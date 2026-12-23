---
name: ck-figure-reconstruct
description: >-
  Reconstructs reference images into high-fidelity, editable Draw.io files with
  rendered previews: native Draw.io elements carry text and structure, SVG covers
  simple icons that match the reference, and cropped or transparent PNGs preserve
  complex visuals. Use when the user wants a diagram image, research figure,
  architecture diagram, slide, UI screenshot, or image folder turned into `.drawio`
  XML; batch requests use a manifest with bounded parallelism when available and a
  full-fidelity serial fallback otherwise. Part of ckstack.
license: CC-BY-NC-SA-4.0
---

# ck-figure-reconstruct

Reconstruct a reference image into an editable `.drawio` file with a rendered preview.
Adapted from Supervisor-Skills `drawio-reconstruction` (CC BY-NC-SA 4.0): see `LICENSE` and the repository `NOTICE.md`.
Paths below are relative to this skill directory.

## Inputs

- Reference image(s) or folder.
- `ck.config.json`: `fonts.figure_cn` for labels.

## Steps

1. Resolve this skill directory; inventory every visible element (`references/workflow.md`, Mandatory Reference Inventory).
2. Rebuild with native shapes, SVG icons or cropped PNGs per the medium rules; use `scripts/crop_assist.py` for crops.
3. Validate with `scripts/check_drawio.py`; export a preview with `scripts/export_drawio.py` (it locates a renderer at runtime).
4. Batch folders: `scripts/batch_manifest.py`, then `scripts/batch_verify.py`. Examples live in `examples/`.

## Gates (exit 0 before delivery)

```bash
python3 ../../tools/ck_rules.py checklist --rules rules/reconstruct-audit.yaml --emit > answers.json
python3 ../../tools/ck_rules.py checklist --rules rules/reconstruct-audit.yaml --answers answers.json
```

## References

| File | Topic |
|---|---|
| `references/workflow.md` | Draw.io Reconstruction |
