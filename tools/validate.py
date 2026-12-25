#!/usr/bin/env python3
"""Checks every plugin and skill in this repository. Python 3.9 or newer, nothing to install.

  python3 tools/validate.py

Looks at: manifests, names, descriptions, file sizes, links and anchors, tables of contents, evals,
private paths and secrets, and descriptions that look too much alike (a weak hint, not a test of
which skill Claude will choose).
"""

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
MAX_DESCRIPTION, MAX_LISTING = 420, 4500  # characters; all descriptions of one plugin are always in the context
MAX_LINES, MAX_WORDS, CONTENTS_FROM = 300, 2600, 100
COMMON = set("a an and any are as at be by for from has have in into is it its make makes of on one or other out so someone that the their them they this to "
             "use uses user using video videos want wants when where which with".split())

errors, notes = [], []


def rel(path):
    return path.relative_to(ROOT).as_posix()


def bad(path, message):
    errors.append(f"{rel(path)}: {message}")


def tracked():
    """Files git knows or would add."""
    out = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "-z"], cwd=ROOT, capture_output=True, check=True).stdout
    return [p for p in (ROOT / n for n in out.decode("utf-8").split("\0") if n) if p.is_file()]


def front(path):
    """Simple `key: value` front matter. Skills here need nothing more."""
    text = path.read_text(encoding="utf-8")
    found = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if not found:
        bad(path, "has no front matter")
        return {}, text
    keys = {}
    for line in found[1].splitlines():
        pair = re.match(r"([\w-]+):\s*(.*)$", line)
        if pair:
            value = pair[2]
            if ": " in value and value[0] not in "\"'[{":
                bad(path, f"'{pair[1]}' has a colon and a space, which YAML reads as a new key; put the value in quotes")
            keys[pair[1]] = value.strip("\"'")
    return keys, found[2]


def slug(heading):
    text = re.sub(r"[`*]", "", re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading)).strip().lower()
    return re.sub(r"\s", "-", re.sub(r"[^\w\s-]", "", text))


def outside_code(text):
    return re.sub(r"`[^`\n]*`", "", re.sub(r"^(```+).*?^\1", "", text, flags=re.S | re.M))


def anchors(path):
    plain = re.sub(r"^(```+).*?^\1", "", path.read_text(encoding="utf-8"), flags=re.S | re.M)
    return {slug(h) for h in re.findall(r"^#{1,6} (.+)$", plain, re.M)}


def check_links(path):
    for target in re.findall(r"\]\(([^)\s]+)\)", outside_code(path.read_text(encoding="utf-8"))):
        if re.match(r"[a-z]+:", target):
            continue
        name, _, anchor = target.partition("#")
        to = (path.parent / name).resolve() if name else path
        if "../../" in target and rel(path).startswith((".github", "docs", "README")):
            continue  # links to GitHub pages such as ../../issues
        if not to.exists():
            bad(path, f"link to a missing file: {target}")
        elif anchor and to.suffix == ".md" and anchor not in anchors(to):
            bad(path, f"link to a missing heading: {target}")


def check_skill(folder):
    page = folder / "SKILL.md"
    if not page.exists():
        return bad(folder, "has no SKILL.md")
    keys, body = front(page)
    name, text = keys.get("name", ""), keys.get("description", "")
    if name != folder.name:
        bad(page, f"name '{name}' is not the folder's name")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) or len(name) > 64 or re.search("claude|anthropic", name):
        bad(page, "name must be small letters, digits and single hyphens, up to 64, without 'claude' or 'anthropic'")
    if not text or len(text) > MAX_DESCRIPTION:
        bad(page, f"description has {len(text)} characters; 1 to {MAX_DESCRIPTION} are allowed")
    if re.search("[<>]", text):
        bad(page, "description must not contain < or >")
    if "Use when" not in text:
        bad(page, "description must say when, in a sentence that starts with 'Use when'")
    if set(keys) - SKILL_KEYS:
        bad(page, f"front matter that other tools reject: {', '.join(sorted(set(keys) - SKILL_KEYS))}")
    if len(body.splitlines()) > MAX_LINES or len(body.split()) > MAX_WORDS:
        bad(page, f"{len(body.splitlines())} lines and {len(body.split())} words; keep to {MAX_LINES} and {MAX_WORDS} and move detail to references/")
    for ref in sorted((folder / "references").glob("**/*")) if (folder / "references").exists() else []:
        if ref.is_dir() or ref.parent.name != "references":
            bad(ref, "references are one level deep")
        elif f"references/{ref.name}" not in body:
            bad(ref, "is not mentioned in SKILL.md, so it will never be read")
        elif ref.suffix == ".md" and len(ref.read_text(encoding="utf-8").splitlines()) > CONTENTS_FROM and "## Contents" not in ref.read_text(encoding="utf-8"):
            bad(ref, "is long and has no '## Contents'")
    return name, text


