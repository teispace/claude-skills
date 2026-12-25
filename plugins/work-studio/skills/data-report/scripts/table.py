#!/usr/bin/env python3
"""A first look at a table: kinds, gaps, ranges, odd values, double rows, and sums by group.

  table.py sales.csv
  table.py sales.csv --by region --sum amount
  table.py sales.csv --json

Python 3.9 or newer, nothing to install. Reads CSV, TSV and semicolon files, row by row. Changes nothing.
"""

import argparse
import csv
import datetime
import hashlib
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

GAPS = {"", "na", "n/a", "null", "none", "nan", "-", "#n/a", "nil"}
DATES = ("%Y-%m-%d", "%Y/%m/%d", "%d.%m.%Y", "%d/%m/%Y", "%m/%d/%Y", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M:%S", "%d-%m-%Y", "%b %d, %Y", "%d %b %Y")
KEEP = 200_000  # values kept for the middle; more than that are sampled evenly


def number(text, comma=False):
    """A number, or None. `comma`: the comma marks the decimals."""
    t = re.sub(r"[\s\u00a0\u202f€$£₹%]|Rs\.?|NPR|USD|EUR", "", text)
    if re.fullmatch(r"\(.+\)", t):
        t = "-" + t[1:-1]
    t = t.replace(".", "").replace(",", ".") if comma else re.sub(r"(?<=\d),(?=\d{2,3}(\D|$))", "", t)
    if not re.fullmatch(r"[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?", t):
        return None
    value = float(t)
    return value if math.isfinite(value) else None


def date(text, form):
    try:
        return datetime.datetime.strptime(text[:19].replace("Z", ""), form)
    except ValueError:
        return None


def open_table(path):
    raw = path.open("rb").read(200_000)
    coding = "utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig"
    try:
        raw.decode(coding)
    except UnicodeDecodeError as e:
        if e.start < len(raw) - 4:
            coding = "cp1252"
    head = raw.decode(coding, "replace")
    first = head.splitlines()[0] if head.strip() else ""
    mark = max(",;\t|", key=lambda c: (first.count(c), -",;\t|".index(c)))
    return coding, mark


class Column:
    def __init__(self, name):
        self.name, self.filled, self.gaps, self.values, self.zeros, self.edges, self.counts, self.full = name, 0, 0, [], 0, 0, Counter(), True
        self.step = 1

    def add(self, text):
        if text.strip() != text:
            self.edges += 1
        text = text.strip()
        if text.lower() in GAPS:
            self.gaps += 1
            return
        self.filled += 1
        if re.fullmatch(r"0\d+", text):
            self.zeros += 1
        if len(self.counts) < 50_000 or text in self.counts:
            self.counts[text] += 1
        else:
            self.full = False
        if self.filled % self.step == 0:
            self.values.append(text)
            if len(self.values) >= KEEP:
                self.values, self.step = self.values[::2], self.step * 2

    def result(self, comma):
        r = {"column": self.name, "filled": self.filled, "gaps": self.gaps, "different": len(self.counts), "all_counted": self.full, "notes": []}
        if self.edges:
            r["notes"].append(f"{self.edges} values with spaces at the edge")
        if not self.filled:
            return {**r, "kind": "empty"}
        same = Counter(re.sub(r"\s+", " ", v).casefold() for v in self.counts)
        if any(n > 1 for n in same.values()):
            r["notes"].append(f"{sum(n > 1 for n in same.values())} values are spelled in more than one way, such as {next(v for v, n in same.items() if n > 1)!r}")
        numbers = [n for n in (number(v, comma) for v in self.values) if n is not None]
        if len(numbers) >= 0.9 * len(self.values) and not self.zeros:
            numbers.sort()
            n = len(numbers)
            low, mid, high = numbers[n // 4], (numbers[(n - 1) // 2] + numbers[n // 2]) / 2, numbers[3 * n // 4]
            odd = [v for v in numbers if v < low - 3 * (high - low) or v > high + 3 * (high - low)] if high > low else []
            r.update(kind="number", least=numbers[0], middle=mid, mean=sum(numbers) / n, most=numbers[-1], half_between=[low, high])
            if odd:
                r["notes"].append(f"{len(odd)} values far from the rest, such as {odd[-1]:g}" + (" (in a sample)" if self.step > 1 else ""))
            if len(numbers) < len(self.values):
                r["notes"].append(f"{len(self.values) - len(numbers)} values are not numbers, such as {next(v for v in self.values if number(v, comma) is None)!r}")
            if numbers[0] < 0:
                r["notes"].append("has values below zero")
            return r
        if self.zeros:
            r["notes"].append("has zeros in front, so treat it as text")
        fits = [f for f in DATES if sum(date(v, f) is not None for v in self.values[:500]) >= 0.9 * len(self.values[:500])]
        fits = [f for f in fits if sum(date(v, f) is not None for v in self.values) >= 0.9 * len(self.values)]
        if fits:
            days = [d for d in (date(v, fits[0]) for v in self.values) if d]
            r.update(kind="date", written=fits[0], least=str(min(days)), most=str(max(days)))
            if {"%d/%m/%Y", "%m/%d/%Y"} <= set(fits):
                r["notes"].append("day and month cannot be told apart here: ask")
            if max(days) > datetime.datetime.now():
                r["notes"].append("has dates in the future")
            if len(days) < len(self.values):
                r["notes"].append(f"{len(self.values) - len(days)} values are not dates in this form")
            return r
        dated = sum(any(date(v, f) for f in DATES) for v in self.values[:2000])
        if dated > 0.5 * len(self.values[:2000]):
            r["notes"].append(f"{dated} of {len(self.values[:2000])} values look like dates, written in different ways")
        unique = self.full and len(self.counts) == self.filled
        return {**r, "kind": "id or free text" if unique else "text", "common": [] if unique else self.counts.most_common(5)}


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("file", type=Path)
    a.add_argument("--by", help="group rows by this column")
    a.add_argument("--sum", help="add up this column in each group")
    a.add_argument("--comma", action="store_true", help="numbers are written 1.234,50")
    a.add_argument("--json", action="store_true")
    o = a.parse_args()
    csv.field_size_limit(10_000_000)
    try:
        coding, mark = open_table(o.file)
        with o.file.open(encoding=coding, errors="replace", newline="") as f:
            rows = csv.reader(f, delimiter=mark)
            names = [n.strip() for n in next(rows, [])]
            if not names:
                sys.exit("Error: the file is empty.")
            for wanted in (o.by, o.sum):
                if wanted and wanted not in names:
                    sys.exit(f"Error: no column '{wanted}'. There are: {', '.join(names)}")
            columns, seen, count, doubles, uneven = [Column(n) for n in names], set(), 0, 0, 0
            groups, unread = {}, 0
            for row in rows:
                if not any(c.strip() for c in row):
                    continue
                count += 1
                if len(row) != len(names):
                    uneven += 1
                    row = (row + [""] * len(names))[:len(names)]
                key = hashlib.blake2b("\x1f".join(row).encode("utf-8", "replace"), digest_size=8).digest()
                doubles += key in seen
                seen.add(key)
                for c, v in zip(columns, row):
                    c.add(v)
                if o.by or o.sum:
                    g = groups.setdefault(row[names.index(o.by)].strip() if o.by else "all", [0, []])
                    g[0] += 1
                    if o.sum:
                        value = number(row[names.index(o.sum)], o.comma)
                        if value is None:
                            unread += 1
                        else:
                            g[1].append(value)
    except OSError as e:
        sys.exit(f"Error: {e}")
    out = {"file": str(o.file), "written_in": coding, "separated_by": {"\t": "tab"}.get(mark, mark), "rows": count, "double_rows": doubles, "rows_of_wrong_length": uneven,
           "columns": [c.result(o.comma) for c in columns]}
    if len(set(names)) < len(names):
        out["same_name"] = [n for n, k in Counter(names).items() if k > 1]
    if groups:
        out["groups"] = [{"group": g, "rows": n, **({"sum": math.fsum(v)} if o.sum else {})} for g, (n, v) in sorted(groups.items(), key=lambda i: -(math.fsum(i[1][1]) if o.sum else i[1][0]))]
        out["not_added"] = unread
    if o.json:
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return 0
    print(f"{o.file}: {count} rows, {len(names)} columns, separated by '{out['separated_by']}', {coding}")
    for text, n in (("rows appear more than once", doubles), ("rows have more or fewer cells than the first line", uneven)):
        if n:
            print(f"  look: {n} {text}")
    if "same_name" in out:
        print(f"  look: columns with the same name: {', '.join(out['same_name'])}")
    for c in out["columns"]:
        print(f"\n{c['column']}: {c['kind']}, {c['filled']} filled, {c['gaps']} gaps, {c['different']}{'' if c['all_counted'] else '+'} different")
        if c["kind"] == "number":
            print(f"  from {c['least']:g} to {c['most']:g}, middle {c['middle']:g}, mean {c['mean']:g}, half lie between {c['half_between'][0]:g} and {c['half_between'][1]:g}")
        elif c["kind"] == "date":
            print(f"  from {c['least']} to {c['most']}, written {c['written']}")
        elif c.get("common"):
            print("  most often: " + ", ".join(f"{v[:40]} ({n})" for v, n in c["common"]))
        for t in c["notes"]:
            print(f"  look: {t}")
    for i, g in enumerate(out.get("groups", [])):
        if i == 0:
            print(f"\nBy {o.by or 'all rows'}:")
        if i == 40:
            print(f"  and {len(out['groups']) - 40} more (--json shows all)")
            break
        print(f"  {g['group'] or '(gap)'}: {g['rows']} rows" + (f", {o.sum} {g['sum']:,.2f}" if o.sum else ""))
    if out.get("not_added") and o.sum:
        print(f"  look: {out['not_added']} rows had no number in {o.sum} and are not in the sums")
    return 0


if __name__ == "__main__":
    sys.exit(main())
