"""Compile contact numbers and concert pitches into one performance timeline."""

import math
from dataclasses import dataclass

import s1
import stylopoly
from harmony import name, pitch, stylus_path, voicing

KEYS = (1, 1.5, 2, 3, 3.5, 4, 4.5, 5, 6, 6.5, 7, 7.5, 8, 8.5, 9, 10, 10.5, 11, 11.5, 12)
LOW = {"bass": 45, "classic": 57, "lead": 69}
# General MIDI fallback, low-pass Hz, attack seconds, release seconds, detune cents
PATCHES = {
    "cross": (81, 2750, 0.002, 0.043, 3),
    "blip": (115, 9500, 0.0015, 0.052, 7),
    "sub": (38, 760, 0.008, 0.09, 0),
    "pad": (89, 1700, 0.32, 1.1, 8),
    "arp": (81, 3600, 0.004, 0.16, 4),
    "pluck": (11, 4800, 0.003, 0.35, 3),
    "saw": (81, 3200, 0.03, 0.22, 6),
}
SR = 48000
PPQ = 960


def bottom(voice, tone):
    return LOW[voice] - (12 if tone == "vintage" else 0)


def index(value, voice, tone="standard"):
    if type(value) in (float, int) and value in KEYS:
        return KEYS.index(value)
    if isinstance(value, str):
        i = pitch(value) - bottom(voice, tone)
        if 0 <= i < len(KEYS):
            return i
    start = bottom(voice, tone)
    raise ValueError(
        f"Invalid key {value!r} for {voice}. Use a printed number or {name(start)} to {name(start + 19)}."
    )


def number(value, label, minimum, maximum):
    if (
        type(value) not in (int, float)
        or not math.isfinite(value)
        or not minimum <= value <= maximum
    ):
        raise ValueError(f"{label} must be a number in [{minimum}, {maximum}]")
    return value


def fields(obj, allowed):
    if not isinstance(obj, dict):
        raise ValueError("Expected a JSON object")
    unknown = set(obj) - set(allowed.split())
    if unknown:
        raise ValueError("Unknown field(s) " + ", ".join(sorted(unknown)))


@dataclass(frozen=True)
class Stroke:
    start: float
    end: float
    # Absolute beats and sounding MIDI numbers, including intermediate contacts.
    points: tuple
    level: float
    vibrato: float


@dataclass
class Part:
    title: str
    voice: str
    gain: float
    pan: float
    strokes: list
    controls: dict


@dataclass
class Song:
    parts: list
    meter: int
    bpm: float
    seconds: float
    output: str
    a4: float
    rate: float
    drift: float
    seed: int
    echo: float
    lufs: float
    fade: float

    @property
    def beat(self):
        return 60 / self.bpm


def gesture(key, voice, duration, tone):
    if not isinstance(key, dict):
        return [index(key, voice, tone)], 0
    fields(key, "from to over via")
    if not {"from", "to", "over"} <= key.keys():
        raise ValueError("Slide needs from, to and over")
    first, last = [index(key[k], voice, tone) for k in ("from", "to")]
    via = key.get("via", "all")
    if via not in ("all", "white") or first == last:
        raise ValueError("Use distinct endpoints and via all or white")
    step = 1 if last > first else -1
    path = list(range(first, last + step, step))
    if via == "white":
        if KEYS[first] % 1 or KEYS[last] % 1:
            raise ValueError("A white-row slide requires integer contacts")
        path = [i for i in path if KEYS[i] % 1 == 0]
    travel = number(key["over"], "over", (len(path) - 1) / PPQ, duration - 1 / PPQ)
    return path, travel


def synth_notes(key, sequential):
    if isinstance(key, dict):
        notes = voicing(key)
    else:
        chord = key if isinstance(key, list) else [key]
        if not chord:
            raise ValueError("Use a nonempty note list")
        notes = [pitch(k) for k in chord]
    if not sequential and len(set(notes)) != len(notes):
        raise ValueError("Use distinct simultaneous pitches")
    return notes


def expand_synth(strokes, voice, key, start, length, level, controls):
    pitches = synth_notes(key, sequential=voice == "arp")
    if voice == "arp":
        step = controls["step"]
        for i in range(math.ceil(length / step - 1e-9)):
            at = start + i * step
            end = min(at + step * controls["gate"], start + length)
            if end - at < 1 / PPQ:
                continue
            pitch = pitches[i % len(pitches)]
            strokes.append(
                Stroke(at, end, ((at, pitch),), level * (1 if i % 2 == 0 else 0.81), 0)
            )
    else:
        for pitch in pitches:
            strokes.append(Stroke(start, start + length, ((start, pitch),), level, 0))


