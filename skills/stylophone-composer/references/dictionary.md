# How chords work

**One pen breaks a chord into notes.** On a stylus, `[0,{"chord":"Cmaj7"},2]` plays C, E, G and B in four equal half-beat strokes. The renderer shifts the voicing by octaves to fit, then folds individual notes when needed. Check the numbered tabs. For simultaneous notes, record several passes or put the event on a synth. On `pad` all four notes start together. On `arp` they cycle in order for the event duration. These are software chord formulas. The S-1 has no physical chord buttons. An Omnichord partner uses its own panel.

**Read a symbol from left to right.** Choose a root from C through B, optionally sharp or flat, then a quality from the table. Each number adds that many semitones to the root. For example, Dm7 adds 0, 3, 7 and 10 to D, giving D, F, A and C. Add a semitone for `#` or subtract one for `b` on the indicated degree. A ninth is a second one octave higher. The same relation connects 11 to 4 and 13 to 6.

- `{"chord":"Cmaj7","octave":3,"inversion":1}` moves the lowest note above the others, giving E3, G3, B3 and C4. Root octave defaults to 3. Higher inversions repeat this operation.
- `{"chord":"G7/B"}` puts B2 below G3, D4 and F4. A slash replaces any higher occurrence of its pitch class. Use either slash bass or an inversion number.
- `{"set":145,"octave":4}` sets bits 0, 4 and 7 for C4, E4 and G4. [All 4,095 nonempty sets](sets.csv) cover unlabelled combinations. Use an explicit synth list like `[48,55,64,71]` to control spacing, omit tones or double octaves.
- Common aliases include `maj`, `min`, `-`, `sus`, `+`, `°`, `ø7`, `6/9` and `Δ7`. See [all spellings and formulas in the parser](../scripts/harmony.py). A chord object distinguishes `{"chord":"C5"}`, an open fifth, from `"C5"`, a single note.

Run `python scripts/stylo.py --chords` for the formula list. Try `python scripts/stylo.py --chord "Dbmaj7/F"` to see the exact synth pitches, MIDI numbers and pen paths in all three modern registers.

### All 63 chord formulas

[All 756 symbols on twelve roots](chords.csv) · [Voicings and examples](models.md)

The examples below use C. Transpose the whole interval pattern to change key. The pitch column uses the renderer's sharp names, so D# can represent Eb in a minor chord. Full extensions include the intermediate degrees listed. The dominant family uses a minor seventh.

