---
name: social-create
description: Writes social media posts, threads, carousels, captions and short video scripts for Instagram, TikTok, YouTube, LinkedIn, X, Threads, Bluesky, Facebook, each fitted to its place. Use when someone asks for a post, tweet, thread, carousel, hook, caption text or hashtags, or wants an article or video turned into posts. Not for burned-in subtitles.
---

# Write for social media

A good post has one point, comes from something real, and sounds like the person whose name is on it.

## Before writing

1. **The material.** What happened, what was measured, what do they know that others do not? Read the source they gave. If there is nothing specific in it, ask one question: "What surprised you?" or "What do people get wrong about this?" Never invent a story, number, customer or quote.
2. **The voice.** Read five to ten of their earlier posts. Note sentence length, favourite words, humour, how they open, what they never do. No earlier posts: ask for a message they wrote to a friend about this.
3. **The place.** Limits and habits are in [references/places.md](references/places.md).

## Write

- **First line.** Most people see only this. Say the most interesting true thing. Not a question that anyone would answer with yes, not "I am excited to announce".
- **One point.** If there are two, write two posts.
- **Things over claims.** "The oven broke at 4 a.m., and we baked 300 loaves in the pizza place next door" over "we never let customers down".
- **The end.** Stop when the point is made. Ask for something only if there is one clear thing to do.
- **Short lines, but not one sentence for each paragraph** all the way down.
- **Hash tags**: none to three, only ones people search for.
- **Links**: where they work. In Instagram texts they do not. On X a post with a link costs more through the API.

Give two or three versions that differ in idea, not in wording, and say which one you would take and why. For a single small request give one.

## Forms

- **Thread**: the first post stands alone and promises something exact. Each part holds one step. No "1/12" if the network shows the order.
- **Carousel**: first picture says the point in under ten words. One idea for each picture, words large enough for a phone, the last picture has what to do next. Write out the text of each picture plus its alt text.
- **Short video**: write what is seen and what is said, in two columns. The first two seconds show the result or the problem. For the film itself use the `video-studio` plugin, if it is installed.
- **From a long piece**: list every claim that stands alone, choose the strongest three to five, write each new for its place, and check each against the source.

## Check before you hand it over

1. Would the person say this out loud?
2. Is each fact in the material? Is each number right, with its unit and date?
3. Could a rival post the same? Then it needs a detail.
4. Is there a picture? Then write alt text: what it shows, in a sentence.
5. Is it advertising, a gift or a partner? Then it is marked, at the start.
6. Were pictures, voices or film made with AI? Networks ask for a label if they look real. Set `ai_media`.
7. Does it name or show a person? Then they agreed.

Take out words that make writing sound like a machine: "game-changer", "dive in", "unlock", "in today's world", "it's not X, it's Y", three adjectives in a row, an emoji for each line.

To post it, go on with `social-publish`. Writing a post is not permission to publish it.
