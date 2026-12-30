"""Adapter for Omnichord Composer 3.1. The partner owns its panel, MIDI and bus mix."""

import copy
import importlib
import inspect
import json
import os
import shutil
import sys
from functools import partial
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import soundfile as sf
from score import SR, compile_score, grid

SHARED = ("meter", "bpm", "a4", "tail", "seconds")
REST = {
    "mode": "manual",
    "chord": "-",
    "sync": True,
    "instantOff": 0,
    "rhythm": "off",
    "sweeps": [],
    "bass": [],
}


def locate(folder=None):
    if folder:
        roots = [Path(folder).expanduser()]
    else:
        roots = [
            Path(__file__).resolve().parents[2] / "omnichord-composer",
            Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
            / "skills/omnichord-composer",
            Path.home() / ".claude/skills/omnichord-composer",
        ]
    for root in roots:
        for d in (root, root / "skills/omnichord-composer"):
            if all((d / "scripts" / n).is_file() for n in ("omni.py", "duet.py")):
                return (d / "scripts").resolve()
    raise FileNotFoundError(
        "Install Omnichord Composer 3.1 or pass --omnichord-dir with its trusted checkout or skill. Score export works without it."
    )


def engines(folder):
    # The score never selects Python code. Only installed skills or the explicit CLI can.
    scripts = locate(folder)
    sys.path.insert(0, str(scripts))
    try:
        import duet
        import omni

        if any(Path(m.__file__).resolve().parent != scripts for m in (omni, duet)):
            raise ValueError(
                "Different Omnichord engine already loaded. Use a fresh process."
            )
        # OM-84 loads tape timing lazily on the first locally calibrated bar.
        # Resolve it while the selected companion directory is still on sys.path.
        if (scripts / "tape_timing.py").is_file():
            timing = importlib.import_module("tape_timing")
            if Path(timing.__file__).resolve().parent != scripts:
                raise ValueError("Tape timing belongs to a different Omnichord engine")
        return omni, duet
    finally:
        sys.path.pop(0)


def is_harp(score):
    bars = score.get("bars")
    return bool(
        isinstance(bars, list)
        and bars
        and isinstance(bars[0], dict)
        and "steps" not in bars[0]
    )


def tracks(data):
    result = data.get("tracks", [data])
    if (
        not isinstance(result, list)
        or not result
        or not all(isinstance(t, dict) for t in result)
    ):
        raise ValueError("Expected Stylophone tracks")
    return result


def chord_from(name, parts, i, meter):
    matches = [p for p in parts if p.get("name") == name and "follow" not in p]
    if len(matches) != 1 or not name or len(matches[0].get("bars", [])) <= i:
        raise ValueError(
            f"Bar {i + 1}: chordFrom needs a unique written track named {name!r}"
        )
    bar = matches[0]["bars"][i]
    events = grid(bar, meter) if isinstance(bar, dict) else bar
    if not isinstance(events, list) or any(not isinstance(e, list) for e in events):
        raise ValueError(f"Bar {i + 1}: chordFrom needs written events or a step grid")
    chords = [
        e[1]["chord"]
        for e in events
        if len(e) >= 2 and e[0] == 0 and isinstance(e[1], dict) and "chord" in e[1]
    ]
    if len(chords) != 1:
        raise ValueError(f"Bar {i + 1}: supply one named chord at beat zero on {name}")
    return chords[0]


def variable(score):
    return bool(score.get("tempoMap")) or any(
        isinstance(bar, dict) and ("bpm" in bar or "endBpm" in bar)
        for bar in score["bars"]
    )


