"""Concert pitches, physical keyboard positions and pitch-class collections."""

import csv
import re

NAMES = "C C# D D# E F F# G G# A A# B".split()
FLATS = "C Db D Eb E F Gb G Ab A Bb B".split()

# Semitones above the root. Extended chords retain all named extensions.
QUALITIES = {
    "": (0, 4, 7),
    "m": (0, 3, 7),
    "5": (0, 7),
    "dim": (0, 3, 6),
    "aug": (0, 4, 8),
    "sus2": (0, 2, 7),
    "sus4": (0, 5, 7),
    "sus2sus4": (0, 2, 5, 7),
    "6": (0, 4, 7, 9),
    "m6": (0, 3, 7, 9),
    "69": (0, 4, 7, 9, 14),
    "m69": (0, 3, 7, 9, 14),
    "add9": (0, 4, 7, 14),
    "madd9": (0, 3, 7, 14),
    "add11": (0, 4, 7, 17),
    "madd11": (0, 3, 7, 17),
    "add#11": (0, 4, 7, 18),
    "add2": (0, 2, 4, 7),
    "madd2": (0, 2, 3, 7),
    "7": (0, 4, 7, 10),
    "maj7": (0, 4, 7, 11),
    "m7": (0, 3, 7, 10),
    "mMaj7": (0, 3, 7, 11),
    "dim7": (0, 3, 6, 9),
    "m7b5": (0, 3, 6, 10),
    "aug7": (0, 4, 8, 10),
    "augMaj7": (0, 4, 8, 11),
    "7b5": (0, 4, 6, 10),
    "maj7b5": (0, 4, 6, 11),
    "7sus4": (0, 5, 7, 10),
    "7sus2": (0, 2, 7, 10),
    "maj7sus4": (0, 5, 7, 11),
    "7b9": (0, 4, 7, 10, 13),
    "7#9": (0, 4, 7, 10, 15),
    "7#11": (0, 4, 7, 10, 18),
    "7b13": (0, 4, 7, 10, 20),
    "maj7#11": (0, 4, 7, 11, 18),
    "7b5b9": (0, 4, 6, 10, 13),
    "7b5#9": (0, 4, 6, 10, 15),
    "7#5b9": (0, 4, 8, 10, 13),
    "7#5#9": (0, 4, 8, 10, 15),
    "9sus4": (0, 5, 7, 10, 14),
    "9b5": (0, 4, 6, 10, 14),
    "9#5": (0, 4, 8, 10, 14),
    "9#11": (0, 4, 7, 10, 14, 18),
    "maj9#11": (0, 4, 7, 11, 14, 18),
    "m9b5": (0, 3, 6, 10, 14),
    "13sus4": (0, 5, 7, 10, 14, 21),
    "13b9": (0, 4, 7, 10, 13, 17, 21),
    "13#11": (0, 4, 7, 10, 14, 18, 21),
    "maj13#11": (0, 4, 7, 11, 14, 18, 21),
}
for prefix in ("", "maj", "m", "mMaj"):
    for k, extra in [("9", (14,)), ("11", (14, 17)), ("13", (14, 17, 21))]:
        QUALITIES[prefix + k] = QUALITIES[prefix + "7"] + extra
ALIASES = {
    "maj": "",
    "M": "",
    "min": "m",
    "-": "m",
    "sus": "sus4",
    "o": "dim",
    "°": "dim",
    "°7": "dim7",
    "o7": "dim7",
    "+": "aug",
    "ø": "m7b5",
    "ø7": "m7b5",
    "7#5": "aug7",
    "maj7#5": "augMaj7",
    "6/9": "69",
    "m6/9": "m69",
    "7sus": "7sus4",
    "9sus": "9sus4",
}
for ext in ("7", "9", "11", "13"):
    for short, long in [
        ("M", "maj"),
        ("Δ", "maj"),
        ("min", "m"),
        ("-", "m"),
        ("mM", "mMaj"),
        ("mmaj", "mMaj"),
    ]:
        ALIASES[short + ext] = long + ext


