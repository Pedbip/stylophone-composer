"""Render an original Stylophone score, audition the registers or print the keyboard."""

import argparse
import csv
import json
from dataclasses import replace
from functools import partial
from pathlib import Path

import band
import ensemble
import make_bank
import mido
import numpy as np
import s1
import samples
import soundfile as sf
import stylopoly
from circuit import vintage_table
from harmony import QUALITIES, frequency, name, stylus_path, tables, voicing
from score import KEYS, LOW, PATCHES, PPQ, SR, bottom, compile_score
from synth import loudness, mix

ROOT = Path(__file__).resolve().parents[1]


def table(path, a4=440):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["voice", "contact", "note", "midi", "Hz"])
        for voice, low in LOW.items():
            for offset, key in enumerate(KEYS):
                n = low + offset
                writer.writerow([voice, key, name(n), n, f"{frequency(n, a4):.5f}"])


def contacts(stroke):
    for i, (beat, midi) in enumerate(stroke.points):
        end = stroke.points[i + 1][0] if i + 1 < len(stroke.points) else stroke.end
        yield beat, midi, end


def tabs(song, clock=None):
    rows = [
        f"{song.bpm:g} BPM | {song.meter}/4 | A4 = {song.a4:g} Hz",
        "Bar/beat counts from 1. Lengths in quarter notes. > = slide without lifting.",
        "Time (s)   Bar/beat    Length   Vibrato (cents)   Contacts    [sounding notes]",
    ]
    if clock is not None:
        rows[0] = "Variable BPM |" + rows[0].split("|", 1)[1]
    for part in song.parts:
        if part.voice in PATCHES:
            continue
        rows.append(f"\n{part.title} / {part.voice} / gain {part.gain:g}")
        for s in part.strokes:
            bar, beat = divmod(s.start, song.meter)
            pos = f"{int(bar) + 1}/{beat + 1:g}"
            base = bottom(part.voice, part.controls["tone"])
            keys = ">".join(str(KEYS[n - base]) for _, n in s.points)
            pitches = " ".join(name(n) for _, n in s.points)
            travel = f" over {s.points[-1][0] - s.start:g}" if len(s.points) > 1 else ""
            rows.append(
                f"{clock.at(s.start) if clock else s.start * song.beat:8.3f}   {pos:10}  {s.end - s.start:6.3f}   {s.vibrato:6g}            {keys}{travel}   [{pitches}]"
            )
    return "\n".join(rows) + "\n"


def midi_file(song, clock=None, seconds=None):
    mid = mido.MidiFile(type=1, ticks_per_beat=PPQ)
    conductor = mid.add_track("Tempo")
    changes = clock.midi_changes(seconds) if clock else [(0, mido.bpm2tempo(song.bpm))]
    previous = 0
    for tick, bpm in changes:
        conductor.append(mido.MetaMessage("set_tempo", tempo=bpm, time=tick - previous))
        if tick == 0:
            conductor.append(
                mido.MetaMessage("time_signature", numerator=song.meter, denominator=4)
            )
        previous = tick
    final = round((clock.beats(seconds) if clock else song.seconds / song.beat) * PPQ)
    conductor.append(mido.MetaMessage("end_of_track", time=final - previous))
    for channel, part in enumerate(song.parts):
        track = mid.add_track(part.title.encode("latin1", "replace").decode("latin1"))
        track.append(
            mido.Message(
                "program_change",
                channel=channel,
                program=PATCHES[part.voice][0] if part.voice in PATCHES else 80,
            )
        )
        for control, value in [
            (7, round(127 * part.gain)),
            (10, round(63.5 * (1 + part.pan))),
        ]:
            track.append(
                mido.Message(
                    "control_change", channel=channel, control=control, value=value
                )
            )
        events = []
        for stroke in part.strokes:
            for start, n, end in contacts(stroke):
                a, b = round(start * PPQ), round(end * PPQ)
                if b <= a:
                    raise ValueError(
                        "MIDI timing conflict. Leave at least one tick per contact."
                    )
                events.extend(
                    [(a, 1, n, max(1, round(127 * stroke.level))), (b, 0, n, 0)]
                )
        last = 0
        for tick, on, n, velocity in sorted(events):
            track.append(
                mido.Message(
                    "note_on" if on else "note_off",
                    channel=channel,
                    note=n,
                    velocity=velocity,
                    time=tick - last,
                )
            )
            last = tick
    return mid


def retime(song, clock, seconds):
    def beat(t):
        return clock.at(t) / song.beat

    def timed(stroke):
        if clock.at(stroke.end) > seconds + 0.5 / SR:
            raise ValueError("seconds cuts a Stylophone stroke")
        return replace(
            stroke,
            start=beat(stroke.start),
            end=beat(stroke.end),
            points=tuple((beat(t), n) for t, n in stroke.points),
        )

    return replace(
        song,
        seconds=seconds,
        parts=[replace(p, strokes=[timed(v) for v in p.strokes]) for p in song.parts],
    )


