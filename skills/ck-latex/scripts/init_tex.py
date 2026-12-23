#!/usr/bin/env python3
"""Render assets/report-template.tex with fonts from ck.config.json.

Only used when the assignment supplies no .tex/.cls template.
Usage: init_tex.py OUT.tex [--config ck.config.json] [--title TEXT] [--author TEXT]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
TEMPLATE = SKILL / "assets" / "report-template.tex"
DEFAULT_FONTS = {"latin": "Times New Roman", "body_cn": "Songti SC", "heading_cn": "Heiti SC", "code": "Menlo"}
CONFIG_NAMES = ("ck.config.json", "ck_config.json")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("out")
    ap.add_argument("--config")
    ap.add_argument("--title", default="")
    ap.add_argument("--author", default="")
    args = ap.parse_args()
    cfg = {}
    for c in ([Path(args.config)] if args.config else [Path(n) for n in CONFIG_NAMES]):
        if c.is_file():
            cfg = json.loads(c.read_text(encoding="utf-8"))
            break
    fonts = {**DEFAULT_FONTS, **(cfg.get("fonts") or {})}
    text = TEMPLATE.read_text(encoding="utf-8")
    for key, value in {**{f"fonts.{k}": v for k, v in fonts.items()}, "title": args.title, "author": args.author}.items():
        text = text.replace("{{" + key + "}}", value)
    Path(args.out).write_text(text, encoding="utf-8")
    print(args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