def prepare(source, partner=None):
    """Convert either host format into two plain scores and a per-bar part selection."""
    data = copy.deepcopy(source)
    players = data.pop("players", None)
    settings = data.pop("duetMix", None)
    native = "stylophone" in data
    if native:
        if partner is not None or "omnichord" in data:
            raise ValueError("Use only one partner score")
        sty = data.pop("stylophone")
        harp = data
    else:
        if partner is not None and "omnichord" in data:
            raise ValueError("Choose embedded omnichord or --omnichord-score")
        harp = (
            copy.deepcopy(partner)
            if partner is not None
            else data.pop("omnichord", None)
        )
        sty = data
    if not isinstance(harp, dict) or not isinstance(sty, dict) or not is_harp(harp):
        raise ValueError(
            "Provide an Omnichord score with nonempty bars and a Stylophone score"
        )
    if any(k in harp for k in ("samples", "ir")):
        raise ValueError(
            "Omnichord samples and impulse responses are local engine options"
        )
    if "stylophone" in harp or "omnichord" in harp or "omnichord" in sty:
        raise ValueError("Nested partner scores are not supported")
    if "duetMix" in harp:
        if settings is not None:
            raise ValueError("Set duetMix only once")
        settings = harp.pop("duetMix")
    if settings is None:
        settings = {}
    parts = tracks(sty)
    defaults = {
        "bpm": 90 if native else 96,
        "meter": 4,
        "a4": 440,
        "tail": 2.4 if native else 1,
    }
    for key in SHARED:
        if key in harp and key in sty and harp[key] != sty[key]:
            raise ValueError(f"Conflicting {key}. Set a single shared value.")
        if key in sty or key in harp or key in defaults:
            harp[key] = sty[key] = harp.get(key, sty.get(key, defaults.get(key)))
    bpm, meter = harp["bpm"], harp["meter"]
    if type(harp["tail"]) not in (int, float) or not 0 <= harp["tail"] <= 30:
        raise ValueError("Use a tail from 0 to 30 seconds")
    if (
        type(meter) is not int
        or meter not in (3, 4)
        or type(bpm) not in (int, float)
        or not 20 <= bpm <= 300
        or type(harp["a4"]) is not int
        or not 434 <= harp["a4"] <= 446
    ):
        raise ValueError(
            "Duets require 3/4 or 4/4, 20–300 BPM and integer A4 from 434 to 446 Hz"
        )
    count = len(harp["bars"])
    if any(not isinstance(t.get("bars", []), list) for t in parts):
        raise ValueError("Stylophone bars must be an array")
    written = max((len(t.get("bars", [])) for t in parts), default=0)
    if written > count:
        if native:
            raise ValueError("Each Stylophone track must fit the Omnichord bar count")
        harp["bars"].extend(dict(REST) for _ in range(written - count))
        count = written
    if "seconds" in harp or not variable(harp):
        duration = harp.get("seconds", count * meter * 60 / bpm + harp["tail"])
        if type(duration) not in (int, float) or not 1 <= duration <= 600:
            raise ValueError("Use a duet duration of 1 to 600 seconds")
        harp["seconds"] = sty["seconds"] = duration
    sty.setdefault("seed", harp.get("seed", 84 if native else 68))
    if players is None:
        players = ["both"] * count
    if (
        not isinstance(players, list)
        or len(players) != count
        or any(p not in ("both", "omnichord", "stylophone", "rest") for p in players)
    ):
        raise ValueError(
            "players needs one of both, omnichord, stylophone or rest per bar"
        )
    for i, (player, bar) in enumerate(zip(players, harp["bars"])):
        if not isinstance(bar, dict):
            raise ValueError(f"Omnichord bar {i + 1} must be an object")
        if player in ("stylophone", "rest"):
            harp["bars"][i] = {
                **REST,
                **{k: bar[k] for k in ("bpm", "endBpm") if k in bar},
            }
        elif "chordFrom" in bar:
            if "chord" in bar:
                raise ValueError("Choose chord or chordFrom")
            bar["chord"] = chord_from(bar.pop("chordFrom"), parts, i, meter)
    return harp, sty, players, settings


