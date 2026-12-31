"""Render the complete Night Platform example and check every synth pairing."""

import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import band
import mido
import numpy as np
import soundfile as sf
from score import SR


def check(condition, reason):
    if not condition:
        raise AssertionError(reason)


def verify(source, folder, options, only=None):
    out = folder / "mix"
    cmd = [
        sys.executable,
        "-B",
        band.ROOT / "scripts/stylo.py",
        "--score",
        source,
        "--out",
        out,
        "--mp3",
        "--stems",
        *options,
    ]
    if only:
        cmd += ["--only", only]
    subprocess.run(cmd, check=True)
    data = json.loads(source.read_text(encoding="utf8"))
    tracks = band.plan(data, only)
    x, rate = sf.read(out.with_suffix(".wav"), dtype="float32")
    check(rate == SR and x.shape[1] == 2 and 0 < np.max(np.abs(x)) <= 0.80001, "Master")
    check(sf.info(out.with_suffix(".mp3")).frames > 0, "Empty MP3")
    summed = np.zeros_like(x)
    for key, name, score, start, _ in tracks:
        base = str(out) + "." + key
        y, rate = sf.read(base + ".wav", dtype="float32")
        check(
            rate == SR
            and x.shape == y.shape
            and not np.any(y[:start])
            and np.any(y[start:]),
            key,
        )
        summed += y
        check(json.loads(Path(base + ".json").read_text()) == score, "Native score")
        midi = mido.MidiFile(base + ".mid")
        time = 0
        for msg in midi:
            time += msg.time
            if msg.type == "note_on" and msg.velocity:
                check(time >= start / SR - 0.002, f"{key} starts early")
                break
        else:
            raise AssertionError(f"No MIDI notes in {key}")
        if name == "stylophone":
            check(Path(base + ".tabs.txt").is_file(), "Missing tabs")
    check(np.max(np.abs(x - summed)) < 2e-7 * len(tracks), "Stem sum")


def main():
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        source = band.ROOT / "assets/night-platform.json"
        verify(source, folder / "all", sys.argv[1:])
        for name in band.ENGINES:
            verify(source, folder / name, sys.argv[1:], "synth," + name)
    print(
        "PASS - all nine libraries, individual synth pairings, aligned WAVs, MIDI and stem sums"
    )


if __name__ == "__main__":
    main()
