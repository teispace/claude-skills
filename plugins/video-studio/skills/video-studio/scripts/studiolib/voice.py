"""Speech from a list of lines, one file a line, with the time of every word where the engine gives it.

voice.json in the video's folder:

    {"language": "en", "voice": "VOICE_ID", "model": "eleven_v4", "settings": {"stability": 0.5},
     "lines": [{"id": "open", "at": 30, "text": "This is the first line."}]}

`at` is a frame, as in beats.json. A line is made again only when its text, voice or settings change.
"""

import argparse
import base64
import hashlib
import json
import os
import platform
import re
import urllib.error
import urllib.request

from .beats import load
from .core import StudioError, encode, find_tool, probe, project_root, read_json, run, say, video_dir, write_json
from .licences import record

SERVER = "https://api.elevenlabs.io"


def words_from_letters(alignment):
    """ElevenLabs gives a time for each letter. Letters between spaces make a word."""
    words = []
    letters = zip(alignment["characters"], alignment["character_start_times_seconds"], alignment["character_end_times_seconds"])
    open_word = False
    for ch, start, end in letters:
        if ch.isspace():
            open_word = False
        elif open_word:
            words[-1]["word"] += ch
            words[-1]["end"] = end
        else:
            words.append({"word": ch, "start": start, "end": end})
            open_word = True
    # Directions such as [whispers] are not spoken.
    text = " ".join(w["word"] for w in words)
    if "[" in text:
        inside, kept = False, []
        for w in words:
            inside = inside or w["word"].startswith("[")
            if not inside:
                kept.append(w)
            if re.search(r"\][^\w]*$", w["word"]):
                inside = False
        words = kept
    return words


