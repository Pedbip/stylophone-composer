"""Offline stylus synthesis. Oscillators and optional local recordings."""

import math

import numpy as np
import pyloudnorm as pyln
import s1
import samples as sampler
import stylopoly
from circuit import charge, rc, speaker
from harmony import frequency
from scipy import signal
from score import PATCHES, SR, bottom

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


def oscillator(stroke, song, rng, samples, part):
    tone = part.controls["tone"]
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
        if tone == "vintage":
            _, k_rc, hz = rc(part.voice, midi - bottom(part.voice, tone), song.a4)
        else:
            hz = frequency(midi, song.a4)
        freq[start:stop] = hz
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
    if tone == "pink":
        # Slight settling at the moment of contact and a small pitch flutter.
        cents += 23 * np.exp(-t / 0.012) + 2.1 * np.sin(2 * np.pi * 12.4 * clock)
    cents += part.controls["trim"]
    delta = freq * np.exp2(cents / 1200) / RATE
    phase = np.cumsum(delta) % 1
    # A narrow asymmetric pulse plus the curved charging ramp of a relaxation oscillator.
    saw = ramp(phase, delta)
    pulse = (saw - ramp((phase + 0.36) % 1, delta)) * 0.5
    raw = 0.62 * pulse + 0.48 * saw + 0.10 * (saw * saw - 1 / 3)
    if tone == "vintage":
        raw = charge(saw, k_rc)
    elif tone == "pink":
        # Narrow reset transient plus a curved ramp. A broad fundamental and
        # high partials survive the midrange notch of the small speaker.
        edge = (saw - ramp((phase + 0.042) % 1, delta)) * 0.5
        raw = (
            0.64 * charge(saw, 0.82)
            + 0.51 * edge
            + 0.22 * np.sin(2 * np.pi * (phase - 0.5))
        )
        raw += 0.32 * rng.standard_normal(count) * np.exp(-t / 0.007)
        # Brief tip impact and a damped metal resonance.
        raw += (
            0.63
            * np.sin(2 * np.pi * (1820 * t + 1.9 * (-np.expm1(-t / 0.004))))
            * np.exp(-t / 0.009)
        )
        raw *= np.clip((freq / 550) ** 0.34, 0.52, 1.18)
    elif tone == "pocket":
        # Sharper reset edge and brief stylus contact noise.
        raw = 0.76 * saw + 0.16 * pulse + 0.28 * (saw * saw - 1 / 3)
        raw += 0.10 * rng.standard_normal(count) * np.exp(-t / 0.004)
        raw *= np.clip((freq / 480) ** 0.89, 0.58, 1.42)
    else:
        raw += 0.025 * rng.standard_normal(count) * np.exp(-t / 0.002)
    rise = 0.0023
    if tone == "vintage":
        rise = 0.0038 * (0.47 if part.voice == "lead" else 1)
    elif tone == "pink":
        rise = 0.00085
    attack = -np.expm1(-t / rise)
    end = (stroke.end - stroke.start) * song.beat
    env = attack * np.exp(-np.maximum(t - end, 0) / 0.009)
    if tone == "pink":
        env *= 0.70 + 0.46 * np.exp(-t / 0.035)
    # Mild drive at twice the delivery rate.
    sound = (
        np.tanh((0.95 if tone == "pink" else 0.86 if tone == "pocket" else 1.65) * raw)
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
    if voice == "cross":
        phase += 0.12 * (-np.expm1(-t / 0.006)) + 0.014 * np.sin(
            2 * np.pi * 6.1 * (t + song.beat * stroke.start)
        )
        # Two digital oscillators. Decay controls both the amplifier and
        # the amount of phase modulation from the second oscillator.
        slow = np.exp(-np.maximum(held - ctl["attack"], 0) / ctl["decay"])
        env *= ctl["sustain"] + (1 - ctl["sustain"]) * slow
        other = phase * min(ctl["ratio"] * spread, 0.42 * SR / hz)
        modulator = np.sin(2 * np.pi * other)
        angle = phase + ctl["mod"] * (0.19 + 0.81 * slow) * modulator / (2 * np.pi)
        # Vary pulse width slightly to keep each sustained step alive.
        duty = 0.033 + 0.005 * np.sin(2 * np.pi * 2.7 * t)
        delta = np.full_like(t, hz / SR)
        carrier = ramp(angle % 1, delta)
        pulse = (carrier - ramp((angle + duty) % 1, delta)) * 0.5
        raw = 1.45 * np.tanh(1.4 * (1.02 * pulse + 0.15 * carrier + 0.09 * modulator))
        raw *= np.clip((hz / 170) ** 0.41, 0.7, 1.2)
        # Taper the sidebands into a sine in the extreme MIDI range.
        if hz > 1400:
            blend = min(1, (hz - 1400) / 1800)
            raw = (1 - blend) * raw + blend * np.sin(2 * np.pi * phase)
    elif voice == "blip":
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


def peak_eq(hz, db, q):
    """Peaking biquad with unity response at DC and Nyquist."""
    w = 2 * np.pi * hz / SR
    a = 10 ** (db / 40)
    alpha = np.sin(w) / (2 * q)
    mid = -2 * np.cos(w)
    return np.array(
        [1 + alpha * a, mid, 1 - alpha * a, 1 + alpha / a, mid, 1 - alpha / a]
    ) / (1 + alpha / a)


def take(song, part, rng, length, bank=None):
    tone = part.controls.get("tone")
    group = (bank or {}).get(
        tone if tone in (*s1.TONES, *stylopoly.TONES) else part.voice
    )
    sampled = part.voice in PATCHES and (bool(group) or "sample" in part.controls)
    recorded = tone in (
        "bright-pink",
        "generated",
        "sampled",
        "sampled-pink",
        "bank",
        *s1.TONES,
        *stylopoly.TONES,
    )
    mono = np.zeros(length)
    for stroke in part.strokes:
        a = round(stroke.start * song.beat * SR)
        tail = part.controls.get("release", 0.075)
        b = min(length, round((stroke.end * song.beat + tail) * SR))
        if sampled:
            mono[a:b] += sampler.synth(song, part, stroke, b - a, group)
        elif recorded:
            mono[a:b] += sampler.stylus(song, part, stroke, b - a, rng, group)
        elif part.voice in PATCHES:
            mono[a:b] += synth_note(song, part, stroke, rng, b - a)
        else:
            mono[a:b] += oscillator(stroke, song, rng, b - a, part)
    if tone in stylopoly.TONES and song.output != "line" and group:
        mono = stylopoly.speaker(group, mono)
    elif tone == "s1-speaker":
        mono = s1.speaker(mono, SR)
    elif part.controls.get("tone") == "sampled-pink":
        mono = np.tanh(1.2 * speaker(mono, SR, "pink")) / 1.2
    elif sampled or recorded:
        pass  # The recordings already contain their instrument's filter and output path.
    elif part.voice in PATCHES:
        mono = signal.sosfilt(
            signal.butter(
                2, [24, part.controls["cutoff"]], "bandpass", fs=SR, output="sos"
            ),
            mono,
        )
        if part.voice == "cross":
            mono = speaker(mono, SR, "cross")
    elif part.controls["tone"] in ("pink", "vintage"):
        mode = part.controls["tone"]
        if song.output == "line" and mode == "vintage":
            mode = "vintage-line"
        mono = speaker(mono, SR, mode)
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
    if part.controls.get("contact"):
        # A short broadband tip impact and a damped metal resonance per stroke.
        # Draw after synthesis to keep sample selection and pitch drift intact.
        taps = rng
        t = np.arange(round(0.024 * SR)) / SR
        env = (1 - np.exp(-t / 0.00032)) * np.exp(-t / 0.0048)
        for stroke in part.strokes:
            start = round(stroke.start * song.beat * SR)
            count = min(len(t), length - start)
            noise = taps.normal(size=len(t))
            ring = np.sin(2 * np.pi * t * taps.uniform(4100, 5400))
            hit = np.tanh(noise * 0.8 + 0.85 * ring)
            hit = signal.lfilter([0.19, 0.81, 0.19], [1.0], hit)
            level = part.controls["contact"] * stroke.level * taps.uniform(0.72, 1.0)
            mono[start : start + count] += level * (env * hit)[:count]
    filters = [peak_eq(hz, db, q) for hz, db, q in part.controls["eq"] if db]
    if filters:
        mono = signal.sosfilt(filters, mono)
    mono *= part.gain
    if song.output != "studio":
        return mono
    angle = (part.pan + 1) * np.pi / 4
    stereo = mono[:, None] * [math.cos(angle), math.sin(angle)]
    if part.controls.get("tone") in ("pocket", "pink", "sampled-pink") or (
        part.voice == "cross" and not sampled
    ):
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


def mix(song, stems=False, bank=None):
    length = round(SR * song.seconds)
    fade = np.sin(np.linspace(np.pi / 2, 0, round(SR * song.fade))) ** 2
    parts = []
    master = np.zeros((length, 2) if song.output == "studio" else length)
    peak = 0
    for i, part in enumerate(song.parts):
        x = take(song, part, np.random.default_rng([song.seed, i]), length, bank)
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
