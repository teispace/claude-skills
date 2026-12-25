# Platforms

Read on 2026-12-25. `studio deliver --list` prints the numbers in use, with sources. "Not confirmed" means that we could not read it on the platform's own page.

## Contents

- [YouTube](#youtube)
- [YouTube Shorts](#youtube-shorts)
- [Instagram Reels](#instagram-reels)
- [TikTok](#tiktok)
- [LinkedIn](#linkedin)
- [X](#x)
- [Websites and apps](#websites-and-apps)
- [Television and cinema](#television-and-cinema)
- [Changing a preset](#changing-a-preset)

## YouTube

MP4 with the index at the start, H.264 High, 4:2:0, two B-frames, closed groups of half a second, AAC-LC at 48 kHz, 384 kbit/s stereo. Same frame rate as recorded.

| SDR upload | 24 to 30 fps | 48 to 60 fps |
| --- | --- | --- |
| 2160p | 35 to 45 Mbit/s | 53 to 68 |
| 1440p | 16 | 24 |
| 1080p | 8 | 12 |
| 720p | 5 | 7.5 |

HDR needs more and its own colour data. Source: support.google.com/youtube/answer/1722171. A film uploaded in 1440p or 2160p often looks better also at 1080p; that is common experience and not a promise by YouTube. Loudness: no published target; -14 LUFS is what others measured.

Realistic material that was made or changed with AI must be disclosed at upload: answer/14328491.

## YouTube Shorts

Square or tall, up to three minutes. Over one minute, a Short with a claimed song is blocked. Songs from its own library up to 90 s: answer/15424877. No published safe area; the preset's is an estimate.

## Instagram Reels

Shapes from 1.91:1 to 9:16, at least 30 fps and 720 pixels, according to its help page as quoted in search. Longest length: sources disagree; up to three minutes is safe for being shown to new people. Safe area as quoted for advertisements: 14 percent top, 35 bottom, 6 at the sides. Not confirmed on Meta's page.

## TikTok

For advertisements: 9:16 at least 540x960, 16:9 at least 960x540, 1:1 at least 640x640; MP4, MOV, MPEG, 3GP or AVI; at least 516 kbit/s; up to 10 minutes and 500 MB. Its safe area comes as files to download and depends on the length of the caption. Get the current one for a campaign.

## LinkedIn

75 KB to 5 GB, 3 s to 15 minutes, 256x144 to 4096x2304, from 1:2.4 to 2.4:1, 10 to 60 fps.

## X

Not confirmed: the help page could not be read. Usually quoted for free accounts: 140 s and 512 MB. Check in the app.

## Websites and apps

`web` makes a small 720p file. For a silent background loop: `muted loop playsinline autoplay`, under 3 MB, with a still as `poster`, and stop it for people who prefer reduced motion. For long films use a video host. Add a subtitle file with `<track>`.

App stores have exact rules for previews: sizes by device, 15 to 30 s, real screens. Read the store's page on the day.

## Television and cinema

Every station and festival sends its own sheet: codec, interlacing, loudness, bars and tone, languages. Ask for it at the start. EBU R 128 asks for -23 LUFS. A cinema package (DCP) needs its own tool, such as DCP-o-matic, and a test in a cinema.

## Changing a preset

Presets are in `video-studio/assets/presets.json`. Change a copy of the entry, add the source and the date. Corrections with a link to the platform's page are welcome in the repository.
