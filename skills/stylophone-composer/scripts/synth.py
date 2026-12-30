"""Offline stylus synthesis. No samples, device access or network calls."""

import math

import numpy as np
import pyloudnorm as pyln
from scipy import signal
from score import PATCHES, SR, frequency

OS = 2
RATE = OS * SR


def ramp(phase, delta):
    """Band-limit the reset edge with a polynomial step correction."""
    wave = 2 * phase - 1
    left = phase < delta
    right = phase > 1 - delta
    wave[left] += (1 - phase[left] / delta[left]) ** 2
    wave[right] -= (1 + (phase[right] - 1) / delta[right]) ** 2
    return wave


def oscillator(stroke, song, rng, samples, tone):
    count = samples * OS
    t = np.arange(count) / RATE
    freq = np.empty(count)
    start = 0
    for i, (at, midi) in enumerate(stroke.points):
        stop = (
            round((stroke.points[i + 1][0] - stroke.start) * song.beat * RATE)
            if i + 1 < len(stroke.points)
            else count
        )
        freq[start:stop] = frequency(midi, song.a4)
        start = stop
    # Only the attack opens the gate. Pitch settles briefly at each new contact.
    if len(stroke.points) > 1:
        k = math.exp(-1 / (RATE * 0.0014))
        freq = signal.lfilter([1 - k], [1, -k], freq, zi=[k * freq[0]])[0]
    clock = t + stroke.start * song.beat
    cents = song.drift * (0.64 * np.sin(4.13 * clock) + rng.uniform(-0.36, 0.36))
    cents += (
        stroke.vibrato
        * np.sin(2 * np.pi * song.rate * clock)
        * np.minimum(t / 0.095, 1)
    )
    delta = freq * np.exp2(cents / 1200) / RATE
    phase = np.cumsum(delta) % 1
    # A narrow asymmetric pulse plus the curved charging ramp of a relaxation oscillator.
    saw = ramp(phase, delta)
    pulse = (saw - ramp((phase + 0.36) % 1, delta)) * 0.5
    raw = 0.62 * pulse + 0.48 * saw + 0.10 * (saw * saw - 1 / 3)
    if tone == "pocket":
        # Sharper reset edge and brief stylus contact noise.
        raw = 0.76 * saw + 0.16 * pulse + 0.28 * (saw * saw - 1 / 3)
        raw += 0.10 * rng.standard_normal(count) * np.exp(-t / 0.004)
        raw *= np.clip((freq / 480) ** 0.89, 0.58, 1.42)
    else:
        raw += 0.025 * rng.standard_normal(count) * np.exp(-t / 0.002)
    attack = -np.expm1(-t / 0.0023)
    end = (stroke.end - stroke.start) * song.beat
    env = attack * np.exp(-np.maximum(t - end, 0) / 0.009)
    # Mild drive at twice the delivery rate.
    sound = (
        np.tanh((0.86 if tone == "pocket" else 1.65) * raw)
        * env
        * (0.90 + 0.1 * np.exp(-t / 0.038))
    )
    return signal.resample_poly(sound, 1, OS) * stroke.level


def synth_note(song, part, stroke, rng, count):
    """Independent envelopes and oscillators for each synth note."""
    t = np.arange(count) / SR
    voice, ctl = part.voice, part.controls
    hz = frequency(stroke.points[0][1], song.a4)
    age = (stroke.end - stroke.start) * song.beat
    held = np.minimum(t, age)
    attack = np.sin(np.minimum(held / ctl["attack"], 1) * np.pi / 2) ** 2
    release = np.maximum(0, (t - age) / ctl["release"])
    env = (
        attack * np.cos(np.minimum(1, release) * np.pi / 2) ** 2 * np.exp(-2 * release)
    )
    phase = hz * t
    spread = 2 ** (ctl["detune"] / 1200)
    if voice == "blip":
        # Pitch falls into a short hollow tone, with a click on the front.
        sweep = phase + 0.52 * hz * 0.009 * (-np.expm1(-t / 0.009))
        mod = 3.6 * np.exp(-t / 0.027) * np.sin(2 * np.pi * phase * spread * 1.5)
        raw = np.sin(2 * np.pi * sweep + mod) * np.exp(-t / 0.045)
        raw += 0.42 * rng.standard_normal(count) * np.exp(-t / 0.005)
        raw = np.tanh(raw * 1.8)
    elif voice == "sub":
        # Keep the fundamental stable and let brighter harmonics decay first.
        cycle = 2 * np.pi * (phase + 0.055 * (1 - np.exp(-t / 0.018)))
        raw = (
            0.81 * np.sin(cycle)
            + 0.27 * np.sin(2 * cycle * spread)
            + 0.17 * np.sin(3 * cycle) * np.exp(-t / 0.12)
        )
        raw = np.tanh(1.32 * raw) * (0.72 + 0.28 * np.exp(-t / 0.14))
    elif voice == "pluck":
        mod = 2.1 * np.exp(-t / 0.11) * np.sin(2 * np.pi * phase * spread * 2)
        raw = np.sin(2 * np.pi * phase + mod) * np.exp(-t / 0.37)
    else:

        def saw(ratio):
            return ramp(
                (phase * ratio + rng.random()) % 1, np.full_like(t, hz * ratio / SR)
            )

        raw = 0.50 * saw(spread) + 0.50 * saw(1 / spread)
        if voice == "pad":
            raw = (0.76 * raw + 0.24 * np.sin(2 * np.pi * phase)) * (
                0.91 + 0.09 * np.sin(2 * np.pi * 0.43 * t)
            )
        elif voice == "arp":
            raw = (raw + 0.3 * np.sin(2 * np.pi * phase)) * np.exp(-t / 0.17)
        else:
            raw = np.tanh(1.45 * raw)
    return raw * env * stroke.level


