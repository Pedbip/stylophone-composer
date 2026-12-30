# Stylophone S-1 reference

For physical controls, the sample player, synth routing and Omnichord panel functions see [instrument controls](controls.md). For the Pink speaker model, vintage resistor ladder, OP–1 field layout, chord library and step sequencer, see [Models and harmony](models.md). The table below applies to modern profiles.

The [Dubreq S-1 instructions](https://stylophone.com/wp-content/uploads/2026/04/STYLO-Instructions-Translations-June24.pdf#page=1) show 12 lower contacts and eight raised accidentals. The [playing guide](https://stylophone.com/wp-content/uploads/2024/04/Stylophone-User-Guide.pdf#page=6) describes individual touches, slides, tuning, the vibrato switch and three octave positions. The [manufacturer FAQ](https://stylophone.com/knowledge-hub/faq/) describes audio output and the absence of MIDI on the S-1. Use exported MIDI with a sequencer or another instrument.

## Software tuning

This model places A3 at contact 1 in the middle register. Check contact 8 against A4 at 440 Hz before playing along. Adjust the physical tuning control and octave if needed. The [full table](keyboard.csv) uses equal temperament, `Hz = A4 × 2^((MIDI − 69)/12)`. The printed numbers skip 2.5, 5.5 and 9.5 because B–C and E–F are adjacent semitones.

| Switch | Voice | Contact 1 | Contact 8 | Contact 12 |
|---|---|---|---|---|
| 1 | bass | A2 | A3 | E4 |
| 2 | classic | A3 | A4 | E5 |
| 3 | lead | A4 | A5 | E6 |

## What is modeled

The standard synthesis uses an asymmetric pulse and a band-limited ramp with light saturation at 2× sample rate. A short transient marks the stylus landing. A slide keeps oscillator phase continuous and changes pitch in steps. The two paths approximate a sweep along the lower row or a deliberate visit to every semitone. For a physical performance, very fast chromatic crossings can be difficult.

The optional `pocket` tone emphasizes the sawtooth reset, adds brief contact noise and weights the upper register. Short stereo reflections suggest a close microphone. Use it with the `blip` patch for the effect of a second player interjecting with short, pitched electronic percussion. Both parts are synthesized from scratch.

[Simon Inns measured a vintage instrument](https://www.waitingforfriday.com/?p=334) with a relaxation oscillator, vibrato near 7 Hz and different speaker and line paths. That work informed the design. The exact waveform, filter curves, tuning anchor, attack, vibrato depth and drift are software choices. The standard oscillator uses no recordings. The optional recorded tones use the libraries described in [Recorded notes](samples.md). Chords, layered takes, synth patches, echo, variable levels and per-stroke vibrato depth are production features. To match an individual unit, compare isolated dry notes recorded from it with the same register and tuning here.
