"""Offline reader for the user's StyloPoly Decent Sampler 2.2.0 archive."""

import io
import xml.etree.ElementTree as ET
from zipfile import BadZipFile, ZipFile

import numpy as np
import soundfile as sf
from scipy import signal

VOICES = ("stylopoly-1", "stylopoly-2", "stylopoly-3")
TONES = (*VOICES, "stylopoly-pink")
TAGS = ("voice-low", "voice-middle", "voice-high", "noise-on", "noise-off")


def read(z, name, limit):
    if z.getinfo(name).file_size > limit:
        raise ValueError(f"Unexpected size for {name}")
    return z.read(name)


def audio(z, name):
    if not name.startswith(("Samples/", "IR/")) or not name.endswith(".wav"):
        raise ValueError("Expected a StyloPoly audio entry")
    with sf.SoundFile(io.BytesIO(read(z, name, 1000000))) as f:
        if f.channels != 1 or f.samplerate != 48000 or not 1 <= len(f) <= 192001:
            raise ValueError(f"Expected mono 48 kHz for {name}")
        wave = f.read()
    if not np.isfinite(wave).all() or not 0 < np.max(abs(wave)) <= 1.01:
        raise ValueError(f"Invalid audio in {name}")
    return wave


def load(path):
    """Read only the voice groups and impulse response. Do not execute preset scripts."""
    try:
        with ZipFile(path) as z:
            xml = read(z, "StyloPoly.dspreset", 500000)
            if b"<!DOCTYPE" in xml.upper():
                raise ValueError("Unexpected preset")
            groups = {
                g.get("tags"): g.findall("sample")
                for g in ET.fromstring(xml).iter("group")
            }
            if any(len(groups[tag]) != 23 for tag in TAGS[3:]):
                raise ValueError("Unexpected noise group size")
            noise = [
                [audio(z, el.attrib["path"]) for el in groups[tag]] for tag in TAGS[3:]
            ]
            ir = audio(z, "IR/speaker.wav")
            result = {}
            for tone, tag, shift in zip(VOICES, TAGS, (0, 0, 24)):
                notes = {}
                if len(groups[tag]) != 39:
                    raise ValueError("Expected 39 samples per StyloPoly voice")
                for el in groups[tag]:
                    row = el.attrib
                    n = int(row["rootNote"])
                    x = audio(z, row["path"])
                    start, end, fade = (
                        int(row[k]) for k in ("loopStart", "loopEnd", "loopCrossfade")
                    )
                    if not 0 < fade < start < end - fade < end <= len(x):
                        raise ValueError("Invalid StyloPoly loop")
                    w = np.linspace(0, 1, fade)
                    x[end - fade : end] = (
                        x[end - fade : end] * (1 - w) + x[start - fade : start] * w
                    )
                    notes[n + shift] = (x, start, end)
                if set(notes) != set(range(38 + shift, 77 + shift)):
                    raise ValueError("Incomplete StyloPoly keyboard")
                result[tone] = (notes, noise, ir)
            result["stylopoly-pink"] = (
                result["stylopoly-1"][0],
                noise,
                ir,
                result["stylopoly-2"][0],
            )
            return result
    except (KeyError, ET.ParseError, BadZipFile, IndexError) as exc:
        raise ValueError("Use the original StyloPoly-DecentSampler-2.2.0.zip") from exc


def play(group, midi, position, slide):
    if not group:
        raise ValueError("Provide --stylopoly with your StyloPoly Decent Sampler ZIP")
    if len(group) == 4:
        return play(group[:3], midi, position, slide) + 0.43 * play(
            (group[3],), midi, position, slide
        )
    notes = group[0]
    root = min(notes, key=lambda k: abs(k - midi))
    x, start, end = notes[root]
    ratio = 2 ** ((midi - root) / 12)
    if ratio > 1.03:
        x = signal.sosfilt(signal.butter(8, 0.93 / ratio, output="sos"), x)
    pos = position * ratio + (4800 if slide else 0)
    pos = np.where(pos >= end, start + (pos - end) % (end - start), pos)
    return np.interp(pos, np.arange(end + 1), np.append(x[:end], x[start]))


def contact(group, rng, release, out):
    for offset, choices in zip((0, release), group[1]):
        noise = choices[rng.integers(len(choices))]
        count = min(len(out) - offset, len(noise))
        if count > 0:
            tap = noise[:count].copy()
            fade = min(240, count)
            tap[-fade:] *= np.linspace(1, 0, fade)
            out[offset : offset + count] += 0.5 * tap


def speaker(group, mono):
    ir = group[2]
    wet = signal.oaconvolve(mono, ir)[: len(mono)] / np.linalg.norm(ir)
    if len(group) == 4:
        # Custom near-field mix. Keep the fundamental and soften the case resonance.
        bands = [
            0,
            180,
            350,
            800,
            1150,
            2000,
            2850,
            3450,
            4600,
            6200,
            8100,
            10500,
            16000,
            24000,
        ]
        gains = [-22, -12, -2, 0, -4, -3, -7, -5, 4, 6, 5, 1, 0, -16]
        taps = signal.firwin2(257, bands, np.power(10, np.array(gains) / 20), fs=48000)
        return signal.oaconvolve(mono + 0.17 * wet, taps, mode="same")
    return wet
