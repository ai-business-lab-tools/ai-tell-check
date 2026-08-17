---
name: ai-tell-eval
description: Blocking pass-fail evaluation for ai-tell-check edits and final preflight.
version: "2.1"
created: 2026-08-17T06:48
modified: 2026-08-17T08:53
---
# AI Tell Evaluation Gate

Answer every applicable check with `PASS`, `FAIL`, or `N/A — <reason>`. Any `FAIL` blocks delivery. Fix the prose and run the gate again.

## Truth and Voice

1. Does the edit preserve the writer’s point without adding claims, examples, statistics, quotations, sources, or opinions?
2. Does it protect precise names, numbers, dates, mechanisms, qualifications, and verified quotations?
3. Does it preserve distinctive vocabulary, cadence, bluntness, humor, uncertainty, digressions, and level of polish?
4. Are strong human sentences left alone instead of normalized for consistency?
5. Is the amount of editing proportional to the actual problem?

## Clarity and Specificity

6. Does the opening serve the reader without deleting personal setup that adds context, tension, or character?
7. Does each generic sentence pass the portability test or become specific to this subject?
8. Do facts, examples, mechanisms, and consequences carry the emphasis instead of interpretive commentary?
9. Do direct verbs replace weak verb phrases where the meaning permits?
10. Are tangled sentences fixed while clear spoken cadence, deliberate fragments, and useful longer sentences remain?
11. Is the original structure preserved unless changing it materially improves the piece?

## Pattern Review

12. Are false binaries, negative listings, compulsive triads, rhetorical setups, and dramatic fragment stacks removed or deliberately justified?
13. Are throat-clearing, faux-insight teasers, launch cues, glue transitions, colon reveals, and universal openers fixed?
14. Are superficial analysis, importance puffery, metadiscourse, anonymous attribution, and portability filler replaced with evidence or removed?
15. Are copula inflation, canned collocations, hype, empty qualifiers, synonym cycling, and weak verb phrases fixed in context?
16. Are bow-tie recaps and fake-profound kickers replaced with a concrete ending, next action, or format-appropriate reader question?
17. Does the piece avoid robotic rhythm, repeated sentence shapes, stacked solo paragraphs, decorative formatting, and em-dash clusters?
18. Did the deterministic scanner pass in strict mode, or was scanner unavailability explicitly disclosed without claiming the two-part gate passed?

## Final Read

19. Would the writer recognize the result as their own voice?
20. Does the prose sound natural when read aloud to a sharp colleague?
21. Does the output follow the requested mode: findings only for detection, or full draft plus `What Changed` for editing?
22. Does the completion evidence state `AI-tell preflight: PASS` only after every applicable check passes?
