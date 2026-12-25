# Other languages

## Contents

- [What has to change](#what-has-to-change)
- [Translating subtitles](#translating-subtitles)
- [Space](#space)
- [Scripts](#scripts)
- [Dubbing](#dubbing)
- [Files and names](#files-and-names)

## What has to change

| Part | Question |
| --- | --- |
| Speech | Subtitles, a new voice, or both? |
| Words on screen | Rebuild the scene with a text file for each language |
| Numbers, dates, money, units | How are they written there? Is the price the same there? |
| Pictures | Gestures, food, clothes, maps, flags, left and right |
| Claims | Is the offer valid and the claim allowed there? |
| Address, link, store badge | The local one |
| Music | Do the rights cover the country? |

Plan for it at the storyboard: fewer words on screen, no text inside pictures.

## Translating subtitles

1. Translate the full text as one piece, with context: who speaks to whom, how formal, what the film wants.
2. Keep a list of terms: names that stay, words of the brand, how "you" is said.
3. Then put sentences onto the times. A sentence may cross cues. Never leave half a thought hanging because the original did.
4. Shorten where it is too fast. Leave out what the picture shows.
5. `studio captions check --cps 17`, or the figure usual in that language.
6. A native speaker reads all of it with the film running. Machine translation, yours included, is a draft until then.

## Space

Text from English usually grows: German, French and Spanish by 15 to 35 percent, short labels by more. Chinese, Japanese and Korean get shorter but need larger letters. Lines in Nepali, Hindi or Thai need more height. Test the longest language first and give the box a fixed width with text that may shrink a little.

## Scripts

- Choose a font that was drawn for the script. A Latin font with borrowed letters looks foreign to its readers. Noto covers nearly everything and is free.
- Never space out letters in Arabic, Devanagari, Bengali and other joined scripts, and never animate letter by letter.
- Right to left (Arabic, Hebrew, Urdu, Persian): set `dir="rtl"`, mirror the layout and the direction of movement, but not logos, photos, clocks or numbers.
- Chinese and Japanese break between characters but not before punctuation. Set `lang` correctly, because the same code can have different shapes.
- Check one real sentence at final size, on a frame. Look for boxes, circles with dots, and marks that float.

## Dubbing

Give each language its own `voice.json` and, where needed, its own `beats.json`: copy the video's folder. Rewrite lines to fit the time instead of speeding the voice up by more than about 10 percent. Lip movements of a real person may be changed only with their consent, and it must be disclosed. Keep music and effects as separate files from the start, or no dubbed version can be mixed.

## Files and names

`name.en.srt`, `name.ne.srt`, with the usual language codes. UTF-8. Upload the original language as well: viewers and search use it.
