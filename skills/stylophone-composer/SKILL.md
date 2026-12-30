---
name: stylophone-composer
description: Compose and render original Stylophone and synth arrangements in local Python. Use for Stylophone S-1 leads, numbered tabs, stylus slides, vibrato, synth bass, pads and arpeggios alongside Stylophone, or revisions and exports of these JSON scores to WAV, MP3, stems and MIDI.
---

# Stylophone Composer

Write an editable score for the scene. Default to a monophonic Stylophone melody supported by synths. For a solo, keep a single stylus track. Use the [score guide](references/score.md) for timing, patches and gestures and [Pocket Orbit](assets/pocket-orbit.json) as a working arrangement. Write new phrases for new music. Keep the original JSON when revising.

- Plan entrances and rests around dialogue and edit points. Give the stylus a short motif with one distinctive slide. Save vibrato for sustained notes. Try a quiet pad with a moving sub and bring in an alternating arpeggio at the turn. Move synth responses into gaps in the tune.
- Use `classic` for the middle register. `bass` is a low Stylophone and `sub` is a separate synth. Write chords on a synth track. For tuning, printed key numbers, model assumptions and physical limits see the [instrument notes](references/instrument.md).
- In the repository run `python setup.py` once and use `python compose.py`. For an installed skill use Python 3.10+ with [requirements.txt](scripts/requirements.txt) in a virtual environment. Reuse `.venv-stylophone` in the project or its `Stylophone/stylophone-composer` subfolder if present. Substitute the actual skill path below. Give each revision a fresh output prefix.

```sh
python "<skill>/scripts/stylo.py" --score scene.json --out output/scene --mp3 --stems
python "<skill>/scripts/stylo.py" --demo --out output/registers --mp3
python "<skill>/scripts/stylo.py" --tables --out output
python "<skill>/scripts/verify.py" output/test
```

Check timing, peaks, the busiest phrase and final decay. Listen when possible. Deliver the requested files, usually MP3 for listening, WAV for editing, plus the score, MIDI, numbered tabs and separate tracks for remixing. Explain any assumptions about scene length or arrangement. The sound is synthesized. MIDI carries editable notes with approximate programs.
