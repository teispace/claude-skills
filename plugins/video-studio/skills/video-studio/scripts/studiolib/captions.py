"""Subtitles: from word times to well-broken lines, checked, and burned in when asked.

Reads the JSON of Whisper, faster-whisper, whisper.cpp and WhisperX, a plain list of
{"word", "start", "end"}, or an .srt or .vtt file.
"""

import argparse
import html
import json
import re
import shutil
import unicodedata
from pathlib import Path

from .core import StudioError, encode, ffmpeg_list, find_tool, probe, read_json, run, say, temp_output, write_json, write_text

STOPS = ".?!…।॥。？！؟"
PAUSES = ",;:،、，；："
TIME = re.compile(r"(?:(\d+):)?(\d+):(\d+)[.,](\d+)")


def width_of(text):
    """Characters as a reader counts them: wide letters are two, marks that sit on a letter are none."""
    return sum(0 if unicodedata.category(c) in ("Mn", "Me", "Cf") else 2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in text)


def seconds(stamp):
    m = TIME.search(stamp)
    if not m:
        raise StudioError(f"'{stamp}' is not a time.")
    h, mi, s, f = m.groups()
    return int(h or 0) * 3600 + int(mi) * 60 + int(s) + float("0." + f)


def stamp(t, mark=","):
    ms = max(0, round(t * 1000))
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02}{mark}{ms % 1000:03}"


def read_words(data):
    """Word times from the shapes the speech tools write."""
    if isinstance(data, dict) and "transcription" in data:  # whisper.cpp: pieces of words, a space starts a new one
        words = []
        for seg in data["transcription"]:
            for t in seg.get("tokens") or [seg]:
                text = t["text"]
                if re.fullmatch(r"\s*\[_.*\]\s*", text) or not text.strip():
                    continue
                item = {"word": text.strip(), "start": t["offsets"]["from"] / 1000, "end": t["offsets"]["to"] / 1000}
                if words and not text.startswith(" ") and seg.get("tokens") and t is not seg["tokens"][0]:
                    words[-1]["word"] += item["word"]
                    words[-1]["end"] = item["end"]
                else:
                    words.append(item)
        return words
    if isinstance(data, dict):
        segments = data.get("segments") or []
        items = [w for s in segments for w in (s.get("words") or [])] or data.get("words") or []
        if segments and not items:
            raise StudioError("This transcript has no word times. Run the speech tool again with word timestamps on.")
    else:
        items = data
    words, last = [], 0.0
    for w in items:
        text = (w.get("word") or w.get("text") or "").strip()
        if not text:
            continue
        # WhisperX leaves the time out for some numbers and signs.
        start = float(w.get("start", last))
        last = float(w.get("end", start + 0.2))
        words.append({"word": text, "start": start, "end": last})
    return words


def read_cues(path):
    text = Path(path).read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    cues = []
    for block in re.split(r"\n\s*\n", text):
        lines = [x for x in block.strip().split("\n") if x.strip()]
        at = next((i for i, x in enumerate(lines) if "-->" in x), None)
        if at is None:
            continue
        a, b = lines[at].split("-->")
        body = [html.unescape(re.sub(r"<[^>]+>", "", x)) for x in lines[at + 1:]]
        if body:
            cues.append({"start": seconds(a), "end": seconds(b), "text": "\n".join(body)})
    if not cues:
        raise StudioError(f"{path} has no subtitles in it.")
    return cues


def two_lines(words, limit):
    """Breaks a cue at the most natural place: after punctuation, near the middle, the lower line longer."""
    text = " ".join(words)
    if width_of(text) <= limit or len(words) < 2:
        return text
    best = None
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        wa, wb = width_of(a), width_of(b)
        cost = abs(wa - wb) + 100 * max(0, wa - limit) + 100 * max(0, wb - limit) + (3 if wa > wb else 0)
        cost -= 12 if words[i - 1][-1] in PAUSES + STOPS else 0
        if best is None or cost < best[0]:
            best = (cost, a + "\n" + b)
    return best[1]


