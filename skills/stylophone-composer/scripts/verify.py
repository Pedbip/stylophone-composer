"""Run deterministic keyboard, synth, arrangement, export and mix checks."""

import json
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import band
import check_band
import ensemble
import make_bank
import mido
import numpy as np
import s1
import samples
import soundfile as sf
import stylopoly
from circuit import rc, vintage_table
from harmony import (
    NAMES,
    QUALITIES,
    frequency,
    name,
    pitch,
    stylus_path,
    tables,
    voicing,
)
from scipy.signal import welch
from score import KEYS, LOW, SR, compile_score, index
from stylo import PINK_SCORE, ROOT, bright_pink, midi_file, render, table, tabs
from synth import mix


def check(condition, label):
    if not condition:
        raise AssertionError(label)


def validate_midi(mid, song):
    check(mid.type == 1 and len(mid.tracks) == len(song.parts) + 1, "Track layout")
    check(abs(mid.length - song.seconds) < 0.002, "MIDI duration")
    for i, t in enumerate(mid.tracks[1:]):
        held = set()
        ons = 0
        for msg in t:
            if msg.type == "note_on":
                check(msg.channel == i and msg.note not in held, "Note pairing")
                held.add(msg.note)
                ons += 1
            if msg.type == "note_off":
                held.remove(msg.note)
        check(
            not held and ons == sum(len(s.points) for s in song.parts[i].strokes),
            "Contact count",
        )


def verify_references():
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        table(folder / "keyboard.csv")
        tables(folder)
        vintage_table(folder / "vintage.csv", KEYS)
        for filename in ("keyboard", "midi", "chords", "sets", "field", "vintage"):
            document = ROOT / "references" / (filename + ".csv")
            generated = folder / document.name
            check(
                document.read_text(encoding="utf8")
                == generated.read_text(encoding="utf8"),
                f"Update {document.name}",
            )
    dictionary = (ROOT / "references/dictionary.md").read_text(encoding="utf8")
    readme = ROOT.parents[1] / "README.md"
    for suffix, intervals in QUALITIES.items():
        distances = " ".join(map(str, intervals))
        notes = " ".join(name(48 + n) for n in intervals)
        row = f"| `C{suffix}` | {distances} | {notes} |"
        check(row in dictionary, f"Update dictionary for C{suffix}")
        if (
            readme.is_file()
            and (ROOT.parents[1] / "compose.py").is_file()
            and ROOT.parent.name == "skills"
        ):
            check(
                row in readme.read_text(encoding="utf8"), f"Update README for C{suffix}"
            )
    print(
        "PASS - all six instrument tables and 63 chord descriptions match the renderer"
    )


