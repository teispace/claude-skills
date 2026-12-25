"""Sound effects made from arithmetic, so there is no licence to clear. The same seed gives the same sound."""

import argparse
import array
import math
import random
import wave
from pathlib import Path

from .core import StudioError, say
from .licences import record

RATE = 48000


def noise(rng):
    return rng.uniform(-1, 1)


def click(n, rng, t, d):
    return (math.sin(2 * math.pi * 2100 * t) * 0.6 + noise(rng) * 0.4) * math.exp(-t * 260)


def tick(n, rng, t, d):
    return math.sin(2 * math.pi * 3400 * t) * math.exp(-t * 420)


def pop(n, rng, t, d):
    return math.sin(2 * math.pi * (320 * t + 900 * t * t)) * math.exp(-t * 38)


def thud(n, rng, t, d):
    phase = 2 * math.pi * (46 * t + 74 * (1 - math.exp(-t * 28)) / 28)
    return math.sin(phase) * math.exp(-t * 9) + noise(rng) * 0.25 * math.exp(-t * 170)


def bell(n, rng, t, d):
    return sum(g * math.sin(2 * math.pi * 880 * r * t) * math.exp(-t * k)
               for r, g, k in ((1, .5, 3), (2.01, .25, 4.5), (2.99, .15, 6), (4.17, .08, 9)))


KINDS = {"click": (click, 0.05), "tick": (tick, 0.03), "pop": (pop, 0.14), "thud": (thud, 0.7), "bell": (bell, 1.6),
         "whoosh": (None, 0.5), "riser": (None, 2.0), "typing": (None, 1.5), "rhythm": (None, 16.0)}


def swept_noise(d, rng, low, high, shape):
    """Noise through a filter whose tone moves from low to high and back, or only up."""
    out, band, lo = [], 0.0, 0.0
    n = int(d * RATE)
    for i in range(n):
        p = i / n
        f = low + (high - low) * (math.sin(math.pi * p) if shape == "arc" else p ** 2)
        k = 2 * math.sin(math.pi * min(f, RATE / 7) / RATE)
        lo += k * band
        band += k * (noise(rng) - lo - 0.5 * band)
        env = math.sin(math.pi * p) ** 2 if shape == "arc" else p ** 2 * min(1, (1 - p) * 60)
        out.append(band * env)
    return out


def plain(fn, d, rng):
    return [fn(i, rng, i / RATE, d) for i in range(int(d * RATE))]


def put(mix, sound, at, gain):
    start = int(at * RATE)
    for i, s in enumerate(sound):
        if start + i < len(mix):
            mix[start + i] += s * gain


def rhythm(d, bpm, rng):
    """A bare placeholder: a low hit on each beat, a tick between, a soft chord every bar."""
    mix, beat = [0.0] * int(d * RATE), 60 / bpm
    kick, hat = plain(thud, 0.35, rng), plain(tick, 0.03, rng)
    chords = ((220, 277.2, 329.6), (174.6, 220, 261.6), (146.8, 220, 293.7), (164.8, 207.7, 246.9))
    for b in range(int(d / beat) + 1):
        put(mix, kick, b * beat, 0.7)
        put(mix, hat, (b + 0.5) * beat, 0.25)
        if b % 4 == 0:
            notes, long = chords[b // 4 % 4], beat * 4
            pad = [sum(math.sin(2 * math.pi * f * i / RATE) for f in notes) / 3 * math.sin(math.pi * i / (long * RATE)) for i in range(int(long * RATE))]
            put(mix, pad, b * beat, 0.3)
    return mix


def make(kind, seconds=None, bpm=120, seed=1):
    fn, default = KINDS[kind]
    d, rng = seconds or default, random.Random(seed)
    if kind == "whoosh":
        data = swept_noise(d, rng, 200, 3200, "arc")
    elif kind == "riser":
        data = swept_noise(d, rng, 200, 6000, "up")
    elif kind == "rhythm":
        data = rhythm(d, bpm, rng)
    elif kind == "typing":
        data, at = [0.0] * int(d * RATE), 0.0
        while at < d - 0.06:
            put(data, plain(click, 0.05, rng), at, rng.uniform(0.5, 1))
            at += rng.uniform(0.06, 0.16)
    else:
        data = plain(fn, d, rng)
    fade = min(240, len(data) // 4)
    for i in range(fade):
        data[-1 - i] *= i / fade
    top = max(map(abs, data), default=0) or 1
    return [x / top * 0.7 for x in data]  # peaks at about -3 dB


def save(data, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = array.array("h", (int(max(-1, min(1, x)) * 32767) for x in data for _ in range(2)))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(pcm.tobytes())


def main(_, argv):
    a = argparse.ArgumentParser(prog="studio.py fx", description="Make simple sound effects and a placeholder rhythm. "
                                "`rhythm` is for timing a cut, not for a finished film.")
    a.add_argument("kind", choices=[*KINDS, "all"])
    a.add_argument("-o", "--out", required=True, help="a .wav file, or a folder for `all`")
    a.add_argument("--seconds", type=float)
    a.add_argument("--bpm", type=float, default=120, help="for rhythm")
    a.add_argument("--seed", type=int, default=1, help="another number gives another version")
    o = a.parse_args(argv)
    if o.seconds is not None and not 0.01 <= o.seconds <= 600:
        raise StudioError("--seconds must be between 0.01 and 600.")
    for kind in ([k for k in KINDS if k != "rhythm"] if o.kind == "all" else [o.kind]):
        path = Path(o.out) / f"{kind}.wav" if o.kind == "all" else Path(o.out)
        save(make(kind, o.seconds, o.bpm, o.seed), path)
        record(path, kind="sound", made_by="video-studio fx", source="own work, made by arithmetic", licence="own work", may_use_commercially="yes",
               notes=f"{kind}, seed {o.seed}")
        say(path)