def name(n):
    return NAMES[n % 12] + str(n // 12 - 1)


def frequency(n, a4=440):
    return a4 * 2 ** ((n - 69) / 12)


def integer(n, lo, hi, label):
    if type(n) is not int or not lo <= n <= hi:
        raise ValueError(f"{label} must be an integer from {lo} to {hi}")
    return n


def spelling(s):
    return s.replace("♭", "b").replace("♯", "#") if isinstance(s, str) else ""


def raw_pc(root):
    return NAMES.index(root[0].upper()) + root.count("#") - root.count("b")


def pitch(value):
    if type(value) is int:
        return integer(value, 0, 127, "MIDI")
    match = re.fullmatch(r"([a-gA-G](?:#{1,2}|b{1,2})?)(-1|[0-9])", spelling(value))
    if not match:
        raise ValueError(
            f"Expected a sounding note such as F#4 or MIDI 0 to 127, got {value!r}"
        )
    return integer(12 * (int(match[2]) + 1) + raw_pc(match[1]), 0, 127, "MIDI")


def voicing(obj):
    if "keys" in obj:
        if (
            obj.keys() - {"keys", "shift"}
            or not isinstance(obj["keys"], list)
            or not obj["keys"]
        ):
            raise ValueError("Use keys [1..24] and optional octave shift")
        bottom = 53 + 12 * integer(obj.get("shift", 0), -4, 4, "shift")
        return [
            integer(bottom + integer(k, 1, 24, "key") - 1, 0, 127, "MIDI")
            for k in obj["keys"]
        ]
    if (
        obj.keys() - {"chord", "set", "octave", "inversion"}
        or len(obj.keys() & {"chord", "set"}) != 1
    ):
        raise ValueError("Specify chord or set, with optional octave and inversion")
    base = 12 * (integer(obj.get("octave", 3), -1, 9, "octave") + 1)
    bass = None
    if "set" in obj:
        mask = integer(obj["set"], 1, 4095, "set")
        notes = [base + i for i in range(12) if mask & (1 << i)]
    else:
        sym = spelling(obj["chord"]).replace("(", "").replace(")", "")
        m = re.fullmatch(r"([A-Ga-g][#b]?)(.*?)(?:/([A-Ga-g][#b]?))?", sym)
        if not m:
            raise ValueError(f"Invalid chord {sym!r}")
        root, suffix, bass = m.groups()
        quality = ALIASES.get(suffix, suffix)
        if quality not in QUALITIES:
            raise ValueError(
                f"Unknown chord {sym!r}. Use an explicit pitch list for a custom voicing."
            )
        notes = [base + raw_pc(root) + i for i in QUALITIES[quality]]
    inv = integer(obj.get("inversion", 0), 0, len(notes) - 1, "inversion")
    if bass and inv:
        raise ValueError("Use slash bass or inversion, not both")
    if bass:
        pc = raw_pc(bass) % 12
        low = notes[0] - (notes[0] - pc) % 12
        notes = [low] + [n for n in notes if n % 12 != pc]
    for _ in range(inv):
        n = notes.pop(0)
        while n <= notes[-1]:
            n += 12
        notes.append(n)
    return [integer(n, 0, 127, "MIDI") for n in notes]


def stylus_path(obj, bottom):
    # Fold each pitch class into the playable span in written order.
    notes = voicing(obj)
    # Prefer a single octave transposition that preserves the voicing.
    center = round((bottom + 9.5 - (notes[0] + notes[-1]) / 2) / 12)
    for shift in sorted(range(center - 1, center + 2), key=abs):
        path = [n + 12 * shift - bottom for n in notes]
        if min(path) >= 0 and max(path) < 20:
            return path
    result = []
    for n in notes:
        choices = [i for i in range(20) if (bottom + i - n) % 12 == 0]
        result.append(min(choices, key=lambda i: abs(bottom + i - n)))
    return result


def tables(folder):
    def save(filename, header, rows):
        with (folder / filename).open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(header)
            w.writerows(rows)

    save(
        "midi.csv",
        ["midi", "sharp", "flat", "Hz"],
        (
            (n, name(n), FLATS[n % 12] + str(n // 12 - 1), f"{frequency(n):.6f}")
            for n in range(128)
        ),
    )
    save(
        "field.csv",
        ["position", "note", "midi", "Hz"],
        ((k, name(52 + k), 52 + k, f"{frequency(52 + k):.6f}") for k in range(1, 25)),
    )
    collection = {}
    rows = []
    for pc, root in enumerate(NAMES):
        for suffix, intervals in QUALITIES.items():
            sym = root + suffix
            pitches = voicing({"chord": sym})
            mask = sum(1 << (n % 12) for n in pitches)
            collection.setdefault(mask, []).append(sym)
            rows.append(
                [sym, " ".join(map(str, intervals)), " ".join(map(name, pitches)), mask]
            )
    save("chords.csv", ["symbol", "intervals", "notes_root_octave_3", "set"], rows)
    save(
        "sets.csv",
        ["set", "size", "pitch_classes", "matching_symbols"],
        (
            (
                mask,
                mask.bit_count(),
                " ".join(NAMES[i] for i in range(12) if mask & (1 << i)),
                " ".join(collection.get(mask, [])),
            )
            for mask in range(1, 4096)
        ),
    )