def make_cues(words, limit=42, lines=2, longest=6.0, gap=0.7, most_words=None):
    """Groups words into cues: a new one at the end of a sentence, at a pause, or when it is full."""
    cues, group = [], []

    def close():
        if group:
            texts = [w["word"] for w in group]
            cues.append({"start": group[0]["start"], "end": group[-1]["end"], "text": two_lines(texts, limit) if lines > 1 else " ".join(texts),
                         "words": list(group)})
            group.clear()

    for w in words:
        if group:
            text = " ".join(x["word"] for x in [*group, w])
            fits = width_of(text) <= limit * lines and (lines == 1 or all(width_of(x) <= limit for x in two_lines(text.split(), limit).split("\n")))
            end = group[-1]["word"][-1]
            now = width_of(" ".join(x["word"] for x in group))
            if (not fits or w["start"] - group[-1]["end"] > gap or w["end"] - group[0]["start"] > longest or end in STOPS
                    or (end in PAUSES and now > limit * lines * 0.6) or (most_words and len(group) >= most_words)):
                close()
        group.append(w)
    close()
    # Short cues stay a little longer where there is room, and cues never meet exactly.
    for i, c in enumerate(cues):
        room = cues[i + 1]["start"] - 0.08 if i + 1 < len(cues) else c["end"] + 1.5
        shortest = min(1.0, 0.35 * len(c["words"])) if most_words else 1.0
        c["end"] = max(c["end"], min(room, max(c["start"] + shortest, c["end"] + 0.25)))
    return cues


def lint(cues, limit=42, lines=2, cps=20, longest=7.0):
    notes = []
    for i, c in enumerate(cues, 1):
        long, parts = c["end"] - c["start"], c["text"].split("\n")
        name = f"{i} at {stamp(c['start'], '.')}"
        if long <= 0:
            notes.append(("wrong", f"{name}: ends before it starts"))
            continue
        if i < len(cues) and c["end"] > cues[i]["start"] + 0.001:
            notes.append(("wrong", f"{name}: still up when the next one starts"))
        if len(parts) > lines:
            notes.append(("wrong", f"{name}: {len(parts)} lines, at most {lines}"))
        for p in parts:
            if width_of(p) > limit:
                notes.append(("look", f"{name}: a line of {width_of(p)} characters, at most {limit}"))
        rate = width_of(c["text"].replace("\n", " ")) / long
        if rate > cps:
            notes.append(("look", f"{name}: {rate:.0f} characters a second, at most {cps:g} is comfortable"))
        if long > longest:
            notes.append(("look", f"{name}: up for {long:.1f} s"))
        if long < 0.5:
            notes.append(("look", f"{name}: up for only {long:.2f} s"))
    return notes


def srt(cues):
    return "\n".join(f"{i}\n{stamp(c['start'])} --> {stamp(c['end'])}\n{c['text']}\n" for i, c in enumerate(cues, 1))


def vtt(cues):
    return "WEBVTT\n\n" + "\n".join(f"{stamp(c['start'], '.')} --> {stamp(c['end'], '.')}\n{html.escape(c['text'], quote=False)}\n" for c in cues)


def default_style(width, height):
    tall = height > width
    return {"font": "Arial, Helvetica, 'Noto Sans', sans-serif", "size": round(height * (0.042 if tall else 0.05)), "weight": 700, "colour": "#ffffff",
            "active": "#ffd84a", "outline": "#101010", "box": "", "bottom": 0.24 if tall else 0.08, "side": 0.12 if tall else 0.1, "language": ""}


PAGE = """<!doctype html><html lang="{language}"><meta charset="utf-8"><style>
{face}* {{ margin: 0; box-sizing: border-box; }}
body {{ width: 100vw; height: 100vh; overflow: hidden; display: flex; align-items: flex-end; justify-content: center;
  padding: 0 {side}% {bottom}px; font: {weight} {size}px/1.25 {font}; color: {colour}; text-align: center; }}
p {{ white-space: pre-line; paint-order: stroke fill; -webkit-text-stroke: {stroke}px {outline}; {box} }}
b {{ font-weight: inherit; color: {active}; }}
</style><p id="p"></p><script>
const cues = {cues};
window.seek = (t, n) => {{
  const p = document.getElementById('p'); p.textContent = '';
  for (const [text, on] of cues[n]) {{ const s = document.createElement(on ? 'b' : 'span'); s.textContent = text; p.append(s); }}
  p.style.visibility = cues[n].length ? 'visible' : 'hidden';
}};
</script></html>"""


