"""Runs the real command line on small made-up clips. Needs ffmpeg; browser and Blender tests skip without them."""

import csv
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "plugins/video-studio/skills/video-studio/scripts"
sys.path.insert(0, str(SCRIPTS))
sys.dont_write_bytecode = True

from studiolib import beats, captions, check, core, cut, fx, study  # noqa: E402

FFMPEG = shutil.which("ffmpeg")


def can_draw():
    node = core.find_tool("node")
    if not (node and core.find_tool("chrome")):
        return False
    return int(subprocess.run([node, "--version"], capture_output=True, text=True).stdout.strip("v\n").split(".")[0]) >= 22


def studio(*args, cwd=None, ok=0):
    done = subprocess.run([sys.executable, str(SCRIPTS / "studio.py"), *map(str, args)], cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                          env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    if ok is not None and done.returncode != ok:
        raise AssertionError(f"studio.py {' '.join(map(str, args))} ended with {done.returncode}\n{done.stdout}\n{done.stderr}")
    return done


def ff(*args):
    subprocess.run([FFMPEG, "-v", "error", "-y", *map(str, args)], check=True)


class Pure(unittest.TestCase):
    def test_a_beat_is_whole_frames(self):
        self.assertEqual(beats.beat_frames(60, 120), 30)
        with self.assertRaisesRegex(core.StudioError, "Nearest"):
            beats.beat_frames(30, 128)

    def test_grid_length_ends_on_a_beat(self):
        self.assertEqual(beats.new_grid(30, 120, 10.2)["length"] % 15, 0)

    def test_grid_problems(self):
        grid = {**beats.new_grid(30, 120, 4), "scenes": [{"name": "a", "in": 0, "out": 60}, {"name": "b", "in": 62, "out": 120}],
                "words": [{"text": "far too many words for so short a time", "in": 0, "out": 10}]}
        errors, warnings = beats.problems(grid, Path("."))
        self.assertTrue(any("Nothing on screen" in e for e in errors))
        self.assertTrue(any("to read" in w for w in warnings))
        self.assertTrue(any("after a beat" in w for w in warnings))

    def test_grid_overlap_and_layers(self):
        grid = {**beats.new_grid(30, 120, 2), "scenes": [{"name": "a", "in": 0, "out": 60}, {"name": "b", "in": 15, "out": 45}]}
        self.assertTrue(beats.problems(grid, Path("."))[0])
        grid["scenes"][1]["layer"] = True
        self.assertEqual(beats.problems(grid, Path("."))[0], [])

    def test_pauses_leave_speech_with_air(self):
        self.assertEqual(cut.keep_parts([(1, 2), (4, float("inf"))], 5, 0.1, 0.2), [[0, 1.1], [1.9, 4.1]])
        self.assertEqual(cut.keep_parts([], 5, 0.1, 0.2), [[0, 5]])
        self.assertEqual(cut.keep_parts([(0, float("inf"))], 5, 0.1, 0.2), [])

    def test_word_times_from_every_tool(self):
        want = [("Hello", 0.0, 0.5), ("world.", 0.5, 1.0)]
        whisper = {"segments": [{"words": [{"word": " Hello", "start": 0, "end": 0.5}, {"word": " world.", "start": 0.5, "end": 1}]}]}
        cpp = {"transcription": [{"text": " Hello world.", "offsets": {"from": 0, "to": 1000}, "tokens": [
            {"text": "[_BEG_]", "offsets": {"from": 0, "to": 0}}, {"text": " Hello", "offsets": {"from": 0, "to": 500}},
            {"text": " world", "offsets": {"from": 500, "to": 900}}, {"text": ".", "offsets": {"from": 900, "to": 1000}}]}]}
        plain = [{"word": "Hello", "start": 0, "end": 0.5}, {"text": "world.", "start": 0.5, "end": 1}]
        for data in (whisper, cpp, plain):
            self.assertEqual([(w["word"], w["start"], w["end"]) for w in captions.read_words(data)], want)
        with self.assertRaisesRegex(core.StudioError, "word times"):
            captions.read_words({"segments": [{"text": "Hello"}]})

    def test_captions_break_well(self):
        text = "This is the first sentence. And here is a second one, which is a good deal longer than the first and must be broken."
        words = [{"word": w, "start": i * 0.3, "end": i * 0.3 + 0.28} for i, w in enumerate(text.split())]
        cues = captions.make_cues(words)
        self.assertEqual(cues[0]["text"], "This is the first sentence.")
        self.assertEqual(" ".join(c["text"].replace("\n", " ") for c in cues), text)
        self.assertEqual([n for n in captions.lint(cues) if n[0] == "wrong"], [])
        self.assertTrue(all(len(x) <= 42 for c in cues for x in c["text"].split("\n")))

    def test_marks_do_not_count_as_letters(self):
        self.assertEqual(captions.width_of("नमस्ते"), 4)  # four letters; the sign and the joiner sit on them
        self.assertEqual(captions.width_of("字幕"), 4)

    def test_subtitle_files_round_trip(self):
        cues = [{"start": 1.5, "end": 3.25, "text": "Fish & chips\n<now>"}]
        with tempfile.TemporaryDirectory() as d:
            for end, text in ((".vtt", captions.vtt(cues)), (".srt", captions.srt([{**cues[0], "text": "Fish & chips\nnow"}]))):
                p = Path(d, "x" + end)
                p.write_text(text, encoding="utf-8")
                got = captions.read_cues(p)[0]
                self.assertEqual((got["start"], got["end"]), (1.5, 3.25))
                self.assertIn("Fish & chips", got["text"])
        self.assertEqual(captions.stamp(3661.0015), "01:01:01,002")

    def test_lint_finds_overlap_and_speed(self):
        notes = captions.lint([{"start": 0, "end": 2, "text": "x" * 90}, {"start": 1, "end": 3, "text": "ok"}])
        self.assertTrue(any(k == "wrong" and "next one" in t for k, t in notes))
        self.assertTrue(any("characters a second" in t for _, t in notes))

    def test_effects_repeat_exactly(self):
        for kind in fx.KINDS:
            a = fx.make(kind, 0.2, seed=3)
            self.assertEqual(a, fx.make(kind, 0.2, seed=3), kind)
            self.assertLessEqual(max(map(abs, a)), 0.71, kind)

    def test_presets_are_complete(self):
        table = json.loads(check.PRESETS.read_text(encoding="utf-8"))
        self.assertRegex(table["checked"], r"^\d{4}-\d\d-\d\d$")
        for name, p in table["presets"].items():
            self.assertTrue(p["for"] and isinstance(p["unsure"], list), name)
            self.assertTrue(p["sources"] or p["unsure"] or name in ("square", "feed", "web", "master"), f"{name} has no source and does not say so")
            self.assertTrue("mbps" in p or "crf" in p or p["codec"] == "prores", name)
            if "safe" in p:
                self.assertTrue(sum(p["safe"][::2]) < 0.7 and p["unsure"], name)


@unittest.skipUnless(FFMPEG, "ffmpeg is not installed")
class Media(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.TemporaryDirectory()
        cls.d = Path(cls.dir.name).resolve()
        cls.sample = cls.d / "sample one.mp4"
        # Three different pictures, one a second, and a click track at 120 bpm.
        ff("-f", "lavfi", "-i", "testsrc=s=320x180:r=30:d=1", "-f", "lavfi", "-i", "mandelbrot=s=320x180:r=30", "-f", "lavfi", "-i", "smptebars=s=320x180:r=30:d=1",
           "-f", "lavfi", "-i", "aevalsrc='0.8*sin(2*PI*1000*t)*exp(-60*mod(t,0.5))':s=48000:d=6", "-filter_complex",
           "[1]trim=duration=1,setpts=PTS-STARTPTS,format=yuv420p[m];[0]format=yuv420p[a];[2]format=yuv420p[c];[a][m][c]concat=n=3:v=1:a=0,loop=1:90:0[v]",
           "-map", "[v]", "-map", "3:a", "-t", "6", "-c:a", "aac", "-pix_fmt", "yuv420p", cls.sample)

    @classmethod
    def tearDownClass(cls):
        cls.dir.cleanup()

    def test_doctor_runs(self):
        d = json.loads(studio("doctor", "--json").stdout)
        self.assertTrue(d["programs"]["ffmpeg"])
        self.assertGreaterEqual(d["advice"]["workers"], 1)
        self.assertTrue(d["encoders"]["libx264"])

    def test_doctor_never_prints_a_key(self):
        os.environ["ELEVENLABS_API_KEY"] = "not-a-real-key-1234"
        try:
            text = studio("doctor", "--json").stdout
        finally:
            del os.environ["ELEVENLABS_API_KEY"]
        self.assertIn("ELEVENLABS_API_KEY", text)
        self.assertNotIn("not-a-real-key-1234", text)

    def test_study_finds_cuts_and_tempo(self):
        out = self.d / "study"
        studio("study", self.sample, "-o", out)
        data = json.loads((out / "study.json").read_text(encoding="utf-8"))
        self.assertEqual([s["start"] for s in data["shots"]], [0, 1, 2, 3, 4, 5])
        self.assertAlmostEqual(data["tempo"]["bpm"], 120, delta=1)
        self.assertEqual(data["cuts_on_beat"], 1)
        for p in data["pictures"]:
            self.assertGreater((out / p).stat().st_size, 1000)
        self.assertIn("What must not be copied", (out / "study.md").read_text(encoding="utf-8"))

    def test_no_tempo_where_there_is_none(self):
        self.assertIsNone(study.tempo([0.1] * 1000))
        self.assertIsNone(study.tempo([1.0]))

    def test_sheet_and_strip(self):
        studio("sheet", self.sample, "-o", self.d / "a.jpg", "--count", 6)
        studio("strip", self.sample, "-o", self.d / "b.jpg", "--at", 0.9)
        self.assertTrue((self.d / "a.jpg").stat().st_size and (self.d / "b.jpg").stat().st_size)
        self.assertIn("Ask for", studio("sheet", self.sample, "-o", self.d / "c.jpg", "--every", 0.01, ok=2).stderr)

    def test_catalog_marks_copies_and_reads_once(self):
        folder = self.d / "footage"
        (folder / "day 1").mkdir(parents=True)
        shutil.copy(self.sample, folder / "day 1" / "a.mp4")
        shutil.copy(self.sample, folder / "b.mp4")
        (folder / "broken.mp4").write_bytes(b"not a film")
        studio("catalog", folder)
        studio("catalog", folder)
        rows = {r["file"]: r for r in json.loads((folder / "_catalog/catalog.json").read_text(encoding="utf-8"))["files"]}
        self.assertEqual(rows["day 1/a.mp4"]["copy_of"], "b.mp4")
        self.assertIn("error", rows["broken.mp4"])
        self.assertTrue((folder / "_catalog" / rows["b.mp4"]["sheet"]).is_file())

    def test_project_film_from_start_to_upload(self):
        root = self.d / "my project"
        studio("new", root)
        self.assertIn("already", studio("new", root, ok=2).stderr)
        studio("add", "First Film", "--project", root, "--seconds", 4, "--also", "9:16")
        self.assertIn("Nearest", studio("add", "bad", "--project", root, "--bpm", 128, ok=2).stderr)
        self.assertFalse((root / "videos/bad").exists())
        film = root / "videos/first-film"
        shutil.copy(self.sample, root / "raw/clip.mp4")
        studio("beats", "scene", "one", "--beats", 4, "--engine", "footage", "--source", "raw/clip.mp4", cwd=film)
        studio("beats", "scene", "two", "--beats", 4, "--engine", "footage", "--source", "raw/clip.mp4", "--source-start", 2, cwd=film)
        studio("fx", "thud", "-o", root / "audio/effects/thud.wav")
        studio("fx", "rhythm", "--seconds", 4, "-o", root / "audio/music/rhythm.wav")
        studio("beats", "sound", "audio/effects/thud.wav", "--start", 4, cwd=film)
        grid = core.read_json(film / "beats.json")
        grid["music"] = {"file": "audio/music/rhythm.wav", "gain": -6}
        core.write_json(film / "beats.json", grid)
        studio("beats", "check", cwd=film)
        studio("mix", cwd=film)
        first = studio("render", "--size", "320x180", cwd=film).stdout
        self.assertIn("120 frames drawn, 0 kept", first)
        (film / "work/frames/320x180/one/f00007.png").unlink()
        self.assertIn("1 frames drawn, 119 kept", studio("render", "--size", "320x180", cwd=film).stdout)
        master = film / "review/first-film-320x180.mp4"
        report = json.loads(studio("check", master, "--json", cwd=film).stdout)
        self.assertTrue(report["passed"], report["notes"])
        self.assertEqual(report["media"]["video"]["frames"], 120)
        self.assertEqual(report["media"]["video"]["matrix"], "bt709")
        self.assertIn("another shape", studio("deliver", master, "--for", "shorts", ok=2).stderr)
        studio("deliver", master, "--for", "web", "-o", film / "out")
        studio("check", film / "out/first-film-320x180-web.mp4", "--for", "web")
        studio("licences", "check", cwd=root)  # fx wrote its own rows
        with open(root / "licences.csv", encoding="utf-8", newline="") as f:
            self.assertEqual(len(list(csv.DictReader(f))), 2)
        shutil.copy(self.sample, root / "broll/stock/x.mp4")
        self.assertIn("no row: broll/stock/x.mp4", studio("licences", "check", cwd=root, ok=1).stdout)
        # A changed scene is drawn again; the untouched one is kept.
        grid["scenes"][1]["start"] = 1
        core.write_json(film / "beats.json", grid)
        self.assertIn("60 frames drawn, 60 kept", studio("render", "--size", "320x180", cwd=film).stdout)

    def test_music_goes_down_under_the_voice(self):
        root = self.d / "duck"
        studio("new", root)
        studio("add", "v", "--project", root, "--seconds", 6)
        film = root / "videos/v"
        ff("-f", "lavfi", "-i", "sine=3000:r=48000:d=6", root / "audio/music/m.wav")
        ff("-f", "lavfi", "-i", "sine=200:r=48000:d=2", "-af", "volume=8dB", root / "audio/voice/v.wav")
        grid = core.read_json(film / "beats.json")
        grid.update(music={"file": "audio/music/m.wav", "fade": 0}, voice=[{"file": "audio/voice/v.wav", "at": 60}])
        core.write_json(film / "beats.json", grid)
        studio("mix", cwd=film)

        def level(start):
            text = core.ffmpeg("-ss", str(start), "-t", "1", "-i", film / "work/mix.wav", "-af", "highpass=f=2000,highpass=f=2000,volumedetect", "-f", "null", "-").stderr
            return float(re.search(r"mean_volume: (-?[\d.]+)", text).group(1))

        self.assertGreater(level(0.5) - level(2.5), 6)
        self.assertLess(abs(level(0.5) - level(5)), 1.5)

    def test_paid_voice_asks_first_and_keeps_lines(self):
        import base64
        import http.server
        import threading
        asked = []
        ff("-f", "lavfi", "-i", "sine=300:d=0.6", self.d / "said.mp3")
        sound = base64.b64encode((self.d / "said.mp3").read_bytes()).decode()

        class Fake(http.server.BaseHTTPRequestHandler):
            def do_POST(self):
                asked.append((self.path, self.headers["xi-api-key"], json.loads(self.rfile.read(int(self.headers["content-length"])))))
                text = asked[-1][2]["text"]
                body = json.dumps({"audio_base64": sound, "alignment": {
                    "characters": list(text), "character_start_times_seconds": [i * 0.05 for i in range(len(text))],
                    "character_end_times_seconds": [i * 0.05 + 0.05 for i in range(len(text))]}}).encode()
                self.send_response(200)
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *a):
                pass

        server = http.server.HTTPServer(("127.0.0.1", 0), Fake)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        root = self.d / "spoken"
        studio("new", root)
        studio("add", "v", "--project", root, "--seconds", 4)
        film = root / "videos/v"
        core.write_json(film / "voice.json", {"language": "en", "voice": "abc123", "lines": [
            {"id": "a", "at": 0, "text": "[softly] Hello there."}, {"id": "b", "at": 60, "text": "Bye."}]})
        old = dict(os.environ)
        os.environ.update(ELEVENLABS_API_KEY="fake-key", ELEVENLABS_API_BASE=f"http://127.0.0.1:{server.server_port}")
        try:
            self.assertIn("25 characters", studio("voice", "--engine", "elevenlabs", cwd=film).stdout)
            self.assertEqual(asked, [])
            studio("voice", "--engine", "elevenlabs", "--spend", cwd=film)
            self.assertEqual(len(asked), 2)
            self.assertEqual(asked[0][:2], ("/v1/text-to-speech/abc123/with-timestamps?output_format=mp3_44100_128", "fake-key"))
            self.assertIn("0 lines made", studio("voice", "--engine", "elevenlabs", "--spend", cwd=film).stdout)
            self.assertEqual(len(asked), 2)
        finally:
            os.environ.clear()
            os.environ.update(old)
            server.shutdown()
            server.server_close()
        words = core.read_json(film / "captions/words.json")
        self.assertEqual([w["word"] for w in words], ["Hello", "there.", "Bye."])
        self.assertAlmostEqual(words[2]["start"], 2)
        self.assertEqual(len(core.read_json(film / "beats.json")["voice"]), 2)
        for p in root.rglob("*"):
            if p.is_file():
                self.assertNotIn(b"fake-key", p.read_bytes())

    @unittest.skipUnless(sys.platform in ("darwin", "win32") or core.find_tool("espeak-ng"), "no system voice")
    def test_placeholder_voice(self):
        root = self.d / "placeholder"
        studio("new", root)
        studio("add", "v", "--project", root, "--seconds", 6)
        core.write_json(root / "videos/v/voice.json", {"lines": [{"id": "a", "at": 0, "text": "It's a test."}]})
        studio("voice", cwd=root / "videos/v")
        self.assertGreater(core.probe(root / "audio/voice/v/a.wav")["duration"], 0.3)

    def test_cutting_out_a_pause(self):
        talk = self.d / "talk.mp4"
        ff("-f", "lavfi", "-i", "testsrc2=s=320x180:r=30:d=5", "-f", "lavfi", "-i", "aevalsrc='0.4*sin(2*PI*300*t)*(lt(t,1.5)+gt(t,3.5))':s=48000:d=5",
           "-c:a", "aac", "-pix_fmt", "yuv420p", talk)
        plan = self.d / "cut.json"
        studio("pauses", talk, "-o", plan)
        data = core.read_json(plan)
        self.assertEqual(len(data["clips"]), 2)
        self.assertEqual(data["clips"][0]["file"], "talk.mp4")
        self.assertAlmostEqual(data["clips"][0]["out"], 1.62, delta=0.06)
        out = self.d / "edit.mp4"
        studio("assemble", plan, "-o", out)
        self.assertIn("0 new", studio("assemble", plan, "-o", out).stdout)
        info = core.probe(out)
        self.assertAlmostEqual(info["duration"], 3.24, delta=0.15)
        self.assertLess(abs(info["video"]["duration"] - info["audio"]["duration"]), 0.05)
        data["clips"][0]["out"] = 99
        core.write_json(plan, data)
        self.assertIn("asks for 99", studio("assemble", plan, "-o", out, ok=2).stderr)

    def test_check_finds_faults(self):
        bad = self.d / "bad.mp4"
        ff("-f", "lavfi", "-i", "color=black:s=320x180:r=30:d=3", "-f", "lavfi", "-i", "sine=400:d=2", "-c:v", "libx264", "-pix_fmt", "yuv444p", bad)
        text = studio("check", bad, ok=1).stdout
        for part in ("yuv420p", "black", "differ by", "faststart", "first frame"):
            self.assertIn(part, text)

    @unittest.skipUnless(can_draw(), "needs a Chromium browser and Node 22")
    def test_html_scenes_and_captions(self):
        root = self.d / "web project"
        studio("new", root)
        studio("add", "v", "--project", root, "--seconds", 2, "--also", "9:16")
        film = root / "videos/v"
        studio("beats", "scene", "one", "--beats", 4, cwd=film)
        studio("beats", "scene", "over", "--beats", 2, "--start", 1, "--layer", cwd=film)
        page = film / "scenes/one/index.html"
        page.write_text("<style>*{margin:0}body{background:#204080}</style><body></body><script>window.seek=(t,f)=>{document.body.style.background=`rgb(${f*4},64,128)`}</script>",
                        encoding="utf-8")
        studio("render", "--size", "320x180", cwd=film)
        data = core.run([FFMPEG, "-v", "error", "-i", film / "work/frames/320x180/one/f00010.png", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], binary=True).stdout
        self.assertEqual(tuple(data[:3]), (40, 64, 128))
        master = film / "review/v-320x180.mp4"
        self.assertEqual(core.probe(master)["video"]["frames"], 60)
        # CSS animations need no seek function.
        page.write_text("<style>*{margin:0}body{animation:a 2s linear}@keyframes a{from{background:#000}to{background:#fff}}</style><body></body>", encoding="utf-8")
        self.assertIn("changed since", studio("render", "--scene", "one", "--size", "320x180", cwd=film).stdout)
        data = core.run([FFMPEG, "-v", "error", "-i", film / "work/frames/320x180/one/f00030.png", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], binary=True).stdout
        self.assertAlmostEqual(data[0], 128, delta=2)
        # Two pages at once, each waiting for a picture: a page in the background must not wait for ever.
        ff("-f", "lavfi", "-i", "color=red:s=64x64", "-frames:v", "1", root / "assets/images/red.png")
        page.write_text("<style>*{margin:0}</style><body><img src='../../../../assets/images/red.png'></body>"
                        "<script>window.ready=document.querySelector('img').decode();window.seek=()=>{}</script>", encoding="utf-8")
        studio("render", "--scene", "one", "--size", "320x180", "--workers", 2, cwd=film)
        data = core.run([FFMPEG, "-v", "error", "-i", film / "work/frames/320x180/one/f00059.png", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], binary=True).stdout
        self.assertGreater(data[0], 240)
        self.assertLess(data[1], 20)
        page.write_text("<script>missing()</script>", encoding="utf-8")
        self.assertIn("missing is not defined", studio("render", "--scene", "one", cwd=film, ok=2).stderr)
        words = self.d / "w.json"
        core.write_json(words, [{"word": w, "start": i * 0.5, "end": i * 0.5 + 0.45} for i, w in enumerate(["One", "two", "नमस्ते"])])
        burned = self.d / "burned.mp4"
        studio("captions", "burn", self.sample, words, "-o", burned, "--highlight")
        self.assertAlmostEqual(core.probe(burned)["duration"], core.probe(self.sample)["duration"], delta=0.1)

    @unittest.skipUnless(core.find_tool("blender") and not os.environ.get("CI"), "needs Blender")
    def test_blender_scene(self):
        root = self.d / "3d"
        studio("new", root)
        studio("add", "v", "--project", root, "--seconds", 1)
        film = root / "videos/v"
        studio("beats", "scene", "box", "--beats", 2, "--engine", "blender", cwd=film)
        studio("render", "--size", "160x90", "--still", 5, cwd=film)
        self.assertEqual(len(list((film / "review").glob("still-*.png"))), 1)


if __name__ == "__main__":
    unittest.main()
