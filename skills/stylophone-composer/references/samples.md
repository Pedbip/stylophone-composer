# Recorded notes

[Contact Check](../assets/contact-check.json) plays a Stylophone alone, a Korg Volca Keys alone and then both together. Set `echo` and `drift` to zero for dry comparisons. Use `tone` on a stylus track and `sample` on a synth track.

```json
{
  "bpm": 100, "echo": 0, "drift": 0,
  "tracks": [
    {"voice":"classic","tone":"sampled","bars":[[[0,3,0.4],[1,{"from":5,"to":8,"over":0.25},1.5,0.8,18]]]},
    {"voice":"cross","sample":"volca-bass","gain":0.4,"bars":[{"steps":["C2","G2",null,"E2"]}]}
  ]
}
```

## Stylophone

- `sampled` plays the recording for each of the 20 contacts. The source tuning runs from about 198.70 to 595.48 Hz. Playback corrects each contact independently to A3–E5 at A4 = 440 Hz in `classic`. The `bass` and `lead` registers transpose the same recordings by one octave. They are software extensions of one recorded range.
- `sampled-pink` adds an oversampled drive stage for upper harmonics, stylus impact and the Pink speaker model. Use `lead` for bright, short taps. Try `classic` for a warmer line. The source recording does not identify the exact hardware revision.
- Slides start with a single attack, then enter the sustained part of each successive contact. A short fade softens each transition. Long notes repeat an integer number of periods with a raised cosine crossfade. Vibrato, tuning trim and drift change playback speed. `line` gives mono and `studio` allows pan and echo. Recorded tones bypass the standard speaker filter.
- For oscillator playback, keep `pink`, `vintage`, `standard` or `pocket`. Existing scores keep their settings.

The recordings come from sisterray's [Notes on a stylophone](https://commons.wikimedia.org/wiki/File:Notes_on_a_stylophone.ogg), released under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). We isolated the first 20 individual notes, omitted the sweep, converted stereo to mono at 48 kHz, removed DC offset and normalized each peak. The [bank manifest](../assets/bank/bank.json) stores the measured pitches and the intended MIDI roots. The names `contact-01` through `contact-20` count chromatic positions in [keyboard order](keyboard.csv). They differ from printed panel labels.

## Synths

Use any of these `sample` values with a synth voice. The voice supplies its default attack, release, pan behavior, arpeggio logic and MIDI program. A recording replaces the oscillator, modulation and filter path. For manual control of those parameters omit `sample` and any local bank. Use pitches near the listed root for the closest match. Large transpositions also stretch or compress the attack.

| Sample | Source | Root | Playback |
|---|---|---|---|
| `volca-bass` | Korg Volca Keys 7 | C2 | Sustained |
| `volca-ring` | Korg Volca Keys 5 | C1 | Sustained |
| `brute-bass` | Arturia MicroBrute 3 | C1 | Sustained |
| `mono-bass` | Korg Monologue 2 | C2 | Sustained |
| `brute-blip` | Arturia MicroBrute 4 | C5 | One shot |
| `moog-blip` | Moog Sub 37 8 | C5 | One shot |

These six individual C notes come from Kenneth Reitz's [Infinite State sample pack](https://github.com/kennethreitz/infinite-state-sample-pack/tree/master/OP-1). The [author's usage statement](https://github.com/kennethreitz/kennethreitz.org/blob/main/data/software/infinite-state-sample-pack.md) permits unrestricted use. The pack prepares recordings of other hardware for the OP-1 sampler. It does not establish which OP-1 field engine or preset was used in a performance. We converted the AIFF notes to mono FLAC, measured harmonic spacing near the expected root and normalized levels. MIDI stores the performance, so use WAV to retain these timbres.

## Stylophone S-1 SoundFont and StyloPoly

Keep these optional files outside the repository. The engine reads local audio offline. There is no plugin installation step. For a duet with local banks, start from Stylophone Composer and pass the local options on each render. Neither file paths nor recordings are embedded in a score.

### Stylophone S-1 by Zotn

Download the [July 2024 SoundFont by Zotn](https://www.polyphone.io/en/soundfonts/synthesizers/687-stylophone-s-1-2021-analogue-sound-version) from Polyphone. Include the author and the title when sharing a performance under the [Give credit license](https://www.polyphone.io/en/licenses#give-credit). Add `--s1-sf2 "PATH/Stylophone S-1.sf2"` and choose the stylus `tone`.

- `s1-pure` and `s1-vibrato` play the two sets of 44 mono recordings at 48 kHz, MIDI 45 through 88. `s1-both` mixes both layers equally with independent loop points. The adapter is specific to the original download. It checks the file identity before interpreting the known sample layout.
- `s1-speaker` is an additional close-speaker approximation built from the vibrato layer, a synthesized contact transient and a filter. It is a custom tone.
- Set `drift`, `trim` and `vibrato` to zero for the natural tuning of the recordings. Extra vibrato adds to any movement already in the sample. The renderer supplies stylus gestures and release envelopes. Different SoundFont players may apply their own filtering and gain.

### StyloPoly by Dehli Musikk

Use the [Decent Sampler edition](https://www.dehlimusikk.no/en/products/stylopoly/) and supply `--stylopoly "PATH/StyloPoly-DecentSampler-2.2.0.zip"`. Keep the original ZIP intact. The reader uses the default preset, 39 recordings per voice, 23 attack and 23 release sounds and the speaker impulse response. It implements monophonic gestures with its own envelopes. The plugin interface, tape echo and room presets are outside this adapter.

- Choose `stylopoly-1`, `stylopoly-2` or `stylopoly-3` to select the recorded voice. `voice` still selects the playable register. The third voice has a prominent partial two octaves above the mapped key. The adapter aligns that partial with the requested note. Pitches outside the recorded span use the nearest recording.
- Use `line` on a single dry part. In `studio` and `speaker`, the three voice options use the recorded speaker response. `stylopoly-pink` is a custom blend of the first two voices with some speaker signal and EQ in studio or speaker mode. It does not identify the sampled instrument as a Pink edition.
- Use the same `seed` on every comparison to repeat the selection of contact noises. Keep purchased source recordings and reference banks private.

## Private Stylophone and synth banks

Use `--samples PATH` to load a folder containing `bank.json` and matching mono 48 kHz FLAC files, 0.05–10 seconds each. For example, `cross-45.flac` and `cross-57.flac` could have this manifest.

```
{
  "cross-45": {"midi":45, "hz":109.92, "loop":true},
  "cross-57": {"midi":57, "hz":220.08, "loop":true}
}
```

Name files with the voice and MIDI root. Enter the measured fundamental in Hz. Use at least eight cycles for a looping note and choose a stable sustain. For a stylus, choose `"tone":"bank"` and name each file for its register and sounding MIDI pitch, such as `lead-75.flac` or `classic-60.flac`. The matching manifest key omits the extension. Assign at least one recording to every register used in bank mode. The player keeps numbered contacts, slides, trim and vibrato, without coloring the sample with the speaker model a second time. Use a dry recording if possible. A slide skips the onset of each new contact. Set vibrato to zero for a recording that already contains it. Other stylus tones ignore local samples.

The closest root within the same voice wins, with ties going to the lower pitch. An explicit bundled `sample` takes precedence. Specify `"sample":"bank"` to require local recordings for a synth track. If `sample` is omitted, unmapped synth voices retain their oscillators. A missing stylus bank raises an error to avoid silently changing the tone. Supply the same folder on each render with Stylophone Composer, including duet renders. Exported JSON contains no private paths, sample data or reference audio. Retain the WAV stems for exact playback outside this setup.
