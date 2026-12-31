# Writing for the nine Composer libraries

Use this mode for any selection of the nine libraries. For a Stylophone or synth by itself use the [ordinary score](score.md). For a two-engine Omnichord arrangement with chord following, shared tempo changes or `players` use [duets](duets.md). For two or more independent players on a common pulse use a `band`. Use the same band format for a single part if you need its start offset.

## Find the instruments

From the skill directory, use the Python environment that has [the renderer requirements](../scripts/requirements.txt). In a checkout, substitute `python compose.py` for `python scripts/stylo.py` and prepend `skills/stylophone-composer/` to asset paths. Render to a fresh prefix outside the installed plugin.

```sh
python scripts/stylo.py --list-composers
python scripts/stylo.py --score assets/night-platform.json --only synth,handpan --out output/steel --mp3 --stems
python scripts/stylo.py --score assets/night-platform.json --out output/night --mp3 --stems
```

Only selected parts require their libraries. Install each through its own Pedbip marketplace. Search order is sibling skills, Codex user skills and Pedbip plugin cache, Claude user skills and Pedbip plugin cache, then user `.agents/skills`. The most recently modified cached version is tried first within each cache. The CLI honors `CODEX_HOME` and `CLAUDE_CONFIG_DIR`. Inspect resolved paths and use trusted installations. To pin a version or supply a custom location, append `--composer-dir handpan="/path/to/handpan-composer"` for each partner. Give a checkout root or the skill folder with `scripts/`. `--omnichord-dir` also works for Omnichord. Never put executable paths or arbitrary shell commands in the music file.

The Python partners run under the current Python interpreter. Check their requirements if a future release needs another package. Chiptune uses Node.js 18+ on PATH. The host encodes the final MP3. No plugin audio is fetched at render time. Keep external assets outside the package. For custom banks follow the partner's native score rules and use absolute paths when supported, since each renderer works in a temporary folder. Keep relative assets in their original project for separate renders.

## Write the music

Start by agreeing on BPM, meter, tuning, chord boundaries, duration and which part carries the tune. Read each selected library's `SKILL.md` and `references/score.md` beside the located scripts. Inspect the matching instrument, preset, gesture and tuning guides. Use the full native track structure, including multiple tracks or layers when supported. Treat the following as arranging suggestions. The choices in [Night Platform](../assets/night-platform.json) are examples, not a patch whitelist.