def render(data, base, mp3=False, stems=False, bank=None, clock=None, seconds=None):
    song = compile_score(data)
    mid = midi_file(song, clock, seconds)
    audio = retime(song, clock, seconds) if clock else song
    x, layers = mix(audio, stems, bank)
    base = Path(base)
    base.parent.mkdir(parents=True, exist_ok=True)
    dest = str(base)
    sf.write(dest + ".wav", x, SR, subtype="PCM_24")
    mid.save(dest + ".mid")
    if any(p.voice in LOW for p in song.parts):
        Path(dest + ".tabs.txt").write_text(tabs(song, clock), encoding="utf-8")
    for i, layer in enumerate(layers, 1):
        sf.write(
            f"{dest}.take-{i:02d}-{song.parts[i - 1].voice}.wav",
            layer,
            SR,
            subtype="PCM_24",
        )
    if mp3:
        sf.write(dest + ".mp3", x, SR, compression_level=0.15)
    print(
        f"{base.name} | {len(x) / SR:.4f} s | {song.output} | {len(song.parts)} take(s) | peak {np.abs(x).max():.4f} | {loudness(x):.1f} LUFS"
    )


PINK_SCORE = ROOT / "assets/bright-pink.json"
PINK_CONFIG = Path.home() / ".config/stylophone-composer/bright-pink.json"


def bright_pink(data, local=False):
    """Fill unwritten parts of the sound without changing pitches or timing."""
    sty = data.get("stylophone", data)
    if not isinstance(sty, dict) or ensemble.is_harp(sty):
        return False, False
    preset = json.loads(PINK_SCORE.read_text(encoding="utf8"))
    lead, cross = preset["tracks"]
    if local:
        lead["tone"] = "stylopoly-pink"
        cross["sample"] = "bank"
    use_zip = use_bank = applied = False
    for track in ensemble.tracks(sty):
        voice = track.get("voice", "classic")
        if voice in LOW:
            defaults, field = lead, "tone"
        elif voice == "cross":
            if "sample" not in track and any(
                key in track
                for key in ("mod", "ratio", "cutoff", "detune", "decay", "sustain")
            ):
                continue  # Keep explicitly programmed oscillator patches.
            defaults, field = cross, "sample"
        else:
            continue
        if field not in track or track[field] == "bright-pink":
            track[field] = defaults[field]
            for key, value in defaults.items():
                if key == "pan" and sty.get("output", "studio") != "studio":
                    continue
                if key not in ("name", "voice", "bars"):
                    track.setdefault(key, value)
            applied = True
        use_zip |= track.get("tone") in stylopoly.TONES
        use_bank |= voice == "cross" and track.get("sample") == "bank"
    if applied:
        for key in ("output", "echo", "drift", "rate"):
            sty.setdefault(key, preset[key])
    return use_zip, use_bank


def apply_preset(data, args):
    use_zip, use_bank = bright_pink(data, local=args.preset == "local")
    if not ((use_zip and not args.stylopoly) or (use_bank and not args.samples)):
        return
    config = {}
    if PINK_CONFIG.is_file():
        config = json.loads(PINK_CONFIG.read_text(encoding="utf-8-sig"))
        if not isinstance(config, dict):
            raise ValueError("Expected a Bright Pink configuration object")
    for key, needed in (("stylopoly", use_zip), ("samples", use_bank)):
        if needed and not getattr(args, key):
            path = config.get(key)
            if not isinstance(path, str) or not Path(path).expanduser().is_absolute():
                raise ValueError(
                    f"Local recordings require --{key} or an absolute {key} path in {PINK_CONFIG}"
                )
            setattr(args, key, Path(path).expanduser())


