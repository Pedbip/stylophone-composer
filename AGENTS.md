# Stylophone Composer

For music requests, use [the skill](skills/stylophone-composer/SKILL.md) and the [score reference](skills/stylophone-composer/references/score.md). Work in the repository root. If `.venv-stylophone` is missing, run `python setup.py`. Save new scores and exports under `output/` with a fresh prefix.

Use `python compose.py --score output/scene.json --out output/scene --mp3 --stems` to render. Preserve the source score for revisions. Check length, the ending and each requested output.

For recorded tones read [Recorded notes](skills/stylophone-composer/references/samples.md). For Omnichord arrangements read [Playing together](skills/stylophone-composer/references/duets.md). For independent parts across the nine libraries, read [the band guide](skills/stylophone-composer/references/band.md). Run `python compose.py --list-composers` to locate each installed engine. Keep personal sample banks outside the repository.

Maintain the skill source under `skills/stylophone-composer/`. The installer creates additional copies for discovery. Run `python setup.py --test` after engine changes. Keep the public documentation and examples in English.
