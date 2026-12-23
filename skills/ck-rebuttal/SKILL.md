---
name: ck-rebuttal
description: >-
  Provides actionable peer-review rebuttal guidance (not full rebuttal prose) using
  conditional persuasion P(Z|X,Y): match reviewer mindset X, recommend strategy Y,
  optionally ground in manuscript evidence and similar successful historical (review,
  rebuttal) pairs. Use when the user pastes reviewer comments, asks for rebuttal help,
  rebuttal guidance, response to reviewers, how to reply to R1.W2, OpenReview rebuttal,
  or the reviewer ignored the rebuttal. Part of ckstack.
license: CC-BY-NC-SA-4.0
---

# ck-rebuttal

Per-concern rebuttal guidance (not full rebuttal prose) by reviewer mindset and strategy.
Adapted from Supervisor-Skills `rebuttal-guidance` (CC BY-NC-SA 4.0): see `LICENSE` and the repository `NOTICE.md`.
Paths below are relative to this skill directory.

## Inputs

- Reviewer comments; optional manuscript and draft rebuttal.

## Steps

1. Inventory and classify concerns (`references/concern-classification.md`).
2. Match mindset (`references/mindset-library.md`, `references/mindset-matching-heuristics.md`).
3. Recommend strategy (`references/strategy-dimensions.md`) and per-concern guidance (`references/response-templates.md`).
4. Scan any draft rebuttal for tone, then pass the gate (`references/checklist.md`).

## Gates (exit 0 before delivery)

```bash
python3 ../../tools/ck_rules.py lint --rules rules/rebuttal-tone.yaml --input <rebuttal.txt>
python3 ../../tools/ck_rules.py checklist --rules rules/rebuttal-gate.yaml --emit > answers.json
python3 ../../tools/ck_rules.py checklist --rules rules/rebuttal-gate.yaml --answers answers.json
```

## References

| File | Topic |
|---|---|
| `references/checklist.md` | Rebuttal 指导完整性检查清单 |
| `references/concern-classification.md` | Concern 分类 |
| `references/mindset-library.md` | Reviewer Mindset Library (Skill Snapshot) |
| `references/mindset-matching-heuristics.md` | 审稿人心态识别启发式规则 |
| `references/response-templates.md` | 回应模板 |
| `references/strategy-dimensions.md` | Rebuttal 策略维度（Y 向量） |
| `references/workflow.md` | Rebuttal Guidance |