def verify_panel(omni):
    # Exercise the companion's score API without requiring private recordings.
    keys = ("C", "Db", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B")
    buttons = ("M", "m", "7", "M7", "m7", "Mm", "Mm7")
    base = dict(model="om84", calibration="stock", bpm=108)
    bars = [{"chord": [key, button]} for key in keys for button in buttons]
    ev, _ = omni.arrange(dict(base, mode="manual", bars=bars))
    check(len(set(ev.buttons.values())) == 84, "OM-84 panel combinations")
    for style in (
        "rock1",
        "rock2",
        "disco",
        "latin",
        "country",
        "march",
        "tango",
        "blues",
        "swing",
        "waltz",
    ):
        meter = {"blues": "6/8", "swing": "6/8", "waltz": 3}.get(style, 4)
        ev, _ = omni.arrange(
            dict(
                base,
                mode="auto",
                meter=meter,
                rhythm=style,
                bars=[{"chord": "Am"}, {"chord": "G7"}],
            )
        )
        check({"drums", "bass", "chord"} <= {e[0] for e in ev}, f"OM-84 {style}")
    print("PASS - 84 chord buttons and ten accompaniment rhythms in the OM-84 engine")


def verify_pitch_library():
    for n in range(128):
        check(pitch(name(n)) == pitch(n) == n, "MIDI range")
    check(
        voicing({"keys": list(range(1, 25))}) == list(range(53, 77)), "Field keyboard"
    )
    check(voicing({"chord": "Dbmaj7/F"}) == [41, 49, 56, 60], "Slash bass")
    check(voicing({"chord": "Bb7", "inversion": 1}) == [62, 65, 68, 70], "Inversion")
    check(voicing({"chord": "D13"}) == [50, 54, 57, 60, 64, 67, 71], "Thirteenth")
    check(voicing({"chord": "F#m7b5"}) == [54, 57, 60, 64], "Half diminished")
    for semitones, root in enumerate(NAMES):
        for quality, intervals in QUALITIES.items():
            spec = {"chord": root + quality}
            chord = voicing(spec)
            check(chord == [48 + semitones + i for i in intervals], "Named voicing")
            for i in range(len(chord)):
                inv = voicing({**spec, "inversion": i})
                check(
                    inv == sorted(inv)
                    and set(n % 12 for n in inv) == set(n % 12 for n in chord),
                    "Chord inversion",
                )
    for mask in range(1, 4096):
        key = {"set": mask}
        chord = voicing(key)
        check(sum(1 << (n % 12) for n in chord) == mask, "Pitch set")
        for base in (33, 45, 57, 69):
            path = stylus_path(key, base)
            check(
                all(0 <= k < 20 for k in path)
                and [(k + base) % 12 for k in path] == [n % 12 for n in chord],
                "Playable path",
            )
    for voice, anchor in zip(("bass", "classic", "lead"), (55, 110, 220)):
        f = [rc(voice, i)[2] for i in range(20)]
        check(abs(f[0] - anchor) < 1e-6 and np.all(np.diff(f) > 0), "Ladder tuning")
        x, _ = mix(
            compile_score(
                {
                    "voice": voice,
                    "tone": "vintage",
                    "drift": 0,
                    "bpm": 60,
                    "seconds": 1.1,
                    "bars": [[[0, 12, 1]]],
                }
            )
        )
        mag = np.abs(np.fft.rfft(x[2400:45600] * np.hanning(43200), n=SR * 4))
        check(abs(mag.argmax() / 4 - f[-1]) < 0.2, "Vintage audio frequency")
    test = compile_score(
        {
            "tracks": [
                {
                    "voice": "classic",
                    "bars": [[[0, {"chord": "Cmaj7", "octave": 4}, 2]]],
                },
                {
                    "voice": "cross",
                    "bars": [
                        {
                            "steps": [{"chord": "Cmaj7"}, None, {"set": 145}, 60],
                            "swing": 0.2,
                        }
                    ],
                },
            ]
        }
    )
    check(
        len(test.parts[0].strokes) == 4 and len(test.parts[1].strokes) == 8,
        "Chord paths",
    )
    check(test.parts[1].strokes[-1].start == 3.2, "Swing")
    validate_midi(midi_file(test), test)
    print(
        f"PASS - 128 notes, {12 * len(QUALITIES)} chords and inversions, 4095 pitch sets, vintage oscillator and grid"
    )


def verify_s1():
    wave = np.array([0.0, 0.5, 1.0, -0.5, 0.0])
    pos = np.array([0, 1, 2, 3, 3.5, 4, 4.5, 7, 10], dtype=float)
    check(
        np.allclose(
            s1.play(((wave, 1, 4),), pos), [0, 0.5, 1, -0.5, 0, 0.5, 0.75, 0.5, 0.5]
        ),
        "SF2 loop and interpolation",
    )
    with TemporaryDirectory() as tmp:
        f = Path(tmp) / "bad.sf2"
        f.write_bytes(b"RIFF")
        try:
            s1.load(f)
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid S-1 SoundFont accepted")
    for tone in stylopoly.TONES:
        song = compile_score({"voice": "lead", "tone": tone, "bars": [[[0, 3, 0.45]]]})
        try:
            mix(song)
        except ValueError as e:
            check("--stylopoly" in str(e), "Missing StyloPoly file hint")
        else:
            raise AssertionError("Missing StyloPoly bank accepted")
    for tone in s1.TONES:
        song = compile_score({"voice": "lead", "tone": tone, "bars": [[[0, 1, 1]]]})
        try:
            mix(song)
        except ValueError as e:
            check("--s1-sf2" in str(e), "Missing S-1 file hint")
        else:
            raise AssertionError("Missing S-1 file accepted")
    print("PASS - SoundFont loops, missing files and version validation")


def verify_recordings():
    errors = []
    for i, key in enumerate(KEYS):
        song = compile_score(
            {
                "bpm": 60,
                "voice": "classic",
                "tone": "sampled",
                "drift": 0,
                "bars": [[[0, key, 1.65]]],
                "seconds": 1.8,
            }
        )
        x, _ = mix(song)
        y = x[4800:74400]
        spec = abs(np.fft.rfft(y * np.hanning(len(y)), n=SR * 8))
        errors.append(abs(spec.argmax() / 8 - frequency(57 + i)))
        check(np.std(y[-12000:]) > 0.01, "Sustain past loop seam")
    check(max(errors) < 0.5, "Sampled contact tuning")
    print(f"20 recorded contacts, max pitch error {max(errors):.3f} Hz")
    for key in (
        "brute-bass",
        "brute-blip",
        "volca-bass",
        "volca-ring",
        "moog-blip",
        "mono-bass",
    ):
        song = compile_score(
            {"voice": "cross", "sample": key, "echo": 0, "bars": [[[0, "C4", 0.75]]]}
        )
        x, _ = mix(song)
        check(np.isfinite(x).all() and abs(x).max() > 0.01, key)
    song = compile_score(
        {
            "voice": "lead",
            "tone": "sampled-pink",
            "bars": [[[0, {"from": 1, "to": 12, "over": 0.25}, 1.7, 0.8, 24]]],
        }
    )
    check(abs(mix(song)[0]).max() > 0.01, "Sampled slide and vibrato")
    with TemporaryDirectory() as tmp:
        path = Path(tmp)
        (path / "bank.json").write_text('{"cross-69":{"midi":69,"hz":440,"loop":true}}')
        sf.write(
            path / "cross-69.flac",
            np.sin(2 * np.pi * 440 * np.arange(SR // 5) / SR),
            SR,
        )
        song = compile_score(
            {"voice": "cross", "echo": 0, "bpm": 60, "bars": [[[0, "A3", 1.1]]]}
        )
        x, _ = mix(song, bank=samples.load(path))
        required = compile_score(
            {
                "voice": "cross",
                "sample": "bank",
                "echo": 0,
                "bpm": 60,
                "bars": [[[0, "A3", 1.1]]],
            }
        )
        check(
            np.array_equal(mix(required, bank=samples.load(path))[0], x),
            "Explicit synth bank",
        )
        try:
            mix(required)
        except ValueError as e:
            check("--samples" in str(e), "Missing synth recordings hint")
        else:
            raise AssertionError("Missing synth bank accepted")
        check(abs(np.fft.rfft(x[2400:50400, 0])).argmax() == 220, "Local synth bank")
        local = {
            "lead-69": {"midi": 69, "hz": 440, "loop": True},
            "lead-76": {"midi": 76, "hz": 660, "loop": True},
        }
        (path / "bank.json").write_text(json.dumps(local))
        for key, row in local.items():
            sf.write(
                path / (key + ".flac"),
                np.sin(2 * np.pi * row["hz"] * np.arange(SR // 5) / SR),
                SR,
            )
        bank = samples.load(path)
        check(samples.nearest(bank["lead"], 74)[1] == 660, "Nearest recorded contact")
        stylus = {
            "voice": "lead",
            "bpm": 60,
            "drift": 0,
            "tone": "bank",
            "bars": [
                [
                    [0, "C5", 1.1],
                    [1.4, {"from": 4, "to": 7, "over": 0.15}, 0.6, 0.7, 15],
                ]
            ],
        }
        song = compile_score(stylus)
        x, _ = mix(song, bank=bank)
        check(
            abs(np.fft.rfft(x[2400:50400])).argmax() == 523
            and np.std(x[72000:90000]) > 0.01,
            "Bank pitch and slide",
        )
        try:
            mix(song)
        except ValueError as exc:
            check("--samples" in str(exc), "Useful missing bank error")
        else:
            raise AssertionError("Missing private bank accepted")
        default = compile_score(dict(stylus, tone="sampled"))
        check(
            np.array_equal(mix(default, bank=bank)[0], mix(default)[0]),
            "Explicit tone unchanged",
        )


def verify_duet():
    score = json.loads((ROOT / "assets/afterglow.json").read_text(encoding="utf8"))
    harp, sty, players, settings = ensemble.prepare(score)
    check(
        harp["bars"][0]["chord"] == "Am7" and harp["bars"][2]["chord"] == "-",
        "Harmony and rests",
    )
    check("chordFrom" in score["omnichord"]["bars"][0], "Non-destructive conversion")
    for bad in (
        dict(score, players=["both"]),
        dict(score, omnichord=dict(score["omnichord"], bpm=40)),
    ):
        try:
            ensemble.prepare(bad)
        except ValueError:
            continue
        raise AssertionError("Invalid timeline accepted")
    with TemporaryDirectory() as tmp:
        path = Path(tmp)
        args = SimpleNamespace(
            out=path / "part",
            omnichord_score=None,
            solo=None,
            export_omnichord=True,
            omnichord_dir=None,
            mp3=False,
            stems=True,
        )
        ensemble.run(score, args, render)
        check(
            json.loads((path / "part.omnichord.json").read_text()) == harp,
            "Omnichord handoff",
        )
        try:
            ensemble.locate()
        except FileNotFoundError:
            print("Partner not installed. Audio duet test skipped.")
            return
        args.out = path / "duo"
        args.export_omnichord = False
        ensemble.run(score, args, render)

        def read(name):
            return sf.read(path / ("duo." + name))[0]

        a, b = read("omnichord.wav"), read("stylophone.wav")
        check(np.max(abs(a + b - read("wav"))) < 1e-6, "Aligned buses")
        check(
            np.max(
                abs(
                    sum(sf.read(p)[0] for p in path.glob("duo.stylophone.take-*.wav"))
                    - b
                )
            )
            < 1e-6,
            "Aligned duet takes",
        )
        check(
            abs(b[: 4 * SR]).max() < 1e-6 and abs(a[6 * SR : 9 * SR]).max() < 1e-5,
            "Alternating solo bars",
        )
        portable = json.loads((path / "duo.duet.json").read_text())
        check(
            ensemble.prepare(portable)[1]["tracks"][-1]["bars"][4], "Expanded follower"
        )
        mid = mido.MidiFile(path / "duo.mid")
        check(abs(mid.length - len(a) / SR) < 0.002, "Duet MIDI timing")
        check(
            all(
                m.channel != 9
                for t in mid.tracks[-4:]
                for m in t
                if hasattr(m, "channel")
            ),
            "Percussion channel reserved",
        )
        print("PASS - Omnichord exchange, bar switches, stems and MIDI")
        omni, _ = ensemble.engines(None)
        if (ensemble.locate() / "tape_timing.py").is_file():
            check("tape_timing" in sys.modules, "Omnichord local rhythm timing")
        if (ensemble.locate() / "models.py").is_file() or (
            ensemble.locate() / "tape_timing.py"
        ).is_file():
            verify_panel(omni)
        if hasattr(omni, "TempoMap"):
            args.out = path / "change"
            score["omnichord"]["bars"][2]["bpm"] = 120
            score["omnichord"]["bars"][4]["endBpm"] = 90
            ensemble.run(score, args, render)
            midi = mido.MidiFile(path / "change.mid")
            duration = sf.info(path / "change.wav").duration
            check(abs(midi.length - duration) < 0.002, "Changing tempo MIDI")
            check(
                (path / "change.stylophone.tempo.json").is_file(),
                "Partner tempo sidecar",
            )
            onset = 8 * 60 / score["bpm"]
            audio = sf.read(path / "change.stylophone.wav")[0]
            check(
                abs(audio[: round(onset * SR)]).max() < 1e-6
                and abs(audio[round(onset * SR) : round((onset + 0.1) * SR)]).max()
                > 0.005,
                "Muted bar tempo retained",
            )
            check(sum(m.type == "set_tempo" for m in midi.tracks[0]) > 3, "Tempo ramp")
            print(
                "PASS - tempo change on a muted Omnichord bar, ramp and conductor track"
            )


def verify_generated():
    bank = samples.generated()
    data = json.loads((ROOT / "assets/generated/recipe.json").read_text())
    jobs = list(make_bank.recipe(data))
    check(len(jobs) == sum(map(len, bank.values())) == 174, "Generated library")
    for voice, midi, seed, settings in jobs:
        x, hz, loop = bank[voice][midi]
        check(
            hz == frequency(midi) and loop == (voice not in make_bank.DECAY),
            "Root and loop",
        )
        check(
            np.max(abs(x - make_bank.generate(voice, midi, seed, settings))) < 2e-6,
            "Generated sample recall",
        )
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "test"
        small = {
            "seed": 8,
            "voices": {
                "cross": {"low": "A2", "high": "A2", "tilt": 2},
                "lead": {"step": 3},
            },
        }
        check(make_bank.build(small, path) == 8, "Custom sample count")
        check(set(samples.load(path)["cross"]) == {45}, "Single note generation")
        try:
            make_bank.build(small, path)
        except ValueError:
            pass
        else:
            raise AssertionError("Replaced an existing bank")
        for invalid in [
            {"step": 0},
            {"noise": 1.1},
            {"low": 12},
            {"tilt": float("nan")},
            {"path": "a"},
        ]:
            try:
                list(make_bank.recipe({"voices": {"lead": invalid}}))
            except ValueError:
                continue
            raise AssertionError(f"Invalid voice recipe {invalid}")
    score = json.loads((ROOT / "assets/freehand.json").read_text())
    song = compile_score(score)
    master, layers = mix(song, stems=True)
    check(np.allclose(master, sum(layers)), "Generated stems")
    check(
        np.array_equal(master, mix(song, bank={"cross": {1: None}})[0]),
        "Generated bank priority",
    )
    for track in score["tracks"]:
        track.pop("eq")
        track.pop("contact", None)
    plain = compile_score(score)
    check(midi_file(plain).tracks == midi_file(song).tracks, "Effects preserve MIDI")
    dry = mix(plain)[0]
    check(not np.array_equal(dry, master), "Audible effects")
    score["tracks"][0]["eq"] = [[500, 0, 1]]
    check(np.array_equal(dry, mix(compile_score(score))[0]), "Flat EQ bypass")
    print(
        "PASS - 174 generated samples, editable recipes, bank priority, EQ and contact"
    )


def verify_pink():
    expected = json.loads(PINK_SCORE.read_text(encoding="utf8"))
    score = {key: expected[key] for key in ("bpm", "seconds")}
    score["tracks"] = [
        {key: track[key] for key in ("name", "voice", "bars")}
        for track in expected["tracks"]
    ]
    check(bright_pink(score) == (False, False) and score == expected, "Pink defaults")
    check(bright_pink(score) == (False, False) and score == expected, "Pink recall")
    lead = {"voice": "lead", "gain": 0.3, "bars": [[[0, 5, 1]]]}
    check(
        bright_pink(lead) == (False, False)
        and lead["gain"] == 0.3
        and lead["tone"] == "bright-pink",
        "Lead defaults",
    )
    compile_score(lead)
    mono = {"output": "speaker", "bars": [[[0, 3, 1]]]}
    bright_pink(mono)
    check(compile_score(mono).parts[0].pan == 0, "Mono keeps centered pan")
    cross = {"voice": "cross", "bars": [[[0, "A2", 1]]]}
    duet = {"stylophone": cross, "bars": [{"chord": "Am"}]}
    check(
        bright_pink(duet) == (False, False)
        and "echo" not in duet
        and cross["sample"] == "bright-pink",
        "Cross duet",
    )
    compile_score(cross)
    explicit = {"voice": "classic", "tone": "generated", "bars": [[[0, 1, 1]]]}
    check(
        bright_pink(explicit) == (False, False) and "eq" not in explicit,
        "Explicit tone",
    )
    oscillator = {"voice": "cross", "mod": 0.4, "bars": [[[0, "A2", 1]]]}
    bright_pink(oscillator)
    check("sample" not in oscillator, "Explicit oscillator")
    check(bright_pink(score, local=True) == (True, True), "Opt-in private banks")
    for voice, lo in {**LOW, "cross": 41}.items():
        for midi in range(lo, lo + 20):
            x, hz, loop = samples.pink_note(voice, midi)
            check(
                hz == frequency(midi)
                and loop
                and np.isfinite(x).all()
                and np.std(x) > 0.01,
                "Voiced native root",
            )
    # Exercise the real entry point with no developer home, then a broken profile.
    with TemporaryDirectory() as tmp:
        home = Path(tmp)
        env = dict(os.environ, HOME=tmp, USERPROFILE=tmp)
        cmd = [sys.executable, "-B", str(ROOT / "scripts/stylo.py")]
        for run in ("fresh", "profile"):
            if run == "profile":
                cfg = home / ".config/stylophone-composer/bright-pink.json"
                cfg.parent.mkdir(parents=True, exist_ok=True)
                cfg.write_text("invalid profile", encoding="utf8")
            subprocess.run(
                [*cmd, "--out", run, "--stems"], cwd=tmp, env=env, check=True
            )
        for suffix in (".wav", ".take-01-lead.wav", ".take-02-cross.wav"):
            check(
                (home / ("fresh" + suffix)).read_bytes()
                == (home / ("profile" + suffix)).read_bytes(),
                "Native profile independence",
            )
        master, rate = sf.read(home / "fresh.wav")
        check(
            rate == SR and master.shape == (18 * SR, 2) and np.max(abs(master)) < 0.81,
            "Native master",
        )
        y = master.mean(axis=1)
        f, e = welch(y, SR, nperseg=4096)
        check(
            1240 < np.average(f, weights=e) < 1310
            and 0.069 < e[f > 4000].sum() / e.sum() < 0.078,
            "Native brightness",
        )
    print(
        "PASS - native Bright Pink, 60 contacts, 20 synth roots, isolated CLI and private opt-in"
    )


def verify_band():
    full = json.loads((ROOT / "assets/night-platform.json").read_text(encoding="utf8"))
    check(
        {j[1] for j in band.plan(full)} == set(band.ENGINES) | {"synth"},
        "Band example coverage",
    )
    check(len(band.plan(full, "synth,handpan")) == 2, "Band selection")
    synth = {
        "composer": "synth",
        "score": {"voice": "cross", "bars": [[[0, "D3", 0.5]]]},
    }
    lead = {
        "composer": "stylophone",
        "at": 1.5,
        "score": {"voice": "lead", "bars": [[[0, 1, 0.5]]]},
    }
    data = {"bpm": 100, "band": [synth, lead]}
    for bad in [
        dict(synth, composer="../other"),
        dict(synth, at=-1),
        dict(synth, gainDb=float("nan")),
        dict(synth, script="test"),
        dict(synth, score={"band": []}),
        dict(synth, score=lead["score"]),
        dict(synth, score=dict(synth["score"], bpm=90)),
        dict(lead, score={"tempoMap": [[0, 80]]}),
        dict(lead, score={"bars": [{"endBpm": 65}]}),
        {"composer": "chiptune", "score": {"speed": 0.75}},
    ]:
        try:
            band.plan(dict(data, band=[bad]))
        except ValueError:
            continue
        raise AssertionError(f"Invalid band part accepted: {bad}")
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        source = folder / "song.json"
        source.write_text(json.dumps(data), encoding="utf8")
        check_band.verify(source, folder, [])
    print("PASS - band routing, offsets, synth and stylus, MIDI and stem sum")


def main(folder):
    verify_references()
    verify_pink()
    verify_generated()
    verify_s1()
    verify_recordings()
    verify_duet()
    verify_band()
    verify_pitch_library()
    for voice, low in LOW.items():
        for i, k in enumerate(KEYS):
            check(
                index(name(low + i), voice) == i == index(k, voice),
                "Keyboard round trip",
            )
    check(index("Bb3", "classic") == 1 and frequency(69) == 440, "Tuning")
    solo = {"bpm": 60, "bars": [[[0, 8, 1]]], "seconds": 1.2, "drift": 0}
    x, _ = mix(compile_score(solo))
    check(x.ndim == 1 and np.array_equal(x, mix(compile_score(solo))[0]), "Mono recall")
    for key, setting, expected in [
        ("a4", 440, 440),
        ("a4", 432, 432),
        ("voice", "lead", 880),
        ("voice", "bass", 220),
    ]:
        y, _ = mix(compile_score({**solo, key: setting}))
        signal = y[4800:43200]
        peak = np.argmax(np.abs(np.fft.rfft(signal * np.hanning(len(signal)), n=SR)))
        check(peak == expected, "Measured fundamental")
    for setting in ({"output": "speaker"}, {"vibrato": 35}):
        y, _ = mix(compile_score({**solo, **setting}))
        check(not np.allclose(y, x) and np.isfinite(y).all(), "Tone switch")
    slide = {"from": 8, "to": 5, "over": 0.6, "via": "white"}
    song = compile_score({"bars": [[[0, slide, 1]]]})
    check("8>7>6>5" in tabs(song), "Descending white slide")
    slide["via"] = "all"
    check(
        "8>7.5>7>6.5>6>5" in tabs(compile_score({"bars": [[[0, slide, 1]]]})),
        "Chromatic slide",
    )
    for bad in [
        dict(solo, eq=[[0, 1, 1]]),
        dict(solo, eq=[[400, 13, 1]]),
        dict(solo, eq=[[400, 1, 0]]),
        dict(solo, eq=[1]),
        dict(solo, contact=1.01),
        {"bars": [[[0, 2.5, 1]]]},
        {"bars": [[[0, "C7", 1]]]},
        {"bars": [[[0, 3, 1], [0.5, 4, 1]]]},
        {"bars": [[[0, slide, 0.5]]]},
        {"bars": [[[0, 1, 2]]], "seconds": 0.5},
        {"bars": [[[0, 3, 1]]], "bpm": float("nan")},
        {"voice": "pad", "bars": [[[0, "C4", 2], [1, "C4", 1]]]},
        {"voice": "pad", "bars": [[[0, 128, 2]]]},
        {"voice": "arp", "step": 0, "bars": [[]]},
        {"tracks": [{"bars": [[]]}]},
        {"tracks": []},
        {"unrecognized": True},
    ]:
        try:
            compile_score(bad)
        except ValueError:
            continue
        raise AssertionError(f"Expected rejection of {bad}")
    print(
        "PASS - 60 contacts, audio tuning, mono recall, vibrato, speaker, slides and invalid scores"
    )
    bright, _ = mix(compile_score({**solo, "tone": "pocket"}))

    def high_band(y):
        spec = np.abs(np.fft.rfft(y)) ** 2
        return spec[np.fft.rfftfreq(len(y), 1 / SR) > 4000].sum() / spec.sum()

    check(high_band(bright) > high_band(x) * 2, "Pocket high harmonics")
    for asset in ("registers", "pocket-orbit", "tin-and-taps", "pocket-relay"):
        song = compile_score(
            json.loads((ROOT / "assets" / (asset + ".json")).read_text(encoding="utf8"))
        )
        validate_midi(midi_file(song), song)
        if asset == "pocket-relay":
            check(len(song.parts[1].strokes) == 64, "64 steps")
            audio, layers = mix(song, stems=True)
            check(
                len(audio) == SR * 18
                and np.allclose(audio, sum(layers))
                and np.max(np.abs(audio)) <= 0.80001,
                "Relay mix",
            )
            check(
                np.max(np.abs(layers[0][: SR // 3])) == 0
                and np.max(np.abs(layers[1][: SR // 3])) > 0.02,
                "Synth first",
            )
        if asset == "tin-and-taps":
            duo, stems = mix(song, stems=True)
            check([p.voice for p in song.parts] == ["classic", "blip"], "Duet parts")
            check(len(duo) == 18 * SR and np.allclose(duo, sum(stems)), "Duet mix")
            check(
                np.max(np.abs(stems[1])) > 0.03
                and np.max(np.abs(stems[1][: SR // 5])) == 0,
                "Delayed synth response",
            )
    score = {
        "bpm": 120,
        "meter": 3,
        "tail": 1.5,
        "tracks": [
            {"voice": "classic", "bars": [[[0, slide, 1.3, 0.7, 17]]]},
            {"voice": "pad", "gain": 0.32, "bars": [[[0, ["A3", "C4", "E4"], 2]]]},
            {"voice": "sub", "bars": [[[0, "A1", 1]]]},
            {"voice": "arp", "bars": [[[1, ["A4", "E5", "G5", "E5"], 2]]]},
            {"voice": "pluck", "bars": [[[0.5, "C5", 0.25]]]},
            {"voice": "saw", "gain": 0.34, "bars": [[[2, "B3", 0.5]]]},
        ],
    }
    song = compile_score(score)
    check(
        [s.points[0][1] for s in song.parts[3].strokes] == [69, 76, 79, 76],
        "Arpeggio order",
    )
    render(score, folder / "check", mp3=True, stems=True)
    validate_midi(mido.MidiFile(folder / "check.mid"), song)
    info = sf.info(folder / "check.wav")
    check(
        info.subtype == "PCM_24"
        and info.samplerate == SR
        and info.channels == 2
        and info.frames == 3 * SR,
        "WAV format",
    )
    master = sf.read(folder / "check.wav")[0]
    check(
        0.01 < np.abs(master).max() < 0.801 and np.max(np.abs(master[-500:])) < 0.001,
        "Peak and release",
    )
    total = np.zeros_like(master)
    for i, part in enumerate(song.parts, 1):
        layer = sf.read(folder / f"check.take-{i:02d}-{part.voice}.wav")[0]
        check(np.max(np.abs(layer)) > 0.001, "Audible stem")
        total += layer
    check(np.max(np.abs(total - master)) < 1e-6, "Sum of stems")
    mp3 = sf.read(folder / "check.mp3")[0]
    check(
        abs(len(mp3) - 3 * SR) < SR * 0.1 and 0.01 < np.max(np.abs(mp3)) < 1,
        "MP3 playback",
    )
    check(
        "8>7.5" in (folder / "check.tabs.txt").read_text(encoding="utf8"), "Tab export"
    )
    print(
        "PASS - examples, seven synth voices, polyphony, MIDI timing, WAV, MP3, tabs and stem sum"
    )


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "output/test"))
