---
name: ai-tell-check
description: >
  Detect, explain, and remove machine-like writing patterns while preserving the
  writer’s facts, intent, structure, and distinctive voice. Use for every
  agent-authored prose deliverable before it is declared done, and whenever a
  user asks to make writing sound human, remove AI tells or AI slop, audit a
  draft, de-AI text, sharpen generic prose, or check whether writing reads as
  machine-made. Supports detect-only, edit, and final-preflight modes.
license: MIT
metadata:
  author: "AI Business Lab"
  version: "2.1.0"
---
# AI Tell Check

Remove recognizable AI-writing reflexes without sanding away the writer. Judge named, observable patterns. Never claim that a person or model authored the text; AI-authorship detectors guess.

The editorial workflow works on any Agent Skills host. Detect Only and Edit can operate on pasted prose without Python. Final Preflight requires the deterministic scanner, which uses only the Python 3.10+ standard library.

## Load the Right References

- Read [references/patterns.md](references/patterns.md) for the full catalog, examples, and fixes.
- Read [eval.md](eval.md) for every edit or final preflight. Treat it as a blocking gate.
- Run `scripts/scan_ai_tells.py` on file-backed prose before manual review when Python is available. Final Preflight cannot pass without it. The scanner catches high-confidence phrases and structural risks; it does not replace editorial judgment.

## Choose One Job

### Detect Only

Use when the user asks whether a draft contains AI tells, requests an audit, or says not to rewrite.

1. Name every catalog pattern that appears.
2. Quote the shortest useful snippet and identify its location.
3. Give a short fix direction.
4. Do not rewrite, score the text, or guess who wrote it.

### Edit

Use by default when the user asks to remove AI tells or make a draft sound more human.

1. Make the minimum effective edit.
2. Preserve meaning, facts, structure, vocabulary, cadence, humor, uncertainty, bluntness, and useful rough edges.
3. Return the full edited draft and a short `What Changed` section.

### Final Preflight

Use before declaring any agent-authored prose deliverable done.

1. Run the deterministic scanner in strict mode.
2. Apply the full catalog manually, including patterns the scanner cannot judge.
3. Complete every check in `eval.md` as `PASS`, `FAIL`, or justified `N/A`.
4. Fix failures and repeat both checks until they pass.
5. Record `AI-tell preflight: PASS` in the work log or completion evidence.

Do not treat a draft as passed when a finding remains merely because it was disclosed. Fix it, or document why the device is deliberate and earns its place.

If the scanner cannot run, disclose that limitation. Do not claim `AI-tell preflight: PASS`, because the required two-part gate is incomplete.

## Establish the Editing Target

Read the entire piece first. Identify internally:

- The core point.
- The intended audience and destination.
- What the reader should think, feel, or do.
- Three to five voice signals to preserve, such as vocabulary, cadence, humor, bluntness, uncertainty, polish, or digression.

If the draft is missing, ask for it. If audience, format, or intended effect materially changes the edit and cannot be inferred, ask one focused question.

## Editing Standard

- **Preserve truth.** Do not invent claims, examples, statistics, quotations, sources, or opinions. Protect precise names, numbers, dates, mechanisms, and qualifications.
- **Preserve voice.** Leave strong human sentences alone. Keep characteristic fragments, long spoken sentences, humor, edge, profanity, admissions, and self-interruptions when they belong.
- **Change proportionally.** A light pattern problem gets a light edit. Do not compress a personal draft into generic polished copy.
- **Lead with the point when setup adds nothing.** Keep a story, aside, or admission when it creates context, tension, or character.
- **Prefer concrete language.** Replace unsupported abstraction with a fact, mechanism, consequence, example, or judgment already available in the source.
- **Use the portability test.** If a sentence could move unchanged to another person, company, product, or country, it is probably filler. Cut it or make it specific.
- **Make verbs work.** Prefer direct verbs and active constructions when they improve clarity. Do not force active voice when the actor is unknown or irrelevant.
- **Keep structure unless it hurts the piece.** If reorganization is necessary, explain why in `What Changed`.
- **Do not overcorrect.** An em dash, triad, colon, short paragraph, or rhetorical question can work. Flag the reflex, cluster, or empty device, not the mere punctuation.

## Deterministic Preflight

Resolve this skill's installed directory, then run:

```bash
python3 "<skill-directory>/scripts/scan_ai_tells.py" "<path-to-draft>" --strict
```

Exit code `0` means the scanner found no unresolved blocking or review findings. Exit code `1` means the prose is not ready. Review every reported location, edit the source, and rerun. Use `--format json` for machine-readable results and `--max-em-dashes N` when a format has a different approved limit.

The scanner deliberately ignores YAML frontmatter, fenced code, and block quotations. Manually review prose inside tables, captions, images, HTML, and other formats it cannot parse reliably.

## Output Contract

For detect-only requests, return:

```markdown
## Findings

- **Pattern Name** — “short quote” (location). Fix direction.
```

For edits, return:

```markdown
[Full edited draft]

## What Changed

- [Only the material changes.]
```

For final preflight, report `AI-tell preflight: PASS` only after both the scanner and `eval.md` pass. If the prose is already clean, say so plainly. Never invent findings to appear useful.

## Source Note

Version 2.1 incorporates useful coverage and evaluation ideas from Peter Yang’s MIT-licensed [No AI Slop](https://github.com/petergyang/no-ai-slop), adapted to this skill’s voice-preservation and delivery workflow.
