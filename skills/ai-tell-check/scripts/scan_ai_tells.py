#!/usr/bin/env python3
"""Scan Markdown or plain text for high-confidence AI-writing tells."""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class Finding:
    severity: str
    pattern: str
    line: int
    excerpt: str
    guidance: str


BLOCKING_PATTERNS = (
    ("throat-clearing", r"\b(?:here(?:'|’)s the thing|let me be (?:clear|honest)|the (?:honest )?truth is|can i be real(?: for a second)?|here(?:'|’)s what i(?:'|’)ve learned)\b", "Cut the windup and state the point."),
    ("faux-insight", r"\b(?:what (?:nobody|no one) (?:tells|is telling) you|the part (?:everyone|most people) (?:misses|skips)|what most people get wrong|the secret (?:experts|they) won(?:'|’)t share)\b", "State and support the insight directly."),
    ("launch-cue", r"\b(?:let(?:'|’)s (?:dive|get) in|ready to get started|without further ado|buckle up)\b", "Cut the cue and begin."),
    ("universal-opener", r"\b(?:in today(?:'|’)s fast-paced world|in an era of unprecedented change|whether you(?:'|’)re a seasoned .{0,35} or just starting out)\b", "Open with a specific person, moment, problem, or fact."),
    ("glue-transition", r"^\s*(?:moreover|furthermore|additionally|in conclusion|all in all)\b", "Start with the point or show the real relationship."),
    ("metadiscourse", r"\b(?:it(?:'|’)s (?:important|worth) to note that|the key point is|as you can see|this distinction matters|that last part matters more than it sounds)\b", "Delete the reader instruction or add evidence."),
    ("weasel-attribution", r"\b(?:experts agree|studies show|many argue|industry reports suggest|widely regarded as)\b", "Name and verify the source or cut the claim."),
    ("importance-puffery", r"\b(?:stands as a testament|marks a pivotal moment|plays a (?:vital|pivotal|critical) role|solidifies (?:its|their) position|underscores (?:its|the) significance)\b", "State the consequential fact and let the reader judge."),
    ("superficial-analysis", r",\s*(?:highlighting|underscoring|reflecting|showcasing)\b", "Replace the trailing interpretation with a mechanism or consequence."),
    ("colon-reveal", r"\b(?:the best part|the key|the detail|the reason|the answer|the truth):\s+[a-z][^.!?\n]{0,80}", "Rewrite the reveal as a plain sentence."),
    ("rhetorical-setup", r"\b(?:what if i told you|think about it|plot twist)\b", "Make the claim directly."),
    ("chat-residue", r"\b(?:great question|certainly!|i hope this helps)\b", "Remove the chat wrapper."),
    ("hype", r"\b(?:game[- ]changer|paradigm shift|cutting-edge|world-class|this changes everything|this is huge)\b", "Replace hype with the specific result."),
)

REVIEW_PATTERNS = (
    ("canned-wording", r"\b(?:delve|foster|leverage|utilize|facilitate|empower|streamline|robust|tapestry|realm|beacon|multifaceted|meticulous|intricate|paramount|transformative|elevate|embark|supercharge|harness|ever-evolving)\b", "Confirm the word is precise and characteristic; otherwise use plain language."),
    ("empty-qualifier", r"\b(?:literally|honestly|simply|actually|truly|fundamentally|importantly|crucially|inherently|inevitably)\b", "Cut it unless it carries real emphasis, uncertainty, contrast, or voice."),
    ("copula-inflation", r"\b(?:serves as|stands as|represents a|marks a)\b", "Prefer is, has, or the concrete action."),
    ("canned-collocation", r"\b(?:navigate the (?:complexities|landscape)|unlock (?:your|the) (?:full )?potential|leverage synergies|rich tapestry|in the realm of)\b", "Replace the preassembled phrase with precise language."),
)


def remove_inline_code(line: str) -> str:
    """Remove Markdown code spans so literal examples and commands are not prose."""
    return re.sub(r"(`+)(.+?)\1", "", line)


def fence_marker(line: str) -> tuple[str, int, str] | None:
    """Return a Markdown fence marker with up to three leading spaces."""
    content = line.lstrip(" ")
    if len(line) - len(content) > 3:
        return None
    match = re.match(r"^(`{3,}|~{3,})(.*)$", content)
    if not match:
        return None
    marker, rest = match.groups()
    return marker[0], len(marker), rest


