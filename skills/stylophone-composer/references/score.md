# Writing Stylophone + synth scores

See [Recorded notes](samples.md) for sampled tones, synth recordings and local banks. See [Playing together](duets.md) for Omnichord, alternating solo bars and joint exports.

See [Models, note maps and harmony](models.md) for the Pink and vintage instruments, cross modulation, chord symbols, inversions and the step grid.

A seven-second cue with a white-row slide, a pad chord and a bass answer follows. Count quarter notes from zero in each bar. Use `[]` for a rest bar.

```json
{
  "bpm": 80, "meter": 4, "tail": 1, "output": "studio",
  "tracks": [
    {"name":"Stylus", "voice":"classic", "gain":0.55, "bars":[
      [[0,3,0.35],[0.5,5,0.6],[1.5,{"from":5,"to":8,"over":0.28,"via":"white"},1.55,0.8,26]],
      [[0.5,"G4",0.4],[1,"E4",0.6],[2,"A3",1.2]]
    ]},
    {"voice":"pad", "gain":0.32, "pan":-0.2, "bars":[
      [[0,["A3","C4","E4"],3.8,0.62]],
      [[0,["G3","C4","E4"],3.4,0.55]]
    ]},
    {"voice":"sub", "gain":0.6, "bars":[
      [], [[0,"C2",1.6],[2,"A1",1.35]]
    ]}
  ]
}
```

For a constant-tempo session with other libraries, use [the band format](band.md). This page describes the native stylus and synth score inside each part. Use [the chord dictionary](dictionary.md) to choose a voicing.

## Timing and mix

- `tracks` takes 1–8 objects. A solo can put track fields directly at the top level instead. `bars` is required on every track and accepts both written events and step objects. Shorter tracks finish early. Strokes may cross into the next bar if that bar exists. Minimum grid unit is 1/960 beat.
- `bpm` defaults to 96 (20–300), `meter` to 4 (1–12 quarter notes per bar). Total seconds = longest track in bars × meter × 60 / bpm + `tail` (default 1 s, 0–30). For a target length use `bpm = 60 × bars × meter / (seconds − tail)`. `seconds` overrides the total, including the fade. It can trim silence or releases but cannot cut a held note. `fade` is in seconds, default 0.05. Leave room for synth releases and echoes. Render long pieces in sections. The limit is 600 seconds and memory grows with duration and stems.
- `output` defaults to `studio` for tracks or synths. A single stylus defaults to `line` (dry mono). Try `speaker` for a narrower, driven mono tone. Studio adds stereo panning and `echo`, a dotted-eighth ping-pong delay (0–0.6, default 0.18). Use 0 for dry timing.
- Each track has an optional `name`, `gain` (0–1, default 1), `pan` (−1 left to +1 right, default 0) and echo `send` (0–1, default 0 for sub, 1 otherwise). A muted track retains its MIDI events at volume 0. Use a fresh prefix for each render. Output files with matching names are replaced.
- `lufs` defaults to −17 (−35 to −8). One gain scales the full mix and all stems, limited to 0.8 sample peak. Loudness can fall short of target. Changing every gain together may leave the resulting level unchanged. `seed` (nonnegative integer, default 68) controls oscillator phase and contact variations. `a4` sets audio tuning in Hz (400–480, default 440).

## Stylus

For `voice` choose `bass`, `classic` (default) or `lead`. Write each stroke as `[beat, key, duration, level, vibrato]`. The last two are optional. Level is 0.001–1 (default 0.8). Vibrato is peak depth in cents (0–100, default track `vibrato` or 0). Global `rate` is 1–12 Hz (default 7). `drift` is 0–20 cents (default 1.8). Set drift and vibrato to zero for tuning checks.

