#!/usr/bin/env python3
"""See all four skills catch mistakes. Run: python3 demo.py

Every check runs twice on fictional files: once on clean work, once on work
with the kind of errors AI makes when nobody looks. Clean work must pass and
broken work must stop. Exit code 1 if either goes wrong.
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EX = ROOT / "examples"
SK = ROOT / "skills"

LIST = [
    "--contacts", EX / "email-list-builder/contacts.csv",
    "--blocklist", EX / "email-list-builder/blocklist.csv",
    "--already-received", EX / "email-list-builder/already_received.csv",
    "--exclude-status", "customer,unsubscribed,bounced,do_not_contact",
    "--segments", "brand,supplier,manufacturer",
]


def article(kind):
    d = EX / "report-to-article"
    return [SK / "report-to-article/scripts/check_article.py", "--article", d / f"article-{kind}.md", "--table", d / "verification-table.md",
            "--source", d / "source-report.md", "--blocked", "Global Pet Market Monitor"]


def geo(kind):
    d = EX / "geo-publishing"
    return [SK / "geo-publishing/scripts/check_batch.py", "--posts", d / f"batch-{kind}", "--facts", d / "brand-facts.csv",
            "--log", d / "publish-log.csv", "--brand", "Kestrel Home Insights"]


def translation(kind):
    d = EX / "doc-localization"
    return [SK / "doc-localization/scripts/check_translation.py", "--source", d / "source-en.md", "--target", d / f"translation-{kind}.md", "--glossary", d / "glossary.csv"]


def run(args):
    r = subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True, encoding="utf-8",
                       env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    if r.stderr:
        sys.exit(r.stderr)
    return r.returncode, [line[6:] for line in r.stdout.splitlines() if line.startswith("STOP  ")]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    with tempfile.TemporaryDirectory() as tmp:
        run([SK / "email-list-builder/scripts/build_list.py", *LIST, "--batch-size", "3", "--out", tmp])
        check = SK / "email-list-builder/scripts/check_list.py"
        cases = [
            ("report-to-article", "article", article("clean"), article("broken")),
            ("geo-publishing", "batch of posts", geo("clean"), geo("broken")),
            ("email-list-builder", "send list", [check, "--list", Path(tmp) / "send_list.csv", *LIST], [check, "--list", EX / "email-list-builder/last-campaign-list.csv", *LIST]),
            ("doc-localization", "translation", translation("clean"), translation("broken")),
        ]
        good, total = True, 0
        for name, thing, clean, broken in cases:
            code_ok, _ = run(clean)
            code_bad, found = run(broken)
            good &= code_ok == 0 and code_bad == 1
            total += len(found)
            print(f"\n{name}")
            print(f"  clean {thing}: {'passed' if code_ok == 0 else 'STOPPED, but it should pass'}")
            print(f"  broken {thing}: {f'stopped, {len(found)} problems' if code_bad else 'PASSED, but it should stop'}")
            for line in found:
                print(f"    - {line}")
    print(f"\n{total} mistakes caught before anyone outside saw them." if good else "\nSomething is wrong with the checks.")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
