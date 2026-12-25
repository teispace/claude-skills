---
name: interface-design
description: Designs and builds web and app interfaces with a character of their own - type, colour, layout, spacing, states, motion, light and dark - from the subject and its users. Use when someone wants a page, app screen, component, theme or design system made or redesigned, or says it looks generic, dated or like AI made it. Not for finding technical faults in a finished page.
---

# Design an interface

The page should look as if someone made it for this subject. That needs decisions before code.

## 1. Understand

Who uses it, where, in what mood, and what must they get done? What is there already: brand, components, tokens, neighbouring pages? **If a design system exists, use it**, and put your ideas into the arrangement. If not, collect the real content first: words, pictures, data. Design with "Lorem ipsum" falls apart when the real text arrives.

## 2. Decide

Write five lines and show them, if the work is larger than one component:

- **Thought**: one sentence, from the subject itself. A tide table, a stamp album, a workshop drawer. Not "modern and clean".
- **Type**: which faces for what, and why. Check that they have the letters of all languages needed, and the licence.
- **Colour**: ground, ink, one accent with a job, colours for states. As roles, in light and dark.
- **Layout**: what is seen first, second, third. Where is it dense, where empty?
- **One thing people will remember**, and everything else stays quiet.

Test: would the same five lines come out for a rival, or for any start-up? Then decide again. Signs of a design nobody decided on are in [references/craft.md](references/craft.md), with sizes, spacing and states.

For a new look, offer two or three directions that differ in their thought, each as one real screen part. Pick the one you would take. Do not take over another company's look; learn why it works.

## 3. Build

- Real HTML: `button` for doing, `a` for going, labels on fields, headings in order.
- All values from tokens. A value that occurs once is suspicious.
- Narrow screen first, then where the content asks for a break. Long words, empty lists, a thousand entries, a name with forty letters, text at double size.
- **Every state**: normal, hover, focus, pressed, off, loading, empty, error, done. Empty and error are screens too.
- Motion explains where something came from or went. 100 to 300 milliseconds for small things, only `transform` and `opacity` where possible, and quiet when `prefers-reduced-motion` asks.
- Pictures with fixed proportions, so nothing jumps. No picture that says nothing.
- No invented numbers, customers or quotes to fill a space.

Check colour pairs:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/contrast.py" "#1c2b33 on #f6f1e7" "#b4471f on #f6f1e7"
```

## 4. Look

Open it in a browser and take pictures: 375 and 1440 wide, light and dark, with long and with missing content. **Judge the picture, not the code.** Squint: is the first thing the right thing? Do edges line up? Does something sit too tight or too loose? What could go? Improve, and look again. Two rounds at least. If you cannot take pictures, say so.

For keyboard, reader and speed go on with `web-check`.

## 5. Hand over

Pictures, how to open it, the five decisions, what is missing: pictures to make, words to confirm, licence of fonts. If the person says "make it nicer", ask for one page they like and one they do not, and what in it.
