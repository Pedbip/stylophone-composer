"""Build original, portable multisamples using only oscillators and seeded noise."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import soundfile as sf
from harmony import frequency, pitch
from score import LOW, PATCHES, SR, fields, number

# Octave tilt, even harmonic level, contact strength, pitch motion in cents.
DEFAULTS = {
    "cross": (0, 1, 0.05, 2),
    "sub": (-5, 0.65, 0, 0),
    "blip": (-2, 0.2, 0.4, 3),
    "arp": (-1, 0.8, 0.08, 2),
    "pluck": (-1, 0.45, 0.1, 1),
    "pad": (-2, 0.75, 0, 4),
    "saw": (0, 1, 0, 2),
}
DECAY = {"blip": 0.065, "arp": 0.19, "pluck": 0.37}


def recipe(data):
    fields(data, "seed voices")
    seed = data.get("seed", 0)
    if type(seed) is not int or not 0 <= seed < 2**32:
        raise ValueError("Use an unsigned 32-bit seed")
    voices = data.get("voices")
    if not isinstance(voices, dict) or not voices:
        raise ValueError("Provide a nonempty voices object")
    for voice, row in voices.items():
        if voice not in (*LOW, *PATCHES):
            raise ValueError(f"Unknown sample voice {voice}")
        fields(row, "low high step tilt even noise motion")
        step = row.get("step", 1)
        if type(step) is not int or not 1 <= step <= 12:
            raise ValueError("step must be 1 to 12 semitones")
        low = pitch(row.get("low", LOW.get(voice, 36)))
        high = pitch(row.get("high", low + (19 if voice in LOW else 35)))
        if not 12 <= low <= high <= 108:
            raise ValueError("Use a sample range within MIDI 12 to 108")
        if voice in LOW and not LOW[voice] <= low <= high < LOW[voice] + 20:
            raise ValueError(f"Choose playable contacts for {voice}")
        tilt, even, noise, motion = DEFAULTS.get(voice, (0, 0.65, 0.48, 2.5))
        settings = (
            number(row.get("tilt", tilt), "tilt", -6, 4),
            number(row.get("even", even), "even", 0, 2),
            number(row.get("noise", noise), "noise", 0, 1),
            number(row.get("motion", motion), "motion", 0, 15),
        )
        for midi in range(low, high + 1, step):
            yield voice, midi, seed, settings


def spectrum(voice, hz, tilt, even):
    # A band-limited periodic waveform with independent harmonic phases.
    ceiling = 16500 if voice == "blip" else 19500
    n = np.arange(1, int(ceiling / hz) + 1)
    f = hz * n
    if voice in LOW:
        # Relaxation pulse. A light diaphragm radiates mostly the fundamental
        # and a cluster around 5 kHz, with little output in the low midrange.
        a = (0.27 + 0.73 * abs(np.sinc(n * 0.036))) / n**0.68
        a *= np.interp(
            f,
            [0, 780, 1150, 1680, 3000, 3700, 4850, 6150, 8000, 11500, 15000, 19500],
            [0.6, 0.95, 0.28, 0.24, 0.45, 0.55, 1.32, 1.29, 0.99, 1.07, 1.17, 0.25],
        )
        a[0] *= 1.45
        a[1:] *= 1 + 0.19 * np.sin(0.016 * hz - 2)
    elif voice == "cross":
        # Narrow pulse, two broad cabinet resonances and a weaker high band.
        a = np.interp(
            f,
            [
                0,
                125,
                200,
                340,
                455,
                640,
                830,
                1200,
                1700,
                2100,
                2700,
                3400,
                4600,
                5700,
                7000,
                10000,
                13500,
                19500,
            ],
            [
                0.025,
                0.055,
                0.17,
                0.56,
                1,
                0.56,
                0.46,
                0.32,
                0.31,
                0.2,
                0.078,
                0.068,
                0.077,
                0.055,
                0.024,
                0.025,
                0.012,
                0.003,
            ],
        )
        a *= 0.82 + 0.18 * np.cos(0.78 * n)
        a[f >= 2500] *= 1 + 0.12 * np.sin(hz * 0.064)
    elif voice == "sub":
        a = np.exp(-1.25 * (n - 1))
    elif voice in DECAY:
        a = (0.7 + 0.3 * np.cos(n * 1.7)) / n**1.15
    else:
        a = 1.0 / n
    a[n % 2 == 0] *= even
    return a * 10 ** (tilt * np.log2(f / 500) / 20)


def generate(voice, midi, seed, settings):
    tilt, even, noise, motion = settings
    rng = np.random.default_rng([seed, midi, *voice.encode("ascii")])
    hz = frequency(midi)
    a = spectrum(voice, hz, tilt, even)
    k = np.arange(1, len(a) + 1)
    phases = -np.pi / 2 + 0.18 * k * np.sin(np.log(k + 1)) + rng.normal(0, 0.14, len(a))
    if voice == "cross":
        phases += 1.35 * np.sin(1.24 * k)
    bins = np.zeros(4097, complex)
    bins[1 : len(a) + 1] = a * np.exp(1j * phases)
    wave = np.fft.irfft(bins)
    wave /= wave.std()
    t = np.arange(round(SR * (1.6 if voice == "pluck" else 0.55))) / SR
    cents = motion * (
        np.sin(2 * np.pi * 5.6 * t + rng.uniform(0, 6.28))
        + 0.35 * np.sin(2 * np.pi * 13 * t)
    )
    if voice in LOW:
        cents += 20 * np.exp(-t / 0.009)
    if voice == "blip":
        cents += 450 * np.exp(-t / 0.011)
    phase = np.cumsum(hz / SR * np.exp2(cents / 1200))
    if voice == "cross":
        phase += 0.06 * (1 - np.exp(-t / 0.004))

    def osc(pos):
        return np.interp(
            (pos % 1) * len(wave), np.arange(len(wave) + 1), np.r_[wave, wave[0]]
        )

    x = osc(phase)
    if voice in ("saw", "pad"):
        x = 0.68 * x + 0.44 * osc(phase * 1.003 + 0.2)
    if voice in DECAY:
        x *= np.exp(-t / DECAY[voice])
    if voice in LOW:
        x *= 1 + 0.35 * np.exp(-t / 0.025)
    x += (
        noise
        * (rng.normal(size=len(t)) + np.sin(2 * np.pi * 1870 * t))
        * np.exp(-t / 0.006)
    )
    x *= np.minimum(1, t / 0.0007) * np.minimum(1, (t[-1] - t) / 0.012)
    x *= min(0.23, 0.94 / np.max(abs(x)))
    return x


def build(data, dest):
    jobs = list(recipe(data))
    dest = Path(dest)
    if dest.exists():
        raise ValueError("Choose a new sample bank folder")
    dest.parent.mkdir(parents=True, exist_ok=True)
    rows = {}
    with TemporaryDirectory(dir=dest.parent) as tmp:
        folder = Path(tmp) / "bank"
        folder.mkdir()
        for voice, midi, seed, settings in jobs:
            key = f"{voice}-{midi}"
            audio = generate(voice, midi, seed, settings)
            sf.write(str(folder / (key + ".flac")), audio, SR, subtype="PCM_24")
            rows[key] = {
                "midi": midi,
                "hz": frequency(midi),
                "loop": voice not in DECAY,
            }
        for name, value in [("bank", rows), ("recipe", data)]:
            (folder / (name + ".json")).write_text(
                json.dumps(value, indent=2) + "\n", encoding="utf8"
            )
        folder.rename(dest)
    return len(rows)