- Use `tone: pink` for a close speaker sound and `tone: vintage` for the historic tuning model one octave lower. `trim` changes stylus tuning in cents from −100 to 100 (default 0). MIDI and tabs use nominal notes.
- The CLI defaults to [native Bright Pink](samples.md#bright-pink) for stylus and cross tracks. With `--preset score` the unconfigured stylus defaults to `standard`. Use `pocket` for a bright, grainy small-speaker sound with more bite on high notes and brief early reflections in stereo. It replaces the stylus output filter and works alongside synth tracks. For the compact duet see [Tin and Taps](../assets/tin-and-taps.json).
- Use printed numbers like `7.5` or absolute note strings like `"Ab4"`. See [keyboard.csv](keyboard.csv). Changing register shifts numbered notes by an octave. An absolute pitch stays fixed and must fit the new range. Write strokes in order. Only one contact sounds at a time per stylus.
- Substitute `{"from":8,"to":5,"over":0.35}` for a key to visit all chromatic contacts. Add `"via":"white"` for an integer-only path. Travel uses part of the total duration, with the rest spent on the target. A slide keeps one continuous gate. Separate events rearticulate the notes.

## Contact and EQ

- Set `contact` on a stylus track from 0 (default) to 1 for an extra tip impact at each stroke. A slide excites it once. Lower it if the sample already has a strong click.
- Any track accepts `"eq":[[340,-1.5,2],[4600,1.2,1]]`. Each peaking band gives center frequency (20–20000 Hz), gain (−12 to +12 dB) and Q (0.2–10). Higher Q narrows the affected range. Up to eight bands run after tone shaping and before pan and echo. Omit the field for unprocessed playback. These controls affect WAV, MP3 and stems. MIDI keeps the original notes.

## Synths

Use `[beat, pitch, duration, level]` with the same level default. Pitch accepts names such as `"F#2"`, MIDI numbers 0–127, arrays of pitches and [chord objects](models.md). Chords sound simultaneously except on `arp`, which cycles in written order and resets per event. Use distinct notes in a chord. An arpeggio can revisit a pitch, e.g. `["A3","C4","E4","C4"]`. Different pitches may overlap. End a note before repeating its pitch or use a separate track.

| voice | sound | cutoff Hz | attack s | release s | detune cents |
|---|---|---:|---:|---:|---:|
| `cross` | dual digital oscillator, short speaker-like buzz | 2750 | 0.002 | 0.043 | 3 |
| `blip` | percussive synth with a fast downward pitch sweep and a hollow click | 9500 | 0.0015 | 0.052 | 7 |
| `sub` | sine bass with decaying upper harmonics | 760 | 0.008 | 0.09 | 0 |
| `pad` | wide paired saws with chorus | 1700 | 0.32 | 1.1 | 8 |
| `arp` | pulsed saw sequence | 3600 | 0.004 | 0.16 | 4 |
| `pluck` | short FM bell | 4800 | 0.003 | 0.35 | 3 |
| `saw` | saturated twin saw lead | 3200 | 0.03 | 0.22 | 6 |

For `cross`, `ratio` (0.25–8, default 2) multiplies the modulation oscillator frequency, `mod` (0–4, default 0.46) controls phase modulation, `decay` (0.001–4 seconds, default 0.095) sets the time constant and `sustain` (0–1, default 0.82) sets the held level. Detune affects the modulation oscillator. The highest notes reduce modulation to limit aliasing.

For `blip`, try short events of 0.12–0.25 beats, separated irregularly. Use two or three quick hits in a gap, then leave the next few beats open. The pitch sweep, noise and FM attack are synthesized in audio. MIDI records the target note.

Override `cutoff` (60–16000), `attack` (0.001–4), `release` (0.01–5) and `detune` (0–40) per synth. Detune offsets the saw pair, the FM modulator or the second harmonic of the bass. For `arp`, `step` is the interval in beats (0.0625–4, default 0.5) and `gate` is the sounding fraction (0.1–1, default 0.65). Try `[0,["A3","E4","C5","G5"],4,0.65]`.

## Files

`--out path/name` writes 48 kHz 24-bit WAV, type 1 MIDI with a tempo track and one track per part, and `.tabs.txt` for stylus parts. Tab positions count bars and beats from **one**. `--mp3` requires MPEG support in libsndfile. `--stems` adds aligned `.take-NN-voice.wav` files including effects. Sum them at unity with no extra panning to recover the mix. MIDI expands each slide and arpeggio into notes. Audio tuning, modulation, synthesis and effects stay in WAV and JSON.