def elevenlabs(line, plan, before, after, out):
    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        raise StudioError("ELEVENLABS_API_KEY is not set. Set it in the shell that starts Claude; never write it in a file or a chat.")
    voice = line.get("voice") or plan.get("voice")
    if not voice or not re.fullmatch(r"\w+", voice):
        raise StudioError("voice.json needs `voice`: the id of a voice you are allowed to use.")
    server = os.environ.get("ELEVENLABS_API_BASE", SERVER).rstrip("/")
    if not (server.startswith("https://") or re.match(r"http://127\.0\.0\.1(:\d+)?$", server)):
        raise StudioError("ELEVENLABS_API_BASE must be an https address.")
    body = {"text": line["text"], "model_id": plan.get("model", "eleven_v4"), "seed": int(line.get("seed", plan.get("seed", 1)))}
    if plan.get("language") and "multilingual_v2" not in body["model_id"]:
        body["language_code"] = plan["language"]
    settings = {**plan.get("settings", {}), **line.get("settings", {})}
    if settings:
        body["voice_settings"] = settings
    if plan.get("context", False):  # not every model takes the lines around this one
        body.update({k: v for k, v in (("previous_text", before), ("next_text", after)) if v})
    request = urllib.request.Request(f"{server}/v1/text-to-speech/{voice}/with-timestamps?output_format={plan.get('format', 'mp3_44100_128')}",
                                     json.dumps(body).encode(), {"xi-api-key": key, "content-type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=180) as answer:
            data = json.load(answer)
    except urllib.error.HTTPError as e:
        raise StudioError(f"ElevenLabs answered {e.code}: {e.read().decode('utf-8', 'replace')[:400]}")
    except urllib.error.URLError as e:
        raise StudioError(f"ElevenLabs could not be reached: {e.reason}")
    out.write_bytes(base64.b64decode(data["audio_base64"]))
    return words_from_letters(data["alignment"]) if data.get("alignment") else []


def system(line, plan, before, after, out):
    """The computer's own voice: free, private, and only good enough for timing."""
    text, raw = re.sub(r"\[[^\]]*\]", "", line["text"]).strip(), out.with_suffix(".part.wav")
    note = out.with_suffix(".part.txt")
    note.write_text(text, encoding="utf-8")
    try:
        if platform.system() == "Darwin":
            raw = out.with_suffix(".part.aiff")
            run(["say", "-f", note, "-o", raw])
        elif platform.system() == "Windows":
            def quote(p):
                return "'" + str(p).replace("'", "''") + "'"
            run(["powershell", "-NoProfile", "-Command", "Add-Type -AssemblyName System.Speech; $s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
                 f"$s.SetOutputToWaveFile({quote(raw)}); $s.Speak([IO.File]::ReadAllText({quote(note)})); $s.Dispose()"])
        else:
            speak = find_tool("espeak-ng") or find_tool("espeak")
            if not speak:
                raise StudioError("Install espeak-ng for a placeholder voice, or record one.")
            run([speak, "-v", plan.get("language", "en"), "-f", note, "-w", raw])
        encode("-i", raw, "-ar", "48000", out)
    finally:
        raw.unlink(missing_ok=True)
        note.unlink(missing_ok=True)
    return []


def main(_, argv):
    a = argparse.ArgumentParser(prog="studio.py voice", description="Speak the lines in voice.json and place them in beats.json.",
                                epilog=__doc__.split("\n\n", 1)[1], formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("video", nargs="?")
    a.add_argument("--engine", choices=("system", "elevenlabs"), default="system", help="system is free and for timing only (default)")
    a.add_argument("--spend", action="store_true", help="really make the paid lines. Without it, only the number of characters is shown")
    a.add_argument("--only", nargs="+", metavar="ID")
    o = a.parse_args(argv)
    video = video_dir(o.video)
    grid, plan = load(video), read_json(video / "voice.json")
    lines, root = plan.get("lines") or [], project_root(video) or video
    ids = [x.get("id") for x in lines]
    for x in lines:
        if not {"id", "at", "text"} <= set(x) or not re.fullmatch(r"[\w-]+", str(x["id"])) or not x["text"].strip():
            raise StudioError(f"Each line needs id (letters, digits, - and _), at and text: {x}")
    if not lines or len(set(ids)) != len(ids):
        raise StudioError("voice.json needs lines, each with its own id.")
    if o.only and set(o.only) - set(ids):
        raise StudioError(f"No line {', '.join(set(o.only) - set(ids))}.")
    folder, end = root / "audio" / "voice" / video.name, ".mp3" if o.engine == "elevenlabs" else ".wav"
    folder.mkdir(parents=True, exist_ok=True)
    todo = []
    for i, x in enumerate(lines):
        what = [o.engine, x["text"], x.get("voice") or plan.get("voice"), plan.get("model"), plan.get("language"), plan.get("settings"), x.get("settings"), x.get("seed", plan.get("seed"))]
        mark = hashlib.sha256(json.dumps(what, sort_keys=True).encode()).hexdigest()
        note = folder / f"{x['id']}.json"
        old = read_json(note) if note.exists() else {}
        if (old.get("mark") != mark or not (folder / (x["id"] + end)).exists()) and (not o.only or x["id"] in o.only):
            todo.append((i, x, mark))
    if o.engine == "elevenlabs" and todo and not o.spend:
        say(f"{len(todo)} lines, {sum(len(x['text']) for _, x, _ in todo)} characters would be sent to ElevenLabs. They cost credits.")
        say("Ask the person who pays. After a yes, run the same command with --spend.")
        return 0
    for i, x, mark in todo:
        out = folder / (x["id"] + end)
        words = {"system": system, "elevenlabs": elevenlabs}[o.engine](x, plan, lines[i - 1]["text"] if i else "", lines[i + 1]["text"] if i + 1 < len(lines) else "", out)
        write_json(folder / f"{x['id']}.json", {"mark": mark, "text": x["text"], "seconds": probe(out)["duration"], "words": words})
        if o.engine == "elevenlabs":
            record(out, kind="voice", made_by=f"ElevenLabs {plan.get('model', 'eleven_v4')}, voice {x.get('voice') or plan.get('voice')}", source="https://elevenlabs.io",
                   licence="terms of the plan it was made on", may_use_commercially="ask", notes="write the plan here and set commercial use")
        else:
            record(out, kind="voice", made_by="the computer's own voice", source="placeholder for timing", licence="see the system's terms", may_use_commercially="no", notes="replace before release")
    fps, words, late = grid["fps"], [], 0
    grid["voice"] = [v for v in grid.get("voice") or [] if f"/voice/{video.name}/" not in v["file"]]
    for i, x in enumerate(lines):
        note = folder / f"{x['id']}.json"
        file = folder / (x["id"] + end)
        if not (note.exists() and file.exists()):
            continue
        made = read_json(note)
        grid["voice"].append({"file": file.relative_to(root).as_posix(), "at": x["at"]})
        words += [{**w, "start": round(w["start"] + x["at"] / fps, 3), "end": round(w["end"] + x["at"] / fps, 3)} for w in made["words"]]
        stop = x["at"] + round(made["seconds"] * fps)
        limit = lines[i + 1]["at"] if i + 1 < len(lines) else grid["length"]
        say(f"{x['id']}: frame {x['at']} to {stop}" + (f"  ! {stop - limit} frames too long" if stop > limit else ""))
        late += stop > limit
    write_json(video / "beats.json", grid)
    if words:
        write_json(video / "captions" / "words.json", words)
        say(f"Word times are in {video / 'captions' / 'words.json'}, ready for `captions`.")
    say(f"{len(todo)} lines made." + (f" {late} run into what follows: shorten the text or move the beat." if late else ""))
    return 1 if late else 0
