"""Cutting, checked to the frame. Every frame of the test clips has its own shade of grey, so a wrong frame shows."""

import json
import shutil
import tempfile
import unittest
import xml.etree.ElementTree as ET
from fractions import Fraction
from pathlib import Path

from test_studio import FFMPEG, core, ff, studio
from studiolib import timeline


def greys(path):
    """The mean brightness of every frame."""
    # The first 64 of 96 bytes of an 8x8 yuv420p frame are its brightness. No other format, so no version of ffmpeg stretches the range.
    raw = core.ffmpeg("-loglevel", "error", "-i", path, "-map", "0:v:0", "-vf", "scale=8:8:flags=area,format=yuv420p", "-f", "rawvideo", "-", binary=True).stdout
    return [sum(raw[i:i + 64]) / 64 for i in range(0, len(raw), 96)]


class Rates(unittest.TestCase):
    def test_broadcast_rates_are_exact(self):
        self.assertEqual(timeline.rate_of(29.97), Fraction(30000, 1001))
        self.assertEqual(timeline.rate_of("24000/1001"), Fraction(24000, 1001))
        self.assertEqual(timeline.rate_of(25), 25)
        self.assertEqual(timeline.rate_text(timeline.rate_of(23.976)), "24000/1001")


@unittest.skipUnless(FFMPEG, "needs ffmpeg")
class Editing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = Path(tempfile.mkdtemp(prefix="edit test "))
        # Frame n of up.mp4 has brightness 20 + 3n; down.mp4 falls the same way.
        for name, light, tone in (("up", "20+3*N", 440), ("down", "200-3*N", 880)):
            ff("-f", "lavfi", "-i", f"nullsrc=s=64x36:r=30:d=2,geq=lum='{light}':cb=128:cr=128", "-f", "lavfi", "-i", f"sine={tone}:sample_rate=48000:duration=2",
               "-c:v", "libx264", "-crf", "8", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", cls.d / f"{name}.mp4")
        ff("-f", "lavfi", "-i", "color=white:s=64x36", "-frames:v", "1", cls.d / "white.png")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.d, ignore_errors=True)

    def cut(self, name, *more, ok=0, **data):
        plan = self.d / f"{name}.json"
        core.write_json(plan, {"fps": 30, "width": 64, "height": 36, **data})
        out = self.d / f"{name}.mov"
        done = studio("assemble", plan, "-o", out, *more, ok=ok)
        return done if ok else greys(out)

    def near(self, got, want, by=1.6):
        self.assertEqual(len(got), len(want))
        for i, (g, w) in enumerate(zip(got, want)):
            self.assertAlmostEqual(g, w, delta=by, msg=f"frame {i} of {len(want)}: {got}")

    def test_every_frame_is_the_right_one(self):
        got = self.cut("plain", clips=[{"file": "up.mp4", "in": 0.5, "out": 1}, {"file": "down.mp4", "in": 0, "out": 0.4}, {"file": "up.mp4", "in": 1.9, "out": 2}])
        self.near(got, [20 + 3 * n for n in range(15, 30)] + [200 - 3 * n for n in range(12)] + [20 + 3 * n for n in range(57, 60)])

    def test_speed_and_reverse(self):
        got = self.cut("fast", clips=[{"file": "up.mp4", "in": 0, "out": 1, "speed": 2}, {"file": "up.mp4", "in": 0.5, "out": 1, "reverse": True}])
        self.near(got[:15], [20 + 6 * n for n in range(15)], 3.5)
        self.near(got[15:], [20 + 3 * n for n in range(29, 14, -1)], 3.5)

    def test_dissolve_keeps_the_length(self):
        got = self.cut("soft", clips=[{"file": "up.mp4", "in": 0, "out": 1}, {"file": "down.mp4", "in": 1, "out": 2, "dissolve": 0.4}])
        self.assertEqual(len(got), 60)
        self.near(got[:24], [20 + 3 * n for n in range(24)])
        self.near(got[36:], [200 - 3 * n for n in range(36, 60)])
        self.assertTrue(got[24] < got[30] + 12)

    def test_cover_overlay_and_colour(self):
        got = self.cut("over", clips=[{"file": "up.mp4", "in": 0, "out": 1}, {"colour": "black", "out": 0.2}], cover=[{"file": "down.mp4", "in": 0, "out": 0.2, "at": 0.3}],
                       overlay=[{"file": "white.png", "at": 0.6, "out": 0.2}])
        want = [20 + 3 * n for n in range(30)] + [16] * 6
        want[9:15] = [200 - 3 * n for n in range(6)]
        want[18:24] = [235] * 6
        self.near(got, want, 2.5)

    def test_fades_and_moves(self):
        got = self.cut("fades", clips=[{"file": "white.png", "out": 1, "fade_in": 0.3, "fade_out": 0.3, "move": {"from": [0.5, 0.5, 1], "to": [1, 0, 1.4]}}])
        self.assertEqual(len(got), 30)
        self.assertLess(got[0], 40)
        self.assertGreater(got[15], 230)
        self.assertLess(got[-1], 80)

    def test_blurred_sides(self):
        self.assertEqual(len(self.cut("tall", width=36, height=64, fit="blur", clips=[{"file": "up.mp4", "in": 0, "out": 0.5}, {"file": "down.mp4", "in": 0.5, "out": 1, "dissolve": 0.2}])), 30)

    def test_broadcast_rate_and_sound_stay_in_step(self):
        plan, out = self.d / "ntsc.json", self.d / "ntsc.mp4"
        core.write_json(plan, {"fps": 29.97, "width": 64, "height": 36, "clips": [{"file": "up.mp4", "in": 0.1, "out": 0.43}] * 20,
                               "sounds": [{"file": "down.mp4", "at": 1, "duck": True, "gain": -6, "fade_in": 0.2, "fade_out": 0.5}]})
        studio("assemble", plan, "-o", out)
        info = core.probe(out)
        self.assertEqual(info["video"]["rate"], "30000/1001")
        self.assertEqual(len(greys(out)), 200)
        self.assertLess(abs(info["video"]["duration"] - info["audio"]["duration"]), 0.03)

    def test_sound_runs_ahead_of_the_picture(self):
        self.cut("lead", clips=[{"file": "up.mp4", "in": 0, "out": 1}, {"file": "down.mp4", "in": 0.5, "out": 1.5, "lead": 0.3}])
        level = core.ffmpeg("-i", self.d / "lead.mov", "-ss", "0.75", "-t", "0.2", "-af", "highpass=f=800,highpass=f=800,volumedetect", "-vn", "-f", "null", "-").stderr
        early = core.ffmpeg("-i", self.d / "lead.mov", "-ss", "0.3", "-t", "0.2", "-af", "highpass=f=800,highpass=f=800,volumedetect", "-vn", "-f", "null", "-").stderr
        loud = [float(x.split("mean_volume: ")[1].split(" dB")[0]) for x in (level, early)]
        self.assertGreater(loud[0], loud[1] + 6)

    def test_mistakes_are_explained(self):
        long = {"file": "up.mp4", "in": 0, "out": 2}
        for clips, text in (([long, {**long, "dissolve": 0.4}], "no more material"), ([{**long, "speed": 50}], "speed"), ([{"source": "x", "in": 0, "out": 1}], "no source")):
            self.assertIn(text, self.cut("bad", clips=clips, ok=2).stderr)

    def test_one_changed_line_makes_one_piece(self):
        clips = [{"file": "up.mp4", "in": 0, "out": 0.5}, {"file": "down.mp4", "in": 0, "out": 0.5}]
        self.cut("again", clips=clips)
        clips[1]["out"] = 0.6
        core.write_json(self.d / "again.json", {"fps": 30, "width": 64, "height": 36, "clips": clips})
        self.assertIn("(1 new)", studio("assemble", self.d / "again.json", "-o", self.d / "again.mov", "--tidy").stdout)
        self.assertEqual(len(greys(self.d / "again.mov")), 33)
        studio("assemble", self.d / "again.json", "-o", self.d / "part.mov", "--from", "0.6", "--to", "0.8")
        self.assertLess(len(greys(self.d / "part.mov")), 33)

    def test_prores_master_and_proxies(self):
        folder = self.d / "raw"
        folder.mkdir(exist_ok=True)
        shutil.copy(self.d / "up.mp4", folder)
        studio("proxy", folder, "-o", self.d / "small", "--height", "18")
        plan = self.d / "master.json"
        core.write_json(plan, {"fps": 30, "width": 64, "height": 36, "clips": [{"file": "raw/up.mp4", "in": 0.2, "out": 0.7}]})
        studio("assemble", plan, "-o", self.d / "master.mov", "--codec", "prores")
        self.assertEqual(core.probe(self.d / "master.mov")["video"]["codec"], "prores")
        studio("assemble", plan, "-o", self.d / "look.mp4", "--proxies", self.d / "small")
        self.assertEqual(core.probe(self.d / "look.mp4")["video"]["width"], 32)
        self.near(greys(self.d / "look.mp4"), greys(self.d / "master.mov"), 3)

    def test_two_recordings_line_up(self):
        a, b = self.d / "room.wav", self.d / "camera.wav"
        ff("-f", "lavfi", "-i", "anoisesrc=r=48000:d=24:seed=7", "-af", "volume='pow(abs(sin(t*1.7)*sin(t*2.9+1)*sin(t*0.61)),2)':eval=frame", a)
        ff("-ss", "3.217", "-t", "15", "-i", a, "-af", "volume=-9dB,lowpass=f=3000", b)
        out = self.d / "sync.json"
        studio("sync", a, b, "-o", out)
        data = core.read_json(out)
        self.assertAlmostEqual(data["sources"]["camera"]["offset"], -3.217, delta=0.012)
        self.assertEqual(data["sound"], "room")

    def test_words_follow_the_cut_and_fillers_go(self):
        words = [{"word": w, "start": s, "end": s + 0.15} for w, s in (("so", 0.1), ("um", 0.5), ("yes", 1.1), ("no", 1.6))]
        core.write_json(self.d / "words.json", {"words": words})
        studio("pauses", self.d / "up.mp4", "-o", self.d / "clean.json", "--words", self.d / "words.json", "--drop", "Um,uh")
        clips = core.read_json(self.d / "clean.json")["clips"]
        self.assertEqual(len(clips), 2)
        studio("captions", "retime", self.d / "clean.json", "--words", self.d / "words.json", "-o", self.d / "moved.json")
        moved = core.read_json(self.d / "moved.json")["words"]
        self.assertEqual([w["word"] for w in moved], ["so", "yes", "no"])
        self.assertAlmostEqual(moved[1]["start"], 1.1 - 0.21, delta=0.04)

    def test_split_and_chapters(self):
        long = self.d / "long.mp4"
        ff("-f", "lavfi", "-i", "color=gray:s=64x36:r=10:d=40", "-g", "10", "-pix_fmt", "yuv420p", long)
        studio("split", long, "-o", self.d / "bits", "--every", "15")
        self.assertEqual(len(list((self.d / "bits").glob("*.mp4"))), 3)
        marks = self.d / "marks.txt"
        core.write_text(marks, "0:00 Start\n0:12 The middle = half\n0:25 End\n")
        self.assertIn("3 chapters inside", studio("chapters", long, marks, "-o", self.d / "marked.mp4").stdout)
        core.write_text(marks, "0:03 Late\n0:06 Short\n")
        self.assertIn("begin at 0:00", studio("chapters", long, marks, ok=2).stderr)

    def test_timelines_for_other_editors(self):
        plan = self.d / "send.json"
        core.write_json(plan, {"fps": 29.97, "width": 64, "height": 36, "clips": [
            {"file": "up.mp4", "in": 0, "out": 1, "note": "A & B"}, {"file": "down.mp4", "in": 0.5, "out": 1.5, "dissolve": 0.4}, {"file": "up.mp4", "in": 0, "out": 1, "speed": 2}, {"file": "white.png", "out": 1}],
            "cover": [{"file": "down.mp4", "in": 0, "out": 0.3, "at": 0.2}], "sounds": [{"file": "up.mp4", "at": 0.5}]})
        for end in ("otio", "fcpxml", "edl"):
            studio("export", plan, "-o", self.d / f"send.{end}")
        data = json.loads((self.d / "send.otio").read_text(encoding="utf-8"))
        self.assertEqual([t["kind"] for t in data["tracks"]["children"]], ["Video", "Video", "Audio", "Audio"])
        tree = ET.parse(self.d / "send.fcpxml")
        self.assertEqual(len(tree.findall(".//spine/asset-clip")), 3)
        self.assertEqual(tree.find(".//format").get("frameDuration"), "1001/30000s")
        self.assertIn("D    012", (self.d / "send.edl").read_text(encoding="utf-8"))
        try:
            import opentimelineio
        except ImportError:
            return
        film = opentimelineio.adapters.read_from_file(str(self.d / "send.otio"))
        self.assertEqual(round(film.duration().value), timeline.Plan(plan).frames)

    def test_a_long_film_is_delivered_in_parts(self):
        from studiolib import deliver
        old, deliver.PART = deliver.PART, 0.5
        try:
            deliver.make(self.d / "up.mp4", "web", {"codec": "h264", "crf": 12, "audio_kbps": 128, "size": [64, 36]}, self.d / "parts.mp4", None, 0.5, 0.5, None)
        finally:
            deliver.PART = old
        self.near(greys(self.d / "parts.mp4"), [20 + 3 * n for n in range(60)], 2.5)
        self.assertFalse((self.d / "parts_parts").exists())


if __name__ == "__main__":
    unittest.main()
