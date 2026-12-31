"""Run native Composer scores independently and mix their audio on one beat grid."""

import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import mido
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
from score import PATCHES, SR
from synth import loudness

ROOT = Path(__file__).resolve().parents[1]
ENGINES = {
    "stylophone": "stylo.py",
    "omnichord": "omni.py",
    "handpan": "handpan.py",
    "liven-ambient": "liven.py",
    "kaossilator": "kaossilator.py",
    "chiptune": "chip.cjs",
    "handmusic": "handmusic.py",
    "seaboard": "seaboard.py",
    "theremin": "theremin.py",
}


def candidates(name):
    slug = name + "-composer"
    yield ROOT.parent / slug
    for var, folder in (("CODEX_HOME", ".codex"), ("CLAUDE_CONFIG_DIR", ".claude")):
        home = Path(os.environ.get(var) or Path.home() / folder).expanduser()
        yield home / "skills" / slug
        market = "pedbip-" + ("liven" if name == "liven-ambient" else name)
        cache = home / "plugins/cache" / market / slug
        if cache.is_dir():
            for version in sorted(
                cache.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True
            ):
                yield version / "skills" / slug
    yield Path.home() / ".agents/skills" / slug


def locate(name, folder=None):
    if name in ("stylophone", "synth"):
        return ROOT / "scripts/stylo.py"
    if folder:
        base = Path(folder).expanduser()
        roots = (base, base / "skills" / (name + "-composer"))
    else:
        roots = candidates(name)
    for root in roots:
        path = root / "scripts" / ENGINES[name]
        if path.is_file():
            return path.resolve()
    raise FileNotFoundError(
        f"Install {name}-composer or pass --composer-dir {name}=PATH to its trusted checkout or skill."
    )


def directories(args):
    dirs = {"omnichord": args.omnichord_dir} if args.omnichord_dir else {}
    for option in args.composer_dir:
        name, sep, path = option.partition("=")
        if (
            name not in ENGINES
            or name == "stylophone"
            or not sep
            or not path
            or name in dirs
        ):
            raise ValueError(f"Expected one NAME=PATH per companion, got {option}")
        dirs[name] = path
    return dirs


def inventory(args):
    dirs = directories(args)
    for name in ENGINES:
        try:
            status = str(locate(name, dirs.get(name)))
        except FileNotFoundError:
            status = "missing"
        if name == "chiptune" and not shutil.which("node"):
            status += " (Node.js required)"
        print(f"{name:16} {status}")
    print("synth            built into stylophone")


def number(value, label, low, high):
    if type(value) not in (int, float) or not low <= value <= high:
        raise ValueError(f"{label} must be between {low} and {high}")
    return value


def plan(data, only=None):
    if set(data) - {"title", "bpm", "band", "lufs"}:
        raise ValueError(
            "Band fields are title, bpm, band and lufs. Put native options inside each score."
        )
    bpm = number(data.get("bpm"), "bpm", 20, 300)
    parts = data["band"]
    if not isinstance(parts, list) or not 1 <= len(parts) <= 32:
        raise ValueError("Expected 1 to 32 band parts")
    selected = set(only.split(",")) if only else set()
    jobs = []
    for i, part in enumerate(parts, 1):
        if not isinstance(part, dict) or set(part) - {
            "composer",
            "score",
            "at",
            "gainDb",
        }:
            raise ValueError(f"Part {i} accepts composer, score, at and gainDb")
        name = part.get("composer")
        if not isinstance(name, str) or name not in (*ENGINES, "synth"):
            raise ValueError(f"Part {i}: unknown composer. See --list-composers")
        if selected and name not in selected:
            continue
        at = number(part.get("at", 0), "at", 0, 3000)
        gain = number(part.get("gainDb", 0), "gainDb", -60, 12)
        score = part.get("score")
        if not isinstance(score, dict) or any(
            k in score for k in ("band", "stylophone", "omnichord")
        ):
            raise ValueError(
                f"Part {i}: supply one native score without nested ensembles"
            )
        bars = score.get("bars")
        changes = isinstance(bars, list) and any(
            isinstance(b, dict) and ("bpm" in b or "endBpm" in b) for b in bars
        )
        if (
            score.get("bpm", bpm) != bpm
            or "tempoMap" in score
            or changes
            or (name == "chiptune" and score.get("speed", 1) != 1)
        ):
            raise ValueError(
                f"Part {i}: use one constant band BPM, no tempo map or speed change"
            )
        native = dict(score, bpm=bpm)
        if name == "synth":
            tracks = score.get("tracks", [score])
            if not isinstance(tracks, list) or any(
                not isinstance(tr, dict) or tr.get("voice") not in PATCHES
                for tr in tracks
            ):
                raise ValueError(
                    f"Part {i}: choose an explicit synth voice on each track"
                )
        if name == "omnichord":
            native.setdefault("calibration", "stock")
        jobs.append((f"{i:02d}-{name}", name, native, round(at * SR * 60 / bpm), gain))
    missing = selected - {job[1] for job in jobs}
    if missing:
        raise ValueError("Missing band parts: " + ", ".join(sorted(missing)))
    return jobs


