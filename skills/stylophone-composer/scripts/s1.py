"""Local playback adapter for Zotn's Stylophone S-1 (2021 Analogue Sound version)."""

import hashlib
import struct

import numpy as np
from scipy import signal

TONES = ("s1-pure", "s1-vibrato", "s1-both", "s1-speaker")
# This adapter only implements the zone layout of the July 2024 Polyphone release.
DIGEST = "aafc69b08108fb30c967ecae361bd491af294040cb5192fcac177e40ea6c83c0"


def chunks(data):
    i = 0
    while i < len(data):
        key, n = struct.unpack_from("<4sI", data, i)
        yield key, data[i + 8 : i + 8 + n]
        i += 8 + n + n % 2


def load(path):
    with path.open("rb") as src:
        data = src.read(2304217)
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError(
            "Expected the original Stylophone S-1.sf2 by Zotn (July 2024). See references/samples.md."
        )
    lists = {v[:4]: dict(chunks(v[4:])) for k, v in chunks(data[12:]) if k == b"LIST"}
    pcm = np.frombuffer(lists[b"sdta"][b"smpl"], dtype="<i2") / 32768
    headers = struct.iter_unpack("<20sIIIIIBbHH", lists[b"pdta"][b"shdr"])
    groups = {tone: {} for tone in TONES}
    for header in headers:
        name, a, b, start, end, rate, midi, *_ = header
        if name.startswith(b"EOS"):
            break
        tone = "s1-" + name.split(b"-")[0].decode("ascii")
        groups[tone][midi] = ((pcm[a:b], start - a, end - a),)
    for midi in range(45, 89):
        groups["s1-both"][midi] = groups["s1-pure"][midi] + groups["s1-vibrato"][midi]
    groups["s1-speaker"] = groups["s1-vibrato"]
    return groups


def play(layers, position):
    """Each recorded layer keeps its own attack and its original loop points."""
    out = np.zeros_like(position, dtype=float)
    for wave, start, end in layers:
        pos = np.where(
            position >= end, start + (position - end) % (end - start), position
        )
        low = pos.astype(np.int64)
        high = np.where(low + 1 == end, start, low + 1)
        out += wave[low] + (wave[high] - wave[low]) * (pos - low)
    return out / len(layers)


def speaker(x, rate):
    """Color the recorded vibrato for a small, close speaker."""
    bands = [
        0,
        175,
        350,
        650,
        820,
        1080,
        1750,
        3200,
        4200,
        5400,
        6900,
        8500,
        11300,
        15100,
        rate / 2,
    ]
    gains = [-25, -12, -1, 1, 0, -7, -5, -5, 3.5, 6, 6, 3, 0, -4, -22]
    fir = signal.firwin2(257, bands, np.power(10, np.array(gains) / 20), fs=rate)
    return signal.oaconvolve(x, fir, mode="same")