def expand(harp, sty, players, omni, duet):
    # Use the upstream event list for exact contact timings, wraps, stops and memory.
    parts = tracks(sty)
    if any("follow" in t for t in parts):
        ev, _ = omni.arrange(harp)
        for track in parts:
            if "follow" not in track:
                continue
            voice = track.get("voice")
            # v3.1 predates cross. Its follower only needs to know this is a synth.
            if voice == "cross":
                track["voice"] = "saw"
            # 3.3 reads its tempo map from the events. 3.1 takes an explicit BPM.
            extra = (
                {"bpm": harp["bpm"]}
                if "bpm" in inspect.signature(duet.follow).parameters
                else {}
            )
            duet.follow(track, ev, len(players), harp["meter"], **extra)
            track["voice"] = voice
    for track in parts:
        if not isinstance(track.get("bars"), list):
            raise ValueError("Give each track bars or follow")
        for i in range(len(track["bars"])):
            if players[i] in ("omnichord", "rest"):
                track["bars"][i] = []
    song = compile_score(sty)
    for part in song.parts:
        for stroke in part.strokes:
            first = int(stroke.start // song.meter)
            last = int((stroke.end - 1e-9) // song.meter)
            if any(p in ("omnichord", "rest") for p in players[first + 1 : last + 1]):
                raise ValueError(
                    f"{part.title}: shorten the note crossing into a muted bar"
                )
    return song


def write(path, data):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(data, stream, indent=2, ensure_ascii=False, allow_nan=False)
        stream.write("\n")


def scale_takes(stage, src, bus):
    """Apply the partner bus gain to individual 24-bit take exports."""
    raw, _ = sf.read(src, always_2d=True)
    final, _ = sf.read(bus, always_2d=True)
    if raw.shape[1] == 1:
        raw = np.repeat(raw, 2, axis=1)
    gain = np.sum(final * raw) / np.sum(raw * raw)
    for file in stage.glob("stylophone.take-*.wav"):
        x, _ = sf.read(file, always_2d=True)
        if x.shape[1] == 1:
            x = np.repeat(x, 2, axis=1)
        x *= gain
        # Preserve headroom for individual takes even when they cancel in the bus.
        sf.write(
            stage / ("master." + file.name),
            x,
            SR,
            subtype="FLOAT" if abs(x).max() > 1 else "PCM_24",
        )


def deliver(stage, base):
    for file in sorted(stage.glob("master.*")):
        path = Path(str(base) + file.name[len("master") :])
        with path.open("xb") as stream, file.open("rb") as src:
            shutil.copyfileobj(src, stream)


def run(data, args, render):
    base = args.out
    partner = None
    if args.omnichord_score:
        partner = json.loads(args.omnichord_score.read_text(encoding="utf-8-sig"))
    base.parent.mkdir(parents=True, exist_ok=True)
    if any(
        p.name.startswith(base.name + ".") and p.name != base.name + ".json"
        for p in base.parent.iterdir()
    ):
        raise FileExistsError("Choose an unused output prefix for Omnichord work")
    if (
        partner is None
        and is_harp(data)
        and "stylophone" not in data
        and "omnichord" not in data
    ):
        if args.solo == "stylophone" or args.export_omnichord:
            raise ValueError("Supply a joint score for this option")
        omni, _ = engines(args.omnichord_dir)
        omni.render(data, base, args.mp3)
        return
    harp, sty, players, settings = prepare(data, partner)
    if args.export_omnichord:
        write(Path(str(base) + ".omnichord.json"), harp)
        return
    solo = args.solo
    if solo is None:
        if set(players) <= {"omnichord", "rest"}:
            solo = "omnichord"
        elif set(players) <= {"stylophone", "rest"}:
            solo = "stylophone"
    need_engine = (
        variable(harp)
        or solo != "stylophone"
        or any("follow" in t for t in tracks(sty))
    )
    omni, duet = engines(args.omnichord_dir) if need_engine else (None, None)
    timing = None
    if variable(harp):
        if not hasattr(omni, "TempoMap"):
            raise ValueError("Tempo changes require Omnichord Composer 3.3 or later")
        clock = omni.TempoMap(harp)
        seconds = harp.setdefault(
            "seconds", clock.at(len(players) * harp["meter"]) + harp["tail"]
        )
        if not 1 <= seconds <= 600:
            raise ValueError("Use a duet duration of 1 to 600 seconds")
        timing = {
            "seconds": seconds,
            "meter": harp["meter"],
            "bpm": harp["bpm"],
            "tempoMap": harp.get("tempoMap", []),
            "bars": [
                {k: b[k] for k in ("bpm", "endBpm") if k in b} for b in harp["bars"]
            ],
        }
        # Compile on an unwarped beat grid, then retime for audio only.
        sty["bpm"] = max(clock.rates)
        sty["seconds"] = min(600, clock.beats(seconds) * 60 / sty["bpm"])
        render = partial(render, clock=clock, seconds=seconds)
    if solo == "omnichord":
        omni.render(harp, base, args.mp3)
        return
    expand(harp, sty, players, omni, duet)
    if solo == "stylophone":
        render(sty, base, args.mp3, args.stems)
        return
    with TemporaryDirectory() as tmp:
        stage = Path(tmp)
        master = stage / "master"
        first, second = stage / "omnichord", stage / "stylophone"
        write(stage / "master.omnichord.json", harp)
        write(stage / "master.stylophone.json", sty)
        portable = dict(sty)
        if timing:
            write(stage / "master.stylophone.tempo.json", timing)
            portable.update(bpm=harp["bpm"], seconds=harp["seconds"])
        write(
            stage / "master.duet.json",
            {**harp, "stylophone": portable, "duetMix": settings},
        )
        omni.render(harp, first)
        render(sty, second, stems=args.stems)
        duet.combine_midi(
            first.with_suffix(".mid"),
            second.with_suffix(".mid"),
            master.with_suffix(".mid"),
        )
        duet.mix(first, second, master, settings, args.mp3)
        if args.stems:
            scale_takes(
                stage, second.with_suffix(".wav"), stage / "master.stylophone.wav"
            )
        for name in ("omnichord.mid", "stylophone.mid", "stylophone.tabs.txt"):
            if (stage / name).exists():
                (stage / name).rename(stage / ("master." + name))
        deliver(stage, base)
    print("Duet exported to", base)
