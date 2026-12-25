"""What this computer can do. Hardware encoders are tried, not assumed from a list."""

import argparse
import json
import os
import platform
import re
import shutil
import sys

from .core import ffmpeg_list, find_tool, run, say, write_json, StudioError

ENCODERS = [
    "h264_videotoolbox", "hevc_videotoolbox", "prores_videotoolbox",
    "h264_nvenc", "hevc_nvenc", "av1_nvenc",
    "h264_qsv", "hevc_qsv", "av1_qsv",
    "h264_amf", "hevc_amf", "av1_amf",
    "libx264", "libx265", "libsvtav1", "prores_ks", "libvpx-vp9",
]
FILTERS = {
    "subtitles": "burns in subtitles (needs libass); without it `captions burn` draws them in the browser",
    "drawtext": "writes text in ffmpeg (needs freetype); without it, words are made as HTML",
    "zscale": "exact colour and HDR conversion (needs zimg)",
    "vidstabdetect": "two-pass stabilising (needs vid.stab); without it `deshake` is the fallback",
    "loudnorm": "loudness", "ebur128": "loudness meter", "sidechaincompress": "ducking", "scdet": "cut detection",
}
PROGRAMS = {
    "ffmpeg": "-version", "ffprobe": "-version", "node": "--version", "chrome": None, "blender": "--version",
    "whisper": None, "whisper-cli": None, "faster-whisper": None, "mlx_whisper": None, "whisperx": None,
    "auto-editor": "--version", "rembg": None, "yt-dlp": "--version", "deno": "--version", "manim": "--version",
    "uv": "--version",
}
# Only whether these are set is reported. Values are never read into the output.
KEYS = ["ELEVENLABS_API_KEY", "OPENAI_API_KEY", "GEMINI_API_KEY", "GOOGLE_API_KEY", "REPLICATE_API_TOKEN",
        "FAL_KEY", "RUNWAYML_API_SECRET", "PEXELS_API_KEY", "PIXABAY_API_KEY", "FREESOUND_API_KEY"]
GB = 1024 ** 3


def _text(cmd, timeout=20):
    try:
        done = run(cmd, check=False, timeout=timeout)
        return done.stdout if done.returncode == 0 else ""
    except StudioError:
        return ""


def memory():
    """(total, free now) in bytes; None where the system does not say."""
    system = platform.system()
    if system == "Darwin":
        total = _text(["sysctl", "-n", "hw.memsize"]).strip()
        stats = _text(["vm_stat"])
        page = re.search(r"page size of (\d+)", stats)
        size = int(page.group(1)) if page else 4096
        pages = {k: int(v) for k, v in re.findall(r"Pages (free|inactive|speculative|purgeable):\s+(\d+)", stats)}
        return (int(total) if total else None), (sum(pages.values()) * size if pages else None)
    if system == "Linux":
        try:
            with open("/proc/meminfo", encoding="utf-8") as f:
                kb = dict(re.findall(r"^(\w+):\s+(\d+) kB", f.read(), re.M))
            return int(kb["MemTotal"]) * 1024, int(kb.get("MemAvailable", kb["MemFree"])) * 1024
        except (OSError, KeyError):
            return None, None
    if system == "Windows":
        import ctypes

        class Status(ctypes.Structure):
            _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [
                (n, ctypes.c_ulonglong) for n in ("total", "free", "tp", "fp", "tv", "fv", "ev")]

        s = Status()
        s.length = ctypes.sizeof(Status)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s)):
            return s.total, s.free
    return None, None


