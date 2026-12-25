# claude-skills

Thirty open skills for [Claude Code](https://code.claude.com) by Teispace, in six plugins. Take only the ones you need.

| Plugin | For |
| --- | --- |
| **video-studio** | Video from a sentence to finished upload files: storyboard, motion graphics, 3D, editing of any length, sound, captions, checks |
| **social-studio** | Social media: plan, write, schedule, publish, answer, measure. Nothing is sent without your yes |
| **content-studio** | Plain writing, web copy, search engine checks, research with sources |
| **dev-studio** | Software: plan, test first, find causes, review, secure, release |
| **design-studio** | Interfaces, checks in a real browser, diagrams |
| **work-studio** | Reports from tables, automation of repeated tasks |

![Six frames of a ten second film: a ball of dough lands on a board, flour rises and turns into stars, the dough becomes the moon, and the moon becomes a lamp beside the words "Now on Mill Street, too."](docs/images/slow-bread.jpg)

*[Slow bread](examples/slow-bread): ten seconds made with these skills. One scene in Blender, one in three.js, one in HTML, joined by one ball.*

## Install

In a terminal:

```bash
claude plugin marketplace add teispace/claude-skills
claude plugin install video-studio@teispace
```

Put another name in place of `video-studio` for the others, and repeat the line for each you want. Inside Claude Code: `/plugin marketplace add teispace/claude-skills`, then `/plugin install video-studio@teispace`. Every installed skill puts a few lines into each session, so do not install what you will not use.

Scripts need **Python 3.9 or newer**, and nothing else for the five smaller plugins. For video you also need **ffmpeg**. For graphics also **Node 22 or newer** and Chrome, Edge or Chromium; for 3D, **Blender**. Nothing else is installed. To see what your computer can do, ask Claude: "check my computer for video work".

## Start

Say what you want in your own words:

> Make a 20 second launch film for our app. Here is the website and our logo.

> Look closely at this ad and tell me why it works. Then plan ours, without copying it.

> Cut this interview to five minutes and pull three shorts from it, with captions.

> This file is refused by TikTok. Fix it.

> Write a post about this for LinkedIn and Bluesky, and send it on Tuesday at nine.

> This page sounds like a robot wrote it. And why does Google not show it?

> The export is empty since yesterday, only on the server. Find out why.

Small jobs are done at once. For larger films Claude shows you the storyboard, then still pictures, then a rough moving version, and waits for your yes at each. It asks before it spends any money, and before anything leaves your computer in your name.

## The skills

### Video: `video-studio`

| Skill | What it does |
| --- | --- |
| [video-studio](plugins/video-studio/skills/video-studio/SKILL.md) | Runs the job: brief, plan, project folder, choice of tools, what your computer can do |
| [video-study](plugins/video-studio/skills/video-study/SKILL.md) | Takes a sample video apart: cuts, tempo, movement, type, colour |
| [video-story](plugins/video-studio/skills/video-story/SKILL.md) | Idea, script, storyboard, beat grid, still pictures, moving storyboard |
| [video-motion](plugins/video-studio/skills/video-motion/SKILL.md) | Motion graphics in HTML, GSAP, SVG, Lottie, Remotion, HyperFrames, Manim |
| [video-3d](plugins/video-studio/skills/video-3d/SKILL.md) | Blender and three.js scenes |
| [video-footage](plugins/video-studio/skills/video-footage/SKILL.md) | Stock, downloads, screen recordings, AI clips, cut-outs, and the rights to them |
| [video-edit](plugins/video-studio/skills/video-edit/SKILL.md) | Cuts real footage: talks, podcasts, shorts, events, colour |
| [video-sound](plugins/video-studio/skills/video-sound/SKILL.md) | Voice, music, effects, mix, loudness |
| [video-captions](plugins/video-studio/skills/video-captions/SKILL.md) | Transcripts, subtitles, burned-in captions, other languages |
| [video-deliver](plugins/video-studio/skills/video-deliver/SKILL.md) | Measures faults and makes the files for each platform |

They share one command line, [`studio.py`](plugins/video-studio/skills/video-studio/scripts/studio.py), which you can also use without Claude. Its commands study samples, index footage, keep the beat grid, render and resume, mix, cut, caption, check and deliver. [Ways of working for whole films](plugins/video-studio/skills/video-studio/references/workflows.md) covers promos, podcasts, clips, courses, events and more, and [MCP servers](plugins/video-studio/skills/video-studio/references/mcp.md) covers Premiere, After Effects, Resolve, Blender, Figma and others.

### Social media: `social-studio`

| Skill | What it does |
| --- | --- |
| [social-plan](plugins/social-studio/skills/social-plan/SKILL.md) | Goals, networks, topics and a calendar one can keep up |
| [social-create](plugins/social-studio/skills/social-create/SKILL.md) | Posts, threads, carousels and short scripts, each for its place |
| [social-publish](plugins/social-studio/skills/social-publish/SKILL.md) | A queue of posts, checks, scheduling and sending through official APIs, after your yes |
| [social-reply](plugins/social-studio/skills/social-reply/SKILL.md) | Sorts comments and drafts answers |
| [social-measure](plugins/social-studio/skills/social-measure/SKILL.md) | Says which posts worked, how sure that is, and what to try next |

### Words and facts: `content-studio`

| Skill | What it does |
| --- | --- |
| [plain-writing](plugins/content-studio/skills/plain-writing/SKILL.md) | Makes text clear and human, in the writer's voice |
| [web-copy](plugins/content-studio/skills/web-copy/SKILL.md) | Headlines, landing pages, product texts, emails |
| [seo-check](plugins/content-studio/skills/seo-check/SKILL.md) | What keeps a page out of search, with a page audit script |
| [source-research](plugins/content-studio/skills/source-research/SKILL.md) | Answers in which each claim has a source |

### Software: `dev-studio`

| Skill | What it does |
| --- | --- |
| [plan-change](plugins/dev-studio/skills/plan-change/SKILL.md) | A plan before the code |
| [test-first](plugins/dev-studio/skills/test-first/SKILL.md) | A failing test, then the code |
| [debug-cause](plugins/dev-studio/skills/debug-cause/SKILL.md) | The cause before the fix |
| [review-change](plugins/dev-studio/skills/review-change/SKILL.md) | Faults that matter in a diff |
| [secure-code](plugins/dev-studio/skills/secure-code/SKILL.md) | Holes in your own code, and how to close them |
| [ship-release](plugins/dev-studio/skills/ship-release/SKILL.md) | Commit, pull request, version, notes, rollout, way back |

### Design: `design-studio`

| Skill | What it does |
| --- | --- |
| [interface-design](plugins/design-studio/skills/interface-design/SKILL.md) | Pages and screens with a character of their own |
| [web-check](plugins/design-studio/skills/web-check/SKILL.md) | Tests in a real browser: tasks, sizes, keyboard, speed |
| [diagram-draw](plugins/design-studio/skills/diagram-draw/SKILL.md) | Clear diagrams in Mermaid, SVG or HTML |

### Everyday work: `work-studio`

| Skill | What it does |
| --- | --- |
| [data-report](plugins/work-studio/skills/data-report/SKILL.md) | From a table to a correct, short report |
| [automate-task](plugins/work-studio/skills/automate-task/SKILL.md) | Repeated work as a safe script or schedule |

## What it cannot do

- **It cannot hear.** It measures loudness and timing. A person has to listen.
- **It does not know your taste.** It shows you pictures early so that you can say no early.
- **It is not a lawyer.** It keeps a register of every file and its licence, and tells you what is open.
- **Platform rules change.** Facts show their source and date, and what we could not confirm.
- **It does not grow accounts by tricks.** No bought or made-up likes, reviews or people, no messages to strangers.
- **It does not prove that code is safe or a page accessible.** It finds faults. For much at stake, ask people who do this for a living.
- **Some tools were read about and not run.** [What was tested](docs/testing.md) says which.
- Good 3D and long films need a strong computer and time.

Speech recognition, voices, music and AI clips come from other programs and services with their own licences and prices. They are your choice, and none is needed.

## Privacy

Three scripts use the network, and only when told to:

- `studio voice --engine elevenlabs --spend` sends the text of your voice lines to ElevenLabs.
- `social.py` talks to the networks whose keys you have set. It sends a post only after an approval and with `--live`.
- `page_audit.py` fetches the pages you name and their site's `robots.txt`.

Keys are read from environment variables, and are never printed or saved. Other tools you choose to use have their own terms.

## Take part

Corrections of platform rules, better recipes, tests on other computers and new skills are welcome. Start with [CONTRIBUTING.md](CONTRIBUTING.md). Questions go to [Discussions](https://github.com/teispace/claude-skills/discussions).

- [Why it is built this way](docs/design.md)
- [How to write a skill for this repository](docs/authoring.md)
- [Sources](docs/research.md) and [projects we learned from](docs/credits.md)

## Licence

[MIT](LICENSE). Films you make are yours.

This is a community project. It is not made or endorsed by Anthropic or by the makers of the tools it describes.
