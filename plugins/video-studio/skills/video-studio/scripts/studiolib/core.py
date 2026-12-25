"""Finding tools, running them, probing media, and locating the project."""

import json
import os
import platform
import re
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

PROJECT_FILE = "studio.json"
SIZE = re.compile(r"^(\d+)x(\d+)$")
VIDEO_EXT = {".mp4", ".mov", ".mkv", ".webm", ".m4v", ".avi", ".mts", ".m2ts", ".mxf", ".mpg", ".mpeg", ".3gp"}
AUDIO_EXT = {".wav", ".mp3", ".m4a", ".aac", ".flac", ".ogg", ".opus", ".aif", ".aiff"}
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff", ".gif", ".svg", ".heic", ".avif", ".exr"}

# Where programs live when they are not on PATH.
PLACES = {
    "blender": [
        "/Applications/Blender.app/Contents/MacOS/Blender",
        r"C:\Program Files\Blender Foundation\*\blender.exe",
        "/snap/bin/blender",
    ],
    "chrome": [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ],
}
NAMES = {"chrome": ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge"]}


class StudioError(Exception):
    """A problem the person can fix. Shown without a traceback."""


def find_tool(name, required=False):
    """Full path of a program: the NAME environment variable, then PATH, then the usual places."""
    override = os.environ.get(name.upper().replace("-", "_"))
    if override:
        if os.path.isfile(override):
            return override
        raise StudioError(f"{name.upper()} is set to {override}, which is not a file.")
    for candidate in NAMES.get(name, [name]):
        found = shutil.which(candidate)
        if found:
            return found
    for pattern in PLACES.get(name, []):
        if "*" in pattern:
            root, _, rest = pattern.partition("*")
            matches = sorted(Path(root).glob("*" + rest.replace("\\", "/"))) if os.path.isdir(root) else []
            if matches:
                return str(matches[-1])
        elif os.path.isfile(pattern):
            return pattern
    if required:
        raise StudioError(f"{name} was not found. Install it, or set {name.upper()} to its full path.")
    return None


def run(cmd, check=True, stdin=None, timeout=None, cwd=None, binary=False):
    """Runs a command without a shell and returns the finished process."""
    cmd = [str(c) for c in cmd]
    options = {} if binary else {"text": True, "encoding": "utf-8", "errors": "replace"}
    try:
        done = subprocess.run(cmd, input=stdin, capture_output=True, timeout=timeout, cwd=cwd, **options)
    except FileNotFoundError:
        raise StudioError(f"{cmd[0]} was not found.")
    except subprocess.TimeoutExpired:
        raise StudioError(f"{os.path.basename(cmd[0])} took longer than {timeout} s and was stopped.")
    if check and done.returncode:
        err = done.stderr if isinstance(done.stderr, str) else done.stderr.decode("utf-8", "replace")
        tail = "\n".join(err.strip().splitlines()[-12:])
        raise StudioError(f"{os.path.basename(cmd[0])} failed ({done.returncode}):\n{tail}")
    return done


def ffmpeg(*args, **kw):
    return run([find_tool("ffmpeg", True), "-hide_banner", "-nostdin", *args], **kw)


def encode(*args):
    """ffmpeg for writing files: quiet, and replaces the output."""
    return ffmpeg("-loglevel", "error", "-y", *args)


_listed = {}


def ffmpeg_list(kind):
    """Names from `ffmpeg -filters`, `-encoders` and so on."""
    if kind not in _listed:
        names = set()
        for line in ffmpeg(f"-{kind}").stdout.splitlines():
            parts = line.split()
            if len(parts) >= 2 and re.match(r"^[A-Z.|]{2,7}$", parts[0]):
                names.add(parts[1])
        _listed[kind] = names
    return _listed[kind]


def existing(path):
    p = Path(path)
    if not p.is_file():
        raise StudioError(f"{path} does not exist or is not a file.")
    return p


def _number(value, kind=float):
    try:
        return kind(value)
    except (TypeError, ValueError):
        return None


def probe(path):
    """Facts about a media file, in plain units."""
    existing(path)
    out = run([find_tool("ffprobe", True), "-v", "error", "-show_format", "-show_streams", "-of", "json", path])
    data = json.loads(out.stdout or "{}")
    fmt = data.get("format", {})
    info = {
        "file": str(path),
        "container": fmt.get("format_name"),
        "duration": _number(fmt.get("duration")),
        "bytes": _number(fmt.get("size"), int),
        "bitrate": _number(fmt.get("bit_rate"), int),
        "video": None,
        "audio": None,
    }
    for s in data.get("streams", []):
        if s.get("codec_type") == "video" and not info["video"] and not s.get("disposition", {}).get("attached_pic"):
            rate = s.get("avg_frame_rate") or "0/1"
            if rate in ("0/0", "0/1"):
                rate = s.get("r_frame_rate") or "0/1"
            try:
                fps = Fraction(rate)
            except (ValueError, ZeroDivisionError):
                fps = Fraction(0)
            turn = 0
            for side in s.get("side_data_list", []):
                turn = int(side.get("rotation", 0) or 0)
            w, h = s.get("width"), s.get("height")
            if abs(turn) % 180 == 90:
                w, h = h, w
            info["video"] = {
                "codec": s.get("codec_name"),
                "profile": s.get("profile"),
                "width": w,
                "height": h,
                "fps": round(float(fps), 3),
                "rate": f"{fps.numerator}/{fps.denominator}",
                "constant_rate": s.get("avg_frame_rate") == s.get("r_frame_rate"),
                "pixels": s.get("pix_fmt"),
                "duration": _number(s.get("duration")),
                "frames": _number(s.get("nb_frames"), int),
                "bitrate": _number(s.get("bit_rate"), int),
                "matrix": s.get("color_space"),
                "primaries": s.get("color_primaries"),
                "transfer": s.get("color_transfer"),
                "range": s.get("color_range"),
                "rotation": turn,
                "sar": s.get("sample_aspect_ratio"),
                "interlaced": s.get("field_order") not in (None, "progressive", "unknown"),
            }
        elif s.get("codec_type") == "audio" and not info["audio"]:
            info["audio"] = {
                "codec": s.get("codec_name"),
                "rate": _number(s.get("sample_rate"), int),
                "channels": s.get("channels"),
                "duration": _number(s.get("duration")),
                "bitrate": _number(s.get("bit_rate"), int),
            }
    if not info["video"] and not info["audio"]:
        raise StudioError(f"{path} has no picture and no sound that ffmpeg can read.")
    return info


def loudness(path):
    """Integrated loudness, range and true peak (EBU R 128). None where there is no sound to measure."""
    text = ffmpeg("-i", path, "-map", "0:a:0", "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-").stderr
    summary = text[text.rfind("Summary:"):]

    def value(pattern):
        m = re.search(pattern, summary)
        n = _number(m.group(1)) if m else None
        return n if n is not None and n > -70 else None

    return {
        "lufs": value(r"I:\s+(-?[\d.]+|-inf) LUFS"),
        "range": value(r"LRA:\s+(-?[\d.]+) LU"),
        "true_peak": value(r"Peak:\s+(-?[\d.]+|-inf) dBFS"),
    }


def parse_size(text):
    m = SIZE.match(text)
    if not m:
        raise StudioError(f"'{text}' is not a size. Write it as 1920x1080.")
    return int(m.group(1)), int(m.group(2))


def clock(seconds):
    minutes, rest = divmod(max(seconds, 0), 60)
    return f"{int(minutes)}:{rest:05.2f}"


def read_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        raise StudioError(f"{path} does not exist.")
    except json.JSONDecodeError as e:
        raise StudioError(f"{path} is not valid JSON: line {e.lineno}, {e.msg}.")


def write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    write_text(path, text)


def write_text(path, text):
    """Writes in one step, so a stopped run never leaves half a file."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + ".part")
    with open(temp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.replace(temp, path)


def project_root(start=None):
    """The folder with studio.json, looking upwards. None outside a project."""
    here = Path(start or os.getcwd()).resolve()
    for folder in [here, *here.parents]:
        if (folder / PROJECT_FILE).is_file():
            return folder
    return None


def video_dir(name=None):
    """The folder of one video: a path, a name inside the project, or the current folder."""
    if name:
        direct = Path(name)
        if (direct / "beats.json").is_file():
            return direct.resolve()
        root = project_root()
        if root and (root / "videos" / name / "beats.json").is_file():
            return root / "videos" / name
        raise StudioError(f"No video '{name}'. Looked for {direct / 'beats.json'} and videos/{name}/beats.json.")
    here = Path.cwd().resolve()
    for folder in [here, *here.parents]:
        if (folder / "beats.json").is_file():
            return folder
    root = project_root()
    videos = sorted(p.parent for p in root.glob("videos/*/beats.json")) if root else []
    if len(videos) == 1:
        return videos[0]
    if videos:
        raise StudioError("Several videos here. Name one: " + ", ".join(v.name for v in videos))
    raise StudioError("No beats.json found. Run this inside a video folder, or give its name.")


def resolve(path, video):
    """A file named in beats.json: relative to the video, then to the project."""
    p = Path(path)
    if p.is_absolute():
        return p
    for base in [video, project_root(video)]:
        if base and (base / p).exists():
            return base / p
    raise StudioError(f"{path} was not found in {video} or in the project folder.")


def temp_output(path):
    """A sibling to write to before replacing the real file. Keeps the extension for ffmpeg."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    return path.with_name(path.stem + ".part" + path.suffix)


def is_windows():
    return platform.system() == "Windows"


def say(*parts):
    print(*parts, flush=True)


def warn(*parts):
    print("!", *parts, file=sys.stderr, flush=True)
