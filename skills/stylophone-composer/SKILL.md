---
name: stylophone-composer
description: Generate original samples and render Stylophone, synth and Omnichord music in local Python. Use for sampled Stylophone S-1 style leads, step sequences, single-note synth banks, tabs, slides, vibrato, chord voicings, solo sections, duets with Omnichord Composer and editable JSON, WAV, MP3, stem or MIDI exports.
---

# Stylophone Composer

Read [instrument controls](references/controls.md) before composing or answering equipment questions. Identify the exact model and playback source, distinguish panel functions from renderer controls, and check the linked manuals for unfamiliar settings. For Omnichord features consult the installed companion's matching panel, memory and rhythm guides. Do not infer a hardware preset from a mixed recording.

Write an editable score for the scene. Use [Bright Pink](assets/bright-pink.json) as the default for Stylophone and synth music when the local Bright Pink profile is configured. Use its StyloPoly Pink lead and calibrated cross synth together or alone. Keep the EQ, contact attack, tuning and levels when replacing the bars. For a new score with the local profile, set the voices to `lead` and `cross` and omit `tone` and `sample` to apply these settings automatically. Render one version unless alternatives are requested. See [Bright Pink setup](references/samples.md#bright-pink) for library requirements and overrides. If a configured file is missing, report it and preserve the requested sound. On systems without this profile use the included generated bank when an independent instrument is wanted.

To create a new single note or multisample, follow [Generate samples](references/samples.md#generate-samples). Edit a copy of the [recipe](assets/generated/recipe.json), run `--make-bank recipe.json --out NEW_FOLDER`, audition with `--samples NEW_FOLDER` and `tone: bank` or `sample: bank`, then keep the recipe, bank and score together. Generate directly from oscillators and noise. Keep existing banks intact. Save private banks outside the repository.

For recorded instruments start with [Contact Check](assets/contact-check.json) and read [Recorded notes](references/samples.md). Prefer `sampled` for a dry Stylophone, `sampled-pink` for bright taps with speaker color and `sample: volca-bass` on `cross` for a hardware bass. When matching a supplied recording, use an existing authorized reference bank if available, for example `--samples ../Samples/reference` from the repository root. For local stylus recordings select `tone: bank` and the matching register. For local synth recordings use `sample: bank` when the track must require the recordings. For Zotn's Stylophone S-1 use `--s1-sf2` with `s1-pure` or `s1-vibrato` and credit Zotn. For Dehli Musikk's StyloPoly use `--stylopoly` with the Decent Sampler ZIP and `stylopoly-pink` for a close speaker mix. Read the [bank guide](references/samples.md) before comparing these options. Keep the synth stem fixed when comparing stylus tones. Check the bank manifest first. Match pitch separately from brightness and compare at equal loudness. Keep private recordings local.

For solo and shared sections with Omnichord Composer, read [Playing together](references/duets.md) and start with [Afterglow](assets/afterglow.json). Set `players` per bar. Use `chordFrom` for shared harmony and `follow` for synth accents. Keep a single shared tempo, tuning and end time. Export the expanded duet for editing in either skill.

For oscillator synthesis start with a two-instrument performance like [Pocket Relay](assets/pocket-relay.json). Write a steady low sequence for `voice: cross` with eight steps per bar. Set `echo` to zero. Let `voice: lead` with `tone: pink` answer with short, irregular stylus taps, occasional slides and rests. Try 108 BPM. Avoid a sub layer when aiming for a small speaker sound.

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

Check timing, peaks, the busiest phrase and final decay. Listen when possible. Deliver the requested files, usually MP3 for listening, WAV for editing, plus the score, MIDI, numbered tabs and separate tracks for remixing. Explain any assumptions about scene length or arrangement. Identify the recorded tones or synthesized patches used. MIDI carries editable notes with approximate programs.