def pictures(cues, highlight):
    """Every different picture as (start, end, parts), with one for each spoken word when highlighting."""
    shown = []
    for c in cues:
        words = c.get("words") if highlight else None
        if not words:
            shown.append((c["start"], c["end"], [[c["text"], False]]))
            continue
        pieces = re.split(r"(\s+)", c["text"])
        for i, w in enumerate(words):
            start = c["start"] if i == 0 else w["start"]
            end = words[i + 1]["start"] if i + 1 < len(words) else c["end"]
            shown.append((start, end, [[x, n == i * 2] for n, x in enumerate(pieces)]))
    return shown


def burn_browser(film, cues, out, style, highlight, crf):
    """Draws each cue in the browser, where every script is shaped correctly, and lays it over the film."""
    info = probe(film)
    v = info["video"]
    work = Path(out).parent / f"{Path(out).stem}_captions"
    work.mkdir(parents=True, exist_ok=True)
    face = ""
    if style.get("font_file"):
        source = Path(style["font_file"])
        if not source.is_file():
            raise StudioError(f"Font {source} does not exist.")
        shutil.copyfile(source, work / ("font" + source.suffix))
        face = f"@font-face {{ font-family: caption; src: url(font{source.suffix}); }}\n"
        style = {**style, "font": "caption, " + style["font"]}
    shown = pictures(cues, highlight)
    parts = json.dumps([[]] + [p for *_, p in shown], ensure_ascii=False).replace("</", "<\\/")
    box = f"background: {style['box']}; padding: .18em .5em; border-radius: .2em; box-decoration-break: clone;" if style.get("box") else ""
    write_text(work / "page.html", PAGE.format(
        face=face, cues=parts, side=style["side"] * 100, bottom=round(v["height"] * style["bottom"]), box=box,
        stroke=0 if style.get("box") else round(style["size"] * 0.14), **{k: style[k] for k in ("language", "weight", "size", "font", "colour", "outline", "active")}))
    write_json(work / "job.json", {"chrome": find_tool("chrome", True), "root": str(work), "page": str(work / "page.html"), "out": str(work), "width": v["width"],
                                   "height": v["height"], "fps": 1, "frames": list(range(len(shown) + 1)), "workers": 2, "transparent": True, "data": {}})
    run([find_tool("node", True), Path(__file__).resolve().parents[1] / "render_html.mjs", work / "job.json"])
    # A picture track with exact lengths: blank, cue, blank, cue...
    fps, frame, lines = v["fps"], 0, ["ffconcat version 1.0"]

    def add(name, count):
        if count > 0:
            lines.extend([f"file '{name}'", f"duration {count / fps:.6f}"])

    for i, (start, end, _) in enumerate(shown, 1):
        a, b = max(frame, round(start * fps)), round(end * fps)
        if b <= a:
            continue
        add("f00000.png", a - frame)
        add(f"f{i:05d}.png", b - a)
        frame = b
    lines.append("file 'f00000.png'")
    write_text(work / "list.txt", "\n".join(lines) + "\n")
    part = temp_output(out)
    encode("-i", film, "-f", "concat", "-safe", "0", "-i", work / "list.txt", "-filter_complex",
           "[1:v]format=rgba,scale=out_color_matrix=bt709:out_range=tv,format=yuva420p[c];[0:v:0][c]overlay=eof_action=repeat:format=yuv420[v]", "-map", "[v]", "-map", "0:a?", "-c:a", "copy",
           "-c:v", "libx264", "-crf", str(crf), "-preset", "medium", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709",
           "-color_trc", "bt709", "-movflags", "+faststart", part)
    part.replace(out)
    shutil.rmtree(work)


