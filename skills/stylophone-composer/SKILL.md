---
name: stylophone-composer
description: Compose, edit, explain and render original Stylophone S-1 and synth music. Use for Pink and vintage models, pen tabs, slides, vibrato, tuning, chords, step sequences, synthesis, sample creation and WAV, MP3, MIDI or stem export. Play solo, duet with Omnichord or combine the seven synth voices with Handpan, LIVEN Ambient, Kaossilator, Chiptune, HandMusic, Seaboard, Theremin and Omnichord Composer in one score.
---

# Stylophone Composer · v1.2.0

## Choose the playing setup

Read [instrument controls](references/controls.md) before composing or answering equipment questions. Identify the exact model and playback source, distinguish panel functions from renderer controls, and check the linked manuals for unfamiliar settings. For Omnichord features consult the installed companion's matching panel, memory and rhythm guides. Do not infer a hardware preset from a mixed recording.

- **Instrument questions.** Identify the physical switch and contact, playing gesture, sound model and software equivalent. Use [the keyboard](references/instrument.md), [model and circuit notes](references/models.md), [chord dictionary](references/dictionary.md) and [score controls](references/score.md). Use `--chord "Dm9"` for MIDI and all three playable contact paths. Use `--chords` for every formula. A single pen plays one note at a time. Use a synth chord or separate takes for harmony. Never claim the physical S-1 has MIDI, chord buttons or pressure sensing.
- **Solo or layered score.** Read [the score guide](references/score.md). Choose bass, classic or lead for the stylus. Use cross, sub, pad, saw, pluck, blip or arp for the synth. Preserve intentional patches and phrasing when editing. A synth-only score needs no stylus or other library.
- **Interacting Omnichord duet.** Use [Playing together](references/duets.md) for shared chord sources, plate or bass following, bar switches and tempo ramps. Respect the chosen Omnichord's panel and memory limits.
- **Any combination of libraries.** Read [the band guide](references/band.md) and inspect [Night Platform](assets/night-platform.json). Run `--list-composers` and read the installed SKILL.md and score reference for every requested partner. Keep all requested native voices and gestures. Write a `band` with one constant BPM, one native score per part and optional beat offsets and gain trims. Combine `synth` with any selection of `stylophone`, `handpan`, `liven-ambient`, `kaossilator`, `chiptune`, `handmusic`, `seaboard`, `theremin` and `omnichord`. Repeat parts for independent stems. Use `--only synth,handpan` or another subset to audition the relationship. Keep the band JSON. Export separate MIDI files to preserve expressive channels. Name missing libraries and their installation routes before offering substitutes.

## Choose a sound

Write an editable score for the scene. Start with [native Bright Pink](assets/bright-pink.json) for Stylophone and synth parts. Both are calibrated in the package. Use `lead` and `cross` alone or together, omitting `tone` and `sample` for the CLI defaults. Keep the envelope, tip attack, tuning, EQ and balance when replacing the bars. For explicit portable selections use `tone: bright-pink` and `sample: bright-pink`. Render one version unless alternatives are requested. No external sound library, local config or calibration step is needed. Use [private playback](references/samples.md#bright-pink) only when the user or an existing score explicitly requests recordings. For the original development reference pair use `--preset local`. Report missing requested files.

To create a new single note or multisample, follow [Generate samples](references/samples.md#generate-samples). Edit a copy of the [recipe](assets/generated/recipe.json), run `--make-bank recipe.json --out NEW_FOLDER`, audition with `--samples NEW_FOLDER` and `tone: bank` or `sample: bank`, then keep the recipe, bank and score together. Generate directly from oscillators and noise. Keep existing banks intact. Save private banks outside the repository.

For recorded instruments start with [Contact Check](assets/contact-check.json) and read [Recorded notes](references/samples.md). Prefer `sampled` for a dry Stylophone, `sampled-pink` for bright taps with speaker color and `sample: volca-bass` on `cross` for a hardware bass. For a requested comparison with an authorized reference bank use `--samples PATH` from the repository root. For local stylus recordings select `tone: bank` and the matching register. For local synth recordings use `sample: bank` when the track must require the recordings. For Zotn's Stylophone S-1 use `--s1-sf2` with `s1-pure` or `s1-vibrato` and credit Zotn. For Dehli Musikk's StyloPoly use `--stylopoly` with the Decent Sampler ZIP and `stylopoly-pink` for a close speaker mix. Read the [bank guide](references/samples.md) before comparing these options. Keep the synth stem fixed when comparing stylus tones. Check the bank manifest first. Match pitch separately from brightness and compare at equal loudness. Keep private recordings local.

## Arrange and export

For solo and shared sections with Omnichord Composer, read [Playing together](references/duets.md) and start with [Afterglow](assets/afterglow.json). Set `players` per bar. Use `chordFrom` for shared harmony and `follow` for synth accents. Keep a single shared tempo, tuning and end time. Export the expanded duet for editing in either skill.

For oscillator synthesis start with a two-instrument performance like [Pocket Relay](assets/pocket-relay.json). Write a steady low sequence for `voice: cross` with eight steps per bar. Set `echo` to zero. Let `voice: lead` with `tone: pink` answer with short, irregular stylus taps, occasional slides and rests. Try 108 BPM. Avoid a sub layer when aiming for a small speaker sound.

For named chords, MIDI pitches, keyboard positions, step grids and historical circuit tuning, read [Models and harmony](references/models.md). A stylus plays chord tones sequentially. Synths can voice them together. For the opposite arrangement with a steady stylus and percussive synth responses, use [Tin and Taps](assets/tin-and-taps.json). For a solo, keep a single stylus track. Use the [score guide](references/score.md) for timing, patches and gestures and [Pocket Orbit](assets/pocket-orbit.json) for a fuller layered arrangement. Write new phrases for new music. Keep the original JSON when revising.

- Plan entrances and rests around dialogue and edit points. Give the stylus a short motif with one distinctive slide. Save vibrato for sustained notes. For a fuller arrangement, try a quiet pad with a moving sub and bring in an alternating arpeggio at the turn. Move synth responses into gaps in the tune.
- Use `classic` for the middle register. `bass` is a low Stylophone and `sub` is a separate synth. Write chords on a synth track. For tuning, printed key numbers, model assumptions and physical limits see the [instrument notes](references/instrument.md).
- In the repository run `python setup.py` once and use `python compose.py`. For an installed skill use Python 3.10+ with [requirements.txt](scripts/requirements.txt) in a virtual environment. Reuse `.venv-stylophone` in the project or its `Stylophone/stylophone-composer` subfolder if present. Substitute the actual skill path below. Give each revision a fresh output prefix.

```sh
python "<skill>/scripts/stylo.py" --score scene.json --out output/scene --mp3 --stems
python "<skill>/scripts/stylo.py" --list-composers
python "<skill>/scripts/stylo.py" --score "<skill>/assets/night-platform.json" --only synth,theremin --out output/air --mp3 --stems
python "<skill>/scripts/stylo.py" --demo --out output/registers --mp3
python "<skill>/scripts/stylo.py" --tables --out output
python "<skill>/scripts/verify.py" output/test
```

Check timing, peaks, the busiest phrase and final decay. Listen when possible. Deliver the requested files, usually MP3 for listening, WAV for editing, plus the score, MIDI, numbered tabs and separate tracks for remixing. Explain any assumptions about scene length or arrangement. Identify the recorded tones or synthesized patches used. MIDI carries editable notes with approximate programs.
