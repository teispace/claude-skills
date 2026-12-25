# Recording screens

## Contents

- [Before recording](#before-recording)
- [Web pages with Playwright](#web-pages-with-playwright)
- [Stills that move](#stills-that-move)
- [Phones](#phones)
- [The whole desktop](#the-whole-desktop)
- [Afterwards](#afterwards)

## Before recording

- A test account with believable, invented data. No real names, addresses, messages, balances or keys, not even for a moment.
- Notifications off. Clean browser profile. Language and time zone of the audience.
- Write the path first: every click, and why. Three clicks are a demo; twelve are a manual.
- Permission, if the product belongs to someone else.

## Web pages with Playwright

A script gives the same result each time. This takes sharp stills at every step:

```js
import { chromium } from 'playwright';

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 3, colorScheme: 'light', locale: 'en-GB' });
await page.goto(process.env.APP_URL);
await page.addStyleTag({ content: '*, *::before { caret-color: transparent !important }' });
let n = 0;
const shot = (name) => page.screenshot({ path: `assets/screens/${String(n++).padStart(2, '0')}-${name}.png`, animations: 'disabled' });
await shot('start');
await page.getByRole('button', { name: 'New order' }).click();
await page.getByRole('dialog').waitFor();
await shot('dialog');
console.log(await page.getByRole('button', { name: 'Save' }).boundingBox());
await browser.close();
```

- Wait for things, not for seconds.
- The printed boxes tell the camera in `video-motion` where to go.
- `omitBackground: true` and a locator's own `screenshot` cut single parts out.
- `recordVideo` is convenient, but its picture is compressed and its rate uneven. Use it for looks only.

## Stills that move

Usually better than a recording: sharp at any zoom, exact timing, small files. Take the state before and after each click. In `video-motion`, move the camera, press the button, and let the new part arrive the way the product does it. Do not add effects that the product does not have.

Record real video when the movement itself is the point: scrolling lists, maps, drawing, games.

## Phones

- **iPhone simulator:** `xcrun simctl status_bar booted override --time 9:41 --batteryState charged --batteryLevel 100 --cellularBars 4`, then `xcrun simctl io booted screenshot screen.png` or `recordVideo --codec h264 clip.mp4`. Stop with Ctrl+C. Clear the bar afterwards.
- **Android:** `adb exec-out screencap -p > screen.png`, and `adb shell screenrecord --bit-rate 20000000 /sdcard/clip.mp4`, at most three minutes a clip. Demo mode cleans the status bar.
- **A real phone:** its own recorder. Turn on Do Not Disturb first.

## The whole desktop

OBS, or the system's recorder (Cmd+Shift+5 on macOS, Win+G on Windows). With ffmpeg the input is `avfoundation` on macOS, `gdigrab` or `ddagrab` on Windows, `x11grab` on Linux with X11. The system will ask for permission, and only the person can give it. Record at 60 fps when the pointer matters.

## Afterwards

Recorders write uneven frame rates. Bring the clip to a fixed one before cutting:

```bash
ffmpeg -i in.mp4 -vf "fps=60" -c:v libx264 -crf 12 -preset fast -c:a pcm_s16le out.mov
```

Look through every second for private data. Check the corners, the tabs and the notifications.
