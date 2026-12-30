"""Pitch-corrected contact and hardware recordings. No network or score-supplied paths."""

import json
import re
from functools import lru_cache
from pathlib import Path

import numpy as np
import s1
import soundfile as sf
import stylopoly
from harmony import frequency
from scipy import signal
from score import LOW, PATCHES, SR, bottom

BANK = Path(__file__).resolve().parents[1] / "assets/bank"


def load(folder):
    rows = json.loads((folder / "bank.json").read_text(encoding="utf-8-sig"))
    if not isinstance(rows, dict) or not rows:
        raise ValueError("Expected a nonempty bank.json")
    groups = {}
    for key, row in rows.items():
        if not re.fullmatch(r"[a-z]+-[0-9]{1,3}", key) or key.split("-")[0] not in (
            *PATCHES,
            *LOW,
        ):
            raise ValueError("Local samples use voice-midi keys, e.g. cross-44")
        midi = int(key.split("-")[1])
        if not isinstance(row, dict) or row.get("midi") != midi or not 0 <= midi <= 127:
            raise ValueError(f"Check the root MIDI note of {key}")
        group = groups.setdefault(key.split("-")[0], {})
        if midi in group:
            raise ValueError(f"Duplicate sample root for {key}")
        group[midi] = read(folder, key, row)
    return groups


def read(folder, key, row):
    hz = row.get("hz")
    loop = row.get("loop", False)
    if type(hz) not in (int, float) or not 10 <= hz <= 14000 or type(loop) is not bool:
        raise ValueError(f"Check hz and loop for {key}")
    with sf.SoundFile(str(folder / (key + ".flac"))) as f:
        if f.samplerate != SR or f.channels != 1 or not SR // 20 <= len(f) <= 10 * SR:
            raise ValueError("Samples must be mono 48 kHz FLAC, 0.05–10 seconds")
        x = f.read()
    if abs(x).max() < 1e-6 or (loop and len(x) * hz / SR < 8):
        raise ValueError(f"Silent or too short to loop: {key}")
    return x, hz, loop


@lru_cache(maxsize=26)
def bundled(key):
    rows = json.loads((BANK / "bank.json").read_text(encoding="utf8"))
    return read(BANK, key, rows[key])


@lru_cache(maxsize=1)
def generated():
    return load(BANK.parent / "generated")


@lru_cache(maxsize=1)
def pink_controls():
    return json.loads((BANK.parent / "bright-pink-eq.json").read_text(encoding="utf8"))


@lru_cache(maxsize=1)
def factory_manifest():
    return json.loads((BANK.parent / "generated/bank.json").read_text(encoding="utf8"))


@lru_cache(maxsize=80)
def pink_note(voice, midi):
    """Voice an original factory note with fixed per-key speaker EQ."""
    params = pink_controls()
    role = "cross" if voice == "cross" else "stylus"
    level, *db = params[role][str(midi)]
    # Only the bundled synthetic roots are used, even with a local bank loaded.
    key = f"{voice}-{midi}"
    x, hz, loop = read(BANK.parent / "generated", key, factory_manifest()[key])
    freq = params["hz"]
    gains = 10 ** (np.array([db[0], *db, db[-1]]) / 20)
    taps = signal.firwin2(513, [0, *freq, SR / 2], gains, fs=SR)
    y = signal.oaconvolve(x, taps, mode="same")
    if role == "stylus":
        # The separate contact layer supplies the tip attack.
        t = np.arange(len(y)) / SR
        y /= 1 + 0.35 * np.exp(-t / 0.025)
        # A brighter edge under the initial tap fades into the sustained tone.
        click = signal.firwin(97, [4000, 8100], pass_zero=False, fs=SR)
        y += 0.63 * signal.oaconvolve(y, click, mode="same") * np.exp(-t / 0.032)
    return y * 10 ** (level / 20), hz, loop


def play(sample, position, ratio):
    x, hz, loop = sample
    if ratio > 1.03:
        x = signal.sosfilt(signal.butter(8, 0.93 / ratio, output="sos"), x)
    # Loop a whole number of periods with a raised cosine across the seam.
    if loop and position[-1] >= 0.75 * len(x):
        period = SR / hz
        span = round(round(0.45 * len(x) / period) * period)
        end = int(0.80 * len(x))
        fade = min(int(0.15 * len(x)), round(0.04 * SR))
        x = x[:end].copy()
        w = np.sin(np.linspace(0, np.pi / 2, fade)) ** 2
        x[-fade:] = x[-fade:] * (1 - w) + x[-span - fade : -span] * w
        position = np.where(
            position >= end, end - span + (position - end) % span, position
        )
        x = np.append(x, x[-span])
    return np.interp(position, np.arange(len(x)), x, right=0)