def graphics():
    system = platform.system()
    nvidia = _text(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"]).strip()
    if nvidia:
        return [line.strip() for line in nvidia.splitlines()]
    if system == "Darwin":
        try:
            data = json.loads(_text(["system_profiler", "SPDisplaysDataType", "-json"]) or "{}")
            return [d.get("sppci_model", "?") + (f", {d['sppci_cores']} cores" if d.get("sppci_cores") else "")
                    for d in data.get("SPDisplaysDataType", [])]
        except json.JSONDecodeError:
            return []
    if system == "Linux":
        return [line.split(": ", 1)[-1] for line in _text(["lspci"]).splitlines() if re.search("VGA|3D|Display", line)]
    names = _text(["powershell", "-NoProfile", "-Command", "(Get-CimInstance Win32_VideoController).Name"])
    return [n.strip() for n in names.splitlines() if n.strip()]


def processor():
    system = platform.system()
    if system == "Darwin":
        name = _text(["sysctl", "-n", "machdep.cpu.brand_string"]).strip()
        fast = _text(["sysctl", "-n", "hw.perflevel0.physicalcpu"]).strip()
        return name, int(fast) if fast.isdigit() else None
    if system == "Linux":
        try:
            with open("/proc/cpuinfo", encoding="utf-8") as f:
                m = re.search(r"model name\s*:\s*(.+)", f.read())
            return (m.group(1) if m else platform.machine()), None
        except OSError:
            pass
    return platform.processor() or platform.machine(), None


def encoder_works(name):
    """Encodes a few frames. A listed hardware encoder often fails for want of the chip or driver."""
    pixels = "yuv422p10le" if "prores" in name else "yuv420p"
    done = run([find_tool("ffmpeg", True), "-hide_banner", "-loglevel", "error", "-nostdin", "-f", "lavfi", "-i",
                "testsrc2=s=640x360:r=30:d=0.2", "-pix_fmt", pixels, "-c:v", name, "-f", "null", "-"],
               check=False, timeout=40)
    return done.returncode == 0


def version_of(name, path):
    flag = PROGRAMS[name]
    if not flag:
        return ""
    lines = _text([path, flag]).splitlines()
    m = re.search(r"\d+(\.\d+)+\S*", lines[0]) if lines else None
    return m.group(0) if m else ""


def collect():
    total, free = memory()
    cpu, fast = processor()
    disk = shutil.disk_usage(os.getcwd())
    found = {}
    for name in PROGRAMS:
        path = find_tool(name)
        found[name] = {"path": path, "version": version_of(name, path)} if path else None
    has_ffmpeg = bool(found["ffmpeg"] and found["ffprobe"])
    listed = ffmpeg_list("encoders") if has_ffmpeg else set()
    filters = ffmpeg_list("filters") if has_ffmpeg else set()
    return {
        "system": f"{platform.system()} {platform.release()}", "machine": platform.machine(), "python": platform.python_version(),
        "cpu": cpu, "threads": os.cpu_count(), "fast_cores": fast,
        "memory_gb": round(total / GB, 1) if total else None, "memory_free_gb": round(free / GB, 1) if free else None,
        "disk_free_gb": round(disk.free / GB, 1), "load": round(os.getloadavg()[0], 1) if hasattr(os, "getloadavg") else None,
        "gpu": graphics(), "programs": found,
        "encoders": {e: encoder_works(e) for e in ENCODERS if e in listed},
        "filters": {f: f in filters for f in FILTERS},
        "keys_set": [k for k in KEYS if os.environ.get(k)],
    }


def advise(d):
    """Settings and warnings that follow from the facts."""
    p, notes = d["programs"], []
    ram, free = d["memory_gb"] or 8, d["memory_free_gb"] or 4
    cores = d["fast_cores"] or max(1, (d["threads"] or 2) // 2)
    # One headless browser at 1080p needs roughly 0.7 GB; 2 GB stays free for everything else.
    workers = max(1, min(cores, 8, int((free - 2) / 0.7)))
    apple = d["system"].startswith("Darwin") and d["machine"] == "arm64"
    nvidia = any("NVIDIA" in g.upper() or "GEFORCE" in g.upper() or "RTX" in g.upper() for g in d["gpu"])
    node = p["node"] and int(p["node"]["version"].split(".")[0] or 0) if p["node"] else 0
    html = bool(p["chrome"] and node >= 22)
    if not (p["ffmpeg"] and p["ffprobe"]):
        notes.append("ffmpeg and ffprobe are missing. Nothing works without them.")
    if not html:
        notes.append("Rendering HTML scenes needs Chrome, Edge or Chromium and Node 22 or newer.")
    for f, why in FILTERS.items():
        if p["ffmpeg"] and not d["filters"][f]:
            notes.append(f"This ffmpeg has no `{f}`: {why}.")
    if d["disk_free_gb"] < 20:
        notes.append(f"Only {d['disk_free_gb']} GB of disk is free. A minute of 1080p60 frames can take 10 GB.")
    if d["load"] and d["threads"] and d["load"] > d["threads"] * 0.7:
        notes.append(f"The computer is busy (load {d['load']}). Wait, or use --workers 1.")
    if free < 3:
        notes.append(f"Only {free} GB of memory is free. Close programs before 3D or 4K work.")
    hardware = [e for e, ok in d["encoders"].items() if ok and re.search("videotoolbox|nvenc|qsv|amf", e)]
    speech = ("mlx-whisper or whisper.cpp" if apple else "faster-whisper on the graphics card" if nvidia
              else "faster-whisper with int8 on the processor")
    strong = nvidia or (apple and ram >= 32)
    return {
        "html_scenes": html, "blender_scenes": bool(p["blender"]), "workers": workers,
        "preview_size": "1280x720" if ram >= 8 else "960x540",
        "final_size": "3840x2160 is realistic" if strong else "1920x1080; time one 4K frame before promising 4K",
        "blender_engine": "Cycles for final shots, EEVEE for previews" if strong else "EEVEE; Cycles only for shots that need glass or soft light",
        "draft_encoder": next((e for e in hardware if e.startswith("h264")), "libx264"),
        "final_encoder": "libx264 or libx265 (smaller files at the same quality than hardware encoders)",
        "hardware_encoders": hardware,
        "speech_to_text": f"{speech}; model {'large-v3' if ram >= 16 else 'small' if ram >= 8 else 'base'}",
        "notes": notes,
    }


def main(_, argv):
    a = argparse.ArgumentParser(prog="studio.py doctor", description="What this computer can do, and the settings that suit it.")
    a.add_argument("--json", action="store_true", help="print everything as JSON")
    a.add_argument("--save", metavar="FILE", help="also write the JSON to a file")
    o = a.parse_args(argv)
    d = collect()
    d["advice"] = advise(d)
    if o.save:
        write_json(o.save, d)
    if o.json:
        json.dump(d, sys.stdout, indent=2)
        print()
    else:
        adv = d["advice"]
        say(f"{d['system']}, {d['machine']}, {d['cpu']} ({d['threads']} threads)")
        say(f"Memory {d['memory_gb']} GB, {d['memory_free_gb']} GB free. Disk {d['disk_free_gb']} GB free. Load {d['load']}.")
        say(f"Graphics: {'; '.join(d['gpu']) or 'not found'}")
        say("Programs: " + ", ".join(f"{n} {v['version']}".strip() for n, v in d["programs"].items() if v))
        say("Missing:  " + (", ".join(n for n, v in d["programs"].items() if not v) or "nothing"))
        say("Encoders that work: " + (", ".join(e for e, ok in d["encoders"].items() if ok) or "none"))
        broken = [e for e, ok in d["encoders"].items() if not ok]
        if broken:
            say("Listed but failed when tried: " + ", ".join(broken))
        say("API keys set: " + (", ".join(d["keys_set"]) or "none"))
        say("\nSuggested settings")
        for k, v in adv.items():
            if k != "notes":
                say(f"  {k.replace('_', ' ')}: {', '.join(v) if isinstance(v, list) else v}")
        for n in adv["notes"]:
            say("  ! " + n)
    return 0 if d["programs"]["ffmpeg"] and d["programs"]["ffprobe"] else 1
