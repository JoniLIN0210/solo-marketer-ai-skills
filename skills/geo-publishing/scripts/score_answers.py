#!/usr/bin/env python3
"""Score how AI assistants describe a brand, round by round.

Input CSV, one row per question, per assistant, per round:
  round, date, assistant, question_id, question_type, mentioned, correct,
  own_source, wrong_claim, claim_source

  question_type  brand (the question names the brand) or category (it does not)
  mentioned      yes / no
  correct        yes / partly / no   (leave empty when not mentioned)
  own_source     yes / no            (the answer cites content you control)

Three rates are reported, always split by question type, because brand
questions flatter the result: the assistant was handed the name.

  mention rate   answers that name the brand / answers
  accuracy rate  correct descriptions / answers that name the brand
  own-source     answers citing your content / answers that name the brand

Rounds are only compared when they ask the same questions to the same
assistants. Exit code 1 if they do not.
"""
from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter
from pathlib import Path


def read(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8-sig") as f:
        return [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f)]


def yes(row: dict, key: str) -> bool:
    return row.get(key, "").lower() == "yes"


def rates(rows: list[dict]) -> dict[str, tuple[int, int]]:
    named = [r for r in rows if yes(r, "mentioned")]
    return {
        "Mention rate": (len(named), len(rows)),
        "Accuracy rate": (sum(yes(r, "correct") for r in named), len(named)),
        "Own-source rate": (sum(yes(r, "own_source") for r in named), len(named)),
    }


def pct(pair: tuple[int, int]) -> str:
    n, d = pair
    return f"{round(100 * n / d)}% ({n}/{d})" if d else "n/a"


def score(rows: list[dict]) -> tuple[str, bool]:
    rounds = list(dict.fromkeys(r["round"] for r in rows))
    asked = {k: {(r["assistant"], r["question_id"]) for r in rows if r["round"] == k} for k in rounds}
    comparable = all(asked[k] == asked[rounds[0]] for k in rounds)
    out = ["# AI answer scorecard", ""]
    if not comparable:
        out += ["**The rounds asked different questions or assistants, so they cannot be compared.**", ""]
        for k in rounds[1:]:
            gap = sorted(asked[rounds[0]] ^ asked[k])
            out += [f"- {rounds[0]} and {k} differ on: " + ", ".join(f"{a} / {q}" for a, q in gap)] if gap else []
        return "\n".join(out + [""]), False
    for kind, label in (("category", "Category questions (the brand is not named in the question)"), ("brand", "Brand questions")):
        part = [r for r in rows if r["question_type"] == kind]
        if not part:
            continue
        out += [f"## {label}", "", "| | " + " | ".join(rounds) + " |", "|---|" + "---|" * len(rounds)]
        table = [rates([r for r in part if r["round"] == k]) for k in rounds]
        out += [f"| {name} | " + " | ".join(pct(t[name]) for t in table) + " |" for name in table[0]]
        out += [""]
    latest = [r for r in rows if r["round"] == rounds[-1] and r.get("wrong_claim")]
    out += [f"## Fix next: wrong claims in {rounds[-1]}", ""]
    if latest:
        out += ["| Claim | Assistants repeating it | Where it comes from |", "|---|---|---|"]
        where = {r["wrong_claim"]: r.get("claim_source") or "unknown" for r in latest}
        out += [f"| {c} | {n} | {where[c]} |" for c, n in Counter(r["wrong_claim"] for r in latest).most_common()]
    else:
        out += ["None recorded."]
    return "\n".join(out + [""]), True


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--answers", required=True)
    p.add_argument("--out", help="Also write the scorecard to this file")
    a = p.parse_args(argv)
    text, ok = score(read(Path(a.answers)))
    print(text)
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
