# claude-skills

Open skills for [Claude Code](https://code.claude.com) by Teispace. The first plugin, **video-studio**, takes a video from a sentence to finished upload files: storyboard, motion graphics, 3D, editing, sound, captions, checks.

![Six frames of a ten second film: a ball of dough lands on a board, flour rises and turns into stars, the dough becomes the moon, and the moon becomes a lamp beside the words "Now on Mill Street, too."](docs/images/slow-bread.jpg)

*[Slow bread](examples/slow-bread): ten seconds made with these skills. One scene in Blender, one in three.js, one in HTML, joined by one ball.*

## Install

In a terminal:

```bash
claude plugin marketplace add teispace/claude-skills
claude plugin install video-studio@teispace
```

Or inside Claude Code: `/plugin marketplace add teispace/claude-skills`, then `/plugin install video-studio@teispace`.

You need **Python 3.9 or newer** and **ffmpeg**. For graphics also **Node 22 or newer** and Chrome, Edge or Chromium; for 3D, **Blender**. Nothing else is installed. To see what your computer can do, ask Claude: "check my computer for video work".

## Start

Say what you want in your own words:

> Make a 20 second launch film for our app. Here is the website and our logo.

> Look closely at this ad and tell me why it works. Then plan ours, without copying it.

> Cut this interview to five minutes and pull three shorts from it, with captions.

> This file is refused by TikTok. Fix it.

Small jobs are done at once. For larger ones Claude shows you the storyboard, then still pictures, then a rough moving version, and waits for your yes at each. It asks before it spends any money.

## The skills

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

They share one command line, [`studio.py`](plugins/video-studio/skills/video-studio/scripts/studio.py), which you can also use without Claude. Its commands study samples, index footage, keep the beat grid, render and resume, mix, cut, caption, check and deliver.

## What it cannot do

- **It cannot hear.** It measures loudness and timing. A person has to listen.
- **It does not know your taste.** It shows you pictures early so that you can say no early.
- **It is not a lawyer.** It keeps a register of every file and its licence, and tells you what is open.
- **Platform rules change.** Each preset shows its source, its date and what we could not confirm.
- **Some tools were read about and not run.** [What was tested](docs/testing.md) says which.
- Good 3D and long films need a strong computer and time.

Speech recognition, voices, music and AI clips come from other programs and services with their own licences and prices. They are your choice, and none is needed.

## Privacy

The scripts send nothing anywhere, with one exception: `studio voice --engine elevenlabs --spend` sends the text of your voice lines to ElevenLabs. Keys are read from environment variables, and are never printed or saved. Other tools you choose to use have their own terms.

## Take part

Corrections of platform rules, better recipes, tests on other computers and new skills are welcome, also for things other than video. Start with [CONTRIBUTING.md](CONTRIBUTING.md). Questions go to [Discussions](https://github.com/teispace/claude-skills/discussions).

- [Why it is built this way](docs/design.md)
- [How to write a skill for this repository](docs/authoring.md)
- [Sources](docs/research.md) and [projects we learned from](docs/credits.md)

## Licence

[MIT](LICENSE). Films you make are yours.

This is a community project. It is not made or endorsed by Anthropic or by the makers of the tools it describes.
