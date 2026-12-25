# Speed

Measure, change one thing, measure again. Numbers for good are from [web.dev](https://web.dev/articles/vitals).

## Largest part late (LCP over 2.5 s)

| Look at | Repair |
| --- | --- |
| First byte over 0.8 s | Cache at the edge, slow query, fewer redirects |
| The main picture is found late | In the HTML, not in CSS or script. `fetchpriority="high"`, never `loading="lazy"` |
| The picture is large | AVIF or WebP, `srcset` and `sizes` for the shown size |
| CSS or script blocks | `defer`, take out unused parts, load other domains later |
| Text waits for the font | `font-display: swap`, own server, only needed letters |
| All content comes by script | Render on the server or ahead of time |

## Slow answer (INP over 200 ms)

Record in the performance panel and look for tasks over 50 ms. Usual: too much script at the start, a filter that draws a thousand rows for each letter, foreign scripts for chat and tracking. Break work up, draw only what is seen, move calculations to a worker, throw out what nobody needs.

## Things jump (CLS over 0.1)

`width` and `height` on pictures and films. Room kept for adverts, banners and late parts. Fallback font of the same width: `size-adjust`. Move with `transform`, not `top`.

## Size

Look at what is loaded: `Coverage` in the browser, the bundler's report. One date library, one icon set, no whole package for one function. Compress with Brotli. Files with a hash in the name: cache for a year. HTML: check each time.

## Careful

A score of 100 on a fast laptop says little. Do not remove something people need for a number. State device, network, and number of runs with each result.
