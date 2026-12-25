# Craft

## Contents

- [Signs that nobody decided](#signs-that-nobody-decided)
- [Type](#type)
- [Space and layout](#space-and-layout)
- [Colour](#colour)
- [Forms](#forms)
- [Tables and lists](#tables-and-lists)
- [Phones](#phones)

## Signs that nobody decided

None is wrong in itself. Several together, without a reason, look like every other page.

- Purple to blue across the top, and on the button, and in the headline
- Headline in the middle, small label above it, two buttons below, three cards after that
- Every part in a rounded box with a thin line and a shadow
- An icon in a coloured square on each card
- The same font as everywhere, at the same weights, because nobody chose
- Glass, glow and floating shapes that mean nothing
- Everything fades in while scrolling
- Emoji as icons
- Big numbers without a source: "10x", "99.9%"
- Cream ground with serif and terracotta, or black with acid green, for any subject at all

## Type

- Body at 16 px or more, line height 1.4 to 1.6, 45 to 75 letters in a line. Large type closer: 1.0 to 1.2.
- Few sizes, clearly apart. Weight and colour can do what a new size would.
- Numbers in tables with `font-variant-numeric: tabular-nums`.
- `text-wrap: balance` for headings, `pretty` for text.
- Devanagari, Arabic, Thai and others need more line height, and no letter spacing. Do not force capitals where the script has none.
- Load only used weights, as woff2, with a fallback of similar width.

## Space and layout

- Steps of 4 or 8 px. What belongs together is closer than what does not: this replaces most lines and boxes.
- Equal gaps everywhere look dead. Give the important part air, and pack the rest.
- Padding inside is not larger than the gap outside.
- Use grid for areas and flex for rows. `gap` and not margins.
- Line things up by eye: round shapes and arrows need a small shift.
- A box within a box within a box: take one away.

## Colour

- Roles, not names: `--ground`, `--ink`, `--accent`, `--danger`.
- Text at least 4.5 to 1 against its ground, large text and parts of controls 3 to 1 ([WCAG 2.2](https://www.w3.org/TR/WCAG22/)).
- Never colour alone: add a word or a sign.
- Grey text on colour looks dirty. Mix it from the ground colour.
- Dark is a design of its own: raised surfaces are lighter, colours calmer, pure white on pure black glares.
- `oklch()` gives even steps.

## Forms

- Label above the field, always seen. The placeholder is an example, not a label.
- Ask only for what is needed now. One column.
- Right `type`, `inputmode`, `autocomplete`. Pasting is allowed.
- Say what is wrong at the field, when it is left, and how to put it right. Keep what was typed.
- Button says what happens: "Send order". While it works, it says so, and a second press does nothing.
- What cannot be undone: better an undo than a question. If a question, name the thing.

## Tables and lists

Text left, numbers right, heads as their column. Head stays while scrolling. Lines or stripes, not both. On a phone: the two important columns, the rest on tap. Search, sorting and filters stay in the address. More than about a hundred rows: pages, or only draw what is seen.

## Phones

Targets of 44 px with a gap. Main action within the thumb's reach. No meaning only on hover. `100dvh`, not `100vh`. `env(safe-area-inset-bottom)`. Fields at 16 px, or iOS zooms in. In apps follow the platform: Apple's and Google's own controls behave as people expect.
