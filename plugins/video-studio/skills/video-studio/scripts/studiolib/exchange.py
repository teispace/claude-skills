"""A cut list as a timeline for an editing program: OpenTimelineIO, Final Cut Pro XML or an EDL."""

import argparse
from fractions import Fraction
from pathlib import Path
from xml.sax.saxutils import quoteattr

from .core import StudioError, say, write_json, write_text
from .timeline import Plan, rate_text


def where(c):
    return c["path"].resolve().as_uri()


def begins(c):
    """Where the clip starts in its own file."""
    return c["in"] + c["shift"]


def gaps(items, total):
    """Clips with the empty stretches between them: (start, frames, clip or None)."""
    at = 0
    for c in items:
        if c["start"] > at:
            yield at, c["start"] - at, None
        yield c["start"], c["frames"], c
        at = max(at, c["start"] + c["frames"])
    if at < total:
        yield at, total - at, None


def otio(plan, name):
    rate = float(plan.fps)

    def time(frames):
        return {"OTIO_SCHEMA": "RationalTime.1", "rate": rate, "value": float(frames)}

    def span(start, frames):
        return {"OTIO_SCHEMA": "TimeRange.1", "start_time": time(start), "duration": time(frames)}

    def base(schema, label, **more):
        return {"OTIO_SCHEMA": schema, "metadata": {}, "name": label, "effects": [], "markers": [], "enabled": True, **more}

    def clip(c, frames, sound=False):
        if c is None or c["path"] is None:
            return base("Gap.1", "", source_range=span(0, frames))
        h = plan.heard(c) if sound else c
        length = frames if c["still"] else round((plan.info(h)["duration"] or 0) * plan.fps)
        reference = {"OTIO_SCHEMA": "ExternalReference.1", "metadata": {}, "name": h["path"].name, "available_range": span(0, length),
                     "available_image_bounds": None, "target_url": where(h)}
        effects = [] if c["speed"] == 1 else [{"OTIO_SCHEMA": "LinearTimeWarp.1", "metadata": {}, "name": "", "effect_name": "LinearTimeWarp", "enabled": True, "time_scalar": float(c["speed"])}]
        data = base("Clip.2", c.get("note") or h["path"].stem, source_range=span(round(begins(h) * plan.fps), frames), media_references={"DEFAULT_MEDIA": reference},
                    active_media_reference_key="DEFAULT_MEDIA")
        data["effects"] = effects
        return data

    def row(kind, label, children):
        return base("Track.1", label, kind=kind, source_range=None, children=children)

    main = []
    for c in plan.clips:
        d = next((d for _s, d, _a, b in plan.joins if b is c), 0)
        if d:
            main.append({"OTIO_SCHEMA": "Transition.1", "metadata": {}, "name": "Dissolve", "transition_type": "SMPTE_Dissolve", "in_offset": time(d // 2), "out_offset": time(d - d // 2)})
        main.append(clip(c, c["frames"]))
    tracks = [row("Video", "Film", main)]
    for label, items in (("Cover", plan.cover), ("Overlay", plan.over)):
        if items:
            if any(a["start"] + a["frames"] > b["start"] for a, b in zip(items, items[1:])):
                say(f"  ! {label.lower()} pictures that lie over each other are written one after another; check that track")
            tracks.append(row("Video", label, [clip(c, n) for _, n, c in gaps(items, plan.frames)]))
    tracks.append(row("Audio", "Speech", [clip(None if c.get("mute") or c["still"] or not plan.info(plan.heard(c))["audio"] else c, c["frames"], True) for c in plan.clips]))
    for i, s in enumerate(plan.sounds, 1):
        tracks.append(row("Audio", f"Sound {i}", [clip(c, n) for _, n, c in gaps([s], plan.frames)]))
    return {"OTIO_SCHEMA": "Timeline.1", "metadata": {}, "name": name, "global_start_time": None, "tracks": base("Stack.1", "tracks", source_range=None, children=tracks)}


def fcpxml(plan, name):
    frame = 1 / plan.fps

    def t(frames):
        value = Fraction(frames) * frame
        return f"{value.numerator}/{value.denominator}s" if value.denominator > 1 else f"{value.numerator}s"

    assets, lines = {}, []

    def asset(c):
        key = str(c["path"].resolve())
        if key not in assets:
            info = None if c["still"] else plan.info(c)
            long = "0s" if info is None else t(int((info["duration"] or 0) * plan.fps))
            kinds = ' hasVideo="1"' if info is None or info["video"] else ""
            kinds += ' hasAudio="1" audioSources="1" audioChannels="2" audioRate="48000"' if info and info["audio"] else ""
            assets[key] = (f"a{len(assets) + 1}", f'<asset id="a{len(assets) + 1}" name={quoteattr(c["path"].name)} start="0s" duration="{long}"{kinds} format="{"still" if info is None else "r1"}">'
                                                  f'<media-rep kind="original-media" src={quoteattr(where(c))}/></asset>')
        return assets[key][0]

    def element(c, offset, lane="", inner=""):
        label = quoteattr(c.get("note") or c["path"].stem)
        if c["still"]:
            return f'<video ref="{asset(c)}"{lane} offset="{offset}" name={label} start="0s" duration="{t(c["frames"])}">{inner}</video>'
        start = t(round(begins(c) * plan.fps / c["speed"]))
        warp = ""
        if c["speed"] != 1:
            whole = Fraction(str(plan.info(c)["duration"]))
            long = whole / c["speed"]
            warp = (f'<timeMap><timept time="0s" value="0s" interp="smooth2"/><timept time="{long.limit_denominator(90000)}s" '
                    f'value="{whole.limit_denominator(90000)}s" interp="smooth2"/></timeMap>')
        volume = f'<adjust-volume amount="{-96 if c.get("mute") else float(c.get("gain", 0))}dB"/>' if c.get("mute") or c.get("gain") else ""
        return f'<asset-clip ref="{asset(c)}"{lane} offset="{offset}" name={label} start="{start}" duration="{t(c["frames"])}">{warp}{volume}{inner}</asset-clip>'

    for c in plan.clips:
        inside, origin = [], Fraction(0) if c["still"] else Fraction(round(begins(c) * plan.fps / c["speed"]))
        for lane, items in ((1, plan.cover), (2, plan.over), (-1, plan.sounds)):
            for x in items:
                if c["start"] <= x["start"] < c["start"] + c["frames"] and x["path"]:
                    inside.append(element(x, t(origin + x["start"] - c["start"]), f' lane="{lane}"'))
        if c["path"] is None:
            lines.append(f'<gap name="Gap" offset="{t(c["start"])}" start="0s" duration="{t(c["frames"])}">{"".join(inside)}</gap>')
            continue
        d = next((x for x in plan.joins if x[3] is c), None)
        if d:
            lines.append(f'<transition name="Cross Dissolve" offset="{t(d[0])}" duration="{t(d[1])}"/>')
        lines.append(element(c, t(c["start"]), inner="".join(inside)))
    body = "\n            ".join(lines)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE fcpxml>
<fcpxml version="1.10">
  <resources>
    <format id="r1" frameDuration="{t(1)}" width="{plan.width}" height="{plan.height}" colorSpace="1-1-1 (Rec. 709)"/>
    <format id="still" name="FFVideoFormatRateUndefined"/>
    {"".join(x for _, x in assets.values())}
  </resources>
  <library><event name={quoteattr(name)}><project name={quoteattr(name)}>
        <sequence format="r1" duration="{t(plan.frames)}" tcStart="0s" tcFormat="NDF" audioLayout="stereo" audioRate="48k"><spine>
            {body}
        </spine></sequence>
  </project></event></library>
</fcpxml>
"""


def edl(plan, name):
    """CMX 3600: one picture track, cuts and dissolves. The oldest format, which everything reads."""
    base = round(plan.fps)

    def code(frames):
        return f"{frames // (3600 * base):02}:{frames // (60 * base) % 60:02}:{frames // base % 60:02}:{frames % base:02}"

    lines = [f"TITLE: {name}", "FCM: NON-DROP FRAME", ""]
    hour = 3600 * base
    for i, c in enumerate(plan.clips, 1):
        d = next((d for _s, d, _a, b in plan.joins if b is c), 0)
        start = 0 if c["path"] is None else round(begins(c) * plan.fps)
        used = round(c["frames"] * c["speed"])
        reel = "BL" if c["path"] is None else "AX"
        lines.append(f"{i:03}  {reel:<8} V     {'D    ' + format(d, '03') if d else 'C       '} {code(start)} {code(start + used)} {code(hour + c['start'])} {code(hour + c['start'] + c['frames'])}")
        if c["speed"] != 1:
            lines.append(f"M2   {reel:<8} {float(c['speed'] * plan.fps):06.1f} {code(start)}")
        if c["path"]:
            lines.append(f"* FROM CLIP NAME: {c['path'].name}")
        if c.get("note"):
            lines.append(f"* COMMENT: {c['note']}")
    if plan.cover or plan.over or plan.sounds:
        say("  ! an EDL holds one picture track: covers, overlays and sounds are left out. Use .otio or .fcpxml for them.")
    return "\n".join(lines) + "\n"


def main(_, argv):
    a = argparse.ArgumentParser(prog="studio.py export", description="Write a cut list as a timeline: .otio (Resolve, Premiere), .fcpxml (Final Cut Pro, Resolve) or .edl (nearly everything). "
                                                                     "Cuts, order, speed, covers and sounds travel. Crops, colour filters, moves and fades do not.")
    a.add_argument("list")
    a.add_argument("-o", "--out", required=True)
    a.add_argument("--name")
    o = a.parse_args(argv)
    plan, out = Plan(o.list), Path(o.out)
    if any("%" in c["path"].name for c in [*plan.clips, *plan.cover, *plan.over] if c["path"]):
        raise StudioError("Numbered pictures cannot be exported. Join them into a .mov with transparency first; see video-edit/references/effects.md.")
    name, kind = o.name or out.stem, out.suffix.lower()
    if kind == ".otio":
        write_json(out, otio(plan, name))
    elif kind == ".fcpxml":
        write_text(out, fcpxml(plan, name))
    elif kind == ".edl":
        write_text(out, edl(plan, name))
    else:
        raise StudioError("The name must end in .otio, .fcpxml or .edl.")
    lost = sum(1 for c in [*plan.clips, *plan.cover] if any(c.get(k) for k in ("filter", "audio_filter", "move", "reverse")) or "x" in c or "y" in c)
    say(f"{out}: {len(plan.clips)} clips at {rate_text(plan.fps)}" + (f". {lost} have crops, moves, colour or reverse that must be made again in the editor." if lost else ""))
