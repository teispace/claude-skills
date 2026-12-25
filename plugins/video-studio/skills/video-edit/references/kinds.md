# Kinds of edits

## Contents

- [Someone talking](#someone-talking)
- [Choosing between takes](#choosing-between-takes)
- [Podcast and interview](#podcast-and-interview)
- [Shorts, reels and clips](#shorts-reels-and-clips)
- [Framing for tall](#framing-for-tall)
- [Events and montage](#events-and-montage)
- [Adverts and brand edits](#adverts-and-brand-edits)
- [Product, food, property](#product-food-property)
- [Vlog and travel](#vlog-and-travel)
- [Music video and dance](#music-video-and-dance)
- [Sport and games](#sport-and-games)
- [Lessons and screen recordings](#lessons-and-screen-recordings)
- [Two cameras or a separate microphone](#two-cameras-or-a-separate-microphone)

## Someone talking

1. Transcript with word times.
2. Mark repeats, false starts and side talk in the text. Keep the last good version of each sentence, usually but not always the last take.
3. Turn the words you keep into a cut list: `in` = start of the first word minus 0.08 s, `out` = end of the last plus 0.15 s.
4. Assemble, and look at the joins.
5. Cover the joins that jump: a cutaway, a change of size (1.0 and 1.2 in turn, not random), a title, or a hand.
6. Then captions, light music, loudness.

First sentence: is it the most interesting one? If a better one comes later, consider starting there, and say so.

## Choosing between takes

Judge by: complete, clear, energy, eyes in the camera, no noise. From the transcript you can judge the first two. For the rest look at stills at three points of each take (`studio sheet --at`), and ask the person when two are close. Say which you chose and where the other one is.

## Podcast and interview

- Fix the sound of each voice before cutting (`video-sound`).
- Show who is speaking, and sometimes who is listening. A reaction says more than another face talking.
- Do not switch on each "yes". Wait until someone has spoken for more than a second and a half.
- An answer must be clear without the question. If it is not, keep a short form of the question as text.

## Shorts, reels and clips

Find moments that have all three:

1. **Complete.** One thought with its own start and end. Someone who knows nothing about the show understands it.
2. **A turn.** A surprise, a disagreement, a number, a laugh, an answer nobody expected.
3. **A strong first line.** It can be moved to the start from later in the same thought, if the meaning stays.

Read the whole transcript and list candidates with times, the first line, the reason, and what is missing. Rank them. Offer five rather than thirty. Loudness and laughter in the sound help to find moments, but do not decide.

Length follows the thought, usually 20 to 60 s. Shorts on YouTube may be up to three minutes; those over one minute with claimed music are blocked. Cut the greeting. End on the last strong word, not on "so yeah". A loop is nice when the end leads into the start.

On screen: face in the upper middle, captions below it and above the app's buttons (`studio safe`), a title only if the first line does not explain itself.

Each short is watched fresh. Start each from the transcript again, not from the one before.

## Framing for tall

- One person: `x` in the cut list places the crop. Take stills through the clip; if the head moves out of a third of the frame, split the clip and give each part its own `x`.
- Two people: cut between two crops, or stack them, each half of the height.
- Slides or screens: the screen above at full width, the speaker below. Never crop text.
- Wide pictures that need their width: `"fit": "pad"` with a designed ground. A blurred copy behind is the last choice.

Automatic face tracking helps with long clips. Smooth it, and hold it still while the head moves only a little; a crop that follows every nod makes people seasick.

## Events and montage

1. Choose with your eyes: faces, hands, movement, light. Reject anything that needs explaining.
2. Put the five best aside: first, last, and three peaks.
3. Cut to the music's sections, then its beats. Vary: four quick, one long.
4. Match across cuts: direction, shape, colour.
5. Keep real sound: a door, a laugh, applause. Let it break through the music two or three times.
6. Slow motion only for footage shot at a high frame rate.

## Adverts and brand edits

1. One promise. Write it down; cut whatever does not serve it.
2. The first second shows the product, a face or a problem. The brand is recognisable by the third second without a logo, by colour, type or sound.
3. Cut 30 s first, then 15, then 6. The short ones are new edits with one idea each, not faster versions.
4. Make three different openings for the same body if they want to test. Name files by what differs.
5. Every claim, price and date has its proof and an end date. Paid partnerships and actors as customers are labelled.
6. A brand kit in `brand/`: logo files, colours, fonts, lower third, end card, sound. Use those, exactly.

## Product, food, property

- Detail, use, whole. Hands give scale.
- Match colour to the real thing; a buyer will compare.
- Property: in walking order, true lens, real daylight, no removed power lines.
- Food: steam, cut, pour, bite. Two seconds each.

## Vlog and travel

- A question in the first ten seconds that the end answers.
- Talking parts carry it; everything else covers them. Keep place sound under both.
- Skip the journey unless something happened on it.

## Music video and dance

- Cut on the phrase, the bar, then the beat. `studio study song-film.mp4` measures the tempo.
- Playback: sync each take to the song with `studio sync song.wav take-1.mp4 take-2.mp4`, then change take like a camera.
- Dance needs whole bodies and long shots. Cut on an accent, and never hide a step.

## Sport and games

- The moment, then again slower, then the reaction. Leave the score visible.
- Slow motion needs 100 frames a second or more from the camera.
- Broadcast pictures of matches belong to someone, also ten seconds of them.

## Lessons and screen recordings

- The result first, 5 to 10 s.
- Cut waiting and loading. For typing, speed 2 with the sound muted, or cut.
- Zoom before the click, not after.
- A chapter every one to three minutes; write the list for the description.
- Say what goes wrong for most people, and show it.
- Voice recorded afterwards is usually shorter and clearer than live.

## Two cameras or a separate microphone

`studio sync recorder.wav cam-a.mp4 cam-b.mp4 -o cut.json` lines them up by their sound; see [cut-list.md](cut-list.md). When a camera has no usable sound, use a clap: the frame where the hands meet and the spike in the sound. To see a waveform:

```bash
ffmpeg -i in.mp4 -filter_complex "[0:a]showwavespic=s=1800x300[v]" -map "[v]" -frames:v 1 wave.png
```

Check at the end as well as at the start. Over an hour, recorders drift by some frames; `sync` writes that into `rate`.
