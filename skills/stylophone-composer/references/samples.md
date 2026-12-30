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

## Private Stylophone and synth banks

Use `--samples PATH` to load a folder containing `bank.json` and matching mono 48 kHz FLAC files, 0.05–10 seconds each. For example, `cross-45.flac` and `cross-57.flac` could have this manifest.

```
{
  "cross-45": {"midi":45, "hz":109.92, "loop":true},
  "cross-57": {"midi":57, "hz":220.08, "loop":true}
}
```

Name files with the voice and MIDI root. Enter the measured fundamental in Hz. Use at least eight cycles for a looping note and choose a stable sustain. For a stylus, choose `"tone":"bank"` and name each file for its register and sounding MIDI pitch, such as `lead-75.flac` or `classic-60.flac`. The matching manifest key omits the extension. Assign at least one recording to every register used in bank mode. The player keeps numbered contacts, slides, trim and vibrato, without coloring the sample with the speaker model a second time. Use a dry recording if possible. A slide skips the onset of each new contact. Set vibrato to zero for a recording that already contains it. Other stylus tones ignore local samples.

The closest root within the same voice wins, with ties going to the lower pitch. An explicit `sample` takes precedence. Unmapped synth voices retain their oscillators. A missing stylus bank raises an error to avoid silently changing the tone. Supply the same folder on each render with Stylophone Composer, including duet renders. Exported JSON contains no private paths, sample data or reference audio. Retain the WAV stems for exact playback outside this setup.
