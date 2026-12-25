---
name: video-footage
description: Gets and prepares material for a video - stock clips and photos, permitted downloads with yt-dlp, screen and web recordings, AI images and AI video clips, cut-outs and green screen - and records the rights to each. Use when a video needs b-roll, a screen recording, a background removed, or AI footage from services such as Veo, Kling, Runway or Seedance, or when someone asks whether a clip may be used.
license: MIT
compatibility: Needs Python 3.9+, ffmpeg and the video-studio skill beside this one. Other tools only for the part that uses them.
---

# Getting material

`studio` stands for `python3 "${CLAUDE_SKILL_DIR}/../video-studio/scripts/studio.py"`.

## 1. List what is missing

From the storyboard, make a list: scene, what must be seen, seconds, shape, and the best source. Look in what exists before anything else. `studio catalog raw` and `studio catalog broll` make the search quick.

| Order | Source | Good | Risk |
| --- | --- | --- | --- |
| 1 | The person's own footage and screens | True and theirs | Quality varies |
| 2 | Filming it: a phone, a window, a table | Nobody else has it | Takes an hour |
| 3 | Making it: graphics or 3D | Fits exactly | Takes longer |
| 4 | Stock | Quick | Others use the same clip; people can tell |
| 5 | AI pictures and clips | Things that cannot be filmed | Cost, faults, disclosure, trust |

For filming, write a short list anyone can follow: where, which side the light comes from, how the phone is held, how long (hold each shot 10 seconds), and what to keep out of the frame.

## 2. Rights come first

Nothing goes into a scene without a row:

```bash
studio licences add broll/stock/rain.mp4 --by "Name of maker" --source "https://..." --licence "Name of licence" --commercial yes --credit "Rain: Name"
studio licences check
```

Read the licence on the page where the file was taken, on that day. Free to download does not mean free to use. Being on the internet is not a licence. People, homes, artworks, logos and music inside a clip have rights of their own. What the usual licences allow, music, people, and fair use: [references/rights.md](references/rights.md).

If someone asks for a clip they may not use, say so once, plainly, and offer something as good that they may.

## 3. Downloads

yt-dlp saves videos from many sites. Use it for the person's own uploads, for material whose licence allows it, and where they have permission. Ask which of these it is if it is not clear, and write the answer in `licences.csv`.

```bash
yt-dlp -F "URL"
yt-dlp -f "bv*[height<=1080]+ba/b" --merge-output-format mp4 -o "raw/%(upload_date)s-%(id)s.%(ext)s" --write-info-json "URL"
```

Do not get around logins, payments or copy protection. When it fails on YouTube, a new version and a JavaScript engine (Deno) usually help.

## 4. Screens and web pages

Use the real product, a test account, and data that belongs to nobody. Write the recording as a script, so it can be made again after the next redesign. Moving through a page with Playwright, clean phone and computer recordings, and stills to move in `video-motion`: [references/capture.md](references/capture.md).

## 5. AI pictures and clips

Only with a yes to the cost, and only for shots that need it.

1. **Check the services today.** Models, prices, lengths and terms change monthly. Open the provider's own pages; note date, price a second, and whether commercial use is allowed on this plan.
2. **Make a still first.** Choose and correct a picture, then turn it into a clip. Stills cost little and decide the look.
3. **Short shots.** 3 to 5 seconds with one movement. Cut before it goes wrong.
4. **Look at every frame that will be used.** Hands, text, faces, things that appear or melt: `studio strip`.
5. **Write down** model, date, plan and prompt in `licences.csv`.
6. **Disclose.** Where something looks real and is not, platforms and some laws ask for a label. YouTube has a setting for it at upload.

Never make a real person say or do something without their consent. Never make a witness, customer, news event or product result that did not exist. Prompts, keeping people and places the same, joining clips, repairing faults, budgets: [references/ai-clips.md](references/ai-clips.md).

## 6. Cut-outs and green screen

- **Photos:** `rembg i -m birefnet-general in.png out.png`. Look at hair, fingers and glass on both a light and a dark ground. Check the licence of the model you chose.
- **Green screen:** key, then clean the edge:

```bash
ffmpeg -i green.mp4 -i background.mp4 -filter_complex "[0:v]chromakey=0x00d000:0.12:0.06,despill=type=green[p];[1:v][p]overlay=shortest=1[v]" -map "[v]" -map "0:a?" -c:v libx264 -crf 16 out.mp4
```

Take the colour from a frame of the clip (`studio study` lists colours), not from habit.

- **Make it sit there:** same light direction, same black level, same sharpness and grain, a contact shadow. A perfect edge with the wrong light still looks pasted.

## 7. Make it ready

Bring everything to the film's frame rate and SDR colour once, keep the original, and put the copy into `work/`. A `footage` scene or `studio assemble` does this for each clip. Watch for changing frame rates from phones and screen recorders: the catalogue marks them.

## Done when

- Every scene in the storyboard has its material, or a decision
- `studio licences check` finds nothing open
- Every clip used was looked at in full, not only its first frame
- Paid items are listed with their cost

Next: `video-edit` for real footage, `video-motion` or `video-3d` for the rest.
