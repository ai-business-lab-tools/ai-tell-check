#!/usr/bin/env python3
"""Generate the portable skill package from the canonical skill directory."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


COPIED_FILES = (
    "eval.md",
    "references/patterns.md",
    "scripts/scan_ai_tells.py",
    "tests/test_scan_ai_tells.py",
)


def split_frontmatter(text: str) -> tuple[str, str]:
    if not text.startswith("---\n"):
        raise ValueError("SKILL.md must start with YAML frontmatter")
    end = text.find("\n---\n", 4)
    if end < 0:
        raise ValueError("SKILL.md frontmatter is not closed")
    return text[4:end], text[end + 5 :]


def public_skill_text(canonical_text: str) -> str:
    frontmatter, body = split_frontmatter(canonical_text)
    name = re.search(r"^name:\s*(\S+)\s*$", frontmatter, re.MULTILINE)
    description = re.search(
        r"^description:\s*>\s*\n(?P<value>(?:  .*\n)+)",
        frontmatter,
        re.MULTILINE,
    )
    version = re.search(r'^version:\s*"([0-9]+)\.([0-9]+)"\s*$', frontmatter, re.MULTILINE)
    if not name or not description or not version:
        raise ValueError("canonical frontmatter is missing name, folded description, or major.minor version")
    semantic_version = f"{version.group(1)}.{version.group(2)}.0"
    private_source_note = (
        " The vault" + " remains the authoring source; public packages must be generated "
        "from this directory and preserve the third-party license notice."
    )
    if private_source_note not in body:
        raise ValueError("canonical SKILL.md is missing the expected private source note")
    body = body.replace(private_source_note, "")
    return (
        "---\n"
        f"name: {name.group(1)}\n"
        "description: >\n"
        f"{description.group('value')}"
        "license: MIT\n"
        "metadata:\n"
        "  author: \"AI Business Lab\"\n"
        f"  version: \"{semantic_version}\"\n"
        "---\n"
        f"{body}"
    )


def expected_files(source: Path) -> dict[str, str]:
    expected = {
        "SKILL.md": public_skill_text((source / "SKILL.md").read_text(encoding="utf-8")),
    }
    for relative in COPIED_FILES:
        expected[relative] = (source / relative).read_text(encoding="utf-8")
    return expected


def check_destination(destination: Path, expected: dict[str, str]) -> int:
    mismatches = []
    for relative, contents in expected.items():
        path = destination / relative
        if not path.is_file() or path.read_text(encoding="utf-8") != contents:
            mismatches.append(relative)
    if mismatches:
        print("Public skill differs from canonical export:", file=sys.stderr)
        for relative in mismatches:
            print(f"- {relative}", file=sys.stderr)
        return 1
    print("Canonical export check: PASS")
    return 0


def write_destination(destination: Path, expected: dict[str, str]) -> None:
    for relative, contents in expected.items():
        path = destination / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(contents, encoding="utf-8")
    scanner = destination / "scripts" / "scan_ai_tells.py"
    scanner.chmod(scanner.stat().st_mode | 0o111)
    print(f"Generated portable skill: {destination}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Canonical ai-tell-check skill directory")
    parser.add_argument("destination", type=Path, help="Portable ai-tell-check skill directory")
    parser.add_argument("--check", action="store_true", help="Verify without writing")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    source = args.source.expanduser().resolve()
    destination = args.destination.expanduser().resolve()
    try:
        expected = expected_files(source)
    except (OSError, UnicodeError, ValueError) as error:
        print(f"Could not read canonical skill: {error}", file=sys.stderr)
        return 2
    if args.check:
        return check_destination(destination, expected)
    write_destination(destination, expected)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
