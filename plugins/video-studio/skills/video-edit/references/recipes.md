# FFmpeg recipes

Every command on this page that starts with `ffmpeg` is run by this repository's tests on small clips, except where it says otherwise. Names: `in.mp4` is your clip, `in.wav` a sound. Look at the result each time.

## Contents

- [Trim, join, speed](#trim-join-speed)
- [Size and shape](#size-and-shape)
- [Picture in picture, overlay, fades](#picture-in-picture-overlay-fades)
- [Colour](#colour)
- [HDR phone footage](#hdr-phone-footage)
- [Stabilise](#stabilise)
- [Noise, flicker, old footage](#noise-flicker-old-footage)
- [Sound repair](#sound-repair)
- [Pictures, GIF, frames](#pictures-gif-frames)
- [Small files](#small-files)

## Trim, join, speed

Exact to the frame (encodes again):

```bash
ffmpeg -ss 1.2 -to 3.0 -i in.mp4 -c:v libx264 -crf 16 -c:a aac -b:a 320k out.mp4
```

Fast, without loss, but only from the nearest key picture:

```bash
ffmpeg -ss 1.2 -to 3.0 -i in.mp4 -c copy -avoid_negative_ts make_zero out.mp4
```

Twice as fast, voice at the same pitch:

```bash
ffmpeg -i in.mp4 -filter_complex "[0:v]setpts=PTS/2[v];[0:a]atempo=2[a]" -map "[v]" -map "[a]" -c:v libx264 -crf 16 out.mp4
```

For joining clips use `studio assemble`; it also handles clips that differ in size and rate.

## Size and shape

Fit inside 1920x1080 with bars:

```bash
ffmpeg -i in.mp4 -vf "scale=1920:1080:force_original_aspect_ratio=decrease:flags=lanczos,pad=1920:1080:-1:-1,setsar=1" -c:v libx264 -crf 16 -c:a copy out.mp4
```

Cut a tall part out of a wide clip, 40 percent from the left:

```bash
ffmpeg -i in.mp4 -vf "crop=trunc(ih*9/16/2)*2:ih:(iw-ow)*0.4:0,scale=1080:1920:flags=lanczos,setsar=1" -c:v libx264 -crf 16 -c:a copy out.mp4
```

Find black bars: run `cropdetect` and read the last values it prints.

```bash
ffmpeg -i in.mp4 -vf cropdetect -frames:v 60 -f null -
```

## Picture in picture, overlay, fades

```bash
ffmpeg -i in.mp4 -i small.mp4 -filter_complex "[1:v]scale=iw/3:-2[s];[0:v][s]overlay=W-w-40:H-h-40:shortest=1[v]" -map "[v]" -map "0:a?" -c:v libx264 -crf 16 out.mp4
```

```bash
ffmpeg -i in.mp4 -loop 1 -i logo.png -filter_complex "[1:v]format=rgba,fade=in:st=0.5:d=0.4:alpha=1[l];[0:v][l]overlay=40:40:shortest=1[v]" -map "[v]" -map "0:a?" -c:v libx264 -crf 16 out.mp4
```

One dissolve between two clips of the same size and rate, starting at 2 s:

```bash
ffmpeg -i in.mp4 -i small.mp4 -filter_complex "[0:v]fps=30,format=yuv420p,settb=AVTB[a];[1:v]fps=30,scale=1280:720,format=yuv420p,settb=AVTB[b];[a][b]xfade=transition=fade:duration=0.5:offset=2[v]" -map "[v]" -c:v libx264 -crf 16 out.mp4
```

## Colour

Correct first: exposure, white, contrast, colour strength.

```bash
ffmpeg -i in.mp4 -vf "exposure=exposure=0.3,colortemperature=temperature=5800,eq=contrast=1.06:saturation=1.08" -c:v libx264 -crf 16 -c:a copy out.mp4
```

A soft curve with gently lifted blacks:

```bash
ffmpeg -i in.mp4 -vf "curves=master='0/0.02 0.25/0.22 0.75/0.79 1/0.98'" -c:v libx264 -crf 16 -c:a copy out.mp4
```

A look from a LUT file. A LUT made for log footage ruins normal footage, so check which it is:

```bash
ffmpeg -i in.mp4 -vf "lut3d=look.cube" -c:v libx264 -crf 16 -c:a copy out.mp4
```

To match two shots, compare numbers: `studio study` gives light and main colours of each. Change exposure, then white, then contrast, one at a time. Put the filter for a clip into its `filter` field in the cut list.

## HDR phone footage

Recent phones record HDR (HLG or Dolby Vision). Used as it is, it looks grey and flat. `studio catalog` marks such clips.

*This one needs an ffmpeg with `zscale` and is not tested here:*

```text
ffmpeg -i in.mov -vf "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p" -c:v libx264 -crf 16 out.mp4
```

Without `zscale`, convert in the phone's or the system's own editor, or record in SDR next time.

## Stabilise

Built in, for slight shake:

```bash
ffmpeg -i in.mp4 -vf "deshake=rx=32:ry=32,crop=iw*0.94:ih*0.94,scale=trunc(iw/2)*2:trunc(ih/2)*2" -c:v libx264 -crf 16 -c:a copy out.mp4
```

Better, in two passes, when `doctor` finds `vidstabdetect` *(not tested here)*:

```text
ffmpeg -i in.mp4 -vf vidstabdetect=shakiness=6:result=shake.trf -f null -
ffmpeg -i in.mp4 -vf vidstabtransform=input=shake.trf:smoothing=20:zoom=3 -c:v libx264 -crf 16 -c:a copy out.mp4
```

Some shake is alive. Do not nail a handheld shot to the wall.

## Noise, flicker, old footage

```bash
ffmpeg -i in.mp4 -vf "hqdn3d=3:2:4:3" -c:v libx264 -crf 16 -c:a copy out.mp4
```

```bash
ffmpeg -i in.mp4 -vf "deflicker=size=5,yadif=deint=interlaced" -c:v libx264 -crf 16 -c:a copy out.mp4
```

`yadif` helps old television footage and leaves normal pictures alone. Too much noise removal turns skin into wax; put some grain back.

## Sound repair

Rumble and hiss:

```bash
ffmpeg -i in.wav -af "highpass=f=80,afftdn=nr=12:nf=-40" out.wav
```

Mains hum (50 Hz; use 60 in the Americas):

```bash
ffmpeg -i in.wav -af "bandreject=f=50:w=4,bandreject=f=100:w=4,bandreject=f=150:w=4" out.wav
```

Hard S sounds, then even level:

```bash
ffmpeg -i in.wav -af "deesser=i=0.4,acompressor=threshold=-20dB:ratio=3:attack=10:release=120:makeup=2" out.wav
```

Echo of a room cannot be removed well this way. Record again, or use a dedicated tool.

## Pictures, GIF, frames

```bash
ffmpeg -ss 1.5 -i in.mp4 -frames:v 1 -update 1 out.png
```

A clean GIF, or better a small MP4 when the place allows it:

```bash
ffmpeg -ss 0.5 -t 2 -i in.mp4 -vf "fps=15,scale=480:-2:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4" -loop 0 out.gif
```

## Small files

Set the quality and let the size follow:

```bash
ffmpeg -i in.mp4 -c:v libx264 -crf 25 -preset slow -vf "scale='min(1280,iw)':-2" -c:a aac -b:a 96k -movflags +faststart out.mp4
```

For a fixed limit, bits a second = limit in megabytes x 8,000,000 / seconds, less the sound. If that is under about 1 million for 720p, make it smaller or shorter.
