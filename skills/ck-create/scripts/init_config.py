#!/usr/bin/env python3
"""Initialize and validate a shared ck_config.json for ckstack child skills."""

from __future__ import annotations

import argparse
import json
import os
import sys

VALID_BACKENDS = ("native-image-gen", "nano-banana", "arkcli-seedream", "drawio-pure-vector", "none")
VALID_OVERLAYS = ("drawio", "pptx", "svg")


def main() -> int:
    ap = argparse.ArgumentParser(description="Create shared ck_config.json for ck-figure and ck-writing.")
    ap.add_argument("output", help="Output path for ck_config.json")
    ap.add_argument("--image-backend", choices=VALID_BACKENDS, default="drawio-pure-vector")
    ap.add_argument("--overlay-tool", choices=VALID_OVERLAYS, default="drawio")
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
    args = ap.parse_args()

    cfg = {
        "image_backend": args.image_backend,
        "overlay_tool": args.overlay_tool,
        "style_preset": args.style_preset,
        "reference_image": args.reference_image,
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
        },
    }

    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)
    print(f"Wrote ck_config.json -> {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
