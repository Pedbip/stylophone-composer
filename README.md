# Stylophone Composer

Write original music for **Stylophone, synths and Omnichord** with Codex, Claude Code or another agent that can edit files. Describe a scene and the agent writes an editable JSON score. The local Python engine turns the score into a recording, separate tracks, MIDI and numbered Stylophone tabs.

> Give me 30 seconds of music for a tiny satellite waking up. Start with a lonely Stylophone over a warm pad. Bring in the synth bass on the second bar. Let the arpeggio take over halfway through, then leave space for two quiet notes.

[Instrument controls and limits](skills/stylophone-composer/references/controls.md) covers the S-1, StyloPoly, synth controls and the OM-84 panel.

## Install

[Codex marketplace](#codex-marketplace) · [Claude Code marketplace](#claude-code-marketplace) · [Skill only](#skill-only) · [First render](#first-render) · [Manual setup](#manual-setup)

Choose **one** installation method. The GitHub repository hosts the `pedbip-stylophone` marketplace. Add it directly to your client. You can use the bundled instruments with Python 3.10+ and Git, without buying a sample library. [Bright Pink](#bright-pink) works on first render. Add [Omnichord Composer](skills/stylophone-composer/references/duets.md) only for Omnichord parts.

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
| Digital sequence | `cross` | Drive a stepped line with two oscillators and an envelope. |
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

## Instrument and verification

The [S-1 playing guide](https://stylophone.com/wp-content/uploads/2024/04/Stylophone-User-Guide.pdf#page=6) informs the registers, tuning and playing gestures. The sound options include independent synthesis models and pitch-corrected recordings. Matching an individual unit would require recordings of that instrument. The software adds multitracking, synth voices and MIDI export. The [physical S-1 uses audio output](https://stylophone.com/knowledge-hub/faq/).

- [How the keyboard and sound model work](skills/stylophone-composer/references/instrument.md)
- [Timing, patches, mixing and export settings](skills/stylophone-composer/references/score.md)
- [Agent skill](skills/stylophone-composer/SKILL.md)
- [Verification script](skills/stylophone-composer/scripts/verify.py) runs with `python setup.py --test`. It checks pitch, contacts, slides, track timing, audio formats and whether the exported stems sum to the mix.
