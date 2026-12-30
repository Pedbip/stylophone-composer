"""Run deterministic keyboard, synth, arrangement, export and mix checks."""

import json
import sys
from pathlib import Path

import mido
import numpy as np
import soundfile as sf
from circuit import rc
from harmony import NAMES, QUALITIES, frequency, name, pitch, stylus_path, voicing
from score import KEYS, LOW, SR, compile_score, index
from stylo import ROOT, midi_file, render, tabs
from synth import mix


def check(condition, label):
    if not condition:
        raise AssertionError(label)


def validate_midi(mid, song):
    check(mid.type == 1 and len(mid.tracks) == len(song.parts) + 1, "Track layout")
    check(abs(mid.length - song.seconds) < 0.002, "MIDI duration")
    for i, t in enumerate(mid.tracks[1:]):
        held = set()
        ons = 0
        for msg in t:
            if msg.type == "note_on":
                check(msg.channel == i and msg.note not in held, "Note pairing")
                held.add(msg.note)
                ons += 1
            if msg.type == "note_off":
                held.remove(msg.note)
        check(
            not held and ons == sum(len(s.points) for s in song.parts[i].strokes),
            "Contact count",
        )


def verify_pitch_library():
    for n in range(128):
        check(pitch(name(n)) == pitch(n) == n, "MIDI range")
    check(
        voicing({"keys": list(range(1, 25))}) == list(range(53, 77)), "Field keyboard"
    )
    check(voicing({"chord": "Dbmaj7/F"}) == [41, 49, 56, 60], "Slash bass")
    check(voicing({"chord": "Bb7", "inversion": 1}) == [62, 65, 68, 70], "Inversion")
    check(voicing({"chord": "D13"}) == [50, 54, 57, 60, 64, 67, 71], "Thirteenth")
    check(voicing({"chord": "F#m7b5"}) == [54, 57, 60, 64], "Half diminished")
    for semitones, root in enumerate(NAMES):
        for quality, intervals in QUALITIES.items():
            spec = {"chord": root + quality}
            chord = voicing(spec)
            check(chord == [48 + semitones + i for i in intervals], "Named voicing")
            for i in range(len(chord)):
                inv = voicing({**spec, "inversion": i})
                check(
                    inv == sorted(inv)
                    and set(n % 12 for n in inv) == set(n % 12 for n in chord),
                    "Chord inversion",
                )
    for mask in range(1, 4096):
        key = {"set": mask}
        chord = voicing(key)
        check(sum(1 << (n % 12) for n in chord) == mask, "Pitch set")
        for base in (33, 45, 57, 69):
            path = stylus_path(key, base)
            check(
                all(0 <= k < 20 for k in path)
                and [(k + base) % 12 for k in path] == [n % 12 for n in chord],
                "Playable path",
            )
    for voice, anchor in zip(("bass", "classic", "lead"), (55, 110, 220)):
        f = [rc(voice, i)[2] for i in range(20)]
        check(abs(f[0] - anchor) < 1e-6 and np.all(np.diff(f) > 0), "Ladder tuning")
        x, _ = mix(
            compile_score(
                {
                    "voice": voice,
                    "tone": "vintage",
                    "drift": 0,
                    "bpm": 60,
                    "seconds": 1.1,
                    "bars": [[[0, 12, 1]]],
                }
            )
        )
        mag = np.abs(np.fft.rfft(x[2400:45600] * np.hanning(43200), n=SR * 4))
        check(abs(mag.argmax() / 4 - f[-1]) < 0.2, "Vintage audio frequency")
    test = compile_score(
        {
            "tracks": [
                {
                    "voice": "classic",
                    "bars": [[[0, {"chord": "Cmaj7", "octave": 4}, 2]]],
                },
                {
                    "voice": "cross",
                    "bars": [
                        {
                            "steps": [{"chord": "Cmaj7"}, None, {"set": 145}, 60],
                            "swing": 0.2,
                        }
                    ],
                },
            ]
        }
    )
    check(
        len(test.parts[0].strokes) == 4 and len(test.parts[1].strokes) == 8,
        "Chord paths",
    )
    check(test.parts[1].strokes[-1].start == 3.2, "Swing")
    validate_midi(midi_file(test), test)
    print(
        f"PASS - 128 notes, {12 * len(QUALITIES)} chords and inversions, 4095 pitch sets, vintage oscillator and grid"
    )


