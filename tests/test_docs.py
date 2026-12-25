"""Keeps the skills honest: every ffmpeg recipe in them is run, and every `studio` command in them exists."""

import os
import re
import shlex
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "plugins/video-studio/skills"
STUDIO = SKILLS / "video-studio/scripts/studio.py"
FFMPEG = shutil.which("ffmpeg")
GROUPS = {"beats", "captions", "licences"}


def commands(start):
    """Lines in ```bash blocks that begin with `start`, with where they are."""
    for page in sorted(SKILLS.rglob("*.md")):
        for block in re.finditer(r"^```bash\n(.*?)^```", page.read_text(encoding="utf-8"), re.S | re.M):
            line = page.read_text(encoding="utf-8")[: block.start()].count("\n") + 2
            for offset, text in enumerate(block[1].splitlines()):
                if text.startswith(start + " "):
                    yield f"{page.relative_to(SKILLS).as_posix()}:{line + offset}", text


@lru_cache(None)
def help_of(*names):
    done = subprocess.run([sys.executable, "-B", str(STUDIO), *names, "--help"], capture_output=True, text=True, encoding="utf-8")
    return done.stdout if done.returncode == 0 else ""


class StudioCommands(unittest.TestCase):
    def test_commands_and_options_exist(self):
        found = list(commands("studio"))
        self.assertGreater(len(found), 30)
        for where, text in found:
            with self.subTest(where=where, command=text):
                parts = shlex.split(text)[1:]
                names = parts[:2] if parts[0] in GROUPS else parts[:1]
                known = help_of(*names)
                self.assertTrue(known, "no such command")
                options = set(re.findall(r"(?<![\w-])--?[a-z][\w-]*", known))
                for part in parts:
                    if re.match(r"--?[a-z]", part):
                        self.assertIn(part, options)


@unittest.skipUnless(FFMPEG and os.environ.get("CI"), "fetches three.js and renders, so it runs in GitHub Actions")
class ThreeExample(unittest.TestCase):
    def test_example_renders(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "three"
            film = root / "videos/v"

            def studio(*args, cwd=None):
                done = subprocess.run([sys.executable, "-B", str(STUDIO), *map(str, args)], cwd=cwd, capture_output=True, text=True, encoding="utf-8")
                self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

            studio("new", root)
            studio("add", "v", "--project", root, "--seconds", 2)
            studio("beats", "scene", "ring", "--beats", 4, cwd=film)
            page = (SKILLS / "video-3d/references/threejs.md").read_text(encoding="utf-8")
            (film / "scenes/ring/index.html").write_text(re.search(r"```html\n(.*?)```", page, re.S)[1], encoding="utf-8")
            subprocess.run([shutil.which("npm"), "pack", "three@0.188.0"], cwd=temp, check=True, capture_output=True)
            with tarfile.open(Path(temp) / "three-0.188.0.tgz") as pack:
                for name in ("three.module.js", "three.core.js"):
                    (root / "assets/lib").mkdir(parents=True, exist_ok=True)
                    (root / "assets/lib" / name).write_bytes(pack.extractfile(f"package/build/{name}").read())
            studio("render", "--size", "320x180", "--still", 45, cwd=film)
            still = next((film / "review").glob("still-*.png"))
            raw = subprocess.run([FFMPEG, "-v", "error", "-i", str(still), "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
            self.assertGreater(max(raw) - min(raw), 60, "the picture is empty")


@unittest.skipUnless(FFMPEG, "ffmpeg is not installed")
class Recipes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.d = Path(cls.temp.name)

        def make(*args):
            subprocess.run([FFMPEG, "-v", "error", "-y", *args], check=True, cwd=cls.d)

        h264 = ("-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest")
        make("-f", "lavfi", "-i", "testsrc2=s=1280x720:r=30:d=6", "-f", "lavfi", "-i", "sine=220:d=6:r=48000", *h264, "in.mp4")
        make("-f", "lavfi", "-i", "smptebars=s=640x360:r=25:d=3", "-f", "lavfi", "-i", "sine=440:d=3:r=48000", *h264, "small.mp4")
        make("-f", "lavfi", "-i", "color=0x00d000:s=640x360:r=30:d=1", "-vf", "drawbox=x=200:y=80:w=200:h=200:color=red:t=fill", "-pix_fmt", "yuv420p", "green.mp4")
        make("-f", "lavfi", "-i", "gradients=s=640x360:r=30:d=1", "-pix_fmt", "yuv420p", "background.mp4")
        make("-f", "lavfi", "-i", "color=white:s=200x100", "-frames:v", "1", "logo.png")
        make("-f", "lavfi", "-i", "sine=220:d=6:r=48000", "-f", "lavfi", "-i", "anoisesrc=a=0.02:d=6:r=48000",
             "-filter_complex", "amix=2,aformat=channel_layouts=stereo", "in.wav")
        cube = ["LUT_3D_SIZE 2"] + [f"{r} {g} {b}" for b in (0, 1) for g in (0, 1) for r in (0, 1)]
        (cls.d / "look.cube").write_text("\n".join(cube) + "\n")

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_every_recipe_runs(self):
        found = list(commands("ffmpeg"))
        self.assertGreater(len(found), 25)
        for where, text in found:
            with self.subTest(where=where, command=text):
                args = shlex.split(text)[1:]
                made = None if args[-1] == "-" else self.d / args[-1]
                if made:
                    made.unlink(missing_ok=True)
                done = subprocess.run([FFMPEG, "-v", "error", "-nostdin", "-y", *args], cwd=self.d, capture_output=True, text=True, encoding="utf-8", errors="replace")
                self.assertEqual(done.returncode, 0, done.stderr[-800:])
                if made:
                    self.assertGreater(made.stat().st_size, 0)


if __name__ == "__main__":
    unittest.main()
