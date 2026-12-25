# Effects

Commands that start with `ffmpeg` are run by this repository's tests. `in.mp4` is your clip, `green.mp4` one in front of a green cloth, `background.mp4` the new ground. An effect needs a reason: if nobody would miss it, leave it out.

## Contents

- [Green screen](#green-screen)
- [Split screens and grids](#split-screens-and-grids)
- [Hide a face, plate or address](#hide-a-face-plate-or-address)
- [Freeze, reverse, change speed](#freeze-reverse-change-speed)
- [Time-lapse and numbered pictures](#time-lapse-and-numbered-pictures)
- [Slow motion that was not filmed slowly](#slow-motion-that-was-not-filmed-slowly)
- [Film looks](#film-looks)
- [Transparent video](#transparent-video)
- [360 degrees](#360-degrees)
- [Old and foreign material](#old-and-foreign-material)
- [Several languages in one file](#several-languages-in-one-file)
- [Jobs for other tools](#jobs-for-other-tools)

## Green screen

```bash
ffmpeg -i background.mp4 -i green.mp4 -filter_complex "[1:v]chromakey=0x00d000:0.12:0.06,despill=type=green[k];[0:v][k]overlay=shortest=1,format=yuv420p[v]" -map "[v]" -c:v libx264 -crf 16 keyed.mp4
```

Take the real colour of the cloth from a still. Raise the first number until the ground is gone, then the second for soft edges. Look at hair, glass and fingers at full size. Uneven light on the cloth cannot be mended here.

## Split screens and grids

```bash
ffmpeg -i in.mp4 -i small.mp4 -filter_complex "[0:v]fps=30,scale=960:1080:force_original_aspect_ratio=increase,crop=960:1080,setsar=1[a];[1:v]fps=30,scale=960:1080:force_original_aspect_ratio=increase,crop=960:1080,setsar=1[b];[a][b]hstack=shortest=1[v]" -map "[v]" -map "0:a?" -c:v libx264 -crf 16 split.mp4
```

For a tall film, speaker below and screen above, use `vstack` with two halves of 1080x960. Four pictures: `xstack=inputs=4:layout=0_0|w0_0|0_h0|w0_h0`.

## Hide a face, plate or address

A fixed place, from second 1 to 3:

```bash
ffmpeg -i in.mp4 -filter_complex "[0:v]split[a][b];[b]crop=200:120:300:200,scale=10:-2,scale=200:120:flags=neighbor[p];[a][p]overlay=300:200:enable='between(t,1,3)'[v]" -map "[v]" -map "0:a?" -c:v libx264 -crf 16 hidden.mp4
```

For something that moves, cut the clip into short pieces with a place for each, or track it in an editor. Check **every** frame with `studio strip`: one clear frame gives a person away. A solid box is safer than a blur. Remove the name from the sound, the file name and the subtitles too.

## Freeze, reverse, change speed

Hold a frame for a second, 1.5 s into the clip:

```bash
ffmpeg -i in.mp4 -filter_complex "[0:v]split=3[a][b][c];[a]trim=0:1.5,setpts=PTS-STARTPTS[x];[b]trim=start=1.5:end=1.54,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=1[y];[c]trim=start=1.5,setpts=PTS-STARTPTS[z];[x][y][z]concat=n=3[v]" -map "[v]" -an -c:v libx264 -crf 16 freeze.mp4
```

In the cut list: `reverse`, `speed`, or a still picture for a freeze. A speed ramp is several short clips whose speed changes in steps, such as 1, 1.5, 2.5, 4.

## Time-lapse and numbered pictures

One frame out of ten, blended so that it does not flicker:

```bash
ffmpeg -i in.mp4 -vf "tmix=frames=10,framestep=10,setpts=N/30/TB" -r 30 -an -c:v libx264 -crf 16 lapse.mp4
```

From photographs: `ffmpeg -framerate 25 -i shot-%04d.jpg -vf "scale=-2:2160,deflicker" -c:v libx264 -crf 16 lapse.mp4`.

## Slow motion that was not filmed slowly

```bash
ffmpeg -t 0.4 -i small.mp4 -vf "minterpolate=fps=50:mi_mode=mci,setpts=2*PTS" -r 25 -an -c:v libx264 -crf 16 slow.mp4
```

It invents pictures between the real ones. It works for slow, simple movement and tears hands, wheels and crowds. It is slow to make.

## Film looks

Grain, a soft vignette and wide bars. Bars are part of the picture, so do not add them for platforms that show the film in a tall frame.

```bash
ffmpeg -i in.mp4 -vf "noise=alls=6:allf=t,vignette=PI/6,drawbox=y=0:h=ih*0.12:t=fill:color=black,drawbox=y=ih*0.88:h=ih*0.12:t=fill:color=black" -c:v libx264 -crf 16 -c:a copy look.mp4
```

Glow on bright parts:

```bash
ffmpeg -i in.mp4 -filter_complex "[0:v]format=gbrp,split[a][b];[b]curves=all='0/0 0.6/0 1/1',gblur=sigma=20[g];[a][g]blend=all_mode=screen:all_opacity=0.5,format=yuv420p[v]" -map "[v]" -map "0:a?" -c:v libx264 -crf 16 glow.mp4
```

## Transparent video

For a logo or title that goes over other films:

```bash
ffmpeg -loop 1 -t 1 -i logo.png -vf "format=rgba,fade=in:d=0.4:alpha=1" -r 30 -c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le title.mov
```

Web pages want VP9: `-c:v libvpx-vp9 -pix_fmt yuva420p title.webm`. Safari wants HEVC with alpha, which only Apple's encoder makes.

## 360 degrees

A normal view out of a round-about picture:

```bash
ffmpeg -t 0.5 -i in.mp4 -vf "v360=e:flat:yaw=40:pitch=-5:h_fov=90:v_fov=55:w=640:h=360" -an -c:v libx264 -crf 16 view.mp4
```

To publish it as 360, keep the full picture; the platform needs the spherical tags, which the camera's own program or Google's Spatial Media tool writes.

## Old and foreign material

| Material | Do |
| --- | --- |
| Interlaced television | The cut list removes the combing by itself. By hand: `bwdif` |
| American film on television (3:2 pulldown) | `fieldmatch,decimate`, then 23.976 |
| 25 to 24 frames, or back | A change of speed by 4 percent sounds normal; tell the person |
| Pixels that are not square (DV, some DVDs) | `scale=iw*sar:ih,setsar=1` |
| Tape noise, low light | `hqdn3d` gently, then a little `noise` |
| Small old films made large | `scale` with `lanczos` first. AI enlarging invents faces and letters: for memories say so, for evidence never. |

## Several languages in one file

```bash
ffmpeg -i in.mp4 -i in.wav -map 0:v -map 0:a -map 1:a -c:v copy -c:a aac -metadata:s:a:0 language=eng -metadata:s:a:1 language=hin -disposition:a:0 default two-voices.mp4
```

Subtitles inside an MP4: `-i film.srt -c:s mov_text -metadata:s:s:0 language=eng`.

## Jobs for other tools

| Wanted | Use |
| --- | --- |
| A mask that follows a person | A matting tool (`video-footage`), Resolve Studio or After Effects |
| A sign or screen replaced in a moving shot | Blender's tracker, After Effects, or film it again with the right screen |
| An object removed | The editor's fill tool, or cover it. Never remove something whose absence changes the truth. |
| Beauty work on faces | Only if the person filmed asks for it |
| Fluid, cloth, crowds | Blender (`video-3d`) |