def main(folder):
    verify_pitch_library()
    for voice, low in LOW.items():
        for i, k in enumerate(KEYS):
            check(
                index(name(low + i), voice) == i == index(k, voice),
                "Keyboard round trip",
            )
    check(index("Bb3", "classic") == 1 and frequency(69) == 440, "Tuning")
    solo = {"bpm": 60, "bars": [[[0, 8, 1]]], "seconds": 1.2, "drift": 0}
    x, _ = mix(compile_score(solo))
    check(x.ndim == 1 and np.array_equal(x, mix(compile_score(solo))[0]), "Mono recall")
    for key, setting, expected in [
        ("a4", 440, 440),
        ("a4", 432, 432),
        ("voice", "lead", 880),
        ("voice", "bass", 220),
    ]:
        y, _ = mix(compile_score({**solo, key: setting}))
        signal = y[4800:43200]
        peak = np.argmax(np.abs(np.fft.rfft(signal * np.hanning(len(signal)), n=SR)))
        check(peak == expected, "Measured fundamental")
    for setting in ({"output": "speaker"}, {"vibrato": 35}):
        y, _ = mix(compile_score({**solo, **setting}))
        check(not np.allclose(y, x) and np.isfinite(y).all(), "Tone switch")
    slide = {"from": 8, "to": 5, "over": 0.6, "via": "white"}
    song = compile_score({"bars": [[[0, slide, 1]]]})
    check("8>7>6>5" in tabs(song), "Descending white slide")
    slide["via"] = "all"
    check(
        "8>7.5>7>6.5>6>5" in tabs(compile_score({"bars": [[[0, slide, 1]]]})),
        "Chromatic slide",
    )
    for bad in [
        {"bars": [[[0, 2.5, 1]]]},
        {"bars": [[[0, "C7", 1]]]},
        {"bars": [[[0, 3, 1], [0.5, 4, 1]]]},
        {"bars": [[[0, slide, 0.5]]]},
        {"bars": [[[0, 1, 2]]], "seconds": 0.5},
        {"bars": [[[0, 3, 1]]], "bpm": float("nan")},
        {"voice": "pad", "bars": [[[0, "C4", 2], [1, "C4", 1]]]},
        {"voice": "pad", "bars": [[[0, 128, 2]]]},
        {"voice": "arp", "step": 0, "bars": [[]]},
        {"tracks": [{"bars": [[]]}]},
        {"tracks": []},
        {"unrecognized": True},
    ]:
        try:
            compile_score(bad)
        except ValueError:
            continue
        raise AssertionError(f"Expected rejection of {bad}")
    print(
        "PASS - 60 contacts, audio tuning, mono recall, vibrato, speaker, slides and invalid scores"
    )
    bright, _ = mix(compile_score({**solo, "tone": "pocket"}))

    def high_band(y):
        spec = np.abs(np.fft.rfft(y)) ** 2
        return spec[np.fft.rfftfreq(len(y), 1 / SR) > 4000].sum() / spec.sum()

    check(high_band(bright) > high_band(x) * 2, "Pocket high harmonics")
    for asset in ("registers", "pocket-orbit", "tin-and-taps", "pocket-relay"):
        song = compile_score(
            json.loads((ROOT / "assets" / (asset + ".json")).read_text(encoding="utf8"))
        )
        validate_midi(midi_file(song), song)
        if asset == "pocket-relay":
            check(len(song.parts[1].strokes) == 64, "64 steps")
            audio, layers = mix(song, stems=True)
            check(
                len(audio) == SR * 18
                and np.allclose(audio, sum(layers))
                and np.max(np.abs(audio)) <= 0.80001,
                "Relay mix",
            )
            check(
                np.max(np.abs(layers[0][: SR // 3])) == 0
                and np.max(np.abs(layers[1][: SR // 3])) > 0.02,
                "Synth first",
            )
        if asset == "tin-and-taps":
            duo, stems = mix(song, stems=True)
            check([p.voice for p in song.parts] == ["classic", "blip"], "Duet parts")
            check(len(duo) == 18 * SR and np.allclose(duo, sum(stems)), "Duet mix")
            check(
                np.max(np.abs(stems[1])) > 0.03
                and np.max(np.abs(stems[1][: SR // 5])) == 0,
                "Delayed synth response",
            )
    score = {
        "bpm": 120,
        "meter": 3,
        "tail": 1.5,
        "tracks": [
            {"voice": "classic", "bars": [[[0, slide, 1.3, 0.7, 17]]]},
            {"voice": "pad", "gain": 0.32, "bars": [[[0, ["A3", "C4", "E4"], 2]]]},
            {"voice": "sub", "bars": [[[0, "A1", 1]]]},
            {"voice": "arp", "bars": [[[1, ["A4", "E5", "G5", "E5"], 2]]]},
            {"voice": "pluck", "bars": [[[0.5, "C5", 0.25]]]},
            {"voice": "saw", "gain": 0.34, "bars": [[[2, "B3", 0.5]]]},
        ],
    }
    song = compile_score(score)
    check(
        [s.points[0][1] for s in song.parts[3].strokes] == [69, 76, 79, 76],
        "Arpeggio order",
    )
    render(score, folder / "check", mp3=True, stems=True)
    validate_midi(mido.MidiFile(folder / "check.mid"), song)
    info = sf.info(folder / "check.wav")
    check(
        info.subtype == "PCM_24"
        and info.samplerate == SR
        and info.channels == 2
        and info.frames == 3 * SR,
        "WAV format",
    )
    master = sf.read(folder / "check.wav")[0]
    check(
        0.01 < np.abs(master).max() < 0.801 and np.max(np.abs(master[-500:])) < 0.001,
        "Peak and release",
    )
    total = np.zeros_like(master)
    for i, part in enumerate(song.parts, 1):
        layer = sf.read(folder / f"check.take-{i:02d}-{part.voice}.wav")[0]
        check(np.max(np.abs(layer)) > 0.001, "Audible stem")
        total += layer
    check(np.max(np.abs(total - master)) < 1e-6, "Sum of stems")
    mp3 = sf.read(folder / "check.mp3")[0]
    check(
        abs(len(mp3) - 3 * SR) < SR * 0.1 and 0.01 < np.max(np.abs(mp3)) < 1,
        "MP3 playback",
    )
    check(
        "8>7.5" in (folder / "check.tabs.txt").read_text(encoding="utf8"), "Tab export"
    )
    print(
        "PASS - examples, seven synth voices, polyphony, MIDI timing, WAV, MP3, tabs and stem sum"
    )


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "output/test"))
