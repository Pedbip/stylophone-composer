# Instruments, tuning and harmony

## Inspect a voicing

Run `python scripts/stylo.py --chords` for every formula on C and `python scripts/stylo.py --chord "Dbmaj7/F"` to display synth pitches, MIDI values and the three modern contact paths. The parser uses octave 3 for the root. For each chord family and the role of every extension read the [formula dictionary](dictionary.md).

## Which model to use

- For a tabletop duet, use [Pocket Relay](../assets/pocket-relay.json). The high stylus plays short, irregular replies over a much steadier digital sequence. Compare the tracks separately before adding more instruments. The sound of two small speakers favors the midrange. Heavy sub bass can mask the gestures.
- `tone: pink` is a listening model of an analog pocket instrument. `tone: vintage` implements a separate approximation from a documented historic circuit. Keep `pocket`, `standard` and `blip` available for older scores.
- `voice: cross` is a digital synth with two oscillators, adjustable phase modulation and an amplitude envelope. Try `ratio` 2, `mod` 0.21, `decay` 0.095, `sustain` 0.91 and `cutoff` 12400 for a bright sequence. Shorten the gate for a plucked sound.

## What the sources establish

The [Dubreq S-1 Pink page](https://stylophone.com/product/stylophone-s-1-pink/) describes an analog instrument with an octave selector, a speaker and an audio jack. The [panel diagram](https://stylophone.com/wp-content/uploads/2026/04/STYLO-Instructions-Translations-June24.pdf#page=1) establishes 20 printed contacts. The [playing guide](https://stylophone.com/wp-content/uploads/2024/04/Stylophone-User-Guide.pdf#page=6) describes the register switch, tuning and vibrato. The [standard contact table](keyboard.csv) gives concert-pitch targets, assuming contact 1 sounds A2, A3 or A4. The actual tuning control can move these anchors.

**Pink.** A band-limited ramp with exponential curvature combines with a narrow pulse, a stronger fundamental and a brief tip transient. An initial pitch offset settles over 12 ms. A band-pass stage and resonances near 595 Hz and 5.24 kHz shape the speaker sound. Short stereo reflections model the room. These are synthesis choices guided by a mixed recording. The exact circuit revision and isolated response of the Pink unit were unavailable. For tuning use `trim` in cents per stylus track, independently of the synth. Set it to zero for the tabulated targets.

**Vintage.** The [1968 schematic, rev. 2.1, traced by Simon Inns](https://github.com/simoninns/stylophone-1968/wiki/Schematic) shows two series resistor modules tapped by the stylus, R32/R33 setting the series resistance, C1/C8 setting the timing capacitance, a programmable unijunction transistor and an RC vibrato stage. [Inns’s bench measurements](https://www.waitingforfriday.com/?p=334) include the oscillator and vibrato. This software uses the component values in the schematic with one threshold calibration per variant.

| `voice` with `tone: vintage` | Contact 1 | Timing capacitor | Series resistance |
|---|---|---|---|
| bass | A1, 55 Hz | 200 nF | 13 kΩ |
| classic | A2, 110 Hz | 100 nF | 13 kΩ in parallel with 390 kΩ |
| lead | A3, 220 Hz | 47 nF | 13 kΩ in parallel with 270 kΩ |

The timing node charges as `1 − exp(−t/RC)`. Set `k = 1/(f₁ R₁ C)` at contact 1 and estimate the frequency of each contact as `1/(k R C)`. This retains pitch discrepancies in the nominal ladder. See [all 60 circuit calculations](vintage.csv). A faster attack approximates C5 in the treble variant. In `line` mode the R31/C6 branch gives a low-pass corner near 154 Hz. In `speaker` or `studio` mode the amplifier bypasses that branch. The transistor, speaker, vibrato and reset are approximations. This model does not perform a full electrical simulation.

**Digital synth.** The [OP–1 field manual](https://assets.teenage.engineering/_img/69f248938d433104c4dd1846_original.pdf) shows the F–E keyboard layout on PDF page 3, synthesis and envelope controls on pages 11–23, dual oscillators and cross-modulation on pages 15 and 37, and the Endless step display on page 48. [Internal hardware photographs](https://op-forums.com/t/op-1f-dis-assembly-teardown/23441/10) and the [FCC filing](https://fccid.io/Z23002A/Internal-Photos/Internal-Photo-5923012) document the physical assembly. The photos show separate keyboard and interface boards. They cannot identify the active sound preset or digital algorithm. The sequencer display is consistent with Endless. The software implements a new patch and a step grid based on these functions. The assignment of the continuous low, harmonically rich part to the sequencer and the short upper attacks to the stylus is an inference from timing, movements and harmonic spacing.

## Notes and chord entry

The [MIDI frequency table](midi.csv) spans MIDI 0–127 (C−1 to G9), with C4 = 60, A4 = 440 Hz. See [UNSW’s explanation of pitch numbering](https://newt.phys.unsw.edu.au/jw/notes.html). MIDI range describes software addressing. The physical boards are smaller. Synths accept numbers, absolute note names with accidentals, or note lists for exact voicings. The [24-key map](field.csv) uses F3–E5 as a software starting position. Use `{"keys":[1,5,8],"shift":1}` for F4, A4 and C5. Positions count chromatically from 1. Shift is −4 through 4 octaves.

| Input in the pitch slot | Meaning |
|---|---|
| `{"chord":"Cm7","octave":4}` | C4, E♭4, G4, B♭4 |
| `{"chord":"Cmaj7","inversion":1}` | E3, G3, B3, C4 |
| `{"chord":"G7/B"}` | B2 below G3, D4 and F4 |
| `{"set":145,"octave":4}` | C4, E4 and G4, using 1 + 16 + 128 |
| `[48,55,64,71]` | Open C major seventh on a synth |

The [chord catalog](chords.csv) lists 63 formulas across 12 roots, with default root octave 3. Sharp, flat and Unicode spellings work. [Open Music Theory](https://viva.pressbooks.pub/app/uploads/sites/12/2021/07/WK-Chord-Symbols-with-Extensions.pdf#page=3) illustrates extended chord spelling. The catalog uses full extensions. To omit tones, use an explicit list. Inversions rotate the lowest pitch to the next available octave above the others. A slash bass takes the nearest occurrence at or below the root and replaces that pitch class in the upper voices.

The [pitch-class catalog](sets.csv) covers every nonempty subset of the 12 chromatic pitch classes. Each bit from 0 to 11 represents one class from C through B. The 4,095 sets include 12 single notes, 66 pairs and 4,017 sets of three or more. Different spellings, inversions, octave doublings and voicings can refer to the same set. This is a software catalog, independent of any hardware preset list.

A stylus reads numeric pitches as contact numbers. For `chord` and `set` events it arpeggiates the tones evenly across the event duration. It shifts the voicing by whole octaves into range where possible, then folds individual tones if necessary. Check the exported tabs for the actual order. The `arp` synth cycles its list, while other synth voices sound simultaneous notes. Use overdubs for simultaneous stylus parts.

## Step entry

A bar can be an event list or a step object. Steps divide the entire bar equally. Use `null` for silence. Gate ranges from 0.1 to 1 and defaults to 0.96. Swing delays alternate onsets by 0–0.48 of one step and shortens the following interval. One bar accepts 1–128 steps. Eight bars of eight steps give a 64-step performance.

```json
{
  "bpm": 108, "echo": 0,
  "tracks": [
    {"voice":"lead","tone":"pink","gain":0.4,
     "bars":[[[0.5,{"chord":"Am","octave":4},1.5],[2.5,5,0.3]]]},
    {"voice":"cross","gain":0.8,
     "bars":[{"steps":["A2","E3",null,"G3",{"chord":"Am","octave":3},null,"B2","E3"],"gate":0.8,"swing":0.1}]}
  ]
}
```
