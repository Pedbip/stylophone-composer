# Instrument controls and performance choices

Use this map before writing a part. It distinguishes the panel, the sample player and the score. For a control that is absent here, check the matching manual and the installed renderer before promising a sound. Preserve explicit choices in a supplied score.

## Dubreq S-1 and Pink

The [Pink panel specifications](https://stylophone.com/product/stylophone-s-1-pink/), [illustrated playing guide, pp. 5–7](https://stylophone.com/wp-content/uploads/2024/04/Stylophone-User-Guide.pdf#page=5) and [S-1 connections FAQ](https://stylophone.com/knowledge-hub/faq/) cover the modern instrument.

| Physical action | Write or check |
|---|---|
| Power, attached stylus and metal keyboard | Power is physical. Each touch starts a note. A rest is an empty bar, gap or null step. Use one monophonic track per player. A repeated note needs a new event. |
| Tap and lift | A stroke is `[beat,key,length,level,vibrato]`. Length is in beats. Level changes the rendered amplitude. The physical contacts supply pitch, with no velocity or aftertouch data. |
| Slide without lifting | Use `{"from":3,"to":6,"over":0.25,"via":"white"}` within a longer event. Reverse the endpoints to descend. Use `all` to visit every intervening semitone. Each path sounds discrete contacts. Repeated taps retrigger the attack. A slide keeps one gesture. |
| Switch 1, 2, 3 | `bass` A2–E4, `classic` A3–E5, `lead` A4–E6 at the modern software tuning. For a mid-song switch use non-overlapping bars on different tracks. The separate [historic model](models.md) starts one octave lower. |
| Contact labels | The lower row is 1 through 12. Raised contacts are 1.5, 3.5, 4.5, 6.5, 7.5, 8.5, 10.5 and 11.5. The same label changes pitch with the switch. A written note keeps its pitch and must fit. Check [all 60 positions](keyboard.csv). |
| Tune on the back | With vibrato and drift off, compare contact 8 on the middle setting against A4. Set global `a4` for concert tuning or `trim` for a stylus offset in cents. For a measured pitch use 1200 × log2(target / measured) in cents. Select the right register before fine tuning. |
| Vibrato switch | Zero depth for off. A positive `vibrato` is in cents with global `rate` in Hz. Override depth on a long note using the fifth event field. A recorded vibrato layer already moves, even at zero added depth. |
| Volume, speaker, 3.5 mm output | Track `gain` sets balance. Master loudness normalization can undo uniform gain changes. Use `line` for one dry mono part, `speaker` for modeled cabinet playback, `studio` for a multi-track mix. The hardware has an audio output and no MIDI or CV/gate control. MIDI files describe a performance for other players. |
| Chord request | On one stylus, play a broken chord using a named chord or pitch set. For a simultaneous chord use synth notes, an Omnichord button or multiple recorded passes. Keep the distinction audible and explain overdubs. |

**Troubleshooting.** If the physical instrument misses notes, check the stylus and contact cleanliness, batteries, power and volume as described in the guide. For a high or piercing digital part check the octave, then tuning, then levels. Reduce `contact` for a harsh attack, lower a narrow EQ band for a sustained whistle, and check that vibrato is not doubled. The stylus itself does not select a higher octave.

## StyloPoly, recordings and synthesis

[Dehli Musikk's product description](https://www.dehlimusikk.no/en/products/stylopoly/) covers the full instrument. The local reader targets the Decent Sampler 2.2.0 ZIP. Keep applications and library editions distinct.

| Sound request | Working route and limits |
|---|---|
| Native Bright Pink | Use [the included pair](samples.md#bright-pink). Original synthesized notes, per-key EQ and a brief tip transient approximate the reference. Preserve the synth envelope, note dynamics and lead trim. The optional private reference uses StyloPoly voices 1 and 2 and a local cross bank. |
| Single recorded voice | Set `stylopoly-1`, `stylopoly-2` or `stylopoly-3`. The third voice is mapped around its strong upper partial. Each voice has 39 roots. Out-of-range pitches transpose the nearest recording. Solo in line mode to check tuning. |
| Onsets, noise and expression | The reader loads separate touch and lift sounds with seeded selection. `contact` adds a synthetic attack once per gesture. Setting it to zero leaves recorded noise. `drift`, velocity-like level, EQ, pan and delay are production controls. |
| Polyphony and effects | Layer tracks to mix independent voices. The plugin's continuously variable mixer, Mono/Static switches, separate noise faders, full ADSR, resonant filter pair, tape echo, room impulses, extended keyboard and preset browser are outside this reader. The score echo and EQ are separate effects. |
| Other sources | See [recorded notes](samples.md) for the S-1 SoundFont, local pitch banks, sampled contacts, credits and loop handling. See [oscillator models](models.md) for standard, pocket, pink and vintage synthesis. Source recordings remain private when required. |

## Synth and OP–1 field terminology

The [OP–1 field guide, revision 10](https://assets.teenage.engineering/_img/69f248938d433104c4dd1846_original.pdf) describes hardware, sound modules, drums, tape, effects, sequencers and connections. Here `cross` means a local synth voice. A recording of a mixed performance cannot establish a device preset.

- For notes, use [24 key positions](field.csv) or [MIDI 0–127](midi.csv). A numeric synth note is MIDI. A stylus number is a printed contact. A plate number is a zero-based Omnichord contact. These are different units.
- For oscillators, choose `cross` for a modulated pulse, `sub` for bass, `pad` for a wide bed, `saw` for a lead, `pluck` for short ringing notes, `blip` for electronic percussion or `arp` for a repeating pitch order. Use [patch controls](score.md#synths). To edit cross modulation on this installation use `--preset score` with no sample bank or sample selection.
- For samples, use `sample: bank`, `generated` or a named recording. Playback keeps the attack and release envelope, but bypasses oscillator detune, modulation, oscillator decay and cutoff. Shape sample brightness with EQ. A local cross root outside the available range uses transposition. Use [the generator](samples.md#generate-samples) to make another root.
- For sequencing, enter exact events or use 1–128 steps with rests, gate and swing. Set arp order using a list. See [harmony](models.md) for 756 named chord entries, inversions, slash basses, sets and octave folding. Check the exported MIDI for overlapping repeats.
- Stereo recording, patch browsing, the full engine and LFO catalogs, hardware sequencer modes, tape operations, USB audio, radio, motion sensors and Bluetooth clock belong to the device. Use the manual for hardware operation. This renderer supplies its own oscillators, mono sample banks, an offline grid, echo, EQ, stereo stems and MIDI files.

## Suzuki OM-84 System Two

Use [the original panel manual](https://www.omnichord-heaven.com/downloads/manuals/om-84/OM-84_Operation_Manual.html) and the installed Omnichord Composer guides `references/om84.md`, `references/panel.md`, `references/score.md` and `references/duets.md`. The following controls belong on the Omnichord side of a joint score.

- **Buttons.** Each of 12 columns has major, minor and seventh rows. For one column the row codes are `M`, `m`, `7`, `M7` (major seventh), `m7` (minor seventh), `Mm` (diminished) and `Mm7` (augmented). For example `["F","M7"]` selects Fmaj7. These 84 combinations are the native panel set. For richer extensions, assign extra tones to a synth.
- **SonicStrings.** In chord modes use a sweep `[beat,first,last,duration,intensity]` across contacts 0–12. Reverse the order for a return stroke. A single tap has identical endpoints and zero traversal time. Use `voice`, `main`, `sub`, `sustain` and `pad` to balance the two string colors, decay and chord backing. Use multiple taps or short sweeps to leave room for the stylus.
- **Panel and rhythm.** Manual holds the chord. Auto supplies accents and bass. Keyboard assigns the panel to melody and drums. Studio allows extra layers. Use `hold`, `press`, `chordLength`, `sync`, `instantOff`, `drum`, `bass`, `fill`, `rhythm` and the shared BPM. The ten rhythms are rock1, rock2, disco, latin, country, march, tango, blues, swing and waltz. Use 3/4 for waltz. Native 6/8 blues and swing require the Omnichord host. The direct duet accepts 3/4 and 4/4. In a [band](band.md), native scores keep their own meter. Use `rhythmTiming: grid` for strict timing or `auto` for available local tape timing.
- **Keyboard and memory.** The companion maps `key:0`…`key:19` from C4 to G5 before octave shifts. Keep melody octave and chord transposition separate. OM-84 memory takes up to 51 slots. Edit the memory list for insertions, omissions or clearing. A dash leaves a blank slot. Pedal events support advancement, repeat and skip. For pedal-driven memory keep hold enabled and omit per-bar chord, press and chordLength. Physical footswitch capture, clock output and live MIDI require the companion workflow and selected hardware.
- **Handoff.** Follow [the duet guide](duets.md) for solos, `players`, `chordFrom`, `follow`, tempo ramps and mix gains. Use a named written chord on beat zero for chordFrom. Follow root, chords, bass or plate on a synth. Leave the other part empty for independent passages. For portable sessions use native Bright Pink on the Stylophone side. Keep the output log to identify the calibration, recorded buttons, drum source and timing actually loaded.

## Additional instruments

Use [the band guide](band.md) and read each selected partner's native guides. Independent parts use a common constant BPM. Leave panel checks enabled for Omnichord unless the user requests a hybrid. Follow the specific model for chord availability. A chord that works on Cross may require different buttons or an added synth note on the partner.

## Before delivery

Run `python setup.py --test` after engine changes. Check the busiest passage and final release, confirm the lead register against the tabs, check WAV and MIDI lengths, and compare the master with the sum of the instrument stems. A WAV preserves the chosen sound. The same JSON needs matching local libraries and versions for an exact re-render. Panel layout, nominal pitch and timing tests alone cannot verify an individual unit's analog response.
