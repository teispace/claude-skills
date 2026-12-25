#!/usr/bin/env python3
"""Contrast between two colours, by the formula of WCAG 2.

  contrast.py "#1c2b33 on #f6f1e7" "rgb(180, 71, 31) on white"

A colour with transparency is laid over its ground first. Ends with 1 if a pair is below 4.5 to 1.
"""

import re
import sys

NAMES = {"white": (255, 255, 255, 1), "black": (0, 0, 0, 1)}


def colour(text):
    t = text.strip().lower()
    if t in NAMES:
        return NAMES[t]
    if re.fullmatch(r"#?([0-9a-f]{3,4}|[0-9a-f]{6}|[0-9a-f]{8})", t):
        h = t.lstrip("#")
        h = "".join(c * 2 for c in h) if len(h) < 6 else h
        return (*(int(h[i:i + 2], 16) for i in (0, 2, 4)), int(h[6:8] or "ff", 16) / 255)
    found = re.fullmatch(r"rgba?\(\s*(\d+)[\s,]+(\d+)[\s,]+(\d+)(?:\s*[,/]\s*([\d.]+)(%?))?\s*\)", t)
    if found:
        return (*(min(255, int(found[i])) for i in (1, 2, 3)), float(found[4] or 1) / (100 if found[5] else 1))
    raise SystemExit(f"Error: '{text}' is not a colour this tool reads. Use #rrggbb or rgb(r, g, b).")


def light(rgb):
    parts = [c / 255 for c in rgb]
    r, g, b = (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in parts)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(front, back):
    *f, alpha = front
    f = [a * alpha + b * (1 - alpha) for a, b in zip(f, back)]
    a, b = sorted((light(f), light(back[:3])), reverse=True)
    return (a + 0.05) / (b + 0.05)


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return 0 if len(sys.argv) > 1 else 2
    low = 0
    for pair in sys.argv[1:]:
        front, middle, back = pair.partition(" on ")
        if not middle:
            raise SystemExit(f"Error: write the pair as 'text on ground', not '{pair}'.")
        r = ratio(colour(front), colour(back))
        cut = int(r * 100) / 100  # never round up to a pass
        says = "all text (AAA)" if r >= 7 else "all text (AA)" if r >= 4.5 else "only large text and parts of controls" if r >= 3 else "nothing that has to be read"
        print(f"{pair}: {cut:.2f} to 1, enough for {says}")
        low += r < 4.5
    return 1 if low else 0


if __name__ == "__main__":
    sys.exit(main())
