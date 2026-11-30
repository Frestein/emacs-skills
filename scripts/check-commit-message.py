#!/usr/bin/env python3
"""Check commit message subject and body width."""

import re
import sys
from pathlib import Path

PREFERRED_SUBJECT = 50
MAX_WIDTH = 72
URL_LINE = re.compile(r"^\s*https?://\S+\s*$")


def check(path):
    """Return width problems for one commit message file."""
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines:
        return ["empty commit message"]

    problems = []
    subject = lines[0]
    if len(subject) > MAX_WIDTH:
        problems.append(f"subject is {len(subject)} chars (max {MAX_WIDTH})")
    elif len(subject) > PREFERRED_SUBJECT:
        print(
            f"{path}: subject is {len(subject)} chars "
            f"(preferred max {PREFERRED_SUBJECT})"
        )

    for number, line in enumerate(lines[2:], start=3):
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or URL_LINE.match(line):
            continue
        if len(line) > MAX_WIDTH:
            problems.append(
                f"body line {number} is {len(line)} chars (max {MAX_WIDTH})"
            )
    return problems


def main():
    failed = []
    for argument in sys.argv[1:]:
        path = Path(argument)
        for problem in check(path):
            failed.append(f"{path}: {problem}")
    for message in failed:
        print(message, file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