def visible_lines(text: str) -> list[tuple[int, str]]:
    """Return scannable lines, excluding frontmatter, code, fences, and quotes."""
    results: list[tuple[int, str]] = []
    lines = text.splitlines()
    frontmatter_end: int | None = None
    if lines and lines[0] == "---":
        frontmatter_end = next(
            (index for index, line in enumerate(lines[1:], 1) if line in ("---", "...")),
            None,
        )
    fence_char: str | None = None
    fence_length = 0
    for number, line in enumerate(lines, 1):
        stripped = line.lstrip()
        if frontmatter_end is not None and number <= frontmatter_end + 1:
            continue

        marker = fence_marker(line)
        if marker is not None:
            char, length, rest = marker
            if fence_char is None:
                if char != "`" or "`" not in rest:
                    fence_char = char
                    fence_length = length
            elif char == fence_char and length >= fence_length and not rest.strip():
                fence_char = None
                fence_length = 0
            continue
        if fence_char is not None or stripped.startswith(">"):
            continue
        results.append((number, remove_inline_code(line)))
    return results


def add_regex_findings(lines: list[tuple[int, str]], findings: list[Finding]) -> None:
    for severity, definitions in (("block", BLOCKING_PATTERNS), ("review", REVIEW_PATTERNS)):
        for name, expression, guidance in definitions:
            regex = re.compile(expression, re.IGNORECASE)
            for number, line in lines:
                for match in regex.finditer(line):
                    findings.append(Finding(severity, name, number, match.group(0), guidance))


def add_structural_findings(text: str, lines: list[tuple[int, str]], findings: list[Finding], max_em_dashes: int) -> None:
    visible = "\n".join(line for _, line in lines)
    dash_count = visible.count("—")
    if dash_count > max_em_dashes:
        findings.append(Finding("block", "em-dash-autopilot", 0, f"{dash_count} em dashes", f"Reduce to {max_em_dashes} or document a format-specific exception."))

    cross_line_patterns = (
        ("false-binary", r"\b(?:this|it|the\s+\w+)(?:\s+(?:isn(?:'|’)t|is not|wasn(?:'|’)t|was not)|(?:'|’)s not)\b[^.\n]{0,100}[.!?]\s+(?:it|this|the\s+\w+)(?:\s+(?:is|was)|(?:'|’)s)\b[^.\n]{0,100}", "State the priority directly or keep one deliberately earned antithesis."),
        ("dramatic-fragment-stack", r"\bthat(?:'|’)s it\.\s+that(?:'|’)s the whole thing\b", "Use a complete sentence or keep only the fragment that earns emphasis."),
        ("fake-profound-kicker", r"\bthe future isn(?:'|’)t coming\.\s+it(?:'|’)s already here\b", "Delete the canned kicker and end on the concrete point."),
    )
    for name, expression, guidance in cross_line_patterns:
        for match in re.finditer(expression, visible, re.IGNORECASE):
            findings.append(Finding("block", name, 0, match.group(0), guidance))

    paragraphs = re.split(r"\n\s*\n", visible)
    solo_streak = 0
    for paragraph in paragraphs:
        clean = re.sub(r"\s+", " ", paragraph).strip()
        if not clean or clean.startswith(("#", "- ", "* ", "+ ")):
            solo_streak = 0
            continue
        sentences = [part for part in re.split(r"(?<=[.!?])\s+", clean) if part]
        if len(sentences) == 1 and len(clean.split()) >= 3:
            solo_streak += 1
            if solo_streak == 3:
                findings.append(Finding("review", "one-sentence-paragraph-string", 0, "three consecutive solo paragraphs", "Group related sentences unless each solo line earns emphasis."))
        else:
            solo_streak = 0


def scan_text(text: str, max_em_dashes: int = 4) -> list[Finding]:
    lines = visible_lines(text)
    findings: list[Finding] = []
    add_regex_findings(lines, findings)
    add_structural_findings(text, lines, findings, max_em_dashes)
    return sorted(findings, key=lambda item: (item.line, item.pattern, item.excerpt.lower()))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, help="Markdown or text file to scan")
    parser.add_argument("--strict", action="store_true", help="Treat review findings as failures")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--max-em-dashes", type=int, default=4)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.max_em_dashes < 0:
        print("--max-em-dashes must be nonnegative", file=sys.stderr)
        return 2
    try:
        text = args.path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        print(f"Could not read {args.path}: {error}", file=sys.stderr)
        return 2

    findings = scan_text(text, args.max_em_dashes)
    if args.format == "json":
        print(json.dumps({"path": str(args.path), "findings": [asdict(item) for item in findings]}, ensure_ascii=False, indent=2))
    elif not findings:
        print("AI-tell scanner: PASS")
    else:
        for item in findings:
            location = f"line {item.line}" if item.line else "document"
            print(f"{item.severity.upper()} [{item.pattern}] {location}: {item.excerpt!r} — {item.guidance}")

    has_failure = any(item.severity == "block" or args.strict for item in findings)
    return 1 if has_failure else 0


if __name__ == "__main__":
    raise SystemExit(main())