def show_chord(symbol):
    obj = {"chord": symbol}
    pitches = voicing(obj)
    print(symbol, "| synth:", " ".join(map(name, pitches)), "| MIDI:", *pitches)
    for voice, low in LOW.items():
        offsets = stylus_path(obj, low)
        print(
            voice,
            "| contacts:",
            *(KEYS[i] for i in offsets),
            "| notes:",
            *(name(low + i) for i in offsets),
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--chord",
        metavar="SYMBOL",
        help="Print synth notes and stylus paths in each modern register",
    )
    group.add_argument(
        "--chords", action="store_true", help="List the chord formulas on C"
    )
    group.add_argument(
        "--list-composers", action="store_true", help="Show installed native engines"
    )
    parser.add_argument(
        "--composer-dir",
        action="append",
        default=[],
        metavar="NAME=PATH",
        help="Trusted partner checkout or skill (repeatable)",
    )
    parser.add_argument(
        "--only", help="Render only these comma-separated band composers"
    )
    group.add_argument("--score", type=Path)
    group.add_argument(
        "--make-bank", type=Path, help="Generate a sample bank from a JSON recipe"
    )
    group.add_argument(
        "--demo", action="store_true", help="Compare three registers, then vibrato"
    )
    group.add_argument(
        "--tables",
        action="store_true",
        help="Write keyboard, MIDI, field, chord, circuit and pitch-class tables",
    )
    parser.add_argument(
        "--preset",
        choices=["bright-pink", "local", "score"],
        help="Use native Bright Pink (default), private reference banks, or only written settings",
    )
    parser.add_argument(
        "--out",
        type=Path,
        help="File prefix, or a directory for --tables or --make-bank",
    )
    parser.add_argument("--mp3", action="store_true")
    parser.add_argument(
        "--stems", action="store_true", help="Also export each take with mix processing"
    )
    parser.add_argument(
        "--samples", type=Path, help="Local stylus and synth bank with bank.json"
    )
    parser.add_argument(
        "--omnichord-dir",
        type=Path,
        help="Trusted Omnichord Composer 3.1+ checkout or skill",
    )
    parser.add_argument(
        "--omnichord-score", type=Path, help="Pair a separate Omnichord JSON file"
    )
    parser.add_argument(
        "--s1-sf2", type=Path, help="Local Stylophone S-1.sf2 by Zotn for s1-* tones"
    )
    parser.add_argument(
        "--stylopoly", type=Path, help="Local StyloPoly Decent Sampler 2.2.0 ZIP"
    )
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--solo", choices=["stylophone", "omnichord"])
    options.add_argument("--export-omnichord", action="store_true")
    args = parser.parse_args()
    if args.chords:
        for quality, intervals in QUALITIES.items():
            print("C" + quality, "|", *intervals)
        return
    if args.chord is not None:
        try:
            return show_chord(args.chord)
        except ValueError as exc:
            parser.error(str(exc))
    if args.list_composers:
        try:
            return band.inventory(args)
        except ValueError as exc:
            parser.error(str(exc))
    if not args.out:
        parser.error("--out is required when exporting")
    if (args.only or args.composer_dir) and not args.score:
        parser.error("Select a band --score or --list-composers")
    if args.preset == "bright-pink" and args.samples and args.stylopoly:
        # Compatibility with the former explicit two-library command.
        args.preset = "local"
    pink = args.preset in ("bright-pink", "local") or (
        args.preset is None and not (args.s1_sf2 or args.samples or args.stylopoly)
    )
    if not (args.score or args.tables or args.demo or args.make_bank):
        if not pink:
            parser.error(
                "Select --score, --preset bright-pink, --make-bank, --demo or --tables"
            )
        args.score = PINK_SCORE
    if args.preset and not args.score:
        parser.error("--preset applies only to music scores")
    joint = (
        args.omnichord_dir or args.omnichord_score or args.solo or args.export_omnichord
    )
    if not args.score and (joint or args.samples or args.s1_sf2 or args.stylopoly):
        parser.error("Partner and sample options require --score")
    try:
        if args.make_bank:
            if args.mp3 or args.stems:
                parser.error("Bank generation writes individual FLAC files")
            data = json.loads(args.make_bank.read_text(encoding="utf-8-sig"))
            count = make_bank.build(data, args.out)
            print(f"Generated {count} samples in {args.out}")
        elif args.tables:
            table(args.out / "keyboard.csv")
            tables(args.out)
            vintage_table(args.out / "vintage.csv", KEYS)
        elif args.demo:
            data = json.loads(
                (ROOT / "assets" / "registers.json").read_text(encoding="utf-8")
            )
            render(data, args.out, args.mp3, args.stems)
        else:
            data = json.loads(args.score.read_text(encoding="utf-8-sig"))
            if not isinstance(data, dict):
                raise ValueError("Expected a JSON score object")
            if "band" in data:
                return band.run(data, args)
            if args.only or args.composer_dir:
                parser.error("--only and --composer-dir require a band score")
            if pink:
                apply_preset(data, args)
            bank = samples.load(args.samples) if args.samples else {}
            if args.s1_sf2:
                bank.update(s1.load(args.s1_sf2))
            if args.stylopoly:
                bank.update(stylopoly.load(args.stylopoly))
            output = partial(render, bank=bank)
            if (
                args.omnichord_score
                or "omnichord" in data
                or "stylophone" in data
                or ensemble.is_harp(data)
            ):
                ensemble.run(data, args, output)
            elif joint:
                raise ValueError(
                    "Supply an Omnichord or joint score to use partner options"
                )
            else:
                output(data, args.out, args.mp3, args.stems)
    except (TypeError, ValueError, OSError, sf.LibsndfileError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