def nearest(group, midi):
    return group[min(group, key=lambda m: (abs(m - midi), m))]


def synth(song, part, stroke, count, group):
    ctl = part.controls
    n = stroke.points[0][1]
    if ctl.get("sample") == "bright-pink":
        sample = pink_note("cross", min(60, max(41, n)))
    elif ctl.get("sample") == "generated":
        sample = nearest(generated()[part.voice], n)
    elif ctl.get("sample", "bank") == "bank":
        if not group:
            raise ValueError(
                f"Provide --samples with recordings for {part.voice} to use sample bank"
            )
        sample = nearest(group, n)
    else:
        sample = bundled(ctl["sample"])
    ratio = frequency(n, song.a4) / sample[1]
    t = np.arange(count) / SR
    age = (stroke.end - stroke.start) * song.beat
    attack = np.sin(np.minimum(np.minimum(age, t) / ctl["attack"], 1) * np.pi / 2) ** 2
    release = np.clip((t - age) / ctl["release"], 0, 1)
    return (
        play(sample, t * SR * ratio, ratio)
        * stroke.level
        * attack
        * np.cos(release * np.pi / 2) ** 2
    )


def stylus(song, part, stroke, count, rng, group=None):
    t = np.arange(count) / SR
    clock = t + stroke.start * song.beat
    cents = part.controls["trim"] + song.drift * (
        0.64 * np.sin(4.13 * clock) + rng.uniform(-0.36, 0.36)
    )
    cents += (
        stroke.vibrato
        * np.sin(2 * np.pi * song.rate * clock)
        * np.minimum(t / 0.095, 1)
    )
    speed = np.exp2(cents / 1200)
    out = np.zeros(count)
    begin = 0
    for i, (_, midi) in enumerate(stroke.points):
        stop = (
            round((stroke.points[i + 1][0] - stroke.start) * song.beat * SR)
            if i + 1 < len(stroke.points)
            else count
        )
        tone = part.controls["tone"]
        pos = np.cumsum(speed[begin:stop]) - speed[begin]
        if tone in stylopoly.TONES:
            x = stylopoly.play(group, midi, pos * (song.a4 / 440), i > 0)
        elif tone in s1.TONES:
            if not group:
                raise ValueError(
                    f"Use --s1-sf2 with Zotn's Stylophone S-1.sf2 for {tone}"
                )
            # The source has one recording per MIDI pitch. Preserve the unit's tuning.
            x = s1.play(group[midi], pos * (song.a4 / 440))
        else:
            if tone == "bright-pink":
                sample = pink_note(part.voice, midi)
            elif tone == "generated":
                sample = nearest(generated()[part.voice], midi)
            elif tone == "bank":
                if not group:
                    raise ValueError(
                        f"Provide --samples with recordings for {part.voice} to use tone bank"
                    )
                sample = nearest(group, midi)
            else:
                sample = bundled(f"contact-{midi - bottom(part.voice, tone) + 1:02}")
            ratio = frequency(midi, song.a4) / sample[1]
            skip = min(round(0.07 * SR), len(sample[0]) // 4) if i else 0
            x = play(sample, pos * ratio + skip, ratio)
        fade = min(64, len(x) // 2)
        if fade:
            w = np.sin(np.linspace(0, np.pi / 2, fade)) ** 2
            x[:fade] *= w
            x[-fade:] *= w[::-1]
        out[begin:stop] = x
        begin = stop
    age = (stroke.end - stroke.start) * song.beat
    if part.controls["tone"] == "s1-speaker":
        # Contact noise excites the case once per stroke, including slides.
        tap = signal.sosfilt(
            signal.butter(2, 3400, "highpass", fs=SR, output="sos"),
            rng.standard_normal(count),
        )
        out += 0.28 * tap * np.exp(-t / 0.005)
    if part.controls["tone"] == "sampled-pink":
        # Blend the upper partials of a driven signal into the close speaker model.
        driven = np.tanh(4.6 * signal.resample_poly(out, 2, 1))
        bright = signal.sosfilt(
            signal.butter(2, 2300, "highpass", fs=2 * SR, output="sos"), driven
        )
        out += 0.53 * signal.resample_poly(bright, 1, 2)
        # A stylus landing excites the case once per gesture, even on long slides.
        out += 0.13 * rng.standard_normal(count) * np.exp(-t / 0.006)
        out += 0.20 * np.sin(2 * np.pi * 1820 * t) * np.exp(-t / 0.009)
        out *= 0.72 + 0.43 * np.exp(-t / 0.036)
    out *= np.exp(-np.maximum(0, t - age) / 0.009)
    if tone in stylopoly.TONES:
        stylopoly.contact(group, rng, round(age * SR), out)
    return out * stroke.level
