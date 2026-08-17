#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts" / "scan_ai_tells.py"
SPEC = importlib.util.spec_from_file_location("scan_ai_tells", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


class ScanAiTellsTest(unittest.TestCase):
    def test_clean_specific_prose_passes(self) -> None:
        text = "Maya cut review time from forty minutes to eight after she changed the approval rule."
        self.assertEqual(MODULE.scan_text(text), [])

    def test_blocking_patterns_are_reported(self) -> None:
        text = "Here’s the thing. Experts agree this is a game-changer."
        patterns = {finding.pattern for finding in MODULE.scan_text(text)}
        self.assertEqual(patterns, {"throat-clearing", "weasel-attribution", "hype"})

    def test_frontmatter_code_quotes_and_inline_code_are_ignored(self) -> None:
        text = """---
description: Here’s the thing
---
```text
Experts agree this is a game-changer.
```
> Let’s dive in.
The phrase `game-changer` appears here as a literal example.
The team shipped the fix Tuesday.
"""
        self.assertEqual(MODULE.scan_text(text), [])

    def test_crlf_frontmatter_is_ignored(self) -> None:
        text = "---\r\ndescription: Here's the thing\r\n---\r\nThe team shipped the fix Tuesday.\r\n"
        self.assertEqual(MODULE.scan_text(text), [])

    def test_unclosed_frontmatter_marker_does_not_hide_prose(self) -> None:
        text = "---\nHere's the thing. Experts agree this is a game-changer.\n"
        patterns = {finding.pattern for finding in MODULE.scan_text(text)}
        self.assertEqual(patterns, {"throat-clearing", "weasel-attribution", "hype"})

    def test_long_fence_does_not_close_on_short_nested_fence(self) -> None:
        text = (
            "````markdown\n"
            "```\n"
            "Here's the thing. Experts agree this is a game-changer.\n"
            "```\n"
            "````\n"
            "The team shipped the fix Tuesday.\n"
        )
        self.assertEqual(MODULE.scan_text(text), [])

    def test_em_dash_limit_is_blocking(self) -> None:
        text = "One—two—three—four—five—six."
        findings = MODULE.scan_text(text, max_em_dashes=4)
        self.assertEqual(findings[0].pattern, "em-dash-autopilot")
        self.assertEqual(findings[0].severity, "block")

    def test_cross_line_patterns_are_reported(self) -> None:
        text = """The best part: it learns.

It isn’t a tool. It is a game-changer.

That’s it.

That’s the whole thing.

The future isn’t coming. It’s already here.
"""
        patterns = {finding.pattern for finding in MODULE.scan_text(text)}
        self.assertTrue({"colon-reveal", "false-binary", "dramatic-fragment-stack", "fake-profound-kicker"}.issubset(patterns))

    def test_strict_cli_exit_codes(self) -> None:
        import subprocess
        import tempfile

        with tempfile.TemporaryDirectory() as directory:
            clean = Path(directory) / "clean.md"
            clean.write_text("Rina shipped the revised contract on May 4.", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(clean), "--strict"],
                check=False,
                capture_output=True,
                text=True,
            )
        self.assertEqual(result.returncode, 0)
        self.assertIn("PASS", result.stdout)


if __name__ == "__main__":
    unittest.main()
