#!/usr/bin/env python3
"""Check a send list that already exists, wherever it came from.

Use it on a list someone sends you, on last campaign's list, or on a list an AI
built by hand. The list is tested against the full contact history, not trusted.

The script stops the list when it contains anyone who is on the block-list, has
already received this content, has an excluded status in any past row, is
outside the target segments, appears twice, has an invalid address, or does not
exist in the master file.

Python 3.9+, no extra packages. Exit code 1 if any problem is found.
"""
from __future__ import annotations

import argparse
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_list import EMAIL_RE, merge_contacts, normalise, read_email_set, read_rows, split_list  # noqa: E402


def check(emails: list[str], contacts: dict, blocklist: set[str], received: set[str], statuses: set[str], segments: list[str]) -> list[tuple[str, str]]:
    problems = []
    for email, count in Counter(normalise(e) for e in emails).items():
        why = []
        if count > 1:
            why.append(f"appears {count} times")
        if not EMAIL_RE.match(email):
            why.append("is not a valid address")
        if email in blocklist:
            why.append("is on the block-list")
        if email in received:
            why.append("already received this content")
        c = contacts.get(email)
        if c is None:
            why.append("is not in the master file")
        else:
            hit = sorted(c["statuses"] & statuses)
            if hit:
                why.append(f"has the status {', '.join(hit)} in its history")
            if segments and not set(c["segments"]) & set(segments):
                why.append(f"is outside the target segments ({', '.join(c['segments']) or 'none recorded'})")
        problems += [(email, w) for w in why]
    return problems


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--list", required=True, help="CSV with an email column: the list to check")
    p.add_argument("--contacts", required=True, help="Master contact CSV")
    p.add_argument("--blocklist")
    p.add_argument("--already-received")
    p.add_argument("--exclude-status", default="")
    p.add_argument("--segments", default="")
    a = p.parse_args(argv)
    emails = [r["email"] for r in read_rows(Path(a.list)) if r.get("email")]
    problems = check(emails, merge_contacts(read_rows(Path(a.contacts))), read_email_set(Path(a.blocklist) if a.blocklist else None),
                     read_email_set(Path(a.already_received) if a.already_received else None), set(split_list(a.exclude_status)), split_list(a.segments))
    for email, why in problems:
        print(f"STOP  {email} {why}")
    bad = len({e for e, _ in problems})
    print(f"\n{len(emails)} rows checked, {bad} address(es) must come off. " + ("Do not send." if problems else "No leaks found. A person sends it."))
    return 1 if problems or not emails else 0


if __name__ == "__main__":
    sys.exit(main())
