"""Vintage RC calculations and the two signal paths of a small speaker model."""

import csv
import math

import numpy as np
from scipy import signal

# Simon Inns, schematic rev. 2.1, resistance in kOhm in order from the high end.
LADDER = np.cumsum(
    [
        21,
        2.05,
        2.18,
        2.32,
        2.45,
        2.59,
        2.75,
        2.91,
        3.08,
        3.27,
        3.46,
        3.66,
        3.88,
        4.11,
        4.35,
        4.59,
        4.84,
        5.15,
        5.49,
        5.85,
    ]
)[::-1]
# Bias from parallel R32 and R33, timing capacitance (nF) and nominal contact 1.
MODELS = {
    "bass": (13, 200, 55),
    "classic": (13 * 390 / (13 + 390), 100, 110),
    "lead": (13 * 270 / (13 + 270), 47, 220),
}


def rc(voice, contact, a4=440):
    """Solve the PUT threshold at contact 1, then predict the other 19 pitches."""
    series, cap, anchor = MODELS[voice]
    tau = (LADDER[contact] + series) * cap * 1e-6
    tau0 = (LADDER[0] + series) * cap * 1e-6
    exponent = 1 / (anchor * a4 / 440 * tau0)
    return tau, exponent, 1 / (tau * exponent)


def vintage_table(path, keys):
    with path.open("w", encoding="utf8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(
            [
                "variant",
                "key",
                "kOhm",
                "nF",
                "tau_ms",
                "threshold_fraction",
                "Hz",
                "offset_cents",
            ]
        )
        for voice, (series, cap, anchor) in MODELS.items():
            for i, key in enumerate(keys):
                tau, k, hz = rc(voice, i)
                writer.writerow(
                    [
                        voice,
                        key,
                        round(LADDER[i] + series, 5),
                        cap,
                        round(1000 * tau, 6),
                        round(1 - math.exp(-k), 6),
                        round(hz, 5),
                        round(1200 * math.log2(hz / anchor) - 100 * i, 3),
                    ]
                )


def charge(saw, k):
    """Exponential capacitor charging between band-limited resets, centered at zero."""
    return 2 * (
        np.expm1(-k * (saw + 1) / 2) / np.expm1(-k) - (1 / (-math.expm1(-k)) - 1 / k)
    )


def speaker(x, sr, mode):
    def peak(f, q, amount):
        nonlocal x
        x = x + amount * signal.lfilter(*signal.iirpeak(f, q, fs=sr), x)

    def band(low, high, order):
        nonlocal x
        x = signal.sosfilt(
            signal.butter(order, [low, high], "bandpass", fs=sr, output="sos"), x
        )

    if mode == "vintage-line":
        # R31 and C6 at the jack are bypassed on the speaker branch.
        return signal.sosfilt(
            signal.butter(1, 1 / (2 * math.pi * 22000 * 47e-9), fs=sr, output="sos"), x
        )
    if mode == "vintage":
        band(220, 5600, 2)
        peak(1300, 1.25, 0.44)
        return np.tanh(x * 1.38)
    if mode == "pink":
        band(348, 15100, 2)
        peak(595, 3.2, 1.16)
        peak(2830, 1.32, -0.40)
        peak(5240, 2.7, 1.67)
        peak(11800, 2, 1.1)
    if mode == "cross":
        direct = signal.sosfilt(
            signal.butter(1, 4100, "highpass", fs=sr, output="sos"), x
        )
        band(340, 2670, 3)
        peak(462, 3.6, 1.1)
        peak(930, 1.75, 0.18)
        peak(1710, 3, 0.66)
        x = np.tanh(1.6 * x) / 1.6 + 0.51 * direct
        x = signal.sosfilt(signal.butter(2, 193, "highpass", fs=sr, output="sos"), x)
    return x
