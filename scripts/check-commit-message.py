#!/usr/bin/env python3
"""Check commit message subject and body width."""

import re
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path

PREFERRED_SUBJECT = 50
MAX_WIDTH = 72
DEFAULT_COMMENT_CHAR = "#"
URL_LINE = re.compile(r"^\s*https?://\S+\s*$")
ANY_SCISSORS_LINE = re.compile(r"^\s*(\S)\s*-{5,}\s*>8\s*-{5,}\s*$", re.MULTILINE)


def scissors_line(comment: str) -> re.Pattern[str]:
    """Match Git's scissors line for the given comment character."""
    return re.compile(rf"^\s*{re.escape(comment)}\s*-{{5,}}\s*>8\s*-{{5,}}\s*$")


def configured_comment_char(text: str) -> str:
    """Resolve core.commentChar, using the scissors line when Git picked it automatically."""
    result = subprocess.run(
        ["git", "config", "--get", "core.commentChar"],
        capture_output=True,
        text=True,
        check=False,
    )
    char = result.stdout.strip()
    if char and char != "auto":
        return char

    # With `auto` Git chooses the character before adding its own comment lines,
    # so the buffer alone cannot reproduce that choice. The scissors line, when
    # present, reveals it; otherwise fall back to Git's default.
    match = ANY_SCISSORS_LINE.search(text)
    return match.group(1) if match else DEFAULT_COMMENT_CHAR


def content_lines(text: str, comment: str) -> Iterator[tuple[int, str]]:
    """Yield original line numbers and content lines Git would keep after cleanup."""
    scissors = scissors_line(comment)
    for number, line in enumerate(text.splitlines(), 1):
        if scissors.match(line):
            break
        if line.lstrip().startswith(comment):
            continue
        line = line.rstrip()
        if not line or URL_LINE.match(line):
            continue
        yield number, line


def check_text(text: str, comment: str) -> tuple[list[str], int | None]:
    """Return width problems and the subject length for one commit message."""
    lines = list(content_lines(text, comment))
    if not lines:
        return ["empty commit message"], None

    _, subject = lines[0]
    subject_length = len(subject)
    problems = []
    if subject_length > MAX_WIDTH:
        problems.append(f"subject is {subject_length} chars (max {MAX_WIDTH})")

    for number, line in lines[1:]:
        if len(line) > MAX_WIDTH:
            problems.append(
                f"body line {number} is {len(line)} chars (max {MAX_WIDTH})"
            )
    return problems, subject_length


def check(path: Path) -> list[str]:
    """Return width problems for one commit message file."""
    text = path.read_text(encoding="utf-8")
    problems, subject_length = check_text(text, configured_comment_char(text))
    if subject_length and PREFERRED_SUBJECT < subject_length <= MAX_WIDTH:
        print(
            f"{path}: subject is {subject_length} chars "
            f"(preferred max {PREFERRED_SUBJECT})"
        )
    return problems


def main() -> int:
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