def check_evals(plugin, names):
    fires, quiet = set(), set()
    for case in sorted((plugin / "evals").glob("*/")):
        if case.name == "results":
            continue
        if not (case / "prompt.md").exists() or not list((case / "graders").glob("*.md")):
            bad(case, "a case needs prompt.md and at least one grader")
            continue
        for grader in (case / "graders").glob("*.md"):
            text = grader.read_text(encoding="utf-8")
            for name in re.findall(r"\?([a-z0-9-]+)\"'?$", text, re.M):
                if name not in names:
                    bad(grader, f"names a skill that does not exist: {name}")
                (quiet if re.search(r"^max: 0$", text, re.M) else fires).add(name)
    for name in sorted(names - fires):
        bad(plugin / "evals", f"no case in which '{name}' should be used")
    for name in sorted(names - quiet):
        bad(plugin / "evals", f"no case in which '{name}' should stay out")


def check_plugin(entry):
    plugin = (ROOT / entry["source"]).resolve()
    manifest = plugin / ".claude-plugin/plugin.json"
    if not manifest.exists():
        return errors.append(f"marketplace.json: {entry['source']} has no plugin.json")
    data = json.loads(manifest.read_text(encoding="utf-8"))
    if data.get("name") != entry["name"]:
        bad(manifest, "name differs from marketplace.json")
    if not re.fullmatch(r"\d+\.\d+\.\d+", data.get("version", "")):
        bad(manifest, "version must be like 1.2.3")
    if f"## [{data.get('version')}]" not in (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"):
        bad(manifest, f"CHANGELOG.md has no entry for {data.get('version')}")
    skills = [s for s in (check_skill(f) for f in sorted((plugin / "skills").iterdir()) if f.is_dir()) if s]
    total = sum(len(n) + len(d) for n, d in skills)
    if total > MAX_LISTING:
        bad(plugin, f"names and descriptions come to {total} characters; {MAX_LISTING} is the limit, because all are loaded all the time")
    notes.append(f"{entry['name']} {data.get('version')}: {len(skills)} skills, {total} of {MAX_LISTING} characters of description")
    words = {n: {w for w in re.findall(r"[a-z0-9-]+", d.lower()) if w not in COMMON} for n, d in skills}
    for a in words:
        for b in words:
            if a < b and len(words[a] & words[b]) / min(len(words[a]), len(words[b])) > 0.3:
                notes.append(f"  {a} and {b} share many words: {', '.join(sorted(words[a] & words[b]))}")
    check_evals(plugin, {n for n, _ in skills})


PRIVATE = {
    "a path in someone's home folder": r"/(?:Users|home)/(?!you\b|me\b|runner\b|\.\.\.)[a-z][\w.-]+/|C:\\Users\\(?!you\b)\w+",
    "a temporary path": r"/private/(?:tmp|var)/",
    "a key": r"\b(?:sk|pk|rk)[-_](?:live|test|proj|ant)?[-_]?[A-Za-z0-9]{20,}|\bgh[pousr]_[A-Za-z0-9]{30,}|\bAKIA[0-9A-Z]{16}|\bAIza[\w-]{30,}|\bxox[abprs]-[\w-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY",
    "an email address": r"\b[\w.+-]+@(?!example\.|users\.noreply\.github\.com)[a-z0-9-]+\.[a-z]{2,}\b(?!/)",
}
ALLOWED = {"info@teispace.com"}


def check_private(path):
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        if path.suffix.lower() not in {".png", ".jpg", ".mp4"}:
            bad(path, "is not UTF-8 text")
        return
    for what, pattern in PRIVATE.items():
        for found in re.finditer(pattern, text):
            if found[0] not in ALLOWED:
                bad(path, f"line {text[: found.start()].count(chr(10)) + 1} has what looks like {what}")


def main():
    market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
    listed = {(ROOT / p["source"]).resolve() for p in market["plugins"]}
    for folder in (ROOT / "plugins").iterdir():
        if folder.is_dir() and folder.resolve() not in listed:
            bad(folder, "is not in marketplace.json")
    for entry in market["plugins"]:
        check_plugin(entry)
    for path in tracked():
        check_private(path)
        if path.stat().st_size > 1_000_000:
            bad(path, "is over 1 MB")
        if path.suffix == ".md":
            check_links(path)
        if path.suffix == ".json":
            try:
                json.loads(path.read_text(encoding="utf-8"))
            except ValueError as e:
                bad(path, f"is not valid JSON: {e}")
    print("\n".join(notes + [f"wrong: {e}" for e in errors]))
    print(f"{len(errors)} wrong.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
