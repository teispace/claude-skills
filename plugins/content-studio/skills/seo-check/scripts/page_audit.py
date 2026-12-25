#!/usr/bin/env python3
"""Reads web pages as a search engine first gets them, and lists what stands in the way.

  page_audit.py https://yoursite.com/ https://yoursite.com/pricing
  page_audit.py dist/index.html --json

Python 3.9 or newer, nothing to install. It fetches only the pages named and each site's robots.txt,
and runs no JavaScript.
"""

import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from html.parser import HTMLParser
from pathlib import Path

AGENT = "page-audit/0.1 (site check by its owner)"
MOST = 5_000_000
EMPTY = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title, self.lang, self.canonical, self.description, self.robots, self.viewport = None, None, [], [], [], None
        self.headings, self.images, self.links, self.data, self.languages, self.og, self.words = [], [], [], [], [], {}, 0
        self.open, self.text = [], []

    def handle_starttag(self, tag, pairs):
        a = {k: v or "" for k, v in pairs}
        if tag not in EMPTY:
            self.open.append((tag, a, len(self.text)))
        if tag == "html":
            self.lang = a.get("lang")
        elif tag == "meta":
            name = (a.get("name") or a.get("property", "")).lower()
            if name == "description":
                self.description.append(a.get("content", "").strip())
            elif name in ("robots", "googlebot"):
                self.robots.append(a.get("content", "").lower())
            elif name == "viewport":
                self.viewport = a.get("content", "")
            elif name.startswith("og:"):
                self.og[name] = a.get("content", "")
        elif tag == "link":
            rel = a.get("rel", "").lower().split()
            if "canonical" in rel:
                self.canonical.append(a.get("href", ""))
            if "alternate" in rel and a.get("hreflang"):
                self.languages.append((a["hreflang"], a.get("href", "")))
        elif tag == "img":
            self.images.append(a)
            if self.inside("a") and a.get("alt"):
                self.text.append(a["alt"])

    def inside(self, *tags):
        return any(t in tags for t, _, _ in self.open)

    def handle_endtag(self, tag):
        for i in range(len(self.open) - 1, -1, -1):
            if self.open[i][0] == tag:
                _, a, start = self.open[i]
                text = " ".join("".join(self.text[start:]).split())
                if tag == "title" and self.title is None and not self.inside("svg"):
                    self.title = text
                elif re.fullmatch(r"h[1-6]", tag):
                    self.headings.append((int(tag[1]), text))
                elif tag == "a" and "href" in a:
                    self.links.append((a["href"], text or a.get("aria-label", "")))
                elif tag == "script" and a.get("type", "").lower() == "application/ld+json":
                    self.data.append("".join(self.text[start:]))
                if tag in ("script", "style", "title", "a", "template"):
                    if tag != "a":
                        del self.text[start:]
                del self.open[i:]
                return

    def handle_data(self, data):
        self.text.append(data)
        if not self.inside("script", "style", "noscript", "template", "title", "head"):
            self.words += len(data.split())


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept": "text/html,*/*;q=0.5"})
    try:
        with urllib.request.urlopen(request, timeout=30) as r:
            return r.status, r.geturl(), {k.lower(): v for k, v in r.headers.items()}, r.read(MOST + 1), r.headers.get_content_charset()
    except urllib.error.HTTPError as e:
        return e.code, url, {k.lower(): v for k, v in e.headers.items()}, b"", None


def allowed(url, seen={}):  # noqa: B006 - one answer for each site
    root = "{0.scheme}://{0.netloc}".format(urllib.parse.urlsplit(url))
    if root not in seen:
        rules = urllib.robotparser.RobotFileParser()
        try:
            status, _, _, body, _ = fetch(root + "/robots.txt")
            rules.parse(body.decode("utf-8", "replace").splitlines() if status == 200 else [])
        except (urllib.error.URLError, OSError):
            rules.parse([])
        seen[root] = rules
    return seen[root].can_fetch("Googlebot", url)


def types(data):
    if isinstance(data, list):
        return [t for d in data for t in types(d)]
    if isinstance(data, dict):
        kind = data.get("@type", [])
        return (kind if isinstance(kind, list) else [kind]) + types(data.get("@graph", []))
    return []


def audit(where):
    """(facts, stops, weak)"""
    stops, weak, web = [], [], bool(re.match(r"https?://", where))
    facts = {"page": where}
    if web:
        status, final, head, raw, charset = fetch(where)
        facts.update(status=status, address=final, bytes=len(raw))
        if status != 200:
            return facts, [f"answers with {status}"], []
        if final != where:
            weak.append(f"redirects to {final}; link to that address directly")
        if not final.startswith("https:"):
            weak.append("is not served by https")
        if "html" not in head.get("content-type", ""):
            return facts, [f"is not HTML ({head.get('content-type')})"], []
        if "noindex" in head.get("x-robots-tag", "").lower() or "none" in head.get("x-robots-tag", "").lower():
            stops.append("X-Robots-Tag header says noindex")
        if not allowed(final):
            stops.append("robots.txt keeps Googlebot out")
    else:
        raw, final, charset = Path(where).read_bytes(), "", None
    if len(raw) > MOST:
        weak.append("is larger than 5 MB; only the first part was read")
    found = re.search(rb"charset=[\"']?([\w-]+)", raw[:2048])
    try:
        text = raw[:MOST].decode(charset or (found[1].decode() if found else "utf-8"), "replace")
    except LookupError:
        text = raw[:MOST].decode("utf-8", "replace")
    p = Page()
    p.feed(text)
    p.close()
    kinds = []
    for block in p.data:
        try:
            kinds += types(json.loads(block))
        except ValueError as e:
            weak.append(f"structured data is not valid JSON: {e}")
    facts.update(title=p.title, description=(p.description or [None])[0], language=p.lang, canonical=(p.canonical or [None])[0], words=p.words, headings=p.headings,
                 links=len(p.links), images=len(p.images), structured_data=kinds, languages=p.languages)
    if any("noindex" in r or r.strip() == "none" for r in p.robots):
        stops.append("the page says noindex")
    if p.words < 50:
        stops.append(f"only {p.words} words in the HTML; if a browser shows more, they come from JavaScript")
    if len(p.canonical) > 1:
        weak.append(f"{len(p.canonical)} canonical links; there must be one")
    if p.canonical and web:
        target = urllib.parse.urljoin(final, p.canonical[0])
        if target.rstrip("/") != final.split("#")[0].rstrip("/"):
            weak.append(f"canonical points elsewhere: {target}. Right only if that page should show in place of this")
    if not p.title:
        weak.append("no title")
    elif len(p.title) > 70:
        weak.append(f"title has {len(p.title)} letters; the end will probably be cut on screen")
    if not p.description or not p.description[0]:
        weak.append("no description")
    first = [t for n, t in p.headings if n == 1]
    if len(first) != 1:
        weak.append(f"{len(first)} main headings (h1)")
    for (a, _), (b, t) in zip(p.headings, p.headings[1:]):
        if b > a + 1:
            weak.append(f"heading level jumps from {a} to {b} at '{t[:50]}'")
            break
    if [t for _, t in p.headings if not t]:
        weak.append("an empty heading")
    if not p.lang:
        weak.append("no language on <html>")
    if not p.viewport:
        weak.append("no viewport; the page will be tiny on a phone")
    no_alt = [i.get("src", "")[:80] for i in p.images if "alt" not in i]
    if no_alt:
        weak.append(f"{len(no_alt)} pictures without alt, such as {no_alt[0]}")
    vague = [t for _, t in p.links if t.lower().strip(" .›»→") in ("here", "click here", "read more", "more", "learn more", "link")]
    if vague:
        weak.append(f"{len(vague)} links that do not say where they lead, such as '{vague[0]}'")
    silent = [h for h, t in p.links if not t.strip()]
    if silent:
        weak.append(f"{len(silent)} links without words, such as {silent[0][:80]}")
    dead = [h for h, _ in p.links if h.startswith("javascript:") or h == "#"]
    if dead:
        weak.append(f"{len(dead)} links that lead nowhere for a crawler")
    if "og:title" not in p.og or "og:image" not in p.og:
        weak.append("no og:title or og:image; shared links will look bare")
    return facts, stops, weak


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("page", nargs="+", help="web address or HTML file")
    a.add_argument("--json", action="store_true", help="everything found, for programs")
    o = a.parse_args()
    results, titles, code = [], {}, 0
    for where in o.page:
        try:
            facts, stops, weak = audit(where)
        except (OSError, ValueError) as e:
            facts, stops, weak = {"page": where}, [f"could not be read: {e}"], []
        if facts.get("title"):
            titles.setdefault(facts["title"], []).append(where)
        results.append({**facts, "stops": stops, "weak": weak})
        code = code or (1 if stops else 0)
    for r in results:
        if len(titles.get(r.get("title"), [])) > 1:
            r["weak"].append(f"same title as {len(titles[r['title']]) - 1} other of these pages")
    if o.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
        return code
    for r in results:
        print(f"\n{r['page']}\n  title: {r.get('title')}\n  description: {r.get('description')}\n  {r.get('words', 0)} words, {len(r.get('headings', []))} headings, {r.get('links', 0)} links, "
              f"structured data: {', '.join(r.get('structured_data', [])) or 'none'}")
        for t in r["stops"]:
            print(f"  STOPS  {t}")
        for t in r["weak"]:
            print(f"  weak   {t}")
    return code


if __name__ == "__main__":
    sys.exit(main())
