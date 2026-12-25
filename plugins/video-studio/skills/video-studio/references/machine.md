# What a computer can do

`studio doctor` reports facts and suggests settings. This page explains them.

## Contents

- [What decides speed](#what-decides-speed)
- [Settings by computer](#settings-by-computer)
- [Time it before promising it](#time-it-before-promising-it)
- [Disk](#disk)
- [Encoders](#encoders)
- [Rented machines](#rented-machines)
- [Being a good guest](#being-a-good-guest)

## What decides speed

| Work | Needs most | Helped by |
| --- | --- | --- |
| HTML scenes | Processor and memory: about 0.7 GB a page at 1080p | More `--workers`, until memory is short |
| Blender EEVEE | Graphics card | Smaller size, fewer lights with soft shadows |
| Blender Cycles | Graphics card and its memory | Fewer samples with denoising |
| Joining, x264, x265 | Processor | A faster preset |
| Transcripts | Graphics card or Apple chip | A smaller model |
| AI models at home | Graphics memory, often 12 GB and more | Renting |

## Settings by computer

| Computer | Preview | Final | 3D |
| --- | --- | --- | --- |
| Old or small: under 8 GB of memory | 960x540, 1 worker | 1920x1080 at 30 fps | EEVEE stills with slow camera moves |
| Ordinary laptop: 8 to 16 GB | 1280x720, 2 to 3 workers | 1920x1080 at 60 fps | EEVEE; Cycles for a few shots |
| Strong laptop, Apple Pro or Max with 32 GB | 1920x1080, 4 to 6 | 3840x2160 | Cycles at moderate samples |
| Desktop with a recent NVIDIA card | 1920x1080, 6 to 8 | 3840x2160 | Cycles for everything |

These are starting points and not measurements of your scene.

## Time it before promising it

Render one frame of the heaviest scene at the final size:

```bash
studio render --still 420 --size 3840x2160
```

Multiply seconds a frame by the number of frames, add a fifth, and tell the person. For Blender, the first frame includes building the scene; time two.

If it comes to more than a night: draw at 1080p and keep only the hero shot in 4K, use 30 fps for the 3D scenes, lower the samples, or rent.

## Disk

One 1080p PNG takes about 1 to 4 MB, a 4K one 4 to 15 MB. A minute at 60 fps is 3,600 frames: up to 14 GB in 1080p and 50 GB in 4K. Rendering stops when the disk is full and carries on after space is made. Delete `work/frames/` of the sizes you no longer need.

## Encoders

Hardware encoders (VideoToolbox, NVENC, Quick Sync, AMF) are fast and good for looks and drafts. For the final file the software encoder gives a better picture at the same size, and a short film takes a minute. `doctor` encodes a few frames with each one, because a listed encoder often fails for want of the chip or driver.

## Rented machines

For long Cycles renders or AI models at home. Check price and terms live, and ask before renting. Send only the scene folder and its assets, never keys. Work out the cost from one timed frame. Copy the frames back into `work/frames/SIZE/SCENE/` and join locally. Stop the machine and say that it is stopped.

## Being a good guest

- One heavy job at a time. Check the load that `doctor` shows.
- Do not stop other programs. Ask.
- Clean up: `work/`, downloaded models, virtual environments. Say what was removed and how much space came back.