def grid(bar, meter):
    """Expand a bar of sequencer steps onto the same timeline as written events."""
    fields(bar, "steps swing gate")
    steps = bar.get("steps")
    if not isinstance(steps, list) or not 1 <= len(steps) <= 128:
        raise ValueError("Use 1 to 128 steps per bar")
    swing = number(bar.get("swing", 0), "swing", 0, 0.48)
    gate = number(bar.get("gate", 0.96), "gate", 0.1, 1)
    tick = meter / len(steps)
    times = [tick * (i + (i % 2) * swing) for i in range(len(steps))] + [meter]
    return [
        [times[i], k, (times[i + 1] - times[i]) * gate]
        for i, k in enumerate(steps)
        if k is not None
    ]


def part(track, meter, n):
    if not isinstance(track, dict):
        raise ValueError("Each track must be an object")
    voice = track.get("voice", "classic")
    if voice not in (*LOW, *PATCHES):
        raise ValueError("Unknown voice. Choose " + ", ".join((*LOW, *PATCHES)))
    controls = {}
    common = "name voice gain pan bars send eq "
    if voice in PATCHES:
        fields(
            track,
            common
            + "cutoff attack release detune sample"
            + (" step gate" if voice == "arp" else "")
            + (" ratio mod decay sustain" if voice == "cross" else ""),
        )
        if "sample" in track:
            if track["sample"] == "bright-pink" and voice != "cross":
                raise ValueError("Use the Bright Pink sample with voice cross")
            if track["sample"] not in (
                "bright-pink",
                "bank",
                "generated",
                "brute-bass",
                "brute-blip",
                "volca-bass",
                "volca-ring",
                "mono-bass",
                "moog-blip",
            ):
                raise ValueError(
                    "Choose a synth recording listed in references/samples.md"
                )
            controls["sample"] = track["sample"]
        _, cutoff, attack, release, detune = PATCHES[voice]
        for param, default, lo, hi in [
            ("cutoff", cutoff, 60, 16000),
            ("attack", attack, 0.001, 4),
            ("release", release, 0.01, 5),
            ("detune", detune, 0, 40),
        ]:
            controls[param] = number(track.get(param, default), param, lo, hi)
        if voice == "cross":
            for k, v, lo, hi in [
                ("ratio", 2, 0.25, 8),
                ("mod", 0.46, 0, 4),
                ("decay", 0.095, 0.001, 4),
                ("sustain", 0.82, 0, 1),
            ]:
                controls[k] = number(track.get(k, v), k, lo, hi)
        if voice == "arp":
            controls["step"] = number(track.get("step", 0.5), "step", 0.0625, 4)
            controls["gate"] = number(track.get("gate", 0.65), "gate", 0.1, 1)
    else:
        fields(track, common + "vibrato tone trim contact")
        controls["contact"] = number(track.get("contact", 0), "contact", 0, 1)
        controls["trim"] = number(track.get("trim", 0), "trim", -100, 100)
        tone = track.get("tone", "standard")
        if tone not in (
            "standard",
            "pocket",
            "pink",
            "vintage",
            "sampled",
            "sampled-pink",
            "bright-pink",
            "generated",
            "bank",
            *s1.TONES,
            *stylopoly.TONES,
        ):
            raise ValueError(
                "Stylus tone must be standard, pocket, pink, sampled, sampled-pink, bright-pink, generated, bank, vintage, s1-pure, s1-vibrato, s1-speaker, s1-both or stylopoly-1 through stylopoly-3 or stylopoly-pink"
            )
        controls["tone"] = tone
        base = bottom(voice, tone)
    bands = track.get("eq", [])
    if not isinstance(bands, list) or len(bands) > 8:
        raise ValueError("eq must be a list of up to eight [Hz, dB, Q] bands")
    controls["eq"] = []
    for band in bands:
        if not isinstance(band, list) or len(band) != 3:
            raise ValueError("Each eq band must be [Hz, dB, Q]")
        controls["eq"].append(
            (
                number(band[0], "eq Hz", 20, 20000),
                number(band[1], "eq dB", -12, 12),
                number(band[2], "eq Q", 0.2, 10),
            )
        )
    controls["send"] = number(
        track.get("send", 0 if voice == "sub" else 1), "send", 0, 1
    )
    title = track.get("name", f"Take {n}")
    if not isinstance(title, str) or not title.strip() or not title.isprintable():
        raise ValueError("Use a printable track name")

    vib = number(track.get("vibrato", 0), "vibrato", 0, 100)
    gain = number(track.get("gain", 1), "gain", 0, 1)
    pan = number(track.get("pan", 0), "pan", -1, 1)
    bars = track.get("bars")
    if not isinstance(bars, list) or not bars:
        raise ValueError("Expected a nonempty bars array")
    strokes = []
    for b, bar in enumerate(bars):
        if isinstance(bar, dict):
            bar = grid(bar, meter)
        if not isinstance(bar, list):
            raise ValueError(f"{title}, bar {b + 1} must be a list")
        for j, event in enumerate(bar):
            try:
                if not isinstance(event, list) or not 3 <= len(event) <= 5:
                    raise ValueError(
                        "Expected [beat, key, length, optional level, optional vibrato]"
                    )
                at, key, length, *opts = event
                start = b * meter + number(at, "beat", 0, meter - 1 / PPQ)
                length = number(
                    length, "length", 1 / PPQ, len(bars) * meter - start + 1e-9
                )
                level = number(opts[0] if opts else 0.8, "level", 0.001, 1)
                if voice in PATCHES:
                    if len(opts) > 1:
                        raise ValueError("Synth events take up to four fields")
                    expand_synth(strokes, voice, key, start, length, level, controls)
                    continue
                depth = number(opts[1] if len(opts) > 1 else vib, "vibrato", 0, 100)
                if strokes and strokes[-1].end > start + 1e-9:
                    raise ValueError(
                        "One stylus per track. Sort events, shorten the previous stroke or overdub."
                    )
                if isinstance(key, dict) and ("chord" in key or "set" in key):
                    path = stylus_path(key, base)
                    step = length / len(path)
                    if step < 2 / PPQ:
                        raise ValueError("Allow two MIDI ticks per arpeggio note")
                    for k, i in enumerate(path):
                        onset = start + k * step
                        strokes.append(
                            Stroke(
                                onset,
                                onset + 0.91 * step,
                                ((onset, base + i),),
                                level,
                                depth,
                            )
                        )
                    continue
                path, travel = gesture(key, voice, length, tone)
                points = tuple(
                    (start + travel * i / max(1, len(path) - 1), base + k)
                    for i, k in enumerate(path)
                )
                strokes.append(Stroke(start, start + length, points, level, depth))
            except ValueError as exc:
                raise ValueError(
                    f"{title}, bar {b + 1}, stroke {j + 1} - {exc}"
                ) from exc
    if voice in PATCHES:
        strokes.sort(key=lambda s: s.start)
        ends = {}
        for stroke in strokes:
            pitch = stroke.points[0][1]
            if ends.get(pitch, 0) > stroke.start + 1e-9:
                raise ValueError(
                    f"{title} - overlapping {name(pitch)} at beat {stroke.start:g}"
                )
            ends[pitch] = stroke.end
    return Part(title, voice, gain, pan, strokes, controls)