def play(folder, name, script, score, args):
    folder.mkdir()
    source = folder / "part.json"
    source.write_text(json.dumps(score, indent=2) + "\n", encoding="utf8")
    dest = folder / "take"
    if name == "chiptune":
        node = shutil.which("node")
        if not node:
            raise ValueError("Chiptune Composer requires Node.js 18+")
        cmd = [node, script, "render", source, dest]
        wav = dest / "mix.wav"
    else:
        cmd = [sys.executable, "-B", script, "--score", source, "--out", dest]
        wav = dest.with_suffix(".wav")
        if name in ("stylophone", "synth"):
            for key in ("preset", "samples", "s1_sf2", "stylopoly"):
                value = getattr(args, key)
                if value:
                    cmd += [
                        "--" + key.replace("_", "-"),
                        value.resolve() if isinstance(value, Path) else value,
                    ]
    result = subprocess.run(
        cmd, cwd=folder, capture_output=True, env=dict(os.environ, PYTHONUTF8="1")
    )
    if result.returncode or not wav.exists():
        error = (result.stderr or result.stdout).decode("utf8", "replace").strip()
        raise ValueError(f"{folder.name}: {error or 'missing mix WAV'}")
    info = sf.info(wav)
    if info.channels not in (1, 2) or not 0 < info.duration <= 600:
        raise ValueError(
            f"{folder.name}: expected mono or stereo audio up to 600 seconds"
        )
    x, rate = sf.read(wav, dtype="float32", always_2d=True)
    if rate != SR:
        divisor = math.gcd(SR, rate)
        x = resample_poly(x, SR // divisor, rate // divisor, axis=0)
    if x.shape[1] == 1:
        x = np.repeat(x, 2, axis=1)
    level = loudness(x)
    if not math.isfinite(level):
        raise ValueError(f"{folder.name}: silent or invalid audio")
    return x, level


def align_midi(source, target, start, bpm):
    """Delay performance events while leaving the conductor at beat zero."""
    midi = mido.MidiFile(source)
    ticks = round(start * bpm * midi.ticks_per_beat / (SR * 60))
    for track in midi.tracks:
        for message in track:
            if message.time or not message.is_meta or message.type == "end_of_track":
                message.time += ticks
                break
    midi.save(target)


def run(data, args):
    if args.solo or args.omnichord_score or args.export_omnichord:
        raise ValueError("Use --only for band scores. Duet options need a duet score.")
    jobs = plan(data, args.only)
    target = number(data.get("lufs", -17), "lufs", -35, -8)
    dirs = directories(args)
    scripts = {name: locate(name, dirs.get(name)) for _, name, *_ in jobs}
    out = str(args.out)
    with TemporaryDirectory() as tmp:
        mix = np.zeros((0, 2), dtype="float32")
        peak = 0
        for key, name, score, start, db in jobs:
            folder = Path(tmp) / key
            x, level = play(folder, name, scripts[name], score, args)
            end = start + len(x)
            if end > SR * 600:
                raise ValueError(f"{key}: the complete band must fit in 600 seconds")
            if end > len(mix):
                mix = np.pad(mix, ((0, end - len(mix)), (0, 0)))
            x *= 10 ** ((-20 + db - level) / 20)
            peak = max(peak, np.max(np.abs(x)))
            mix[start:end] += x
            if args.stems:
                sf.write(folder / "stem.wav", x, SR, subtype="FLOAT")
            print(
                f"{key} | starts {start / SR:.3f} s | {len(x) / SR:.3f} s | {db:+g} dB"
            )
        level = loudness(mix)
        if not math.isfinite(level):
            raise ValueError("Silent or invalid band mix")
        mix_gain = min(
            10 ** ((target - level) / 20), 0.8 / max(peak, np.max(np.abs(mix)))
        )
        mix *= mix_gain
        args.out.parent.mkdir(parents=True, exist_ok=True)
        sf.write(out + ".wav", mix, SR, subtype="PCM_24")
        if args.mp3:
            sf.write(out + ".mp3", mix, SR, compression_level=0.15)
        for key, name, _, start, _ in jobs:
            folder = Path(tmp) / key
            prefix = out + "." + key
            for file in [
                folder / "part.json",
                *folder.rglob("*.mid"),
                *folder.glob("*.tabs.txt"),
            ]:
                suffix = ".tabs.txt" if file.suffix == ".txt" else file.suffix
                if suffix == ".mid":
                    align_midi(file, prefix + suffix, start, data["bpm"])
                else:
                    shutil.copyfile(file, prefix + suffix)
            if args.stems:
                audio = sf.read(folder / "stem.wav", dtype="float32")[0]
                stem = np.zeros_like(mix)
                stem[start : start + len(audio)] = audio * mix_gain
                sf.write(prefix + ".wav", stem, SR, subtype="PCM_24")
        print(
            f"{args.out.name} | {len(mix) / SR:.3f} s | {loudness(mix):.1f} LUFS | peak {np.max(np.abs(mix)):.4f}"
        )
