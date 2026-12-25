"""How each network counts letters, and where links, names and tags are."""

import re
import unicodedata

LINK = re.compile(r"https?://[^\s<>\"']*[^\s<>\"'.,;:!?)\]]")
TAG = re.compile(r"(?<![\w&/])#(\w*[^\W\d]\w*)")
NAME = re.compile(r"(?<![\w@/])@((?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,})")


def signs(text):
    """Letters as a person sees them: an emoji with skin colour or a family counts as one."""
    count, joined, flag = 0, False, False
    for ch in unicodedata.normalize("NFC", text):
        code = ord(ch)
        if ch == "\u200d":
            joined = True
            continue
        if unicodedata.category(ch) in ("Mn", "Me", "Mc") or 0xFE00 <= code <= 0xFE0F or 0x1F3FB <= code <= 0x1F3FF:
            continue
        if joined:
            joined = False
            continue
        if 0x1F1E6 <= code <= 0x1F1FF:
            flag = not flag
            if not flag:
                continue
        else:
            flag = False
        count += 1
    return count


def x_length(text):
    """X counts a link as 23 and most letters outside the Latin, Greek, Cyrillic, Arabic and Indic ranges as 2."""
    total = 23 * len(LINK.findall(text))
    rest = unicodedata.normalize("NFC", LINK.sub("", text))
    single = ((0, 4351), (8192, 8205), (8208, 8223), (8242, 8247))
    plain = "".join(c for c in rest if any(a <= ord(c) <= b for a, b in single) and c != "\u200d")
    others = "".join(c for c in rest if c not in plain or c == "\u200d")
    return total + len(plain) + 2 * signs(others)


def linkedin(text):
    """LinkedIn reads some signs as commands. They are written with a backslash; hash tags stay."""
    return re.sub(r"([\\|{}@\[\]()<>*_~])", r"\\\1", text)


def facets(text):
    """Bluesky wants links, tags and names marked with their place in bytes."""
    found = []

    def place(m):
        return {"byteStart": len(text[:m.start()].encode()), "byteEnd": len(text[:m.end()].encode())}

    for m in LINK.finditer(text):
        found.append({"index": place(m), "features": [{"$type": "app.bsky.richtext.facet#link", "uri": m[0]}]})
    for m in TAG.finditer(text):
        found.append({"index": place(m), "features": [{"$type": "app.bsky.richtext.facet#tag", "tag": m[1]}]})
    names = [(place(m), m[1]) for m in NAME.finditer(text)]
    return found, names