def compile_score(data):
    fields(
        data,
        "bpm meter tail seconds output a4 rate drift seed echo lufs fade tracks name voice gain pan eq vibrato contact tone trim bars send cutoff attack release detune step gate ratio mod decay sustain sample",
    )
    meter = data.get("meter", 4)
    if type(meter) is not int or not 1 <= meter <= 12:
        raise ValueError("meter must be an integer from 1 to 12")
    bpm = number(data.get("bpm", 96), "bpm", 20, 300)
    output = data.get(
        "output",
        "studio" if "tracks" in data or data.get("voice") in tuple(PATCHES) else "line",
    )
    if output not in ("speaker", "line", "studio"):
        raise ValueError("output must be speaker, line or studio")
    settings = {
        k: data[k]
        for k in [
            "name",
            "voice",
            "gain",
            "pan",
            "eq",
            "vibrato",
            "contact",
            "sample",
            "tone",
            "trim",
            "bars",
            "send",
            "cutoff",
            "attack",
            "release",
            "detune",
            "step",
            "gate",
            "ratio",
            "mod",
            "decay",
            "sustain",
        ]
        if k in data
    }
    tracks = data.get("tracks", [settings])
    if "tracks" in data and settings:
        raise ValueError(
            "Put all performance settings inside each track when using tracks"
        )
    if not isinstance(tracks, list) or not 1 <= len(tracks) <= 8:
        raise ValueError("Use 1 to 8 tracks")
    parts = [part(t, meter, i + 1) for i, t in enumerate(tracks)]
    echo = number(data.get("echo", 0.18 if output == "studio" else 0), "echo", 0, 0.6)
    if output != "studio" and (
        len(parts) > 1 or parts[0].pan or echo or parts[0].voice in PATCHES
    ):
        raise ValueError("Use output studio for synths, overdubs, pan or echo")
    end = max((s.end for p in parts for s in p.strokes), default=0)
    if not any(p.gain and p.strokes for p in parts):
        raise ValueError("Score contains no audible strokes")
    tail = number(data.get("tail", 1), "tail", 0, 30)
    duration = max(len(t["bars"]) for t in tracks) * meter * 60 / bpm + tail
    seconds = number(data.get("seconds", duration), "seconds", 0.1, 600)
    if end * 60 / bpm > seconds + 0.5 / SR:
        raise ValueError("seconds cuts a stroke. Raise the tempo or change the score.")
    seed = data.get("seed", 68)
    if type(seed) is not int or seed < 0:
        raise ValueError("seed must be a nonnegative integer")
    return Song(
        parts,
        meter,
        bpm,
        seconds,
        output,
        number(data.get("a4", 440), "a4", 400, 480),
        number(data.get("rate", 7), "rate", 1, 12),
        number(data.get("drift", 1.8), "drift", 0, 20),
        seed,
        echo,
        number(data.get("lufs", -17), "lufs", -35, -8),
        number(data.get("fade", min(0.05, seconds)), "fade", 0.001, seconds),
    )
