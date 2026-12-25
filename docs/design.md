# Why it is built this way

Written on 2026-12-25 for video-studio 0.1.0, with a part about the other plugins from 2026-12-26. When a decision changes, add to the table at the end instead of rewriting history.

## Contents

- [The question](#the-question)
- [One skill or many](#one-skill-or-many)
- [Where the line is drawn](#where-the-line-is-drawn)
- [The method](#the-method)
- [The command line](#the-command-line)
- [The other plugins](#the-other-plugins)
- [What we left out](#what-we-left-out)
- [How we know that it works](#how-we-know-that-it-works)
- [Decisions](#decisions)

## The question

There are already good skills for single tools: Remotion, HyperFrames, GSAP, ElevenLabs, FFmpeg. What was missing is the part between them: what to make, in which order, how the pieces fit, who may use what, and how to know that it is finished.

One public comparison is worth reading before writing a video skill. The list [awesome-claude-video-skills](https://github.com/zhuyansen/awesome-claude-video-skills) gave the same 15 second promo to 16 skills and to Claude Code without any skill, in October 2026. All of them delivered a file that passed its four basic checks. Plain Claude needed 4.4 minutes, the skills from 2 to 23.5, and six of the films looked like the one made without a skill. A skill must therefore bring something Claude does not do by itself. For us that is a way of planning that avoids slideshows, looking at real frames, exact timing across tools, rights, and honest checks. And it must stay out of the way for small jobs.

## One skill or many

| | One large skill | Many small ones | A leading one with nine others |
| --- | --- | --- | --- |
| Always in memory | One description | Many, competing | Ten, held under 4,500 characters in all |
| Loaded when used | Everything, or a long chain of references | Little | One page for the step at hand |
| "Add captions to this clip" | Loads the way to make a film | Right | Right |
| "Make a launch film" | Right | Nobody is in charge | Right |
| After a long session | Claude Code keeps only the first part of each skill | Good | Good: each is short and starts with what matters |

The limits come from the documentation of Claude Code and of the Agent Skills format; see [research.md](research.md). The third way fits both kinds of request, so we chose it.

## Where the line is drawn

A skill is split off when people ask for it alone and in other words. "Subtitle this" and "make a film" share almost no words. Blender and three.js stay together, because the craft of light, camera and material is the same and the person seldom names the tool. Remotion, GSAP and HyperFrames are references inside `video-motion` for the same reason, and because their makers publish deeper skills of their own.

## The method

1. **Turning into.** The storyboard has a column for what each scene becomes. It is the cheapest cure we know for films that look like slides.
2. **One grid.** Times live in `beats.json`, in whole frames. A beat is a whole number of frames, so cuts and sounds cannot drift. Every tool reads the same file.
3. **Gates.** Storyboard, still pictures, rough film, picture, sound, files. Each costs more than the one before, so a no should come early.
4. **Frames, not videos.** Each scene becomes numbered pictures. That lets tools mix, renders continue after a stop, and one changed scene be drawn alone.
5. **Look.** Contact sheets, and strips of consecutive frames, because movement cannot be judged from one picture. In the example film, a strip showed that the dough slowed down as it fell. No still would have.
6. **Say what is unknown.** Claude cannot hear. Platforms do not publish everything. Both are said in the open.

## The command line

It uses Python's own library, ffmpeg, and Node's own modules, so there is nothing to install and nothing that breaks in a year. The renderer speaks to the browser directly instead of bringing a second browser with it.

It does what has one right answer: counting, placing, measuring, encoding. It does not judge.

- Work is kept by a fingerprint of its sources, so running a command twice is cheap.
- Paid calls need `--spend`. A refusal that only the instructions ask for is not enough.
- `deliver` refuses to change the shape of a film without being told how.

## The other plugins

We looked at what people install most, in the stars on GitHub and in the counts on [skills.sh](https://skills.sh), in December 2026. The same needs come back: planning, tests, debugging, review, interfaces that do not all look alike, text that sounds human, search engines, research, security, diagrams, social media, automation. Each of the twenty skills here answers one of them. We wrote no skills for Word, Excel, PowerPoint and PDF, because Anthropic's own are good.

**Why five more plugins, and not one.** All descriptions of an installed plugin are in every session. Someone who cuts films should not pay for code review. So a plugin is a subject that one person wants as a whole.

**Short pages.** Claude knows how to write a test. It does not always see the test fail first. The pages hold the order of work, the traps and the checks, and little that Claude knows anyway.

**Social posts need a yes in the script, too.** An instruction can get lost in a long session. `social.py` therefore stores a fingerprint of the approved text, settings and files, and sends nothing that differs. It writes "unsure" before each request and "sent" after it, so that a broken line leads to a look at the account and not to a second post. The script cannot know who typed the approval. The skill has to ask for it, and a person has to watch.

**No automatic answers, likes or follows.** Networks forbid most of it, and the rest harms the person in whose name it happens.

## What we left out

- **A web interface.** The conversation is the interface.
- **Our own catalogue of effects.** HyperFrames has a large one. Ready effects are also why many films look alike.
- **Hooks and MCP servers in the plugin.** They would run for everyone all the time. The skills say which to add, and when.
- **Automatic choice of the best moments.** We describe how to choose and let Claude and the person decide.

## How we know that it works

See [testing.md](testing.md) for what was run and what was not. Whether Claude picks the right skill is a question for the evals. The check in `tools/validate.py` for descriptions with many words in common is only a hint.

## Decisions

| Date | Decision | Reason |
| --- | --- | --- |
| 2026-12-25 | A marketplace called `teispace`, with plugins by subject | Skills that are not about video can join without a change for users |
| 2026-12-25 | Ten skills in one plugin | They share one command line; separate plugins could not rely on it |
| 2026-12-26 | Five plugins beside video-studio, by subject | Nobody has to load descriptions they do not need |
| 2026-12-26 | A fingerprint of what was approved, in `social.py` | A rule that only stands in the instructions is not enough for something that cannot be taken back |
| 2026-12-25 | MIT | Same as our other public work, and simple for everyone |
