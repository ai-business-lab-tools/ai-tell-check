# AI Tell Check

AI Tell Check finds and removes recognizable AI-writing reflexes without sanding away the writer. It judges named, observable patterns. It does not claim to determine whether a person or a model wrote the text.

The package works in three modes:

- **Detect Only** reports each pattern, location, and fix direction without rewriting.
- **Edit** makes the minimum effective change and preserves facts, meaning, structure, and voice.
- **Final Preflight** blocks completion until both the deterministic scanner and the manual editorial gate pass.

## Install

Give a skills-compatible AI platform this instruction:

> Install the Agent Skill in the skills/ai-tell-check folder of https://github.com/ai-business-lab-tools/ai-tell-check into my personal skills library, preserving the folder structure. Review scripts/scan_ai_tells.py before enabling it; it should read one file and write nothing. If you cannot write to my skills library yourself, package the complete folder in this platform’s skill-file format, hand it to me, and tell me exactly where to click to add it. Report the outcome in one of three forms—installed, packaged for me to add, or unsupported—along with the version, the source commit or release tag, and one request I can make in a new session to confirm the skill loads. Never report an install you cannot verify.

The portable skill lives in [`skills/ai-tell-check`](skills/ai-tell-check). The repository also includes an OpenAI plugin manifest for packaging and future directory distribution across ChatGPT and Codex. The manifest is not a one-command Codex installer; public plugin installation requires submission to OpenAI's universal plugin directory. Installation commands vary by platform, and a product that does not support the open Agent Skills format may require a manual prompt, custom instruction, or different package.

### Manual installation

1. Clone the repository or download a tagged release.
2. Copy the complete [`skills/ai-tell-check`](skills/ai-tell-check) folder into the platform's documented personal skills directory. Do not copy only `SKILL.md`; the evaluation gate, pattern catalog, and scanner are required parts of the skill.
3. Ask the platform to load `ai-tell-check` and report its version, source commit or release tag, three operating modes, and exact completion phrase.
4. Run the bundled tests if the platform provides Python 3.10 or newer.

For ChatGPT and Codex distribution, see OpenAI's official [skill](https://learn.chatgpt.com/docs/build-skills) and [plugin packaging](https://developers.openai.com/plugins/build/plugins) documentation.

## The 29 Tells

The scanner catches high-confidence phrases and structural risks. Detect Only and Edit can operate on pasted prose without Python. Final Preflight requires both the scanner and manual review because software cannot reliably judge voice, context, rhythm, or whether a device earns its place.

### Structural

1. **False Binary**: repeated “not X, but Y” turns that manufacture contrast.
2. **Negative Listing**: “Not X. Not Y. Z.” instead of a supported claim.
3. **Compulsive Rule of Three**: repeated balanced triads used by reflex.
4. **Metronome Rhythm**: sentences with nearly identical length and structure.
5. **Dramatic Fragment Stacks**: clipped fragments stacked for borrowed emphasis.
6. **One-Sentence Paragraph String**: every sentence receives its own paragraph.
7. **Colon Reveal**: a colon creates fake drama before an ordinary statement.
8. **Rhetorical Setup**: self-answered questions or cues such as `Plot twist`.
9. **Bow-Tie Conclusion**: a recap that restates the piece instead of ending it.
10. **Fake-Profound Kicker**: a mic-drop aphorism replaces a concrete ending.

### Framing and Analysis

11. **Throat-Clearing Opener**: a windup such as `Here's the thing`.
12. **Universal-Stakes Opener**: a broad claim about everyone or “today’s world.”
13. **False-Exclusivity or Faux-Insight Teaser**: `What nobody tells you` without proof.
14. **Content-Free Launch Cue**: `Let's dive in` or another empty start signal.
15. **Glue-Word Transition**: “Moreover,” “Furthermore,” or a similar bridge by habit.
16. **Interpretive Metadiscourse**: instructions telling readers how to weigh the prose.
17. **Superficial Analysis**: a trailing `-ing` clause that pretends to explain meaning.
18. **Importance Puffery**: significance asserted instead of demonstrated.
19. **Weasel Attribution**: unnamed experts, studies, reports, or consensus.
20. **Portability Filler**: generic prose that could move unchanged to another subject.

### Word Level

21. **Copula Inflation and Fake-Strong Verbs**: `serves as` or “represents” replacing a plain verb.
22. **Thesaurus Words and Canned Collocations**: preassembled phrases outside the writer’s vocabulary.
23. **Hype Inflation**: `game-changer`, `world-class`, or unsupported superlatives.
24. **Empty Qualifiers and Adverbs**: modifiers that add no meaning.
25. **Synonym Cycling**: rotating nouns merely to avoid precise repetition.
26. **Weak Verb Phrases**: abstract noun phrases hiding a direct action.

### Presentation

27. **Formatting and Chat Residue**: assistant wrappers, decorative emphasis, or excessive headings.
28. **Em-Dash Autopilot**: repeated decorative dashes used as a rhythm crutch.
29. **Over-Polished Uniformity**: tidy, frictionless prose with no owned human edges.

See the [full pattern catalog](skills/ai-tell-check/references/patterns.md) for examples, judgment rules, and fixes.

## Use

Invoke the skill by name and specify the mode when needed:

```text
Use ai-tell-check in Detect Only mode on this draft. Report findings, but do not rewrite.
```

```text
Use ai-tell-check in Edit mode. Preserve the writer's facts, structure, and distinctive voice.
```

```text
Run ai-tell-check in Final Preflight mode. Do not declare the draft done until both gates pass.
```

For file-backed Markdown or plain text, the scanner uses only the Python standard library. It is optional for Detect Only and Edit, but required for a passing Final Preflight:

```bash
python3 skills/ai-tell-check/scripts/scan_ai_tells.py path/to/draft.md --strict
```

The scanner ignores YAML frontmatter, fenced code, and block quotations. It cannot replace the manual gate in [`eval.md`](skills/ai-tell-check/eval.md).

## Test

```bash
python3 -m unittest discover -s skills/ai-tell-check/tests -v
python3 -m unittest discover -s tests -v
```

## Maintain the Public Edition

The private canonical skill is the authoring source. Maintainers generate this repository's portable skill from that source, then run the full test suite:

```bash
python3 tools/sync_from_canonical.py /path/to/canonical/ai-tell-check skills/ai-tell-check
python3 tools/sync_from_canonical.py /path/to/canonical/ai-tell-check skills/ai-tell-check --check
```

The sync command normalizes the public `SKILL.md` frontmatter and removes one private authoring-source sentence. It copies the evaluation gate, pattern catalog, scanner, and scanner tests from the canonical directory byte for byte.

## License and Attribution

AI Tell Check is available under the [MIT License](LICENSE). It incorporates and adapts useful ideas from Peter Yang’s MIT-licensed [`no-ai-slop`](https://github.com/petergyang/no-ai-slop). The original copyright and license notice are preserved in [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
