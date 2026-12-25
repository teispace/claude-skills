# Voices

Facts about services were read on 2026-12-25. Read the terms again before publishing.

## Contents

- [Recording a person](#recording-a-person)
- [Writing for a voice](#writing-for-a-voice)
- [ElevenLabs](#elevenlabs)
- [Free voices at home](#free-voices-at-home)
- [Other languages](#other-languages)
- [Consent](#consent)
- [Treating a voice](#treating-a-voice)

## Recording a person

A phone 15 to 20 cm away, a little to the side, in a wardrobe or under a blanket, beats a good microphone in an empty room. Turn off fans. Record ten seconds of silence. Three takes of each line: plain, slower, as if to a friend. WAV or the best setting. One file a line, or one long take that `video-edit` cuts.

Direction that helps: who is being told this, and why now. Not "more energy".

## Writing for a voice

- Short sentences. Commas are breaths.
- Spell out what could be read in two ways: "read" and "read", 1/2, St., 2026.
- For a name, write it as it sounds and test it alone.
- One thought a line in `voice.json`, so one bad line can be made again.

## ElevenLabs

| Model | For | Notes |
| --- | --- | --- |
| `eleven_v4` | Films, many languages | Over 90 languages |
| `eleven_v3` | Expressive reading with directions in square brackets | Over 70 languages, 5,000 characters a request |
| `eleven_multilingual_v2` | Even, long narration | 29 languages |
| `eleven_flash_v2_5` | Cheap drafts, many lines | 32 languages |

Models are replaced often. The list is at elevenlabs.io/docs/overview/models.

- **Settings:** `stability` lower for feeling, higher for sameness; `similarity_boost` how close to the voice; `speed` near 1. Change one at a time, on one line.
- **Directions** such as `[softly]` or `[laughs]` work with the v3 generation of models. `studio voice` leaves them out of the captions. Which directions work depends on the model and voice: test one line.
- **Same again:** `seed` makes results similar, not equal. Keep the files.
- **Neighbouring lines:** `"context": true` in `voice.json` sends the text before and after, for a smoother flow. Not every model takes it; if the service refuses, turn it off.
- **Terms:** the free plan is not for commercial use and asks for credit. Speech made during a paid plan may be used commercially, also later. Some library voices have limits of their own. elevenlabs.io/terms-of-use

`studio voice` was tested against a stand-in server with the documented format, not against the paid service.

## Free voices at home

**Kokoro** (Apache-2.0): small and natural. English, Spanish, French, Hindi, Italian, Japanese, Portuguese, Chinese. Python 3.10 to 3.12.

```python
from kokoro import KPipeline
import soundfile as sf
import numpy as np

speak = KPipeline(lang_code='a')  # a American, b British, h Hindi, e Spanish...
parts = [audio for _, _, audio in speak("He starts before the birds do.", voice='af_heart')]
sf.write('audio/voice/a.wav', np.concatenate(parts), 24000)
```

Then add the file to `voice` in `beats.json` yourself, with its frame, and make word times with a speech tool.

**Chatterbox** (MIT): expressive, can copy a voice, with consent. **Piper** (GPL-3.0): very light, many languages; each voice has a licence of its own.

**The computer's voice** (`studio voice`): for timing. The systems' terms for publishing these voices are unclear or restrictive, so `licences.csv` marks them "no".

These were not run while writing this page.

## Other languages

- Ask a native speaker to hear every line. A wrong stress can be comical or rude.
- The same text takes longer in many languages. Give each version its own times, or shorten the text.
- For small languages test three models with one hard sentence before choosing.
- Numbers, dates and foreign names go wrong most often.

## Consent

For a real person's voice, copied or imitated: written consent that names the use, the languages, the length of time and how to end it. No voices of celebrities or politicians, no "sounds like". If someone asks for it without consent, decline and offer a voice made for the purpose.

## Treating a voice

Cut low rumble, tame hard S sounds, even out the level, then leave it alone. See `mix.md`.
