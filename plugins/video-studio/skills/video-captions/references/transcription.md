# Transcription

The commands were checked against each project's documentation on 2026-12-25. They were not run here; what they write was tested with made-up files in the same form.

## Contents

- [Choosing a model](#choosing-a-model)
- [faster-whisper](#faster-whisper)
- [Several speakers](#several-speakers)
- [Long and difficult sound](#long-and-difficult-sound)
- [Languages](#languages)
- [Services](#services)
- [Correcting](#correcting)

## Choosing a model

| Model | Size on disk | For |
| --- | --- | --- |
| tiny, base | Under 0.2 GB | Finding places in a long file |
| small | About 0.5 GB | Clear English on a weak computer |
| medium | About 1.5 GB | Other languages, weak computer |
| large-v3-turbo | About 1.6 GB | The usual choice: near large, much faster |
| large-v3 | About 3 GB | Difficult sound, smaller languages |

Try one minute first and count the mistakes.

## faster-whisper

```python
import json
import sys
from faster_whisper import WhisperModel

model = WhisperModel("large-v3-turbo", device="auto", compute_type="auto")
segments, info = model.transcribe(sys.argv[1], language="en", word_timestamps=True, vad_filter=True, initial_prompt="Mill Street, Asha, sourdough")
words = [{"word": w.word, "start": w.start, "end": w.end} for s in segments for w in s.words]
json.dump(words, open("captions/words.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
```

On a processor without a graphics card use `compute_type="int8"`.

## Several speakers

WhisperX adds tighter word times and says who speaks. The speaker part needs an account at Hugging Face and accepted terms, which only the person can do. With one microphone for each speaker, transcribe each track alone; it is simpler and better.

## Long and difficult sound

- Clean rumble and hiss first (`video-edit`, recipes). Do not overdo it: models are used to noise, not to artefacts.
- Skip silence and music (`vad_filter`, or `--vad` in whisper.cpp). Invented sentences come from there.
- Repeated sentences: turn off "condition on previous text".
- Over an hour: cut at pauses, transcribe each part, and add the start time of the part to every word.

## Languages

Results are good for languages with much material on the internet and weak for others. Test, count, and say so. For mixed speech (Hindi and English, say) set the main language and expect mistakes at the changes. A model trained further for one language may be better; check who made it and its licence. The "translate" task gives English only, and roughly.

Languages without spaces between words (Chinese, Japanese, Thai) come as pieces. `studio captions` puts spaces between pieces, so for these correct the text in the `.srt` by hand.

## Services

ElevenLabs Scribe (`scribe_v3`), and those of Google, OpenAI, Deepgram, AssemblyAI and others cost by the minute and may keep the sound. Ask before sending: it costs money, and the recording may be private. Interviews, medical and legal recordings and children stay on the computer unless the person says otherwise.

## Correcting

1. Put the script beside it, if there is one.
2. Search for each name and number.
3. Read the lines at the start and end of pauses, where inventions sit.
4. Correct the text in the words file, not only in the `.srt`, so that every format gets it.
5. Give the person a list of doubtful places with times. Do not guess.