def ass(cues, style, w, h):
    def colour(c):
        return "&H00" + c[5:7] + c[3:5] + c[1:3]
    name = style["font"].split(",")[0].strip("'\" ")
    head = (f"[Script Info]\nScriptType: v4.00+\nPlayResX: {w}\nPlayResY: {h}\nWrapStyle: 0\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\n"
            "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV\n"
            f"Style: Default,{name},{style['size']},{colour(style['colour'])},{colour(style['outline'])},&H80000000,{-1 if style['weight'] >= 600 else 0},"
            f"1,{style['size'] * 0.07:.1f},0,2,{round(w * style['side'])},{round(w * style['side'])},{round(h * style['bottom'])}\n\n"
            "[Events]\nFormat: Layer, Start, End, Style, Text\n")
    def time(t):
        return f"{int(t // 3600)}:{int(t // 60 % 60):02}:{t % 60:05.2f}"
    def clean(s):
        return s.replace("\\", "/").replace("{", "(").replace("}", ")").replace("\n", "\\N")
    return head + "".join(f"Dialogue: 0,{time(c['start'])},{time(c['end'])},Default,{clean(c['text'])}\n" for c in cues)


def retime(cut_list, sets):
    """Words said in the footage, at the moment they are heard in the film."""
    from .timeline import Plan
    plan, scripts = Plan(cut_list), {}
    for item in sets:
        name, _, file = item.rpartition("=")
        scripts[name] = read_words(read_json(file))
    if len(scripts) != len(sets):
        raise StudioError("Give one transcript for everything, or NAME=FILE for each source.")
    out = []
    for begin, end, clips in plan.voices():
        for i, c in enumerate(clips):  # in a dissolve each clip speaks for its own half
            a, b = (begin, end) if len(clips) == 1 else ((begin, (begin + end) // 2), ((begin + end) // 2, end))[i]
            h = plan.heard(c)
            names = ("", c.get("source"), h.get("file"), Path(h.get("file", "")).name, Path(h.get("file", "")).stem)
            words = next((scripts[n] for n in names if n in scripts), None)
            if words is None or c.get("mute") or c.get("reverse") or h["still"]:
                continue
            first, speed, fps = float(h["in"] + h["shift"]), float(c["speed"]), float(plan.fps)
            for w in words:
                s, e = ((t - first) / speed + c["start"] / fps for t in (w["start"], w["end"]))
                if a / fps <= (s + e) / 2 < b / fps:
                    out.append({**w, "start": round(max(s, a / fps), 3), "end": round(min(e, b / fps), 3)})
    if not out:
        raise StudioError("None of the words fall inside the film. Is this the transcript of the right file?")
    return out


def load_cues(path, o):
    path = Path(path)
    if path.suffix.lower() in (".srt", ".vtt"):
        return read_cues(path)
    data = read_json(path)
    if isinstance(data, dict) and "cues" in data:
        return data["cues"]
    words = read_words(data)
    if not words:
        raise StudioError(f"{path} has no words in it.")
    return make_cues(words, o.chars, o.lines, most_words=o.words)


def main(_, argv):
    a = argparse.ArgumentParser(prog="studio.py captions", description="Make, check and burn in subtitles.")
    sub = a.add_subparsers(dest="do", required=True)
    s = sub.add_parser("retime", help="move word times from the footage to the cut film", description="Word times of the footage become word times of the film a cut list makes.")
    s.add_argument("source", help="cut list (.json)")
    s.add_argument("--words", nargs="+", required=True, help="transcript, or NAME=FILE for each source or file name in the list")
    s.add_argument("-o", "--out", required=True)
    for name, text in (("make", "word times to .srt, .vtt, .ass and .json"), ("check", "reading speed, length, overlaps"), ("burn", "draw them into the film")):
        s = sub.add_parser(name, help=text, description=text)
        if name == "burn":
            s.add_argument("film")
        s.add_argument("source", help="transcript .json, or .srt or .vtt")
        s.add_argument("--chars", type=int, default=42, help="most characters a line (default 42; 24 to 30 for tall films)")
        s.add_argument("--lines", type=int, default=2, choices=(1, 2))
        s.add_argument("--words", type=int, help="most words at once, for short lively captions (2 to 5)")
        if name == "check":
            s.add_argument("--cps", type=float, default=20, help="most characters a second (default 20; 17 for many languages, less for children)")
        else:
            s.add_argument("-o", "--out", required=True, help="output, without an ending for make" if name == "make" else "film to write")
        if name == "burn":
            s.add_argument("--style", help="JSON with any of: font, font_file, size, weight, colour, active, outline, box, bottom, side, language")
            s.add_argument("--highlight", action="store_true", help="colour each word as it is spoken (needs word times)")
            s.add_argument("--with", dest="using", choices=("auto", "browser", "libass"), default="auto")
            s.add_argument("--crf", type=int, default=17)
    o = a.parse_args(argv)
    if o.do == "retime":
        words = retime(o.source, o.words)
        write_json(o.out, {"words": words})
        say(f"{len(words)} words on the clock of the film: {o.out}")
        return 0
    cues = load_cues(o.source, o)
    if o.do == "make":
        base = Path(o.out)
        base = base.with_suffix("") if base.suffix in (".srt", ".vtt", ".ass", ".json") else base
        for end, text in ((".srt", srt(cues)), (".vtt", vtt(cues)), (".ass", ass(cues, default_style(1920, 1080), 1920, 1080))):
            write_text(base.with_name(base.name + end), text)
        write_json(base.with_name(base.name + ".cues.json"), {"cues": cues})
        say(f"{len(cues)} subtitles: {base}.srt, .vtt, .ass and .cues.json")
        say("Names, numbers and foreign words are where speech tools go wrong. Read them against the sound.")
        return 0
    if o.do == "check":
        notes = lint(cues, o.chars, o.lines, o.cps)
        for kind, text in notes:
            say(f"{kind}: {text}")
        wrong = sum(k == "wrong" for k, _ in notes)
        say(f"{len(cues)} subtitles, {wrong} wrong, {len(notes) - wrong} to look at.")
        return 1 if wrong else 0
    info = probe(o.film)
    if not info["video"]:
        raise StudioError(f"{o.film} has no picture.")
    if Path(o.out).resolve() == Path(o.film).resolve():
        raise StudioError("The output would replace the film. Give another name.")
    style = {**default_style(info["video"]["width"], info["video"]["height"]), **(read_json(o.style) if o.style else {})}
    if o.highlight and not any(c.get("words") for c in cues):
        raise StudioError("Highlighting needs word times: use the transcript or the .cues.json file, not an .srt.")
    using = o.using
    if using == "auto":
        using = "browser" if find_tool("chrome") and find_tool("node") else "libass"
    if using == "libass":
        if o.highlight or style.get("font_file") or style.get("box"):
            raise StudioError("Highlighting, boxes and font files need the browser way: install Chrome and Node 22.")
        if "subtitles" not in ffmpeg_list("filters"):
            raise StudioError("This ffmpeg has no libass. Install Chrome and Node 22, or an ffmpeg built with libass.")
        file = Path(o.out).resolve().with_name("captions.part.ass")
        write_text(file, ass(cues, style, info["video"]["width"], info["video"]["height"]))
        part = temp_output(Path(o.out).resolve())
        try:
            # Run from its folder: a path with a colon or quote in it cannot be written safely inside a filter.
            run([find_tool("ffmpeg", True), "-hide_banner", "-nostdin", "-loglevel", "error", "-y", "-i", Path(o.film).resolve(), "-vf", f"subtitles={file.name}", "-map", "0:v:0",
                 "-map", "0:a?", "-c:a", "copy", "-c:v", "libx264", "-crf", str(o.crf), "-pix_fmt", "yuv420p", "-movflags", "+faststart", part], cwd=file.parent)
            part.replace(o.out)
        finally:
            file.unlink(missing_ok=True)
    else:
        burn_browser(o.film, cues, o.out, style, o.highlight, o.crf)
    say(f"{o.out}: {len(cues)} subtitles drawn with {using}. Look at a few: studio.py sheet {o.out} -o look.jpg --at "
        + " ".join(f"{(c['start'] + c['end']) / 2:.1f}" for c in cues[:: max(1, len(cues) // 4)][:4]))
    return 0
