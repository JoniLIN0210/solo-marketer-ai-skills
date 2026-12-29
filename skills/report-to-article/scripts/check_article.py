#!/usr/bin/env python3
"""Check an article against its verification table and its source report.

The script stops the article when:
  1. a number in the article has no row in the verification table
  2. a row cites a page that does not contain its numbers
  3. a row is marked gated, private, inference or to confirm
  4. a number listed under "Deliberately not used" appears in the article
  5. the article uses a claim word the source never uses ("worldwide", "fastest")
  6. a block-listed source is named

Page references are read from headings in the source text such as "**p. 9.**"
or "**p. 30-41. [Tables]**". Python 3.9+, no extra packages.
Exit code 1 if any problem is found.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

WORDS = {w: str(i) for i, w in enumerate("two three four five six seven eight nine ten eleven twelve".split(), 2)}
NUM = re.compile(r"(?<![\w.])(?<![A-Za-z]-)\d[\d,]*(?:\.\d+)?\s?%?")
CLAIMS = ["worldwide", "around the world", "globally", "everywhere", "fastest", "largest", "biggest", "leading", "best-selling", "number one", "no. 1", "proven", "guaranteed", "revolutionary"]
PAGE = re.compile(r"\*\*[^*]*?pp?\.\s?(\d+)(?:\s?[–-]\s?(\d+))?[^*]*\*\*")


def digits(text: str) -> set[str]:
    return {n.replace(",", "").replace(" ", "") for n in NUM.findall(text)}


def numbers(text: str) -> set[str]:
    return digits(text) | {WORDS[w] for w in re.findall(r"[a-z]+", text.lower()) if w in WORDS}


def tables(text: str) -> list[list[dict]]:
    found, rows = [], []
    for line in text.splitlines() + [""]:
        if line.strip().startswith("|"):
            rows.append([c.strip() for c in line.strip().strip("|").split("|")])
        elif rows:
            head = [h.lower() for h in rows[0]]
            found.append([dict(zip(head, r)) for r in rows[1:] if not set("".join(r)) <= set("-: ")])
            rows = []
    return found


def pages(source: str) -> list[tuple[int, int, str]]:
    marks = list(PAGE.finditer(source))
    ends = [m.start() for m in marks[1:]] + [len(source)]
    return [(int(m[1]), int(m[2] or m[1]), source[m.start():end]) for m, end in zip(marks, ends)]


def clean(article: str) -> list[str]:
    text = re.sub(r"<!--.*?-->", lambda m: "\n" * m[0].count("\n"), article, flags=re.S)
    return [re.sub(r"\]\([^)]*\)", "]", line) for line in text.splitlines()]


def check(article: str, table: str, source: str, blocked: list[str]) -> list[tuple[str, str]]:
    problems, used, withheld = [], [], []
    for t in tables(table):
        if t and "statement as used in the article" in t[0]:
            used += t
        elif t and "source content" in t[0]:
            withheld += t

    traced: set[str] = set()
    for r in used:
        traced |= numbers(" ".join(r.values()))
    held = set().union(*(digits(r["source content"]) for r in withheld)) - traced if withheld else set()

    lines, low = clean(article), source.lower()
    for n, line in enumerate(lines, 1):
        where = f"line {n}"
        for num in sorted(digits(line)):
            if num in held:
                problems.append((where, f"{num} is on the withheld list; it belongs to the paid report"))
            elif num not in traced:
                problems.append((where, f"{num} has no row in the verification table"))
        for c in CLAIMS:
            if re.search(rf"\b{re.escape(c)}\b", line.lower()) and not re.search(rf"\b{re.escape(c)}\b", low):
                problems.append((where, f'"{c}" is not supported by the source'))
        for b in blocked:
            if b.lower() in line.lower():
                problems.append((where, f'names a block-listed source: "{b}"'))

    book = pages(source)
    for r in used:
        row = f"row {r.get('#', '?')}"
        support, tier = r.get("support", "").lower(), r.get("disclosure tier", "").lower()
        if not support.startswith(("direct", "calculated")):
            problems.append((row, f'support is "{r.get("support", "")}"; only direct or calculated facts are published'))
        if not tier.startswith("public"):
            problems.append((row, f'tier is "{r.get("disclosure tier", "")}"; it stays in the paid report'))
        loc = re.search(r"pp?\.\s?(\d+)", r.get("location", ""))
        if not loc:
            problems.append((row, "has no page reference"))
            continue
        text = " ".join(t for a, b, t in book if a <= int(loc[1]) <= b)
        if not text:
            problems.append((row, f"cites p. {loc[1]}, which is not in the source"))
        elif support.startswith("direct"):
            absent = sorted(digits(r["statement as used in the article"]) - numbers(text))
            if absent:
                problems.append((row, f"p. {loc[1]} does not contain {', '.join(absent)}"))
    return problems


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--article", required=True)
    p.add_argument("--table", required=True, help="Verification table (Markdown)")
    p.add_argument("--source", required=True, help="Source report as text, with page markers")
    p.add_argument("--blocked", default="", help="Block-listed source names, separated by semicolons")
    a = p.parse_args(argv)
    read = lambda f: Path(f).read_text(encoding="utf-8")
    problems = check(read(a.article), read(a.table), read(a.source), [b.strip() for b in a.blocked.split(";") if b.strip()])
    for where, msg in problems:
        print(f"STOP  {where}: {msg}")
    print(f"\n{len(problems)} problem(s). " + ("Do not hand this article over." if problems else "Every number traces back to a page."))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
