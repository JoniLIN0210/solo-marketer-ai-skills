#!/usr/bin/env python3
"""Check a batch of GEO posts before anything is published.

Each post is a Markdown file that starts with a short header:

  ---
  question: What is Kestrel Home Insights?
  title: What is Kestrel Home Insights?
  source: Company fact page
  status: draft            (draft / submitted / under review / published / rejected)
  link:                    (required once status is "published")
  ---

The script stops the batch when:
  1. a title repeats, or nearly repeats, a title in the log or in this batch
  2. the first paragraph does not name the brand, or is too long to be quoted
  3. a number written in digits is not in the list of approved facts
  4. the source is not on the approved list, or is not named in the text
  5. a post is marked "published" without a public link
  6. the text is nearly the same as another post in the batch

Works for English and Chinese titles. Python 3.9+, no extra packages.
Exit code 1 if any problem is found.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

STATUSES = {"draft", "submitted", "under review", "published", "rejected"}
STOP = {"a", "an", "the", "of", "for", "to", "in", "on", "and", "or", "do", "does", "did", "it", "its", "their", "your", "our", "with", "by", "about"}
WORDS = {w: str(i) for i, w in enumerate("two three four five six seven eight nine ten eleven twelve".split(), 2)}
NUM = re.compile(r"(?<![\w.])(?<![A-Za-z]-)\d[\d,]*(?:\.\d+)?\s?%?")
CJK = re.compile(r"[\u4e00-\u9fff]+")


def read_csv(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8-sig") as f:
        return [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f)]


def digits(text: str) -> set[str]:
    return {n.replace(",", "").replace(" ", "") for n in NUM.findall(text)}


def numbers(text: str) -> set[str]:
    """Digits, plus "two" to "twelve" written as words."""
    return digits(text) | {WORDS[w] for w in re.findall(r"[a-z]+", text.lower()) if w in WORDS}


def title_tokens(title: str, brand: str) -> set[str]:
    """Words (and two-character Chinese chunks) that carry the meaning of a title."""
    t = title.lower().replace(brand.lower(), " ")
    tokens = {w for w in re.findall(r"[a-z0-9]+", t) if w not in STOP}
    for run in CJK.findall(t):
        tokens |= {run[i:i + 2] for i in range(len(run) - 1)} or {run}
    return tokens


def similarity(a: str, b: str, brand: str) -> float:
    x, y = title_tokens(a, brand), title_tokens(b, brand)
    return len(x & y) / len(x | y) if x | y else 1.0


def shingles(text: str) -> set[str]:
    """Runs of five words (or five Chinese characters), to compare whole texts."""
    words = re.findall(r"[a-z0-9%]+|[\u4e00-\u9fff]", text.lower())
    return {" ".join(words[i:i + 5]) for i in range(max(1, len(words) - 4))}


def read_post(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if not m:
        return {}, text
    head = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            head[k.strip().lower()] = v.strip()
    return head, m.group(2)


def length(text: str) -> int:
    """English words plus one word for every two Chinese characters."""
    return len(re.findall(r"[A-Za-z0-9%.,'’-]+", text)) + sum(len(r) for r in CJK.findall(text)) // 2


def check(posts: list[Path], facts: list[dict], log: list[dict], brand: str, max_words: int = 60, threshold: float = 0.6) -> list[tuple[str, str]]:
    approved = [f for f in facts if f.get("approved", "").lower() == "yes"]
    ok_numbers = set().union(*(numbers(f["statement"]) for f in approved)) if approved else set()
    ok_sources = {f["source"].lower() for f in approved}
    earlier = [(r["title"], "the log") for r in log if r.get("title")]
    problems, texts = [], []
    for path in posts:
        head, body = read_post(path)
        add = lambda msg: problems.append((path.name, msg))
        missing = [k for k in ("question", "title", "source", "status") if not head.get(k)]
        if missing:
            add(f"header is missing: {', '.join(missing)}")
            continue

        for other, where in earlier:
            if similarity(head["title"], other, brand) >= threshold:
                add(f'title repeats "{other}" in {where}')
                break
        earlier.append((head["title"], path.name))

        own = shingles(body)
        for other, name in texts:
            if own and len(own & other) / min(len(own), len(other)) >= 0.6:
                add(f"the text is nearly the same as {name}; write it again from the facts")
                break
        texts.append((own, path.name))

        paragraphs = [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip() and not p.strip().startswith("#")]
        first = paragraphs[0] if paragraphs else ""
        if not first:
            add("the post is empty")
        elif brand.lower() not in first.lower():
            add("the first paragraph does not name the brand, so a quoted answer loses its origin")
        if length(first) > max_words:
            add(f"the first paragraph is {length(first)} words; keep the answer under {max_words} so it can be quoted whole")

        text = re.sub(r"\]\([^)]*\)", "]", re.sub(r"(?m)^\s*\d+\.\s", "", body))
        unknown = sorted(digits(text) - ok_numbers)
        if unknown:
            add(f"not in the approved facts: {', '.join(unknown)}")

        if head["source"].lower() not in ok_sources:
            add(f'source is not approved: "{head["source"]}"')
        elif head["source"].lower() not in body.lower():
            add(f'the text never names its source, "{head["source"]}"')

        status = head["status"].lower()
        if status not in STATUSES:
            add(f'unknown status "{head["status"]}"')
        if status == "published" and not head.get("link", "").startswith("http"):
            add('marked "published" without a public link; use "submitted" until the platform shows it live')
    return problems


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--posts", required=True, help="Folder of Markdown posts")
    p.add_argument("--facts", required=True, help="CSV of brand facts: statement, source, approved")
    p.add_argument("--log", help="CSV of earlier posts with a title column")
    p.add_argument("--brand", required=True)
    p.add_argument("--max-first-paragraph", type=int, default=60)
    a = p.parse_args(argv)
    posts = sorted(Path(a.posts).glob("*.md"))
    problems = check(posts, read_csv(Path(a.facts)), read_csv(Path(a.log)) if a.log else [], a.brand, a.max_first_paragraph)
    for name, msg in problems:
        print(f"STOP  {name}: {msg}")
    print(f"\n{len(posts)} posts checked, {len(problems)} problem(s). " + ("Do not publish this batch." if problems else "Ready for a person to publish."))
    return 1 if problems or not posts else 0


if __name__ == "__main__":
    sys.exit(main())