| Symbol | Semitones | Sounding pitches | What changes |
|---|---|---|---|
| `C` | 0 4 7 | C3 E3 G3 | Major third and perfect fifth establish major. |
| `Cm` | 0 3 7 | C3 D#3 G3 | Lower the third for a minor triad. |
| `C5` | 0 7 | C3 G3 | Keep only root and fifth. No major or minor third. |
| `Cdim` | 0 3 6 | C3 D#3 F#3 | Lower both third and fifth for a diminished triad. |
| `Caug` | 0 4 8 | C3 E3 G#3 | Raise the fifth of a major triad. |
| `Csus2` | 0 2 7 | C3 D3 G3 | Replace the third with a second. |
| `Csus4` | 0 5 7 | C3 F3 G3 | Replace the third with a fourth. |
| `Csus2sus4` | 0 2 5 7 | C3 D3 F3 G3 | Use both suspended neighbors and omit the third. |
| `C6` | 0 4 7 9 | C3 E3 G3 A3 | Add a major sixth to major. |
| `Cm6` | 0 3 7 9 | C3 D#3 G3 A3 | Add a major sixth to minor. |
| `C69` | 0 4 7 9 14 | C3 E3 G3 A3 D4 | Add sixth and ninth to major, skipping the seventh. |
| `Cm69` | 0 3 7 9 14 | C3 D#3 G3 A3 D4 | Add sixth and ninth to minor, skipping the seventh. |
| `Cadd9` | 0 4 7 14 | C3 E3 G3 D4 | Keep the major third and add a high second. |
| `Cmadd9` | 0 3 7 14 | C3 D#3 G3 D4 | Keep the minor third and add a high second. |
| `Cadd11` | 0 4 7 17 | C3 E3 G3 F4 | Keep the major third and add a high fourth. |
| `Cmadd11` | 0 3 7 17 | C3 D#3 G3 F4 | Keep the minor third and add a high fourth. |
| `Cadd#11` | 0 4 7 18 | C3 E3 G3 F#4 | Add a raised eleventh over the major triad. |
| `Cadd2` | 0 2 4 7 | C3 D3 E3 G3 | Place the second beside the major third. |
| `Cmadd2` | 0 2 3 7 | C3 D3 D#3 G3 | Place the second a semitone below the minor third. |
| `C7` | 0 4 7 10 | C3 E3 G3 A#3 | Major triad plus minor seventh gives dominant tension. |
| `Cmaj7` | 0 4 7 11 | C3 E3 G3 B3 | Major triad plus major seventh, just below the octave. |
| `Cm7` | 0 3 7 10 | C3 D#3 G3 A#3 | Minor triad plus minor seventh. |
| `CmMaj7` | 0 3 7 11 | C3 D#3 G3 B3 | Minor triad with a major seventh leading up to the root. |
| `Cdim7` | 0 3 6 9 | C3 D#3 F#3 A3 | Stack three minor thirds for a fully diminished seventh. |
| `Cm7b5` | 0 3 6 10 | C3 D#3 F#3 A#3 | Diminished triad plus minor seventh, or half diminished. |
| `Caug7` | 0 4 8 10 | C3 E3 G#3 A#3 | Augmented triad with a minor seventh. |
| `CaugMaj7` | 0 4 8 11 | C3 E3 G#3 B3 | Augmented triad with a major seventh. |
| `C7b5` | 0 4 6 10 | C3 E3 F#3 A#3 | Lower the fifth of a dominant seventh. |
| `Cmaj7b5` | 0 4 6 11 | C3 E3 F#3 B3 | Lower the fifth while keeping the major seventh. |
| `C7sus4` | 0 5 7 10 | C3 F3 G3 A#3 | Replace the dominant third with a fourth. |
| `C7sus2` | 0 2 7 10 | C3 D3 G3 A#3 | Replace the dominant third with a second. |
| `Cmaj7sus4` | 0 5 7 11 | C3 F3 G3 B3 | Suspend the fourth above a major seventh chord without its third. |
| `C7b9` | 0 4 7 10 13 | C3 E3 G3 A#3 C#4 | Add a flat ninth to a dominant seventh. |
| `C7#9` | 0 4 7 10 15 | C3 E3 G3 A#3 D#4 | Add a sharp ninth against the major third. |
| `C7#11` | 0 4 7 10 18 | C3 E3 G3 A#3 F#4 | Add a raised eleventh while keeping the perfect fifth. |
| `C7b13` | 0 4 7 10 20 | C3 E3 G3 A#3 G#4 | Add a flat thirteenth above the perfect fifth. |
| `Cmaj7#11` | 0 4 7 11 18 | C3 E3 G3 B3 F#4 | Raise the eleventh over a major seventh chord. |
| `C7b5b9` | 0 4 6 10 13 | C3 E3 F#3 A#3 C#4 | Lower the fifth and add a flat ninth. |
| `C7b5#9` | 0 4 6 10 15 | C3 E3 F#3 A#3 D#4 | Lower the fifth and add a sharp ninth. |
| `C7#5b9` | 0 4 8 10 13 | C3 E3 G#3 A#3 C#4 | Raise the fifth and add a flat ninth. |
| `C7#5#9` | 0 4 8 10 15 | C3 E3 G#3 A#3 D#4 | Raise the fifth and add a sharp ninth. |
| `C9sus4` | 0 5 7 10 14 | C3 F3 G3 A#3 D4 | Add a ninth to the suspended dominant fourth. |
| `C9b5` | 0 4 6 10 14 | C3 E3 F#3 A#3 D4 | Flatten the fifth of a dominant ninth. |
| `C9#5` | 0 4 8 10 14 | C3 E3 G#3 A#3 D4 | Raise the fifth of a dominant ninth. |
| `C9#11` | 0 4 7 10 14 18 | C3 E3 G3 A#3 D4 F#4 | Add a raised eleventh above the dominant ninth. |
| `Cmaj9#11` | 0 4 7 11 14 18 | C3 E3 G3 B3 D4 F#4 | Add a raised eleventh above the major ninth. |
| `Cm9b5` | 0 3 6 10 14 | C3 D#3 F#3 A#3 D4 | Add a ninth to a half-diminished seventh. |
| `C13sus4` | 0 5 7 10 14 21 | C3 F3 G3 A#3 D4 A4 | Use fourth, minor seventh, ninth and thirteenth without a third. |
| `C13b9` | 0 4 7 10 13 17 21 | C3 E3 G3 A#3 C#4 F4 A4 | Flatten the ninth and keep the eleventh and thirteenth. |
| `C13#11` | 0 4 7 10 14 18 21 | C3 E3 G3 A#3 D4 F#4 A4 | Raise the eleventh in a full dominant thirteenth. |
| `Cmaj13#11` | 0 4 7 11 14 18 21 | C3 E3 G3 B3 D4 F#4 A4 | Raise the eleventh in a full major thirteenth. |
| `C9` | 0 4 7 10 14 | C3 E3 G3 A#3 D4 | Add a ninth to the dominant seventh. |
| `C11` | 0 4 7 10 14 17 | C3 E3 G3 A#3 D4 F4 | Extend the dominant ninth with a natural eleventh. |
| `C13` | 0 4 7 10 14 17 21 | C3 E3 G3 A#3 D4 F4 A4 | Extend the dominant eleventh with a major thirteenth. |
| `Cmaj9` | 0 4 7 11 14 | C3 E3 G3 B3 D4 | Add a ninth above a major seventh chord. |
| `Cmaj11` | 0 4 7 11 14 17 | C3 E3 G3 B3 D4 F4 | Keep the major seventh and ninth and add the fourth up an octave. |
| `Cmaj13` | 0 4 7 11 14 17 21 | C3 E3 G3 B3 D4 F4 A4 | Add a thirteenth above the full major eleventh. |
| `Cm9` | 0 3 7 10 14 | C3 D#3 G3 A#3 D4 | Add a ninth to a minor seventh chord. |
| `Cm11` | 0 3 7 10 14 17 | C3 D#3 G3 A#3 D4 F4 | Extend the minor ninth with an eleventh. |
| `Cm13` | 0 3 7 10 14 17 21 | C3 D#3 G3 A#3 D4 F4 A4 | Keep the minor third and minor seventh under a major thirteenth. |
| `CmMaj9` | 0 3 7 11 14 | C3 D#3 G3 B3 D4 | Add a ninth to a minor triad with major seventh. |
| `CmMaj11` | 0 3 7 11 14 17 | C3 D#3 G3 B3 D4 F4 | Add the eleventh over a minor-major ninth. |
| `CmMaj13` | 0 3 7 11 14 17 21 | C3 D#3 G3 B3 D4 F4 A4 | Extend the minor-major eleventh with a major thirteenth. |
