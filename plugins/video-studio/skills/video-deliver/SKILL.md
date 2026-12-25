---
name: video-deliver
description: Finishes a video - measures the file for faults, exports correct uploads for YouTube, Shorts, Instagram Reels, TikTok, LinkedIn, X, web or broadcast, recomposes wide films for vertical, checks safe areas, licences and credits, and hands over the project. Use when someone asks to export, compress, convert, resize or upload a video, make a 9:16 version, check quality or fix a file that a platform rejects.
license: MIT
compatibility: Needs Python 3.9+, ffmpeg and the video-studio skill beside this one.
---

# Checking and delivering

`studio` stands for `python3 "${CLAUDE_SKILL_DIR}/../video-studio/scripts/studio.py"`.

**Quick lane:** for "make this ready for YouTube", run steps 1, 3 and 4 on the file they gave, and report.

## 1. Measure

```bash
studio check review/film-1920x1080.mp4 --for youtube
```

It measures size, frame rate, codec, colour tags, black and frozen parts, length of picture against sound, loudness, true peak, silence, and whether the file starts while loading. `wrong` has to be mended. `look` has to be looked at: a still ending is meant, a frozen middle is not.

It cannot tell whether a word is misspelled, a face is cut off or the film is dull.

## 2. Look and read

```bash
studio sheet review/film-1920x1080.mp4 --count 40 -o review/final.jpg
```

Go through this list. Write each answer down; "looks fine" is not an answer.

- [ ] First frame: would you stop for it? It is the thumbnail when nobody makes one.
- [ ] Every word on screen, read letter by letter against the approved text
- [ ] Names, prices, dates, addresses and links, compared with the brief
- [ ] Nothing cut off, no fallback font, no placeholder, no test data, no private data
- [ ] Every join
- [ ] The logo is the original, with clear space, and holds for at least two seconds
- [ ] Every claim has its proof
- [ ] No fast flashing
- [ ] Readable on a phone at arm's length: look at a still at 300 pixels wide
- [ ] Understandable without sound
- [ ] A person has heard it, on a phone and on headphones

## 3. Make the upload files

```bash
studio deliver --list
studio deliver review/film-1920x1080.mp4 --for youtube linkedin web master -o out --name film
```

Each file gets the platform's size, bit rate, loudness and colour tags, and is measured again. The master is never changed. `master` makes a ProRes file to keep. Keep the film's own frame rate: platforms want it as it was made.

The presets carry their sources, the date they were read and what is **not certain**. Tell the person about the uncertain ones that matter to them. Television, cinema and large streaming services: [references/broadcast.md](references/broadcast.md). A film longer than a quarter of an hour is encoded in parts, so a stopped job carries on. `--keep-tags` keeps chapters.

Limits change, so read the platform's page again before a paid campaign. Details for each: [references/platforms.md](references/platforms.md).

## 4. Other shapes

`deliver` refuses to turn a wide film into a tall one by itself, because cropping cuts off what the picture was about. Three ways, best first:

1. **Compose again.** The scenes are code or have their sources: `studio render --shape 9:16`. Move, enlarge and restack for the new frame.
2. **Crop each shot.** In the cut list, each clip gets its own `x`.
3. **Crop everything the same.** `--fit fill --x 0.4`, for simple films whose subject stays in one place. `pad` and `blur` keep the whole picture small.

Then check what the apps cover:

```bash
studio safe out/film-shorts.mp4 --for shorts --at 3 -o review/safe.jpg
```

How to compose for tall and square: [references/vertical.md](references/vertical.md).

## 5. Rights and credits

```bash
studio licences check
studio licences credits
```

Nothing is published with an open row. Put credits where the licence asks for them, usually in the description. Note whether realistic AI material has to be disclosed on that platform.

## 6. Hand over

Give the person:

- the files in `out/`, each with length, size and where it goes
- title, description, chapters, tags and alternative text, if they want them, in their own way of speaking
- subtitle files for each language
- a thumbnail as its own picture: one face or thing, at most four words, clear at the size of a stamp
- the master, the project folder, `licences.csv`
- what you did not or could not check

**Do not upload or publish yourself** unless the person has asked for exactly that, for this file and this account. Suggest a private or unlisted upload first: platforms convert the file, and faults show up there.

## 7. Clean up

When it is accepted, offer to delete `work/` and unneeded looks. Say how much space comes back. Keep `raw/`, scenes, the JSON files and the master. Write into `research/` what should be done differently next time.

## When a platform rejects a file

| Message or sign | Usual cause | Do |
| --- | --- | --- |
| "Unsupported format" | Codec or 10-bit pixels | `studio deliver --for` that platform |
| Looks washed out | HDR, or missing colour tags | `studio check`; tone map or tag |
| Sound drifts | Changing frame rate | Bring to a fixed rate first (`video-edit`) |
| Soft after upload | The platform's own compression | Upload larger; add a little grain; wait for the high version |
| Louder or quieter than others | Loudness | `studio check`, then `deliver` |
| Claimed or muted | Music | Licence at hand; answer the claim with it |
