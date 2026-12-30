---
name: stylophone-composer
description: Compose and render original Stylophone and synth arrangements in local Python. Use for Stylophone S-1 leads, numbered tabs, stylus slides, vibrato, OP-1 field inspired step sequences, chord voicings, vintage tuning and arpeggios alongside Stylophone, or revisions and exports of these JSON scores to WAV, MP3, stems and MIDI.
---

# Stylophone Composer

Write an editable score for the scene. Start with a two-instrument performance like [Pocket Relay](assets/pocket-relay.json). Write a steady low sequence for `voice: cross` with eight steps per bar. Set `echo` to zero. Let `voice: lead` with `tone: pink` answer with short, irregular stylus taps, occasional slides and rests. Try 108 BPM. Avoid a sub layer when aiming for a small speaker sound.

For named chords, MIDI pitches, keyboard positions, step grids and historical circuit tuning, read [Models and harmony](references/models.md). A stylus plays chord tones sequentially. Synths can voice them together. For the opposite arrangement with a steady stylus and percussive synth responses, use [Tin and Taps](assets/tin-and-taps.json). For a solo, keep a single stylus track. Use the [score guide](references/score.md) for timing, patches and gestures and [Pocket Orbit](assets/pocket-orbit.json) for a fuller layered arrangement. Write new phrases for new music. Keep the original JSON when revising.

- Plan entrances and rests around dialogue and edit points. Give the stylus a short motif with one distinctive slide. Save vibrato for sustained notes. For a fuller arrangement, try a quiet pad with a moving sub and bring in an alternating arpeggio at the turn. Move synth responses into gaps in the tune.
- Use `classic` for the middle register. `bass` is a low Stylophone and `sub` is a separate synth. Write chords on a synth track. For tuning, printed key numbers, model assumptions and physical limits see the [instrument notes](references/instrument.md).
- In the repository run `python setup.py` once and use `python compose.py`. For an installed skill use Python 3.10+ with [requirements.txt](scripts/requirements.txt) in a virtual environment. Reuse `.venv-stylophone` in the project or its `Stylophone/stylophone-composer` subfolder if present. Substitute the actual skill path below. Give each revision a fresh output prefix.

```sh
python "<skill>/scripts/stylo.py" --score scene.json --out output/scene --mp3 --stems
python "<skill>/scripts/stylo.py" --demo --out output/registers --mp3
python "<skill>/scripts/stylo.py" --tables --out output
python "<skill>/scripts/verify.py" output/test
```

Check timing, peaks, the busiest phrase and final decay. Listen when possible. Deliver the requested files, usually MP3 for listening, WAV for editing, plus the score, MIDI, numbered tabs and separate tracks for remixing. Explain any assumptions about scene length or arrangement. The sound is synthesized. MIDI carries editable notes with approximate programs.
