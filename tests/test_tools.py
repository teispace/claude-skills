"""The small scripts of the other plugins, and every command for them that a skill shows."""

import json
import re
import shlex
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOCIAL = ROOT / "plugins/social-studio/skills/social-publish/scripts/social.py"
AUDIT = ROOT / "plugins/content-studio/skills/seo-check/scripts/page_audit.py"
TABLE = ROOT / "plugins/work-studio/skills/data-report/scripts/table.py"
CONTRAST = ROOT / "plugins/design-studio/skills/interface-design/scripts/contrast.py"


def run(tool, *args):
    r = subprocess.run([sys.executable, "-B", str(tool), *map(str, args)], capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout + r.stderr


class Commands(unittest.TestCase):
    def test_commands_in_the_skills_exist(self):
        """Each `social ...` line and each `python3 "${CLAUDE_SKILL_DIR}/..."` line names a real script, command and option."""
        count = 0
        for page in sorted((ROOT / "plugins").glob("*/skills/**/*.md")):
            text = page.read_text(encoding="utf-8")
            skill = page.parent if page.name == "SKILL.md" else page.parent.parent
            for path in re.findall(r"\$\{CLAUDE_SKILL_DIR\}/([\w./-]+\.py)", text):
                self.assertTrue((skill / path).resolve().is_file(), f"{page}: {path}")
            if page.parts[-4] == "video-studio":
                continue
            for block in re.findall(r"^ *```bash\n(.*?)^ *```", text, re.S | re.M):
                for line in block.splitlines():
                    parts = shlex.split(line.strip())
                    if parts[:1] == ["social"]:
                        code, known = run(SOCIAL, parts[1], "--help")
                    elif parts[:1] == ["python3"] and "CLAUDE_SKILL_DIR" in parts[1]:
                        code, known = run((skill / parts[1].split("}/", 1)[1]).resolve(), "--help")
                    else:
                        continue
                    count += 1
                    self.assertEqual(code, 0, line)
                    for option in (p for p in parts if p.startswith("--")):
                        self.assertIn(option, known, line)
        self.assertGreater(count, 12)


GOOD = """<!doctype html><html lang="en"><head><title>Rye bread in Mill Street</title><meta name="description" content="Baked at four.">
<meta name="viewport" content="width=device-width"><link rel="canonical" href="/"><meta property="og:title" content="x"><meta property="og:image" content="y">
<script type="application/ld+json">{"@type": "Bakery"}</script><script>var lots = "of words that do not count";</script></head>
<body><h1>Rye <em>bread</em></h1><img src="a.jpg" alt="A loaf"><a href="/menu">See the menu</a><p>%s</p></body></html>""" % ("bread " * 60)


class Audit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        class Site(BaseHTTPRequestHandler):
            def do_GET(self):
                body, status = GOOD.encode(), 200
                if self.path == "/robots.txt":
                    body = b"User-agent: *\nDisallow: /private\n"
                elif self.path == "/gone":
                    status = 404
                self.send_response(status)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                if self.path == "/hidden":
                    self.send_header("X-Robots-Tag", "noindex")
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *_):
                pass

        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Site)
        cls.root = f"http://127.0.0.1:{cls.server.server_port}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def test_a_good_page(self):
        code, text = run(AUDIT, self.root + "/", "--json")
        page = json.loads(text)[0]
        self.assertEqual((code, page["stops"], page["title"], page["words"]), (0, [], "Rye bread in Mill Street", 65))
        self.assertEqual(page["headings"], [[1, "Rye bread"]])
        self.assertEqual(page["structured_data"], ["Bakery"])
        self.assertEqual(page["weak"], ["is not served by https"])

    def test_what_stops_a_page(self):
        for path, says in (("/private/x", "robots.txt keeps"), ("/hidden", "header says noindex"), ("/gone", "answers with 404")):
            code, text = run(AUDIT, self.root + path)
            self.assertEqual(code, 1)
            self.assertIn(says, text)

    def test_a_poor_file(self):
        with tempfile.TemporaryDirectory() as temp:
            page = Path(temp) / "a page.html"
            page.write_text('<html><head><meta name="robots" content="noindex"><script type="application/ld+json">{oops</script></head>'
                            '<body><h2>A</h2><h4>B</h4><img src="x.jpg"><a href="#">click here</a><a href="/y"><svg><title>arrow</title></svg></a></body></html>', encoding="utf-8")
            code, text = run(AUDIT, page)
        self.assertEqual(code, 1)
        for says in ("page says noindex", "words in the HTML", "no title", "no description", "0 main headings", "jumps from 2 to 4", "no language", "no viewport",
                     "1 pictures without alt", "do not say where", "lead nowhere", "not valid JSON"):
            self.assertIn(says, text)


class Table(unittest.TestCase):
    def look(self, text, *args, coding="utf-8"):
        with tempfile.TemporaryDirectory() as temp:
            file = Path(temp) / "my table.csv"
            file.write_bytes(text.encode(coding))
            code, out = run(TABLE, file, "--json", *args)
            self.assertEqual(code, 0, out)
            return json.loads(out)

    def test_kinds_and_faults(self):
        r = self.look('zip,day,amount,town\n01234,2026-01-05,"1,200.50",Bern\n04567,2026-01-06,(3),bern\n04567,2026-01-06,(3),bern\n09999,2026-01-07,n/a,Thun\n')
        kinds = {c["column"]: c for c in r["columns"]}
        self.assertEqual([c["kind"] for c in r["columns"]], ["text", "date", "number", "text"])
        self.assertEqual(r["double_rows"], 1)
        self.assertEqual((kinds["amount"]["least"], kinds["amount"]["most"], kinds["amount"]["gaps"]), (-3, 1200.5, 1))
        self.assertIn("zeros in front", kinds["zip"]["notes"][0])
        self.assertIn("more than one way", " ".join(kinds["town"]["notes"]))

    def test_dates_that_cannot_be_told_apart(self):
        notes = self.look("d\n03/04/2026\n05/06/2026\n")["columns"][0]["notes"]
        self.assertIn("day and month cannot be told apart here: ask", notes)
        self.assertEqual(self.look("d\n13/04/2026\n05/06/2026\n")["columns"][0]["notes"], [])

    def test_groups_add_up(self):
        r = self.look("a;b\nx;1.234,50\ny;2,5\nx;0,5\ny;?\n", "--by", "a", "--sum", "b", "--comma", coding="cp1252")
        self.assertEqual([(g["group"], g["rows"], g["sum"]) for g in r["groups"]], [("x", 2, 1235.0), ("y", 2, 2.5)])
        self.assertEqual(r["not_added"], 1)

    def test_wrong_column_is_told(self):
        with tempfile.TemporaryDirectory() as temp:
            file = Path(temp) / "a.csv"
            file.write_text("a,b\n1,2\n", encoding="utf-8")
            code, out = run(TABLE, file, "--by", "c")
        self.assertEqual(code, 1)
        self.assertIn("There are: a, b", out)


class Contrast(unittest.TestCase):
    def test_known_pairs(self):
        self.assertIn("21.00 to 1", run(CONTRAST, "#000 on white")[1])
        self.assertEqual(run(CONTRAST, "#767676 on #fff")[0], 0)
        self.assertEqual(run(CONTRAST, "#777777 on #fff")[0], 1)  # 4.478: not rounded up
        self.assertIn("1.00 to 1", run(CONTRAST, "rgb(0 0 0 / 0%) on white")[1])


if __name__ == "__main__":
    unittest.main()
