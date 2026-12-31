# Playing with Omnichord Composer

For panel buttons, memory and rhythm controls see [instrument controls](controls.md#suzuki-om-84-system-two). Use [Afterglow](../assets/afterglow.json) for a complete example. The first two bars are Omnichord, the next two are Stylophone and synths, then the players join for four bars. The synth chords also supply the harmony for the Omnichord. The blip follows the strumplate.

A Stylophone score needs no companion. For joint audio, install [Omnichord Composer](https://github.com/Pedbip/omnichord-composer) 3.1 or later, or pass `--omnichord-dir PATH` pointing to its trusted checkout or skill directory. The Python interpreter needs the dependencies for both engines. The adapter searches neighboring skills and user installations under Codex and Claude. Only the CLI may select a code directory.

For Omnichord Composer 4.1+, check the installed model guide first. Pick OM-27, OM-36, OM-84, OM-100, OM-200M, OM-150, OM-250M, OM-300 or OM-108 explicitly when the model matters. Preserve panel checks. Use `panelOnly: false` only for a requested hybrid. Give unsupported extension tones to the synth or change the voicing. Use [band scores](band.md) for additional libraries or independent parts without automatic chord following.

## Choose a starting point

- Add an `omnichord` object with `model`, `mode` and `bars` to a Stylophone score, or pair two standalone files using `--omnichord-score`. The longer part sets the bar count. Shorter parts end with rests.
- Open a native Omnichord score with its optional `stylophone` block directly. Its bars set the length. With no Stylophone block the Omnichord plays alone.
- Set `bpm`, `meter`, `a4`, `tail` and optional `seconds` once. Reject conflicting values. Use 3/4 or 4/4, 20–300 BPM and integer A4 from 434 to 446 Hz. Keep the joint duration between 1 and 600 seconds. A shared 960 PPQ clock keeps MIDI in sync.
- Optional `players` takes one entry for every bar. Choose `omnichord`, `stylophone` (including synths), `both` or `rest`. Default is `both`. Leave room for releases and effects. End held notes before a muted bar. For a synth-only or stylus-only bar, write `[]` on the other tracks.
- To pass harmony to the Omnichord use `"chordFrom":"Harmony"` instead of `chord` in its bar. Put a named chord on beat zero of a uniquely named written track. Use a chord the selected Omnichord panel supports. The source track can be muted in that bar.
- To pass parts back use `follow` on a synth track without `bars`. Choose `chords`, `root`, `plate` or `bass`. Use optional integer `shift` from −48 to 48 semitones, keeping pitches within C1–C7. Write independent notes for sections where the Omnichord rests.
- Set `duetMix` with optional `omnichordDb` and `stylophoneDb` from −60 to +12 dB and `lufs` from −35 to −8. Afterglow requests stock calibration so a private Omni-84 profile cannot change the example.

```sh
python compose.py --score skills/stylophone-composer/assets/afterglow.json --out output/song --mp3 --stems
python compose.py --score output/song.duet.json --solo omnichord --out output/harp
python compose.py --score output/song.duet.json --solo stylophone --out output/keys
python compose.py --score output/song.stylophone.json --omnichord-score output/song.omnichord.json --out output/rejoined
python compose.py --score skills/stylophone-composer/assets/afterglow.json --export-omnichord --out output/exchange
```

Use a fresh prefix each time. `--export-omnichord` needs no partner installation. `--solo` keeps the arrangement and normalizes the selected part separately. A written Stylophone solo can play without the companion. Expanding `follow` requires both engines.

## Tempo changes with Omnichord Composer 3.3+

For changes inside a duet, put `tempoMap` on the Omnichord score or use `bpm` and `endBpm` in its bars. A muted bar still advances the shared tempo. The adapter keeps MIDI on the original beat grid and converts every stylus contact to wall time before audio synthesis. The shared clock also controls the times in the tabs. A studio echo uses the reference beat duration.

Keep `.stylophone.tempo.json` next to `.stylophone.json` when exporting a variable-tempo arrangement. Reopen the complete `.duet.json` to preserve the tempo changes in either engine. The individual Stylophone JSON uses a constant reference tempo on its own. If the arrangement uses local sample flags, render the duet from Stylophone Composer with those flags.

## Exchange and mixing

Keep the original score to revise the arrangement. Open `.duet.json` from either skill, or edit `.omnichord.json` and `.stylophone.json` separately. The joint file keeps `duetMix`. The standalone files omit the group gains so either player can open them alone. Rejoining those two files starts with default group gains. These exports use explicit events in place of the routing instructions. From the Omnichord checkout, use `python compose.py --score PATH/song.duet.json --stylophone-dir PATH/stylophone-composer --out output/replay`. Use the same versions, instrument profiles and bank settings for matching audio.

The mix includes a master WAV and MIDI, two aligned WAV groups and their individual MIDI files, plus tabs for stylus parts. Add `--mp3` for listening and `--stems` for separate Stylophone and synth takes. To rebuild the mix, sum the two groups at unity gain or substitute the individual takes for the Stylophone group. MIDI channel 10 stays available for the Omnichord drums.
