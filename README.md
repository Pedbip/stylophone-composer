# Stylophone Composer

Write original music for **Stylophone and seven synth voices** with Codex, Claude Code or another agent that can edit files. Describe a scene and the agent writes an editable JSON score. The local Python engine turns the score into a recording, separate tracks, MIDI and numbered Stylophone tabs. Play solo, write an Omnichord duet or combine any of the [nine Composer libraries](#play-with-all-nine-libraries).

[Hear all nine](previews/night-platform.mp3) · [Install](#install) · [Play the S-1](#how-to-play-the-s-1) · [Chord dictionary](#all-63-chord-formulas) · [Synth controls](#program-the-synth-and-mix)

> Give me 30 seconds of music for a tiny satellite waking up. Start with a lonely Stylophone over a warm pad. Bring in the synth bass on the second bar. Let the arpeggio take over halfway through, then leave space for two quiet notes.

[Instrument controls and limits](skills/stylophone-composer/references/controls.md) covers the S-1, StyloPoly, synth controls and the OM-84 panel.

## Install

[Codex marketplace](#codex-marketplace) · [Claude Code marketplace](#claude-code-marketplace) · [Skill only](#skill-only) · [First render](#first-render) · [Manual setup](#manual-setup)

Choose **one** installation method. The GitHub repository hosts the `pedbip-stylophone` marketplace. Add it directly to your client. You can use the bundled instruments with Python 3.10+ and Git, without buying a sample library. [Bright Pink](#bright-pink) works on first render. Each additional library is optional. See the [partner marketplaces](#play-with-all-nine-libraries).

### Codex marketplace

Run these commands in a terminal with the [Codex CLI](https://developers.openai.com/codex/plugins/build) installed.

```sh
codex plugin marketplace add Pedbip/stylophone-composer --ref main
codex plugin add stylophone-composer@pedbip-stylophone
codex plugin list --marketplace pedbip-stylophone
```

**Desktop option.** After the first command, you can finish in the desktop app instead. Restart it, open the Plugins Directory, select **Pedbip Stylophone** as the source and install **Stylophone Composer**.

In the terminal, look for `installed, enabled`. Start a new Codex session, type `$` and select `stylophone-composer`. If your CLI doesn't recognize `codex plugin`, use the [skill installer](#skill-only).

### Claude Code marketplace

Inside [Claude Code](https://code.claude.com/docs/en/discover-plugins), run these commands one at a time.

```text
/plugin marketplace add Pedbip/stylophone-composer
/plugin install stylophone-composer@pedbip-stylophone
/reload-plugins
```

Open `/plugin` to check that Stylophone Composer is enabled. Invoke it with `/stylophone-composer:stylophone-composer`. From a terminal, recent Claude Code versions also support `claude plugin install stylophone-composer --marketplace Pedbip/stylophone-composer`.

### Skill only

In Codex, ask the built-in installer to fetch the skill folder.

```text
$skill-installer install https://github.com/Pedbip/stylophone-composer/tree/main/skills/stylophone-composer
```

Alternatively, with Node.js and the [Skills CLI](https://github.com/vercel-labs/skills), run the following in your project. Replace `codex` with `claude-code` for Claude Code. Add `-g` for a user-wide install.

```sh
npx skills add Pedbip/stylophone-composer --skill stylophone-composer -a codex
```

Start a new session. A standalone Claude Code skill uses `/stylophone-composer`.

### First render

After a marketplace or skill-only install, send this prompt to your agent. The plugin bundles the scripts and instruments. The first render also needs a Python environment.

> Use Stylophone Composer. Create or reuse .venv-stylophone in this project. Install the skill's scripts/requirements.txt there, then run its scripts/stylo.py with --out output/check --mp3 --stems. Give me the MP3.

Open `output/check.mp3`. You should hear an 18-second Bright Pink arrangement with synth and stylus. The installed skill resolves its own files. The `python compose.py` examples below use a repository checkout.

### Manual setup

Use this route for the repository examples, development or terminal-only rendering. On Windows you can substitute `py` for `python`. On macOS and Linux try `python3`.

```sh
git clone https://github.com/Pedbip/stylophone-composer.git
cd stylophone-composer
python setup.py --agent both --test
```

Open `output/test/registers.mp3` and start a new agent session in the checkout. Setup creates `.venv-stylophone`, installs the dependencies and registers the skill in this project. Replace `both` with `codex` or `claude` for one client. Add `--user` to register across projects. Existing modified copies are preserved.

For the renderer alone, run `python setup.py --test` instead. Rendering works offline on the CPU after setup. No GPU or API key is required for the audio engine.

<details>
<summary>Update or uninstall a marketplace installation</summary>

**Codex** — refresh the marketplace and install the current version. To uninstall, run `codex plugin remove stylophone-composer@pedbip-stylophone`.

```sh
codex plugin marketplace upgrade pedbip-stylophone
codex plugin add stylophone-composer@pedbip-stylophone
```

**Claude Code** — run these in a terminal, then restart Claude Code. To uninstall, run `claude plugin uninstall stylophone-composer@pedbip-stylophone`.

```sh
claude plugin marketplace update pedbip-stylophone
claude plugin update stylophone-composer@pedbip-stylophone
```

</details>

## Play with all nine libraries

[Listen to Night Platform](previews/night-platform.mp3) · [Open the score](skills/stylophone-composer/assets/night-platform.json) · [Read the band guide](skills/stylophone-composer/references/band.md)

**Night Platform** is a 22.4-second original at 96 BPM. A low Cross pattern and handpan open the piece. Hand percussion enters after four beats, followed by a strumplate, a Seaboard glide, XY gestures and chip bells. A theremin rises through the last phrase before the pen returns. The ten independently editable parts use all nine libraries, with the synth and stylus on separate tracks.

> Use Stylophone Composer to write a new eight-bar piece. Start with Cross and handpan. Let the pen and theremin trade phrases, then add a quiet Omnichord sweep. Deliver the score, MP3 and aligned WAV stems.

Install only the companions you want. Each link below has the marketplace instructions for that library. With the Codex commands above, replace the repository, plugin and marketplace names with the corresponding row. For instance, add `Pedbip/handpan-composer` and install `handpan-composer@pedbip-handpan`. Chiptune also needs Node.js 18+. The other engines use Python.

| Repository and plugin | Marketplace | Score ID | Role to try |
|---|---|---|---|
| [stylophone-composer](https://github.com/Pedbip/stylophone-composer) | `pedbip-stylophone` | `stylophone`, `synth` | Pen taps, slides, sequenced bass and synth chords |
| [omnichord-composer](https://github.com/Pedbip/omnichord-composer) | `pedbip-omnichord` | `omnichord` | Chord buttons, strumplate, rhythms and keyboard |
| [handpan-composer](https://github.com/Pedbip/handpan-composer) | `pedbip-handpan` | `handpan` | Handpan, Hang and tongue drum fields |
| [liven-ambient-composer](https://github.com/Pedbip/liven-ambient-composer) | `pedbip-liven` | `liven-ambient` | Drone, pad, atmos and noise layers |
| [kaossilator-composer](https://github.com/Pedbip/kaossilator-composer) | `pedbip-kaossilator` | `kaossilator` | XY sweeps, gates, loops and chord programs |
| [chiptune-composer](https://github.com/Pedbip/chiptune-composer) | `pedbip-chiptune` | `chiptune` | Pulses, FM textures, bends and percussion |
| [handmusic-composer](https://github.com/Pedbip/handmusic-composer) | `pedbip-handmusic` | `handmusic` | Claps, snaps, body and object percussion |
| [seaboard-composer](https://github.com/Pedbip/seaboard-composer) | `pedbip-seaboard` | `seaboard` | Expressive pressure, slides, glides and lifts |
| [theremin-composer](https://github.com/Pedbip/theremin-composer) | `pedbip-theremin` | `theremin` | Continuous pitch and volume phrases |

From a checkout, list the engines, audition the synth with just one partner, then render the complete session when all eight partners are installed.

```sh
python compose.py --list-composers
python compose.py --score skills/stylophone-composer/assets/night-platform.json --only synth,handpan --out output/duo --mp3
python compose.py --score skills/stylophone-composer/assets/night-platform.json --out output/night --mp3 --stems
```

Replace `handpan` with any other ID, or add several separated by commas. If a plugin lives elsewhere, append `--composer-dir handpan="/path/to/handpan-composer"`. Each `band` entry takes a `composer` ID, a complete native `score`, an optional `at` offset in quarter beats and a `gainDb` trim. Use any supported native instrument or patch in that score. Each library renders its own sound. The host places all performances on one constant BPM grid and converts their audio to 48 kHz stereo. For variable tempo with Omnichord, use [Afterglow](skills/stylophone-composer/references/duets.md).

Keep the band JSON. It holds the arrangement and mix. Import the optional stems and separate MIDI files at zero in your DAW. Separate instrument ports preserve independent pitch bends. Per-part JSON and tabs use local time. The [band guide](skills/stylophone-composer/references/band.md) includes a two-player score, timing conventions, controls and test commands.

## Bright Pink

[Listen to Bright Pink](previews/bright-pink.mp3) · [Editable arrangement](skills/stylophone-composer/assets/bright-pink.json) · [Calibration and overrides](skills/stylophone-composer/references/samples.md#bright-pink)

Version 1.1 ships with a calibrated Stylophone and cross synth. The default runs offline after Python setup. It uses original synthesized notes and fixed per-key EQ. No private profile, StyloPoly ZIP, SoundFont or extra sample download is needed.

```sh
python compose.py --out output/bright-pink --mp3 --stems
```

For a new score use `lead` and `cross` and omit the tone and sample selectors. You can also write `"tone":"bright-pink"` for a stylus or `"sample":"bright-pink"` for the cross synth. The included sound approximates the reference mix. To replay the original recorded setup on a machine with both private libraries, request `--preset local`. Older scores that explicitly request those recordings still need them.

The [sample generator](skills/stylophone-composer/references/samples.md#generate-samples) and 174 included synthesized samples remain available for designing original instruments offline.

## Hear the recorded instruments

[Play Contact Check](previews/contact-check.mp3) · [Score](skills/stylophone-composer/assets/contact-check.json) · [Recorded notes and credits](skills/stylophone-composer/references/samples.md)

Hear the Stylophone first, a Korg Volca Keys at 2.2 seconds and both together at 4.4 seconds. The skill includes 20 individually tuned Stylophone contacts and six synth recordings from Korg, Arturia and Moog. Set `tone` to `sampled` for the recorded stylus or `sampled-pink` for the extra bite of the speaker model. Select a synth recording with `"sample":"volca-bass"`. You can also load your own Stylophone and synth notes with `--samples`.

### Use your own S-1 library

The [recorded instrument guide](skills/stylophone-composer/references/samples.md) explains how to play the [Stylophone S-1 SoundFont by Zotn](https://www.polyphone.io/en/soundfonts/synthesizers/687-stylophone-s-1-2021-analogue-sound-version) and [StyloPoly by Dehli Musikk](https://www.dehlimusikk.no/en/products/stylopoly/). These optional files stay local. Select `tone: s1-vibrato` with `--s1-sf2` or `tone: stylopoly-pink` with `--stylopoly`. For synth tracks that depend on an external bank, use `sample: bank` with `--samples` to catch missing recordings.

## Afterglow · Play with Omnichord Composer

[Play Afterglow](previews/afterglow.mp3) · [Score](skills/stylophone-composer/assets/afterglow.json) · [MIDI](previews/afterglow.mid) · [Tabs](previews/afterglow.tabs.txt) · [Duet guide](skills/stylophone-composer/references/duets.md)

The Omnichord opens alone. The Stylophone and synths take over at 4.7 seconds. At 9.4 seconds, the strumplate returns with the full ensemble. Edit `players` to trade parts by bar or let a synth follow the Omnichord harmony, bass or strumplate.

After setup, the first command works on its own. The second uses [Omnichord Composer](https://github.com/Pedbip/omnichord-composer) 3.1 or later. Install the companion skill or append `--omnichord-dir PATH` with its checkout. Both programs can open the exported `.duet.json`.

```sh
python compose.py --score skills/stylophone-composer/assets/contact-check.json --out output/check --mp3 --stems
python compose.py --score skills/stylophone-composer/assets/afterglow.json --out output/session --mp3 --stems
```

## Pocket Relay · Stylophone and a 64-step synth

[Listen to the new duet](previews/pocket-relay.mp3) · [Open the score](skills/stylophone-composer/assets/pocket-relay.json) · [Tabs](previews/pocket-relay.tabs.txt) · [MIDI](previews/pocket-relay.mid)

A low synth pattern starts the 18-second cue. A high, bright stylus interrupts it with short notes and fast slides. This version uses synthesized oscillators.

[Download Keys & Chords](docs/keys-and-chords.html) and open the saved HTML file in a browser. Tap the 20 numbered contacts, compare the Pink and Vintage profiles, choose a root and chord type, or build your own voicing. Listen to the synth chord and the playable stylus arpeggio. The page includes 153 isolated synthesized sounds and the duet.

The [model guide](skills/stylophone-composer/references/models.md) separates the documented 1968 circuit, the S-1 Pink listening model and the OP–1 field inspired digital patch. Browse [128 MIDI pitches](skills/stylophone-composer/references/midi.csv), [756 chord symbols](skills/stylophone-composer/references/chords.csv) and [4,095 pitch-class sets](skills/stylophone-composer/references/sets.csv).

```sh
python compose.py --score skills/stylophone-composer/assets/pocket-relay.json --out output/pocket-relay --mp3 --stems
```

## Listen to Tin and Taps

[Play the 18-second duet](previews/tin-and-taps.mp3) · [Score](skills/stylophone-composer/assets/tin-and-taps.json) · [Tabs](previews/tin-and-taps.tabs.txt) · [MIDI](previews/tin-and-taps.mid)

This alternate arrangement reverses the roles. A bright Stylophone carries the phrase while a second player answers with short synth hits. Listen for the flurry of clicks at eight seconds. The score uses `tone: pocket` on the Stylophone and `voice: blip` on the other track.

## Listen to Pocket Orbit

[Play the 30-second MP3](https://raw.githubusercontent.com/Pedbip/stylophone-composer/main/previews/pocket-orbit.mp3) · [Download the interactive listening guide](https://github.com/Pedbip/stylophone-composer/raw/refs/heads/main/docs/listening-guide.html) · [Open the score](skills/stylophone-composer/assets/pocket-orbit.json) · [MIDI](previews/pocket-orbit.mid) · [Numbered tabs](previews/pocket-orbit.tabs.txt)

Open the downloaded HTML file in a browser. The guide includes all five recordings and works offline. Solo the Stylophone and watch its notes light up on the keyboard. Bring the pad and bass back in, then jump to 10 seconds to hear the arpeggio. The bell-like pluck answers the melody in the gaps.

[Compare the three registers and vibrato](https://raw.githubusercontent.com/Pedbip/stylophone-composer/main/previews/registers.mp3) in a second, 10.5-second recording. The same gesture starts every 2.5 seconds.

## Make a track

Try this in your agent.

> Use Stylophone Composer to write 20 seconds in 3/4 time. Let the Stylophone slide down to a long note with vibrato. Add a soft synth bass, then a wide pad in the second half. Export MP3, WAV, MIDI, stems, tabs and JSON.

For a revision, try “Keep the melody and timing. Give the pad a slower attack, drop the bass for the last two bars and save a new version.” The notes, gestures and synth settings live in JSON.

To reproduce the previews from the terminal, run these commands from the repository root.

```sh
python compose.py --score skills/stylophone-composer/assets/pocket-orbit.json --out output/pocket-orbit --mp3 --stems
python compose.py --score skills/stylophone-composer/assets/tin-and-taps.json --out output/tin-and-taps --mp3 --stems
python compose.py --demo --out output/registers --mp3
python compose.py --tables --out output
```

The first command writes a **48 kHz, 24-bit stereo WAV** and five aligned WAV tracks with effects, plus an MP3, type 1 MIDI and a text tablature. Import the five tracks into your editor at time zero and unity gain. Use MIDI to change notes or replace sounds in a DAW. The fourth command writes the [contact chart](skills/stylophone-composer/references/keyboard.csv).

## Choose the parts

| Part | JSON voice | How to use it |
|---|---|---|
| Stylophone | `bass`, `classic`, `lead` | One stylus per track. Tap numbered contacts or slide across them. |
| Digital sequence | `cross` | Play a calibrated Bright Pink sequence or program two oscillators and an envelope. |
| Percussive synth | `blip` | Play short, hollow replies with a downward pitch sweep. |
| Synth bass | `sub` | Anchor the harmony with a clean low fundamental. |
| Synth pad | `pad` | Sustain chords with gentle detuning and stereo chorus. |
| Arpeggiator | `arp` | Cycle through pitches in the order written. Set the step and gate. |
| FM pluck | `pluck` | Add a short, bell-like reply to the melody. |
| Synth lead | `saw` | Play a counterline with two detuned sawtooth oscillators. |

For a solo, save the following as `solo.json` and run `python compose.py --score solo.json --out output/solo --mp3`.

```json
{
  "voice": "classic", "output": "speaker", "bpm": 100,
  "bars": [
    [[0,3,0.4],[0.75,5,0.35],[1.5,{"from":5,"to":8,"via":"white","over":0.28},1.8,0.8,28]]
  ]
}
```

The last stroke travels from contact 5 to 8 in 0.28 beats. The stylus stays on 8 for the remaining 1.52 beats with 28 cents of vibrato. For chords and layered parts, start with the [seven-second example](skills/stylophone-composer/references/score.md).

## How to play the S-1

The S-1 has one pen and 20 contacts. Touch a plate to start a note, lift to stop, tap again to retrigger or keep the pen down to slide. The pen does not change octave. The switch selects a register and the rear tuning control adjusts pitch. These are the renderer's modern tuning targets at A4 = 440 Hz. A particular unit may differ.

| Printed contact | Switch 1 · `bass` | Switch 2 · `classic` | Switch 3 · `lead` |
|---|---|---|---|
| 1 | A2 | A3 | A4 |
| 1.5 | A#2 | A#3 | A#4 |
| 2 | B2 | B3 | B4 |
| 3 | C3 | C4 | C5 |
| 3.5 | C#3 | C#4 | C#5 |
| 4 | D3 | D4 | D5 |
| 4.5 | D#3 | D#4 | D#5 |
| 5 | E3 | E4 | E5 |
| 6 | F3 | F4 | F5 |
| 6.5 | F#3 | F#4 | F#5 |
| 7 | G3 | G4 | G5 |
| 7.5 | G#3 | G#4 | G#5 |
| 8 | A3 | A4 | A5 |
| 8.5 | A#3 | A#4 | A#5 |
| 9 | B3 | B4 | B5 |
| 10 | C4 | C5 | C6 |
| 10.5 | C#4 | C#5 | C#6 |
| 11 | D4 | D5 | D6 |
| 11.5 | D#4 | D#5 | D#6 |
| 12 | E4 | E5 | E6 |

The integers are lower-row contacts. The fractional labels are raised accidentals. B–C and E–F are adjacent semitones. An absolute note such as `"Bb4"` keeps its sounding pitch when switching registers. A number follows the switch. Use a second non-overlapping track for a register change. [All 60 positions and frequencies](skills/stylophone-composer/references/keyboard.csv) · [Vintage circuit tuning](skills/stylophone-composer/references/vintage.csv)

| Gesture or control | How it works in the score |
|---|---|
| Touch and lift | `[beat,key,duration,level,vibrato]` uses beats from zero. The last two fields are optional. Level is a mix control. The physical contacts have no velocity or pressure sensing. Write `[]` for a rest bar. |
| Slide | Replace the key with `{"from":8,"to":5,"over":0.3,"via":"all"}` to descend through every contact in 0.3 beats. Use `white` for integer labels. The remaining duration holds the target. A slide has one attack. |
| Tune and vibrato | Check contact 8 on `classic` with `drift` and `vibrato` at zero. `a4` sets concert tuning in Hz. `trim` shifts one pen by up to 100 cents either way. Set vibrato depth from 0 to 100 cents and `rate` from 1 to 12 Hz. A recorded vibrato layer already moves. |
| Power, volume and output | On the device check power, contact cleanliness, volume and the audio jack. In software use `gain` for balance, `line` for dry mono, `speaker` for a driven cabinet or `studio` for stereo pan and delay. The physical S-1 has no MIDI or CV/gate control. |
| Contact and speaker color | `contact` adds a tip transient from 0 to 1. `tone` selects the playing model. `bright-pink` uses calibrated synthetic roots. `standard` is direct, `pocket` emphasizes the small speaker, `pink` models its resonances and `vintage` approximates an older resistor ladder one octave lower. |
| Recordings and sample creation | `sampled` and `sampled-pink` use included recordings. `generated` selects generated roots. `bank` uses a personal set. `s1-pure`, `s1-vibrato`, `s1-both` and `s1-speaker` need the private SoundFont. `stylopoly-1` through `stylopoly-3` and `stylopoly-pink` need the private ZIP. See the [sample guide](skills/stylophone-composer/references/samples.md) for each layer, licensing and generating new notes. |

## How chords work

**One pen breaks a chord into notes.** On a stylus, `[0,{"chord":"Cmaj7"},2]` plays C, E, G and B in four equal half-beat strokes. The renderer shifts the voicing by octaves to fit, then folds individual notes when needed. Check the numbered tabs. For simultaneous notes, record several passes or put the event on a synth. On `pad` all four notes start together. On `arp` they cycle in order for the event duration. These are software chord formulas. The S-1 has no physical chord buttons. An Omnichord partner uses its own panel.

**Read a symbol from left to right.** Choose a root from C through B, optionally sharp or flat, then a quality from the table. Each number adds that many semitones to the root. For example, Dm7 adds 0, 3, 7 and 10 to D, giving D, F, A and C. Add a semitone for `#` or subtract one for `b` on the indicated degree. A ninth is a second one octave higher. The same relation connects 11 to 4 and 13 to 6.

- `{"chord":"Cmaj7","octave":3,"inversion":1}` moves the lowest note above the others, giving E3, G3, B3 and C4. Root octave defaults to 3. Higher inversions repeat this operation.
- `{"chord":"G7/B"}` puts B2 below G3, D4 and F4. A slash replaces any higher occurrence of its pitch class. Use either slash bass or an inversion number.
- `{"set":145,"octave":4}` sets bits 0, 4 and 7 for C4, E4 and G4. [All 4,095 nonempty sets](skills/stylophone-composer/references/sets.csv) cover unlabelled combinations. Use an explicit synth list like `[48,55,64,71]` to control spacing, omit tones or double octaves.
- Common aliases include `maj`, `min`, `-`, `sus`, `+`, `°`, `ø7`, `6/9` and `Δ7`. See [all spellings and formulas in the parser](skills/stylophone-composer/scripts/harmony.py). A chord object distinguishes `{"chord":"C5"}`, an open fifth, from `"C5"`, a single note.

Run `python compose.py --chords` for the formula list. Try `python compose.py --chord "Dbmaj7/F"` to see the exact synth pitches, MIDI numbers and pen paths in all three modern registers.

### All 63 chord formulas

[All 756 symbols on twelve roots](skills/stylophone-composer/references/chords.csv) · [Voicings and examples](skills/stylophone-composer/references/models.md)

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

## Program the synth and mix

| Function | How to use it |
|---|---|
| Pitch and voicing | Synth numbers are [MIDI 0–127](skills/stylophone-composer/references/midi.csv). Use note names, chords or `{"keys":[1,5,8],"shift":1}` for F4, A4 and C5 on the [24-key layout](skills/stylophone-composer/references/field.csv). `shift` counts octaves. Overlap different pitches freely and release a pitch before repeating it on one track. |
| Oscillators and envelopes | The seven voices are listed under [Choose the parts](#choose-the-parts). `attack` and `release` control the edges in seconds. `cutoff` filters the oscillator in Hz. `detune` offsets paired oscillators or harmonics in cents. For oscillator Cross use `--preset score` and omit `sample`. `ratio` multiplies the modulator frequency, `mod` sets phase modulation depth, `decay` controls the initial fall and `sustain` sets the held level. |
| Sample playback | Default Cross uses `bright-pink`. `sample` also selects `generated`, `bank`, `brute-bass`, `brute-blip`, `volca-bass`, `volca-ring`, `mono-bass` or `moog-blip`. Playback keeps the edge envelope and bypasses oscillator controls. Use EQ to change brightness. Cross is a local voice. The [control guide](skills/stylophone-composer/references/controls.md) explains the limits of the OP–1 field comparison. |
| Step sequencer | Replace a bar with `{"steps":["D2",null,"A2","C3"],"gate":0.7,"swing":0.1}`. The 1–128 equal slots span that bar. `null` rests, gate shortens notes and swing delays alternate onsets. Eight bars of eight slots give 64 steps. For `arp`, track `step` sets beats per note and `gate` controls the sounding fraction. Each event resets the cycle. |
| Timing and layers | One native score holds 1–8 tracks. `bpm` sets quarter notes per minute, `meter` sets beats per bar. The longest track sets the number of bars. `tail` leaves room for releases. `seconds` overrides total duration and `fade` softens the ending. `seed` fixes generated variations. |
| Balance and space | `gain` sets each track level and `pan` positions it left to right. `eq` takes up to eight `[Hz,dB,Q]` bands. Higher Q narrows a band. `echo` sets studio dotted-eighth ping-pong delay and `send` feeds it per track. `lufs` requests integrated loudness. The peak ceiling takes priority. |
| Export | `--out` sets the prefix. The local renderer writes 48 kHz 24-bit WAV, MIDI and pen tabs when relevant. `--mp3` adds a listening copy. `--stems` adds aligned tracks. `--tables` rebuilds the six note, chord and circuit tables. `--demo` auditions the registers and vibrato. See the [score reference](skills/stylophone-composer/references/score.md) for exact ranges and defaults. |

## Instrument and verification

The [S-1 playing guide](https://stylophone.com/wp-content/uploads/2024/04/Stylophone-User-Guide.pdf#page=6) informs the registers, tuning and playing gestures. The sound options include independent synthesis models and pitch-corrected recordings. Matching an individual unit would require recordings of that instrument. The software adds multitracking, synth voices and MIDI export. The [physical S-1 uses audio output](https://stylophone.com/knowledge-hub/faq/).

- [How the keyboard and sound model work](skills/stylophone-composer/references/instrument.md)
- [Timing, patches, mixing and export settings](skills/stylophone-composer/references/score.md)
- [Agent skill](skills/stylophone-composer/SKILL.md)
- [Verification script](skills/stylophone-composer/scripts/verify.py) runs with `python setup.py --test`. It checks pitch, contacts, slides, track timing, audio formats and whether the exported stems sum to the mix.
