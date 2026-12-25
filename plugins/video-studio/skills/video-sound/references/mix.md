# Mixing

## Contents

- [Order of work](#order-of-work)
- [A clear voice](#a-clear-voice)
- [Room for each](#room-for-each)
- [Reading the numbers](#reading-the-numbers)
- [What `studio mix` does](#what-studio-mix-does)
- [Common faults](#common-faults)

## Order of work

1. Clean each voice file.
2. Voice alone: every word clear.
3. Music under it.
4. Effects.
5. Loudness, last.

Clean into new files in `work/`, and point `beats.json` at them. Originals stay.

## A clear voice

```bash
ffmpeg -i in.wav -af "highpass=f=80,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1:g=2,deesser=i=0.3,acompressor=threshold=-18dB:ratio=3:attack=8:release=120:makeup=2" out.wav
```

Low cut, a little less boxiness at 250 Hz, a little more clarity at 3.5 kHz, softer S, steadier level. For very uneven speakers, `dynaudnorm=f=250:g=15` first. Each step a little; three gentle steps beat one hard one.

## Room for each

Take 2 to 4 dB out of the music between 1 and 4 kHz where speech lives:

```bash
ffmpeg -i in.wav -af "equalizer=f=2200:t=q:w=0.8:g=-3" out.wav
```

Keep voice, kick and bass in the middle. Spread music and air to the sides. Check in mono, since many phones are:

```bash
ffmpeg -i in.wav -ac 1 out.wav
```

## Reading the numbers

| Number | Means | Aim |
| --- | --- | --- |
| LUFS, integrated | How loud the whole is | The target of the platform |
| LRA | Difference between quiet and loud parts | 4 to 8 for social, up to 15 for film |
| True peak, dBTP | Highest point after conversion | -1 or lower |

A short film with much silence measures quieter than it feels, since very quiet parts are left out of the count.

Level of the voice against the music: at least 10 dB apart while someone speaks. Measure each part alone over the same seconds:

```bash
ffmpeg -ss 1 -t 2 -i in.wav -af volumedetect -f null -
```

## What `studio mix` does

Each file is placed by sample from its frame. The voice controls a compressor on the music: down within 15 ms, back within about half a second. A larger `--duck` pushes harder; 0 turns it off. All parts are added without changing their levels, then the loudness is measured and set by one steady change. If the peaks do not allow that, `loudnorm` limits them. The result is 48 kHz, 24 bit, exactly as long as the film.

When music pumps between words, lower `--duck` and lower the music's `gain` instead.

## Common faults

| Someone says | Try |
| --- | --- |
| "I can't understand it" | Music 3 dB lower; less at 2 kHz; slower text |
| "It's tiring" | Less at 3 to 6 kHz; more silence |
| "It sounds cheap" | Fewer effects, better ones; remove the whooshes |
| "The hit is late" | Move it 1 or 2 frames earlier; check for silence at the start of the file |
| "It's quiet on my phone" | Bass carries the loudness: give the hit a middle part |
| "The end is cut off" | Longer hold on the last picture; `fade` in `music` |
