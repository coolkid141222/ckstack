---
name: ck-vibe
description: >-
  Guides AI-assisted research across three sub-flows, Vibe Coding, Vibe Figure, and
  Vibe Writing, with behavioural rules that keep the user in charge of academic
  judgment while delegating mechanical work to AI. Recommends tooling options for the
  current stage. Use when the user asks 'how to use AI for research', 'Vibe Coding
  tips', 'AI-assisted writing workflow', 'which AI tool for this', or starts an
  AI-assisted work session. Part of ckstack.
license: CC-BY-NC-SA-4.0
---

# ck-vibe

AI-assisted research across coding, figure and writing sub-flows with the user owning judgment.
Adapted from Supervisor-Skills `vibe-research-workflow` (CC BY-NC-SA 4.0): see `LICENSE` and the repository `NOTICE.md`.
Paths below are relative to this skill directory.

## Inputs

- Current research stage.
- `ck.config.json` for any tool preference; recommendations never override it.

## Steps

1. Pick the sub-flow: `references/vibe-coding.md`, `references/vibe-figure.md` or `references/vibe-writing.md`.
2. Choose tooling with `references/tool-selection.md` as options, not mandates.
3. Apply `references/behavior-guidelines.md`, then pass the gate.

## Gates (exit 0 before delivery)

```bash
python3 ../../tools/ck_rules.py checklist --rules rules/vibe-integrity.yaml --emit > answers.json
python3 ../../tools/ck_rules.py checklist --rules rules/vibe-integrity.yaml --answers answers.json
```

## References

| File | Topic |
|---|---|
| `references/behavior-guidelines.md` | Behavioural guidelines for Vibe Research |
| `references/tool-selection.md` | Tool selection for Vibe Research |
| `references/vibe-coding.md` | Vibe Coding: mindset and techniques |
| `references/vibe-figure.md` | Vibe Figure: four-step workflow |
| `references/vibe-writing.md` | Vibe Writing: red-line rules and recommended flow |
| `references/workflow.md` | Vibe Research Workflow |
