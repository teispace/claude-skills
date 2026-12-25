---
name: video-captions
description: Transcribes speech and makes subtitles - word-timed transcripts with Whisper variants, SRT, VTT and ASS files, reading-speed checks, burned-in and word-by-word highlighted captions in any script, translation and localisation. Use when someone wants captions, subtitles, a transcript, burned-in text for reels, subtitles in another language, or an SRT fixed, synced or styled.
license: MIT
compatibility: Needs Python 3.9+, ffmpeg and the video-studio skill beside this one. A speech tool to transcribe. Node 22+ and a Chromium browser, or an ffmpeg with libass, to burn in.
---

# Transcripts and captions

`studio` stands for `python3 "${CLAUDE_SKILL_DIR}/../video-studio/scripts/studio.py"`.

## 1. Get the words with times

If the film's voice came from `studio voice --engine elevenlabs`, `captions/words.json` already exists. If there is a script, use it to correct the transcript.

Otherwise use the speech tool that is installed (`studio doctor`). Ask before installing one or downloading a model of up to 3 GB.

| Computer | Tool | Command |
| --- | --- | --- |
| Apple chip | mlx-whisper | `mlx_whisper talk.wav --model mlx-community/whisper-large-v3-turbo --word-timestamps True -f json` |
| Any | whisper.cpp | `whisper-cli -m model.bin -f talk.wav -ojf -of talk` |
| Any | openai-whisper | `whisper talk.wav --model turbo --word_timestamps True --output_format json` |
| NVIDIA card, or processor | faster-whisper | A few lines of Python, see the reference |

Make the sound file first:

```bash
ffmpeg -i in.mp4 -vn -ac 1 -ar 16000 out.wav
```

Name the language instead of letting it guess. Give names and terms in the prompt option. Models, several speakers, long files, languages that go badly, and services: [references/transcription.md](references/transcription.md).

## 2. Read it against the sound

Speech tools invent words in silence and music, and miss names, numbers and negations. "Can" and "can't" change everything. Compare with the script, look for repeated lines, check each number and name, and ask the person about what you cannot settle. You cannot hear it, so mark doubtful places with their times.

## 3. Make and check the subtitles

```bash
studio captions make captions/words.json -o captions/en
studio captions check captions/en.srt
```

This breaks lines at sentence ends, pauses and commas, puts the longer line below, and leaves short gaps. It writes `.srt`, `.vtt`, `.ass` and `.cues.json`, which keeps the word times. `check` finds overlaps, long lines and text that is too quick to read.

| | Wide film | Tall short |
| --- | --- | --- |
| Letters a line | 42 | 24 to 30 (`--chars 28`) |
| Lines | 2 | 1 or 2 |
| Words at once | A phrase | 2 to 5 (`--words 4`) |
| Longest | 6 to 7 s | 2 to 3 s |
| Speed | Up to 17 to 20 letters a second | The voice decides |

Subtitles for deaf viewers also name important sounds and who speaks: `[door slams]`, `ANNA:`. Do not shorten what is said without a reason.

## 4. File or burned in?

| | File beside the film | Burned into the picture |
| --- | --- | --- |
| For | YouTube, websites, courses, several languages, accessibility | Reels, shorts, places without subtitle support |
| Good | Can be turned off, resized, searched, translated | Looks the same everywhere |
| Bad | Style belongs to the player | Cannot be corrected later |

Often both: burn the short, add the file to the long film.

```bash
studio captions burn review/edit.mp4 captions/en.cues.json -o review/edit-en.mp4 --highlight --style style.json
```

It draws in the browser, where every script is shaped correctly: Devanagari, Arabic, Thai, Chinese. It works also when ffmpeg has no subtitle support. A style file:

```json
{"font_file": "assets/fonts/film.woff2", "size": 78, "weight": 700, "colour": "#ffffff", "active": "#ffd84a",
 "outline": "#101010", "box": "", "bottom": 0.26, "side": 0.12, "language": "en"}
```

Sizes are pixels of the film. `bottom` is a share of the height. Then look:

```bash
studio sheet review/edit-en.mp4 --at 1.2 4.8 9.5 -o review/captions.jpg
studio safe review/edit-en.mp4 --for reels --at 4.8 -o review/safe.jpg
```

Captions never cover a mouth, eyes, other text or a product. They keep clear of the app's buttons. One typeface, one highlight colour, no more than one kind of movement.

For captions that are part of the design, build them as an HTML `layer` with `video-motion` from the same word times.

## 5. Other languages

Translate the meaning of whole sentences, not cue by cue. Then fit the text to the times. Lines grow: German and Spanish often by a fifth to a third. On-screen words, dates, units, money, gestures, music and jokes need a decision too. Have a native speaker read every line before it is published, and say so if none has. Method, right-to-left scripts, dubbing: [references/localisation.md](references/localisation.md).

## Done when

- Every name and number was checked with a person or a source
- `studio captions check` finds nothing wrong
- Burned-in text was seen on at least four frames, including the longest line
- A reader of each language has read it, or the report says that nobody has

Next: `video-deliver`.
