"""Regression tests for check-commit-message.py."""

import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "check-commit-message.py"
spec = importlib.util.spec_from_file_location("check_commit_message", SCRIPT)
check_commit_message = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_commit_message)
check_text = check_commit_message.check_text

SCISSORS = "# ------------------------ >8 ------------------------"
LONG_LINE = "x" * 73
FULL_LINE = "x" * 72


class CheckTextTests(unittest.TestCase):
    def test_long_subject_is_reported(self) -> None:
        problems, _ = check_text(f"{LONG_LINE}\n\nshort body\n", "#")
        self.assertEqual(problems, ["subject is 73 chars (max 72)"])

    def test_long_body_line_keeps_original_number(self) -> None:
        problems, _ = check_text(f"subject\n\n{LONG_LINE}\n", "#")
        self.assertEqual(problems, ["body line 3 is 73 chars (max 72)"])

    def test_verbose_diff_below_scissors_is_ignored(self) -> None:
        text = (
            f"subject\n\nshort body\n\n{SCISSORS}\ndiff --git a/f b/f\n+{LONG_LINE}\n"
        )
        self.assertEqual(check_text(text, "#")[0], [])

    def test_comment_lines_are_ignored(self) -> None:
        self.assertEqual(check_text(f"subject\n\n#{LONG_LINE}\nshort\n", "#")[0], [])

    def test_url_lines_are_ignored(self) -> None:
        text = f"subject\n\nhttps://example.com/{LONG_LINE}\n"
        self.assertEqual(check_text(text, "#")[0], [])

    def test_trailing_whitespace_does_not_count_toward_width(self) -> None:
        text = f"subject\n\n{FULL_LINE}   \n"
        self.assertEqual(check_text(text, "#")[0], [])

    def test_custom_comment_char(self) -> None:
        scissors = "; ------------------------ >8 ------------------------"
        text = f";subject\n\n;{LONG_LINE}\nshort\n\n{scissors}\n+{LONG_LINE}\n"
        self.assertEqual(check_text(text, ";")[0], [])

    def test_empty_message(self) -> None:
        self.assertEqual(check_text("", "#")[0], ["empty commit message"])


if __name__ == "__main__":
    unittest.main()
