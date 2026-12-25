# Rules for this repository

For people and coding agents alike. [CONTRIBUTING.md](CONTRIBUTING.md) has the reasons.

## What is where

| Path | Holds |
| --- | --- |
| `.claude-plugin/marketplace.json` | The list of plugins |
| `plugins/NAME/` | One plugin: `skills/`, `evals/`, its manifest |
| `plugins/video-studio/skills/video-studio/scripts/` | The `studio` command line, shared by all video skills |
| `plugins/video-studio/skills/video-studio/assets/` | Scene helpers, templates, platform presets |
| `tests/` | Tests for the scripts, and for every command in the skills |
| `tools/` | Checks for the repository |
| `docs/` | Design, authoring guide, sources, credits, tests, releasing |
| `examples/` | Films made with the skills, as source |
| `templates/skill/` | Start for a new skill |

## Before every commit

```bash
python3 tools/validate.py
cd tests && python3 -m unittest
```

## Must hold

- Python 3.9, standard library only. Node 22, own modules only. macOS, Linux and Windows.
- Read and write text as UTF-8. Pass commands as lists, never through a shell.
- Scripts give a clear message and exit 2 when they cannot work, 1 when they found something wrong.
- Every `studio` and `ffmpeg` line in a `bash` block of a skill is tested. Put a command that cannot be tested into a `text` block and say why.
- `SKILL.md` stays under 300 lines, a description under 420 characters, all descriptions of a plugin under 4,500.
- References are one level deep and are named in `SKILL.md` with a reason to read them.
- Own words, own code. Sources and dates go to `docs/research.md`.
- Never write "tested" for something that was not run.
- No spending, uploading or publishing without the user's yes, in skills and in scripts.
- No private names, paths, keys, clips or brands.

## Writing

Plain words and short sentences. Say what to do, then why. No hype, no emoji. British spelling, "colour" and "licence", in texts and commands. "Use when" starts the second sentence of each description.

## Git

Conventional Commits in small letters, lines up to 100 characters. Never force-push `main`. Pull requests are squashed.
