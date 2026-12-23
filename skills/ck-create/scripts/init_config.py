#!/usr/bin/env python3
"""Initialize a unified ck.config.json for ckstack orchestrator and child skills."""

from __future__ import annotations

import argparse
import json
import os
import sys

INTENTS = (
    "rebuttal", "polish", "course-report", "lab-report", "tech-report",
    "research-report", "paper", "prototype", "topic-selection",
)
TRACKS = ("rebuttal", "polish", "report", "bench-paper", "tech-paper", "prototype", "ideation", "ask")
DELIVERY_FORMATS = ("docx", "pdf", "md", "ask")
DELIVERY_PIPELINES = ("ck-docx", "ck-latex", "none", "ask")
FIGURE_MODES = ("generate", "reconstruct", "advice", "none")
GENERATOR_MODES = ("builtin", "browser", "api", "manual")
OVERLAY_MODES = ("vector-editor", "slides", "svg")
MATH_DENSITIES = ("minimal", "standard", "formal")


def main() -> int:
    ap = argparse.ArgumentParser(description="Create unified ck.config.json for ckstack.")
    ap.add_argument("output", help="Output path for ck.config.json")
    ap.add_argument("--intent", choices=INTENTS, default="course-report")
    ap.add_argument("--track", choices=TRACKS, default="report")
    ap.add_argument("--paper-kind", choices=("technical", "benchmark"), default=None)
    ap.add_argument("--delivery-format", choices=DELIVERY_FORMATS, default="docx")
    ap.add_argument("--delivery-pipeline", choices=DELIVERY_PIPELINES, default="ck-docx")
    ap.add_argument("--delivery-export", default=None)
    ap.add_argument("--latex-engine", default=None)
    ap.add_argument("--available-models", default="", help="Comma-separated runtime models exposed by host")
    ap.add_argument("--primary-model", default="inherit")
    ap.add_argument("--prose-auditor-model", default="inherit")
    ap.add_argument("--visual-auditor-model", default="inherit")
    ap.add_argument("--presubmit-reviewer-model", default="inherit")
    ap.add_argument("--worker-model", default="inherit")
    ap.add_argument("--no-parallel-workers", action="store_true")
    ap.add_argument("--figure-mode", choices=FIGURE_MODES, default="generate")
    ap.add_argument("--generator-mode", choices=GENERATOR_MODES, default="manual")
    ap.add_argument("--generator-target", default="")
    ap.add_argument("--generator-model", default="default")
    ap.add_argument("--generator-credential-env", default=None)
    ap.add_argument("--overlay-mode", choices=OVERLAY_MODES, default="vector-editor")
    ap.add_argument("--overlay-target", default="")
    ap.add_argument("--style-preset", default="cvpr-morandi")
    ap.add_argument("--reference-image", default=None)
    ap.add_argument("--body-cn", default="Songti SC")
    ap.add_argument("--heading-cn", default="Heiti SC")
    ap.add_argument("--latin", default="Times New Roman")
    ap.add_argument("--code", default="Menlo")
    ap.add_argument("--figure-cn", default="Hiragino Sans GB")
    ap.add_argument("--template-cover", default=None)
    ap.add_argument("--allow-limitations", action="store_true")
    ap.add_argument("--allow-abstract", action="store_true")
    ap.add_argument("--allow-refs", action="store_true")
    ap.add_argument("--allow-color", action="store_true")
    ap.add_argument("--math-density", choices=MATH_DENSITIES, default="standard")
    args = ap.parse_args()

    available = [m.strip() for m in args.available_models.split(",") if m.strip()]
    cfg = {
        "task": {
            "intent": args.intent,
            "track": args.track,
            "paper_kind": args.paper_kind,
        },
        "delivery": {
            "format": args.delivery_format,
            "pipeline": args.delivery_pipeline,
            "export": args.delivery_export,
        },
        "latex": {
            "engine": args.latex_engine,
        },
        "agents": {
            "available_models": available,
            "primary_model": args.primary_model,
            "subagents": {
                "prose_auditor": args.prose_auditor_model,
                "visual_auditor": args.visual_auditor_model,
                "presubmit_reviewer": args.presubmit_reviewer_model,
                "worker": args.worker_model,
            },
            "parallel_workers": not args.no_parallel_workers,
        },
        "figure": {
            "mode": args.figure_mode,
            "image_generator": {
                "mode": args.generator_mode,
                "target": args.generator_target,
                "model": args.generator_model,
                "credential_env": args.generator_credential_env,
            },
            "overlay": {
                "mode": args.overlay_mode,
                "target": args.overlay_target,
            },
            "style_preset": args.style_preset,
            "reference_image": args.reference_image,
        },
        "fonts": {
            "body_cn": args.body_cn,
            "heading_cn": args.heading_cn,
            "latin": args.latin,
            "code": args.code,
            "figure_cn": args.figure_cn,
        },
        "writing": {
            "template_cover": args.template_cover,
            "allow_limitations": args.allow_limitations,
            "allow_abstract": args.allow_abstract,
            "allow_refs": args.allow_refs,
            "allow_color": args.allow_color,
            "math_density": args.math_density,
        },
    }

    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)
    print(f"Wrote ck.config.json -> {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
