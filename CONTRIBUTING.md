# Contributing

Thank you for helping. Small corrections are as welcome as new skills.

## What helps most

- A platform changed its rules: correct [`presets.json`](plugins/video-studio/skills/video-studio/assets/presets.json) with a link to the platform's own page and the date.
- Something fails on your computer: open a bug with the output of `studio doctor`.
- A recipe that works better, with what you tried it on.
- A run of the [evals](plugins/video-studio/evals/README.md).
- A tool we only read about: tell us what happened when you ran it.

For a new skill or a large change, open a proposal first, so that nobody writes something twice.

## Set up

```bash
git clone https://github.com/teispace/claude-skills
cd claude-skills
python3 tools/validate.py
cd tests && python3 -m unittest
```

You need Python 3.9 or newer, and ffmpeg for the video plugin. The tests that draw need Node 22 and a Chromium browser, and one needs Blender; they are skipped without them.

To try your copy in Claude Code:

```bash
claude --plugin-dir plugins/video-studio   # or another plugin
```

## Rules

1. **Your own words and code.** Do not paste from other skills, docs or articles, even where the licence would allow it. Link to them.
2. **True and dated.** A fact that can change has a source and a date in [docs/research.md](docs/research.md). Say "tested" only for what you ran.
3. **No new packages.** Scripts use Python's own library, ffmpeg and Node's own modules. Other tools are the user's choice.
4. **Works everywhere.** macOS, Linux, Windows. Paths with spaces, any script and language.
5. **No spending and no sending without a yes.** Nothing that costs money or speaks in someone's name may start by itself. The script has to ask, not only the instructions.
6. **Rights.** Nothing that helps to copy a voice or face without consent, to get around copy protection, to fake likes, reviews or people, or to break a network's terms.
7. **Nothing private.** No keys, no clips or brands of clients, no paths from your computer.
8. **Small.** A skill's description is loaded in every session of everyone who installs it. Every line must earn its place.

[docs/authoring.md](docs/authoring.md) explains how a good skill is written here, and [templates/skill](templates/skill) is a start.

## Pull requests

- Branch from `main`. One subject for each pull request.
- Titles follow [Conventional Commits](https://www.conventionalcommits.org) in small letters: `fix(captions): keep hindi marks together`. Pull requests are squashed, so the title becomes the commit.
- Add or change a test for a script, and a case in the evals for a skill.
- Say what you ran, on which system, and what you did not.
- Add a line to `CHANGELOG.md` under "Unreleased".

If you used an AI tool, you are still the author: read every line, and be able to explain it.

By contributing you agree that your work is published under the [MIT licence](LICENSE), and to the [code of conduct](CODE_OF_CONDUCT.md).
