#!/usr/bin/env python3
"""Check a translation against its source: structure, numbers and glossary.

Both files are plain text or Markdown, with paragraphs separated by blank lines.
For slides, Word or Excel, export the text first and check the layout by eye.

The script stops the translation when:
  1. the number of paragraphs differs (something was dropped or merged)
  2. a number changed, including Chinese units: 6,000 is 6000 or 0.6 万, not 6 万
  3. a glossary term is missing, or a wording the glossary rules out was used
  4. a paragraph was left in the source language

Glossary CSV columns: source_term, target_term, avoid (several separated by ;).
Written for English to Chinese. Checks 1, 3 and 4 work for other languages too.
Python 3.9+, no extra packages. Exit code 1 if any problem is found.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

EN = {w: i for i, w in enumerate("two three four five six seven eight nine ten eleven twelve".split(), 2)}
ZH = {"两": 2, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9, "十": 10, "十一": 11, "十二": 12}
MONTHS = {m: i for i, m in enumerate("january february march april may june july august september october november december".split(), 1)}
SCALE = {"thousand": 1e3, "million": 1e6, "billion": 1e9, "万亿": 1e12, "亿": 1e8, "千万": 1e7, "百万": 1e6, "万": 1e4}
NUM = re.compile(r"(?<![\w.])(?<![A-Za-z]-)(\d[\d,]*(?:\.\d+)?)\s*(%|thousand|million|billion|万亿|亿|千万|百万|万)?", re.I | re.A)


def norm(text: str) -> str:
    return text.translate({**{0xFF10 + i: str(i) for i in range(10)}, 0xFF05: "%", 0xFF0C: "，", 0xFF0E: "."})


def written(text: str) -> dict[str, str]:
    """Numbers in digits: comparable value -> how it was written."""
    out = {}
    for m in NUM.finditer(norm(text)):
        unit = (m[2] or "").lower()
        value = float(m[1].replace(",", "")) * SCALE.get(unit, 1)
        out[f"{value:.10g}" + ("%" if unit == "%" else "")] = m[0].strip()
    return out


def spelled(text: str) -> set[str]:
    """Numbers in words, used only to explain a digit on the other side."""
    low = text.lower()
    found = {EN[w] for w in re.findall(r"[a-z]+", low) if w in EN}
    found |= {MONTHS[w] for w in re.findall(r"[a-z]+", low) if w in MONTHS}
    found |= {ZH[w] for w in re.findall(r"十[一二]|[两二三四五六七八九十]", text)}
    return {str(n) for n in found}


def paragraphs(text: str) -> list[str]:
    return [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]


def check(source: str, target: str, glossary: list[dict]) -> list[tuple[str, str]]:
    src, tgt = paragraphs(source), paragraphs(target)
    problems = []
    if len(src) != len(tgt):
        problems.append(("structure", f"source has {len(src)} paragraphs, translation has {len(tgt)}; line them up before checking anything else"))
        return problems
    for n, (s, t) in enumerate(zip(src, tgt), 1):
        where = f"paragraph {n}"
        a, b = written(s), written(t)
        lost = [w for v, w in a.items() if v not in b and v not in spelled(t)]
        new = [w for v, w in b.items() if v not in a and v not in spelled(s)]
        if lost or new:
            problems.append((where, "number changed: " + (", ".join(lost) or "nothing") + " became " + (", ".join(new) or "nothing")))
        for g in glossary:
            if not re.search(rf"\b{re.escape(g['source_term'].lower())}\b", s.lower()):
                continue
            banned = [w for w in re.split(r"[;；]", g.get("avoid", "")) if w.strip() and w.strip() in t]
            if banned:
                problems.append((where, f'"{g["source_term"]}" is translated as {banned[0]}; the glossary says {g["target_term"]}'))
            elif g["target_term"].lower() not in t.lower():
                problems.append((where, f'"{g["source_term"]}" should be {g["target_term"]}'))
        if s == t and len(re.findall(r"[A-Za-z]+", s)) > 3:
            problems.append((where, "left untranslated"))
    return problems


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--source", required=True)
    p.add_argument("--target", required=True)
    p.add_argument("--glossary", required=True)
    a = p.parse_args(argv)
    with open(a.glossary, newline="", encoding="utf-8-sig") as f:
        glossary = [{k.strip(): (v or "").strip() for k, v in r.items() if k} for r in csv.DictReader(f)]
    read = lambda f: Path(f).read_text(encoding="utf-8")
    problems = check(read(a.source), read(a.target), glossary)
    for where, msg in problems:
        print(f"STOP  {where}: {msg}")
    print(f"\n{len(problems)} problem(s). " + ("Do not deliver this file." if problems else "Structure, numbers and terms match. Now open the file and check the layout."))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
