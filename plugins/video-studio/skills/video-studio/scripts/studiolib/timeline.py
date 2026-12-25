"""The cut list as a timeline: which frame of which file is on screen, and which sound is under it.

All arithmetic is in whole frames and exact fractions, so hours of film stay in step at 23.976 or 29.97 too.
"""

from fractions import Fraction
from pathlib import Path

from .core import IMAGE_EXT, StudioError, probe, read_json

PART = 60  # longest piece made in one go, in seconds: a stopped job loses at most this much
NTSC = {24, 30, 48, 60, 120}


def rate_of(value):
    """A frame rate as an exact fraction. 29.97 means 30000/1001."""
    if isinstance(value, str) and "/" in value:
        rate = Fraction(value)
    else:
        number = float(value)
        near = round(number * 1.001)
        rate = Fraction(near * 1000, 1001) if near in NTSC and abs(number - near / 1.001) < 0.005 else Fraction(number).limit_denominator(1000)
    if not 1 <= rate <= 240:
        raise StudioError(f"{value} is not a usable frame rate.")
    return rate


def rate_text(rate):
    return str(rate.numerator) if rate.denominator == 1 else f"{rate.numerator}/{rate.denominator}"


class Plan:
    """A cut list that has been read, checked and laid out."""

    def __init__(self, path):
        self.path = Path(path)
        self.folder = self.path.resolve().parent
        self.data = read_json(path)
        self.probes = {}
        self.sources = self.data.get("sources") or {}
        clips = self.data.get("clips")
        if not clips:
            raise StudioError("The cut list has no clips.")
        self.clips = [self.item(c, f"Clip {i}") for i, c in enumerate(clips, 1)]
        first = next((self.info(c)["video"] for c in self.clips if c["path"] and not c["still"] and self.info(c)["video"]), None) or {}
        self.fps = rate_of(self.data.get("fps") or first.get("rate") or 30)
        self.width = int(self.data.get("width") or first.get("width") or 1920) // 2 * 2
        self.height = int(self.data.get("height") or first.get("height") or 1080) // 2 * 2
        at = 0
        for c in self.clips:
            c["frames"] = max(1, round((c["out"] - c["in"]) / c["speed"] * self.fps))
            c["start"], at = at, at + c["frames"]
        self.frames = at
        self.cover = self.placed("cover")
        self.over = self.placed("overlay")
        self.sounds = self.placed("sounds")
        self.check_dissolves()

    def find(self, name):
        p = Path(name)
        p = p if p.is_absolute() else self.folder / p
        if "%" not in p.name and not p.is_file():
            raise StudioError(f"{name} was not found beside the cut list.")
        return p

    def item(self, clip, name):
        """One line of the list with numbers as fractions, its file found and its values checked."""
        c = dict(clip)
        c["name"] = name
        if "source" in c:
            if c["source"] not in self.sources:
                raise StudioError(f"{name}: there is no source '{c['source']}'.")
            c["file"] = self.sources[c["source"]]["file"]
        if "colour" in c:
            c["path"] = None
        elif "file" in c:
            c["path"] = self.find(c["file"])
        else:
            raise StudioError(f"{name} needs file, in and out.")
        c["still"] = c["path"] is None or (c["path"].suffix.lower() in IMAGE_EXT and "%" not in c["path"].name)
        if c["still"]:
            c.setdefault("in", 0)
        if "in" not in c or "out" not in c:
            raise StudioError(f"{name} needs file, in and out.")
        for k, default in (("in", 0), ("out", 0), ("speed", 1), ("lead", 0), ("dissolve", 0), ("fade_in", 0), ("fade_out", 0)):
            c[k] = Fraction(str(c.get(k, default)))
        # Times of a synced source count on the shared clock; the file has its own.
        c["shift"] = self.clock(c["source"], c["in"]) - c["in"] if "source" in c else Fraction(0)
        if not 0 <= c["in"] < c["out"]:
            raise StudioError(f"{name}: in ({float(c['in']):g}) must be before out ({float(c['out']):g}).")
        if not Fraction(1, 10) <= c["speed"] <= 20:
            raise StudioError(f"{name}: speed must be between 0.1 and 20.")
        if not c["still"] and "%" not in c["path"].name:
            length = self.info(c)["duration"] or 0
            if c["in"] + c["shift"] < 0:
                raise StudioError(f"{name}: {c['file']} was not running yet at {float(c['in']):.2f}.")
            if c["out"] + c["shift"] > length + 0.05:
                raise StudioError(f"{c['file']} is {length:.2f} s long; {name.lower()} asks for {float(c['out'] + c['shift']):.2f}.")
        return c

    def clock(self, source, t):
        s = self.sources[source]
        return Fraction(str(s.get("offset", 0))) + Fraction(t) * Fraction(str(s.get("rate", 1)))

    def info(self, clip):
        key = str(clip["path"])
        if key not in self.probes:
            self.probes[key] = probe(clip["path"])
        return self.probes[key]

    def placed(self, track):
        """Things laid over the film. `at` is in seconds of the film."""
        items = []
        for i, c in enumerate(self.data.get(track) or [], 1):
            name = f"{track} {i}"
            if "at" not in c:
                raise StudioError(f"{name} needs `at`, its start in the film in seconds.")
            if "out" not in c and "file" in c and "%" not in c["file"] and Path(c["file"]).suffix.lower() not in IMAGE_EXT:
                c = {**c, "out": self.info({"path": self.find(c["file"])})["duration"]}
            c = self.item({"in": 0, **c}, name)
            c["start"] = round(Fraction(str(c["at"])) * self.fps)
            c["frames"] = max(1, round((c["out"] - c["in"]) / c["speed"] * self.fps))
            if not 0 <= c["start"] < self.frames:
                raise StudioError(f"{name} starts outside the film, which is {float(self.frames / self.fps):.2f} s long.")
            c["frames"] = min(c["frames"], self.frames - c["start"])
            items.append(c)
        items.sort(key=lambda c: c["start"])
        if track == "cover":
            for a, b in zip(items, items[1:]):
                if a["start"] + a["frames"] > b["start"]:
                    raise StudioError(f"{a['name']} and {b['name']} are on screen at the same time. Use `overlay` for pictures over pictures.")
        return items

    def check_dissolves(self):
        self.joins, end = [], 0
        for a, b in zip(self.clips, self.clips[1:]):
            d = round(b["dissolve"] * self.fps)
            if not d:
                continue
            if b["lead"]:
                raise StudioError(f"{b['name']}: use dissolve or lead, not both.")
            start = b["start"] - d // 2
            if d < 2 or start < max(end, a["start"]) or start + d > b["start"] + b["frames"]:
                raise StudioError(f"{b['name']}: the dissolve is longer than the clips beside it allow.")
            end = start + d
            self.joins.append((start, d, a, b))
            self.reach(a, 0, start + d - a["start"])
            self.reach(b, start - b["start"], 0)

    def reach(self, c, first, last):
        """Is there film before and after the cut for a dissolve, or for sound that runs on?"""
        if c["still"] or "%" in c["path"].name:
            return
        before = c["in"] + c["shift"] + first / self.fps * c["speed"]
        after = c["in"] + c["shift"] + last / self.fps * c["speed"]
        if before < 0 or after > (self.info(c)["duration"] or 0) + 0.05:
            raise StudioError(f"{c['name']}: the file has no more material there for the overlap. Shorten the clip, the dissolve or the lead.")

    def pictures(self):
        """The film as pieces, one after another. Each is a clip or a dissolve, with what lies over it."""
        cuts, base = {0, self.frames}, []
        for start, d, a, b in self.joins:
            base.append((start, start + d, (a, b)))
        for c in self.cover:
            begin, end = c["start"], c["start"] + c["frames"]
            for s, d, _a, b in self.joins:
                if begin < s + d and end > s and not (begin <= s and end >= s + d):
                    raise StudioError(f"{c['name']} covers half of the dissolve into {b['name'].lower()}. Cover all of it or none.")
            base.append((begin, end, (c,)))
        for c in self.over:
            for edge in (c["start"], c["start"] + c["frames"]):
                if any(s < edge < s + d for s, d, _a, _b in self.joins):
                    raise StudioError(f"{c['name']} begins or ends inside a dissolve. Move one of them.")
                cuts.add(edge)
        for begin, end, _ in base:
            cuts |= {begin, end}
        cuts |= {c["start"] for c in self.clips}
        points, pieces, now = sorted(cuts), [], 0
        for begin, end in zip(points, points[1:]):
            what = next((w for s, e, w in reversed(base) if s <= begin < e), None)
            while now + 1 < len(self.clips) and self.clips[now + 1]["start"] <= begin:
                now += 1
            what = what or (self.clips[now],)
            step = end - begin if len(what) == 2 else max(1, int((5 if what[0].get("reverse") else PART) * self.fps))
            for at in range(begin, end, step):
                pieces.append({"clips": what, "at": at, "frames": min(step, end - at),
                               "over": [o for o in self.over if o["start"] <= at < o["start"] + o["frames"]]})
        return pieces

    def voices(self):
        """The sound of the clips, one after another: (first frame, end frame, one clip or two that blend)."""
        edges = [0]
        for a, b in zip(self.clips, self.clips[1:]):
            lead = round(b["lead"] * self.fps)
            edge = b["start"] - lead
            if edge <= edges[-1] or edge >= b["start"] + b["frames"]:
                raise StudioError(f"{b['name']}: the lead is longer than the clips beside it.")
            if lead > 0:
                self.reach(self.heard(b), -lead, 0)
            elif lead < 0:
                self.reach(self.heard(a), 0, a["frames"] - lead)
            edges.append(edge)
        edges.append(self.frames)
        joins = {id(b): (s, s + d) for s, d, _a, b in self.joins}
        parts = []
        for i, c in enumerate(self.clips):
            begin, end = edges[i], edges[i + 1]
            if id(c) in joins:
                s, e = joins[id(c)]
                parts.append((s, e, (self.clips[i - 1], c)))
                begin = e
            if i + 1 < len(self.clips) and id(self.clips[i + 1]) in joins:
                end = joins[id(self.clips[i + 1])][0]
            if end > begin:
                parts.append((begin, end, (c,)))
        return parts

    def heard(self, c):
        """The file a clip's sound comes from: its own, or the separate recorder all cameras share."""
        name = c.get("sound", self.data.get("sound"))
        if not name or "source" not in c:
            return c
        if name not in self.sources:
            raise StudioError(f"{c['name']}: there is no source '{name}' for the sound.")
        return {**c, "path": self.find(self.sources[name]["file"]), "file": self.sources[name]["file"], "shift": self.clock(name, c["in"]) - c["in"]}