| Composer ID | Native writing and timing | Pair with the Stylophone synth |
|---|---|---|
| `synth` | Use [synth voices](score.md#synths) explicitly. Set `voice` on every track. Events use beat, pitch, duration and level. | Let `cross` state the pulse, `sub` double just the roots or `pad` complete chord tones missing from a panel. Try `arp`, `blip`, `pluck` or `saw` for answers. |
| `stylophone` | Numbered contacts on bass, classic or lead. A tap resets the envelope. A slide visits intermediate contacts. Ordinary synth tracks also work in this score. | Reserve the upper octave for the pen. Split the synth into its own part to control or export it separately. |
| `omnichord` | Pick the model first. Follow `references/models.md` and `panel.md` for buttons, plate, rhythm, memory, pedal and keyboard. Check `panelOnly` on versions that support it. | Match the strumplate to the synth chord. Let the synth add extensions or play bass when the automatic bass is resting. Keep panel checks unless a hybrid was requested. |
| `handpan` | Read `library.md` and `accessories.md` for handpan, Hang and tongue drum scales, faces and techniques. Use compatible field numbers or sounding pitches in track bars. | Choose the metal scale before the progression. Give unavailable pitches to the synth. Leave space for ringing notes. |
| `liven-ambient` | Use drone, pad, atmos or noise layers. Notes start at step **1**. For straight clocks, local beat = (step index − 1) × step size. Check layer divisions, lengths, chain, dice and motion in `instrument.md`. | Move the synth above the drone or use short gated chords against slow attacks. Include the room tail. |
| `kaossilator` | Read `panel.md`. Use program, key, scale, gate and touches with `at` and `dur`. Set X/Y or relative-beat XY curves. Check register shifts, loops and built-in chord voicings. | Give the synth a stable root under X sweeps. Avoid doubling a running bass or drum program. |
| `chiptune` | Select a full patch ID in the native catalog. Write `[start,duration,pitch,velocity,bend]` using beats. Keep `speed` at 1. | Use short high pulses against longer synth notes. Check bends and loop boundaries. |
| `handmusic` | Write `[beat,voice,strength,options]` in track bars. Check `references/recordings.md` for available hand, body and object sounds. Use `body_only` when requested. | Use claps and snaps to answer the offbeats of `cross`. Keep the synth attack distinct from taps. |
| `seaboard` | Read `gear.md` and `roli.md` for surface models, instruments and touch. Give strike, press, glide, slide and lift a musical purpose. Check the selected response and pitch range. | Leave the moving pitch to the expressive part. Avoid doubling a bend with fixed unison notes. Keep its MPE channels separate. |
| `theremin` | Write continuous pitch and volume curves inside each phrase. Use normalized positions from 0 to 1. Check the model, tone and vibrato. | Let the synth sustain the harmony while the hand approaches the target pitch. Fade before a large repositioning. |

For example, put a low two-beat synth answer under a continuous theremin phrase. Save as `air.json` and render with `--score air.json --out output/air --stems`.

```json
{
  "bpm": 96,
  "band": [
    {"composer":"synth","score":{"voice":"cross","bars":[
      [[0,"D2",0.4],[0.75,"A2",0.2],[2,{"chord":"Dm7"},1.5]]
    ]}},
    {"composer":"theremin","at":0.5,"gainDb":-3,"score":{"tracks":[
      {"tone":"campo","model":"etherwave","phrases":[
        {"at":0,"dur":3,"pitch":[[0,"A4"],[0.6,"D5"],[1,"F5"]],
         "volume":[[0,0],[0.3,0.7],[0.85,0.5],[1,0]]}
      ]}
    ]}}
  ]
}
```

## Session rules and export

- `bpm` is required. Use a single constant tempo in the intersection of the selected engines' ranges. 96 works in the example. Matching nested BPM is allowed. Omit tempo maps, per-bar tempo changes and playback speed changes. Write separate sections for different tempi. Set any native meter and tuning inside each score. One common quarter-note clock does not force a common bar length.
- `band` accepts 1–32 objects containing `composer` and a native `score`. Add `at` for the entry in quarter beats from zero and `gainDb` for a relative level from −60 to +12 dB. Both default to zero. Repeat a composer for independent takes. Keep duet or band wrappers outside native scores. Only `synth` and `stylophone` receive Stylophone preset and library CLI flags. Omnichord defaults to stock calibration. The default synth and pen use the package's Bright Pink calibration.
- Use `--only synth,theremin` to check a pairing or `--only synth` for the sequence alone. This selects every occurrence of each ID. Original entry times remain intact. For a clean start in a standalone version set its `at` to zero. Silence between notes and empty bars belongs inside the native score.
- Each renderer produces its own mix. The host resamples to 48 kHz, centers mono sources, matches active loudness to −20 LUFS before part trims and applies a single master gain. `lufs` defaults to −17 (−35 to −8). A sample peak ceiling of 0.8 for both mix and stems can lower the result. Use `gainDb` to change relative levels. A silent player should be removed. The longest release determines the end, including offsets, up to 600 seconds.
- Keep the input session with the mix. The output includes stereo 24-bit WAV, optional MP3, numbered native JSON files with BPM, separate MIDI files where available and local tabs where emitted. MIDI performance events include the entry delay. Import each at time zero on an independent instrument port. Native scores and tabs retain their local beat zero. MIDI represents gestures approximately. The WAV carries the actual timbre.
- `--stems` writes one full-length stereo WAV per part. Sum these at unity without further panning. Split parts in the session for independent stems or rerun a native score with its own stem option for internal layers. Recheck the first attack, transitions, tuning, headroom, tab range, busiest passage and final decay. Listen to the solo and combined versions. Do not substitute a generic patch for a missing library.
- With all companions available, `python scripts/check_band.py` tests the full example and the synth with each other player. The same `--composer-dir NAME=PATH` flags work here. The ordinary `verify.py` tests the local engine without requiring the whole collection.
