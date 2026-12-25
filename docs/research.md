# Sources

Read on 2026-12-25 unless another date is given. "Not confirmed" means that the maker's own page could not be read, so the skills say so too.

## Contents

- [Skills and plugins](#skills-and-plugins)
- [Tools and their licences](#tools-and-their-licences)
- [Terms that decide what you may do](#terms-that-decide-what-you-may-do)
- [Platforms](#platforms)
- [Captions and sound](#captions-and-sound)
- [Not confirmed](#not-confirmed)

## Skills and plugins

| Fact | Source |
| --- | --- |
| Name, description, folders, front matter, under 500 lines, references one level deep | [agentskills.io/specification](https://agentskills.io/specification) |
| Description and "when to use" are cut at 1,536 characters; the list of all skills gets about 1 percent of the context; after a conversation is shortened, the first 5,000 tokens of each used skill come back | [Skills in Claude Code](https://code.claude.com/docs/en/skills) |
| Third person, what and when, lean pages, scripts for exact work, evals first | [Best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices) |
| Marketplace and plugin files | [Plugin marketplaces](https://code.claude.com/docs/en/plugin-marketplaces) |

## Tools and their licences

Versions from PyPI, npm and GitHub.

| Tool | Version | Licence |
| --- | --- | --- |
| [HyperFrames](https://github.com/heygen-com/hyperframes) | 0.10.72 | Apache-2.0 |
| [Remotion](https://github.com/remotion-dev/remotion) | 4.0.551 | Its own, see below |
| [GSAP](https://github.com/greensock/GSAP) | 3.15.1 | Its own, see below |
| [three.js](https://github.com/mrdoob/three.js) | 0.188.0 | MIT |
| [Playwright](https://github.com/microsoft/playwright) | 1.66.1 | Apache-2.0 |
| [lottie-web](https://github.com/airbnb/lottie-web) | 5.13.0 | MIT |
| [Motion Canvas](https://github.com/motion-canvas/motion-canvas) | 3.17.2 | MIT |
| [Manim Community](https://github.com/ManimCommunity/manim) | 0.22.1 | MIT |
| [skia-python](https://github.com/kyamagu/skia-python) | 144.1 | BSD-3-Clause |
| [p5.js](https://github.com/processing/p5.js) | 2.4.0 | LGPL-2.1 |
| [PixiJS](https://github.com/pixijs/pixijs) | 8.24.0 | MIT |
| [Whisper](https://github.com/openai/whisper) | 20250625 | MIT |
| [faster-whisper](https://github.com/SYSTRAN/faster-whisper) | 1.2.1 | MIT |
| [whisper.cpp](https://github.com/ggml-org/whisper.cpp) | | MIT |
| [mlx-whisper](https://github.com/ml-explore/mlx-examples) | 0.4.3 | MIT |
| [WhisperX](https://github.com/m-bain/whisperX) | 3.8.6 | BSD-2-Clause |
| [auto-editor](https://github.com/WyattBlue/auto-editor) | 31.13.0 | Unlicense |
| [PySceneDetect](https://github.com/Breakthrough/PySceneDetect) | 0.7.4 | BSD-3-Clause |
| [rembg](https://github.com/danielgatis/rembg) | 2.0.98 | MIT; models have their own |
| [yt-dlp](https://github.com/yt-dlp/yt-dlp) | 2026.12.12 | Unlicense |
| [Demucs](https://github.com/adefossez/demucs) | 4.1.0 | MIT |
| [Kokoro](https://github.com/hexgrad/kokoro) | 0.9.4 | Apache-2.0 |
| [Chatterbox](https://github.com/resemble-ai/chatterbox) | 0.1.7 | MIT |
| [Piper](https://github.com/OHF-Voice/piper1-gpl) | 1.9.2 | GPL-3.0 |
| [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN) | 0.3.0 | BSD-3-Clause |
| [MCP for Blender](https://github.com/ahujasid/mcp-for-blender) | 2.7.0 | GPL-3.0 |
| [Playwright MCP](https://github.com/microsoft/playwright-mcp) | | Apache-2.0 |

## Terms that decide what you may do

| Subject | What we read | Source |
| --- | --- | --- |
| Remotion | Free for individuals, non-profits, companies of up to three people, and evaluation. Otherwise a company licence: creators from $25 a seat a month; automated rendering $0.01 a render, at least $100 a month; enterprise from $500 a month | [remotion.dev/docs/license](https://www.remotion.dev/docs/license) |
| GSAP | Free with all plugins, also commercially. Not for no-code animation builders that compete with Webflow | [gsap.com/community/standard-license](https://gsap.com/community/standard-license/) |
| HyperFrames usage data | Can be turned off with a command or with `DO_NOT_TRACK=1` | Its repository |
| ElevenLabs models and languages | See `video-sound` | [elevenlabs.io/docs/overview/models](https://elevenlabs.io/docs/overview/models) |
| ElevenLabs speech | No commercial use on the free plan, which also asks for credit | [elevenlabs.io/terms-of-use](https://elevenlabs.io/terms-of-use) |
| ElevenLabs music | Smaller plans are for individuals or small companies. Film, television, radio and large games only on the enterprise plan. No names of artists or songs in prompts | [elevenlabs.io/music-terms](https://elevenlabs.io/music-terms), updated 2026-10-09 |

## Platforms

The numbers are in [`presets.json`](../plugins/video-studio/skills/video-studio/assets/presets.json), each with its source.

| Fact | Source |
| --- | --- |
| Upload settings and bit rates for YouTube | [support.google.com/youtube/answer/1722171](https://support.google.com/youtube/answer/1722171) |
| Shorts up to three minutes; claimed music over one minute is blocked | [answer/15424877](https://support.google.com/youtube/answer/15424877) |
| Saying that realistic content was made with AI | [answer/14328491](https://support.google.com/youtube/answer/14328491) |

## Captions and sound

Forty-two letters a line, five sixths of a second to seven seconds a cue, and 17 to 20 letters a second come from the style guides Netflix publishes for its partners. EBU R 128 asks for -23 LUFS. The -14 LUFS for YouTube is a figure measured by others; YouTube does not publish one.

## Not confirmed

- The official Blender MCP server: its page did not open for us.
- X's limits; the longest Reel; safe areas of Reels and TikTok on their own pages. The areas in the presets are estimates or come from others.
- Which AI video services are best: opinions, from articles. OpenAI's announcement that its Sora service ended was reported in the articles we read; we did not test any service.
- Lists of trends: nearly all are written by companies that sell something. The skills treat them as opinion.