def take(song, part, rng, length):
    mono = np.zeros(length)
    for stroke in part.strokes:
        a = round(stroke.start * song.beat * SR)
        tail = part.controls.get("release", 0.075)
        b = min(length, round((stroke.end * song.beat + tail) * SR))
        if part.voice in PATCHES:
            mono[a:b] += synth_note(song, part, stroke, rng, b - a)
        else:
            mono[a:b] += oscillator(stroke, song, rng, b - a, part.controls["tone"])
    if part.voice in PATCHES:
        mono = signal.sosfilt(
            signal.butter(
                2, [24, part.controls["cutoff"]], "bandpass", fs=SR, output="sos"
            ),
            mono,
        )
    elif part.controls["tone"] == "pocket":
        # Small speaker coloration, usable inside a stereo mix.
        mono = signal.sosfilt(
            signal.butter(2, [370, 12400], "bandpass", fs=SR, output="sos"), mono
        )
        mono = np.tanh(1.15 * mono)
        mono += 0.42 * signal.lfilter(*signal.iirpeak(615, 2.35, fs=SR), mono)
        mono += 1.12 * signal.lfilter(*signal.iirpeak(5250, 1.5, fs=SR), mono)
        mono = signal.sosfilt(
            signal.butter(2, 240, "highpass", fs=SR, output="sos"), mono
        )
    elif song.output == "speaker":
        mono = signal.sosfilt(
            signal.butter(2, [310, 4300], "bandpass", fs=SR, output="sos"), mono
        )
        mono += 0.42 * signal.lfilter(*signal.iirpeak(1650, 1.4, fs=SR), mono)
        mono = np.tanh(1.9 * mono)
    else:
        mono = signal.sosfilt(
            signal.butter(2, [48, 5400], "bandpass", fs=SR, output="sos"), mono
        )
    mono *= part.gain
    if song.output != "studio":
        return mono
    angle = (part.pan + 1) * np.pi / 4
    stereo = mono[:, None] * [math.cos(angle), math.sin(angle)]
    if part.controls.get("tone") == "pocket":
        # Early reflections approximate a nearby microphone.
        for ms, channel, amount in [
            (5.7, 0, 0.23),
            (8.9, 1, 0.27),
            (14.8, 1, -0.16),
            (17.9, 0, 0.14),
            (23.5, 1, 0.11),
            (28.2, 0, 0.1),
        ]:
            lag = round(ms * SR / 1000)
            stereo[lag:, channel] += amount * stereo[:-lag, channel]
    if part.voice == "pad":
        # Opposite-polarity side signal keeps the dry center intact in mono.
        time = np.arange(length)
        delay = SR * (0.015 + 0.0028 * np.sin(time * 2 * np.pi * 0.31 / SR))
        side = np.interp(time - delay, time, mono, left=0) * 0.30 * (1 - abs(part.pan))
        stereo[:, 0] += side
        stereo[:, 1] -= side
    if song.echo and part.controls["send"]:
        dark = signal.sosfilt(signal.butter(2, 2900, fs=SR, output="sos"), mono)
        for i in range(1, 6):
            delay = round(SR * song.beat * 0.75 * i)
            if delay >= length:
                break
            stereo[delay:, i % 2] += (
                dark[:-delay] * song.echo * part.controls["send"] * 0.48 ** (i - 1)
            )
    return stereo


def loudness(x):
    if len(x) < SR * 0.4:
        x = np.pad(x, [(0, SR - len(x))] + [(0, 0)] * (x.ndim - 1))
    return pyln.Meter(SR).integrated_loudness(x)


def mix(song, stems=False):
    length = round(SR * song.seconds)
    fade = np.sin(np.linspace(np.pi / 2, 0, round(SR * song.fade))) ** 2
    parts = []
    master = np.zeros((length, 2) if song.output == "studio" else length)
    peak = 0
    for i, part in enumerate(song.parts):
        x = take(song, part, np.random.default_rng([song.seed, i]), length)
        x[-len(fade) :] *= fade if x.ndim == 1 else fade[:, None]
        master += x
        peak = max(peak, np.max(np.abs(x)))
        if stems:
            parts.append(x)
    peak = max(peak, np.max(np.abs(master)))
    if not np.isfinite(peak) or peak < 1e-10:
        raise ValueError("No usable signal")
    level = loudness(master)
    gain = min(0.8 / peak, 10 ** ((song.lufs - level) / 20))
    master *= gain
    for x in parts:
        x *= gain
    return master, parts
