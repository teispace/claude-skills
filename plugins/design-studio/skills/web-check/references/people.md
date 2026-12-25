# Usable by everyone

The measure is [WCAG 2.2](https://www.w3.org/TR/WCAG22/), level AA. Laws in many countries ask for it. How a menu, tab or dialog has to behave is in the [ARIA patterns](https://www.w3.org/WAI/ARIA/apg/patterns/).

| Fault | WCAG | Repair |
| --- | --- | --- |
| Clickable `div` | 2.1.1, 4.1.2 | `<button type="button">` |
| Icon button without a name | 4.1.2 | `aria-label`, or hidden text |
| Field without a label | 1.3.1, 3.3.2 | `<label for>` |
| Error only in red | 1.4.1, 3.3.1 | Text at the field, tied with `aria-describedby`; `aria-invalid` |
| Focus not seen | 2.4.7 | Never `outline: none` without something better on `:focus-visible` |
| Focus hidden under a fixed bar | 2.4.11 | `scroll-padding` |
| Text contrast under 4.5 to 1; large under 3 to 1 | 1.4.3 | Darker or lighter |
| Edge of field or icon under 3 to 1 | 1.4.11 | The same |
| Picture without `alt` | 1.1.1 | What it says here. Only decoration: `alt=""` |
| Dialog lets focus out | 2.4.3 | `<dialog>` with `showModal()`; back to the button after |
| New content is not announced | 4.1.3 | `role="status"`, for errors `role="alert"` |
| Sideways scrolling at 320 px | 1.4.10 | Flexible widths |
| Target under 24 by 24 px | 2.5.8 | Larger, or more gap |
| Only by dragging | 2.5.7 | Buttons as well |
| Page without title or `lang` | 2.4.2, 3.1.1 | Add |
| No way past the menu | 2.4.1 | Skip link, `main` |
| Film without captions | 1.2.2 | Captions, checked by a person |
| Moves by itself for over 5 s | 2.2.2 | Pause button |
| Sign-in needs remembering or a puzzle | 3.3.8 | Allow paste and password managers |

## ARIA

First rule: use the HTML element that does it already. ARIA changes what is said, never what happens: `role="button"` does not make Enter work. A wrong role is worse than none. `aria-hidden` never on something that can have focus.

## Quick keyboard test

Tab from the top to the end, Shift and Tab back. Open the menu, choose, leave with Escape. Fill in the form with mistakes, send, find the mistake. Open the dialog and close it. Write down where you got lost.
