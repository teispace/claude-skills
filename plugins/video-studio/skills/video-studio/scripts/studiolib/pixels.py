"""Raw frames in plain Python: contact sheets with times written on them, and palettes.

Many ffmpeg builds have no `drawtext`, so the digits are drawn here.
"""

from pathlib import Path

from .core import StudioError, clock, encode, ffmpeg, probe

# 5 x 7 dots, one string a row.
GLYPHS = {
    "0": "01110 10001 10011 10101 11001 10001 01110", "1": "00100 01100 00100 00100 00100 00100 01110",
    "2": "01110 10001 00001 00110 01000 10000 11111", "3": "11110 00001 00001 01110 00001 00001 11110",
    "4": "00010 00110 01010 10010 11111 00010 00010", "5": "11111 10000 11110 00001 00001 10001 01110",
    "6": "00110 01000 10000 11110 10001 10001 01110", "7": "11111 00001 00010 00100 01000 01000 01000",
    "8": "01110 10001 10001 01110 10001 10001 01110", "9": "01110 10001 10001 01111 00001 00010 01100",
    ":": "00000 00100 00100 00000 00100 00100 00000", ".": "00000 00000 00000 00000 00000 01100 01100",
    " ": "00000 00000 00000 00000 00000 00000 00000", "f": "00110 01000 11100 01000 01000 01000 01000",
}


def label(pixels, width, height, x, y, text, scale=2):
    """Writes text on RGB pixels: light dots on a dark box."""
    w, h = (len(text) * 6 + 1) * scale, 9 * scale
    for row in range(max(y, 0), min(y + h, height)):
        a, b = (row * width + x) * 3, (row * width + min(x + w, width)) * 3
        pixels[a:b] = b"\x10" * (b - a)
    for i, ch in enumerate(text):
        for r, bits in enumerate(GLYPHS.get(ch, GLYPHS[" "]).split()):
            for c, bit in enumerate(bits):
                if bit == "1":
                    px = x + (i * 6 + c + 1) * scale
                    for dy in range(scale):
                        row = y + (r + 1) * scale + dy
                        if row < height and px + scale <= width:
                            a = (row * width + px) * 3
                            pixels[a:a + scale * 3] = b"\xf5" * (scale * 3)


def grab(path, at, width, height):
    """One frame as RGB, fitted inside width x height with bars. The last frame when `at` is past the end."""
    fit = f"scale={width}:{height}:force_original_aspect_ratio=decrease:force_divisible_by=2,pad={width}:{height}:-1:-1:color=0x202020,setsar=1"
    for t in (max(at, 0), max(at - 0.12, 0), max(at - 0.6, 0)):
        data = ffmpeg("-loglevel", "error", "-ss", f"{t:.4f}", "-i", path, "-map", "0:v:0", "-frames:v", "1", "-vf", fit,
                      "-f", "rawvideo", "-pix_fmt", "rgb24", "-", binary=True).stdout
        if len(data) == width * height * 3:
            return data
    raise StudioError(f"No frame at {at:.2f} s in {path}.")


def save(pixels, width, height, out):
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    raw = out.with_name(out.stem + ".part.ppm")
    try:
        with open(raw, "wb") as f:
            f.write(b"P6 %d %d 255\n" % (width, height))
            f.write(pixels)
        encode("-i", raw, "-frames:v", "1", "-q:v", "3", "-update", "1", out)
    finally:
        raw.unlink(missing_ok=True)


def tile(frames, names, tw, th, cols, out):
    gap = 4
    rows = (len(frames) + cols - 1) // cols
    W, H = cols * (tw + gap) + gap, rows * (th + gap) + gap
    W, H = W + W % 2, H + H % 2
    sheet = bytearray(b"\x30" * (W * H * 3))
    for i, frame in enumerate(frames):
        x0, y0 = gap + (i % cols) * (tw + gap), gap + (i // cols) * (th + gap)
        for y in range(th):
            a = ((y0 + y) * W + x0) * 3
            sheet[a:a + tw * 3] = frame[y * tw * 3:(y + 1) * tw * 3]
        label(sheet, W, H, x0 + 4, y0 + 4, names[i])
    save(sheet, W, H, out)


def tile_size(info, cols, width):
    tw = max(80, width // cols) // 2 * 2
    return tw, max(2, round(tw * info["video"]["height"] / info["video"]["width"] / 2) * 2)


def contact_sheet(path, times, out, cols=4, width=1600):
    info = probe(path)
    if not info["video"]:
        raise StudioError(f"{path} has no picture.")
    tw, th = tile_size(info, cols, width)
    tile([grab(path, t, tw, th) for t in times], [clock(t) for t in times], tw, th, cols, out)


def frame_strip(path, first, count, out, cols=6, width=1800):
    """Consecutive frames, each marked with its frame number."""
    info = probe(path)
    if not info["video"]:
        raise StudioError(f"{path} has no picture.")
    tw, th = tile_size(info, cols, width)
    fps = info["video"]["fps"]
    # Half a frame early, so rounding never skips the first one.
    start = max(first - 0.5, 0) / fps
    data = ffmpeg("-loglevel", "error", "-ss", f"{start:.5f}", "-i", path, "-map", "0:v:0", "-frames:v", str(count), "-vf",
                  f"scale={tw}:{th},setsar=1", "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-", binary=True).stdout
    size = tw * th * 3
    frames = [data[i:i + size] for i in range(0, len(data) - size + 1, size)]
    if not frames:
        raise StudioError(f"No frames from frame {first} on in {path}.")
    tile(frames, [f"f{first + i} {clock((first + i) / fps)}" for i in range(len(frames))], tw, th, cols, out)
    return len(frames)


def palette(path, at, count=5):
    """The main colours of one frame, largest first, as (hex, share)."""
    data = grab(path, at, 64, 36)
    buckets = {}
    for i in range(0, len(data), 3):
        r, g, b = data[i], data[i + 1], data[i + 2]
        if r == g == b == 0x20:  # the bars
            continue
        s = buckets.setdefault((r >> 5, g >> 5, b >> 5), [0, 0, 0, 0])
        s[0] += 1
        s[1] += r
        s[2] += g
        s[3] += b
    total = sum(s[0] for s in buckets.values()) or 1
    top = sorted(buckets.values(), reverse=True)[:count]
    return [("#%02x%02x%02x" % tuple(round(c / s[0]) for c in s[1:]), round(s[0] / total, 2)) for s in top]
