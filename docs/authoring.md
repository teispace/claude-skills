# Writing a skill for this repository

Read the official pages first: [the format](https://agentskills.io/specification), [skills in Claude Code](https://code.claude.com/docs/en/skills), and Anthropic's [advice on writing them](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices). This page says only what we add.

## Contents

- [Is it a skill?](#is-it-a-skill)
- [Steps](#steps)
- [The description](#the-description)
- [The page](#the-page)
- [References](#references)
- [Scripts](#scripts)
- [Evals](#evals)
- [Another subject than video](#another-subject-than-video)

## Is it a skill?

Give the task to Claude without it, three times. Write down what goes wrong. If nothing does, you have saved yourself the work. If something does, the skill is about exactly that.

## Steps

1. Open a proposal and wait for an answer.
2. Copy `templates/skill` to `plugins/PLUGIN/skills/NAME`.
3. Write three requests as a person would type them, and one that only sounds similar.
4. Write the page. Then use it for a real job, and watch where Claude hesitates.
5. Add the cases to `tools/make_evals.py`, and run it.
6. Run `python3 tools/validate.py` and the tests.

## The description

It is the only part Claude sees before it decides, and it is in every session of everyone who installed the plugin.

- First sentence: what it does, with the nouns people use. Second: "Use when", followed by situations and the words people say.
- Third person. Under 420 characters. The important part first, since long lists are cut at the end.
- Name file types, tools and symptoms: "an SRT", "GSAP", "drowned by music".
- Say what separates it from its neighbour. Read theirs.

Bad: "Helps with audio." Good: "Creates and mixes sound for video - voiceover, music, effects, loudness. Use when speech is drowned by music, or when someone asks about LUFS."

## The page

- Start with rules that must survive a long session. Only the first part is kept when a conversation is shortened.
- Tell Claude what it does not know: an order of work, numbers, traps, how to check. Leave out what it does.
- Give the reason with the rule. "Never cut on a blink, because the eye notices" works better than "NEVER".
- Tables for choices, numbered steps for order, one good example instead of five.
- A small job needs a short way. Say where it ends.
- Finish with "Done when", in things that can be seen or measured.

## References

One subject for each file, one level deep, linked from the page with the reason to open it. Over a hundred lines they need a "Contents" list. Facts that change carry a date.

## Scripts

Write one when the same code would be written again each time, or when exactness matters.

- Python 3.9 with its own library. `--help` for everything. Clear messages: what is wrong, and what to do.
- Keep finished work. Never change an original.
- Exit 0 when well, 1 when something was found wrong, 2 when it could not work.
- Ask before spending, sending or deleting, in the script itself.
- A test on small made-up files.

## Evals

Two requests for which the skill must open, one for which it must not, and for larger skills one real job. The near miss teaches most: "add a fade when the menu opens on our React site" is not a job for `video-motion`.

## Another subject than video

Make a new folder in `plugins/` with its own manifest, `skills/` and `evals/`, and add it to `.claude-plugin/marketplace.json`. A plugin is one subject that people would install as a whole. Its name must not start with `claude-`. `tools/validate.py` picks it up by itself.
