---
name: video-sound
description: Creates and mixes sound for video - voiceover with ElevenLabs or free local voices, music choice and generation, sound effects on exact frames, ducking, noise repair, loudness for YouTube, social or broadcast. Use when a video needs a voice, narration, music, sound design or a mix, when speech is too quiet or drowned by music, or when someone asks about LUFS or AI voice and music licences.
license: MIT
compatibility: Needs Python 3.9+, ffmpeg and the video-studio skill beside this one. ElevenLabs needs ELEVENLABS_API_KEY and costs money.
---

# Sound

**You cannot hear.** You can place sounds exactly and measure level and loudness. Whether it is good, a person has to say. Tell them where to listen and what to listen for.

`studio` stands for `python3 "${CLAUDE_SKILL_DIR}/../video-studio/scripts/studio.py"`.

## 1. Plan it with the picture

The storyboard's sound column comes first. For each scene decide what carries it: voice, music, one effect, or silence. Then:

- One leads at a time. When the voice speaks, the music steps back and effects wait for gaps.
- Not everything that moves makes a sound. Choose the three to eight moments that matter.
- Plan one silence, before the most important moment.
- Real sounds of real things (a kettle, a latch, a page) say more than whooshes.

## 2. Voice

Best: a person, near a microphone, in a room with curtains. Next: a good synthetic voice, with the right to use it.

```json
{"language": "en", "voice": "VOICE_ID", "model": "eleven_v4", "settings": {"stability": 0.5},
 "lines": [
   {"id": "a", "at": 60, "text": "He starts before the birds do."},
   {"id": "b", "at": 420, "text": "By six, the street smells of bread."}
 ]}
```

```bash
studio voice
studio voice --engine elevenlabs
studio voice --engine elevenlabs --spend
```

The first speaks `voice.json` with the computer's own voice, free, for timing. The second only shows how many characters would be sent. Ask, and after a yes run the third. Lines that did not change are never paid for twice. Word times are written to `captions/words.json`.

- The key lives in `ELEVENLABS_API_KEY`. Never ask for it in the chat, print it or save it.
- Clone a voice only with that person's written consent for this use.
- Check that the plan allows this use. The free one does not allow commercial work.

Models, settings, scripts that speak well, free voices, recording a person, other languages: [references/voice.md](references/voice.md).

## 3. Music

| Source | For | Watch |
| --- | --- | --- |
| Composed for the film | The best films | Money, time; a contract with both rights |
| Licensed library | Most work | The licence must cover this platform and paid advertising |
| AI music | Drafts, small films | Terms differ by plan and use; film and television are often left out |
| `studio fx rhythm` | Timing a cut | A placeholder. Never publish it. |

Choose by tempo, shape and space, then mood. Does its build fit the film's? Is there room for a voice in the middle? Does it end, or only stop? `studio study` measures the tempo of a film with the track. Edit music at bar lines, and let it end on a real ending.

Searching, briefing a composer, AI prompts and terms, and cutting music: [references/music-effects.md](references/music-effects.md).

## 4. Effects

```bash
studio fx all -o audio/effects
studio beats sound audio/effects/thud.wav --start 16 --gain -4
```

`fx` makes clicks, ticks, pops, thuds, bells, whooshes, risers and typing with nothing to license. They are plain; layer them or replace them with recordings for a film.

- The loudest point belongs on the frame of contact. A whoosh has its peak in the middle, so start it half its length earlier.
- Build a hit from three: a low body, a middle with the material, a bright edge.
- Repeats differ slightly in level and pitch, or they sound like a machine.

## 5. Mix

Write voice, music and sounds in `beats.json`, then:

```bash
studio mix
studio render
```

`mix` places each file to the sample, moves the music down under the voice (`--duck`, default 12) and sets loudness in two passes with a true-peak limit. Start here:

| Part | `gain` |
| --- | --- |
| Voice | 0 |
| Music under a voice | -14 to -8 |
| Music alone | -6 to 0 |
| Effects | -12 to -3 |

| For | `--lufs` | `--peak` |
| --- | --- | --- |
| YouTube, social | -14 | -1.5 |
| Podcast | -16 | -1.5 |
| European television (EBU R 128) | -23 | -1 |

Platforms do not all publish a target. -14 is the figure others have measured for YouTube, and it is safe. Clear voices, space, and mending a bad recording: [references/mix.md](references/mix.md).

## 6. Give a listening list

Send the file with three to six exact questions:

> 0:04, does the thud land with the box? 0:12, can you understand "Mill Street"? 0:18, is the pause too long? Please listen on a phone speaker and with headphones.

Change, mix, ask again. Tick "sound" in `storyboard.md` only after a person has heard it.

## Done when

- `studio check` finds loudness, peak and length right
- Every file has a row in `licences.csv`, with plan and date for generated sound
- A person has listened on small speakers and on headphones

Next: `video-captions`, `video-deliver`.
