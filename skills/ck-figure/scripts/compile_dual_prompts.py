#!/usr/bin/env python3
"""Compile a structured figure_plan.json into decoupled dual sub-prompts:

  1. prompt_clean.txt     Sub-Prompt A: 100% text-free, formula-free clean visual canvas
  2. prompt_labeled.txt   Sub-Prompt B: matching blueprint with short slot markers (S1, S2, F1...)
  3. layout_skeleton.json Pre-populated Chinese labels + LaTeX math entries for compose_drawio.py
"""

from __future__ import annotations

import argparse
import json
import os
import sys


STYLE_DESCRIPTIONS = {
    "cvpr-morandi": (
        "CVPR top-conference scientific architecture diagram on pure white background (#FFFFFF), "
        "restrained low-saturation Morandi pastel fills (slate steel blue #F4F8FC->#E3EDF7, "
        "soft sage teal #F2FAF7->#E0F2EC, muted warm sand #FFFBF4->#F8EBD7, lavender #F8F5FD->#EAE2F8), "
        "thin 1.5px crisp borders, subtle soft card elevation, dashed light-gray grouping containers (#CBD5E1), "
        "dead-straight orthogonal slate arrows (#64748B), minimal flat vector icons, generous whitespace"
    ),
    "pastel-airy-ui": (
        "modern pastel airy academic schematic on pure white background, soft rounded cards, "
        "delicate hairline borders, clean orthogonal connectors, balanced whitespace"
    ),
    "classic-technical": (
        "classic top-conference technical block diagram on pure white background, crisp rectangular modules, "
        "thin solid borders, clean black/slate orthogonal arrows, minimal pastel zone tints"
    ),
}


def compile_prompts(plan: dict, cfg: dict | None, out_dir: str) -> None:
    style_key = (
        ((cfg or {}).get("figure") or {}).get("style_preset")
        or (cfg or {}).get("style_preset")
        or plan.get("style_preset")
        or "cvpr-morandi"
    )
    style_desc = STYLE_DESCRIPTIONS.get(style_key, style_key)
    figure_cn_font = ((cfg or {}).get("fonts") or {}).get("figure_cn", "Hiragino Sans GB")

    direction = plan.get("direction", "left-to-right")
    zones = plan.get("zones", [])
    nodes = plan.get("nodes", [])
    edges = plan.get("edges", [])
    formulas = plan.get("formulas", [])

    zone_desc = "; ".join(f"{z['id']} ({z.get('role', 'group')})" for z in zones) if zones else "single clean stage"
    node_clean_desc = "; ".join(
        f"box {n['id']} in zone {n.get('zone', 'main')} ({n.get('color', 'slate blue')} card, icon: {n.get('icon', 'none')}, EMPTY interior)"
        for n in nodes
    )
    edge_desc = "; ".join(
        f"arrow from {e['from']} to {e['to']} ({e.get('style', 'solid orthogonal')})"
        for e in edges
    )

    formula_clean_desc = (
        f" Reserve clean open white space for {len(formulas)} formula slot(s): "
        + "; ".join(f"{f_item.get('id', f'F{i}')} ({f_item.get('placement', 'below target zone')})" for i, f_item in enumerate(formulas, 1))
        + "."
    ) if formulas else ""

    # Sub-Prompt A: Strictly ZERO text, ZERO Chinese characters, ZERO numbers, ZERO formulas
    prompt_clean = (
        f"Create a publication-grade {direction} scientific schematic in {style_desc}. "
        f"Layout zones: {zone_desc}. "
        f"Visual modules: {node_clean_desc}. "
        f"Connections: {edge_desc}.{formula_clean_desc} "
        f"CRITICAL STRICT REQUIREMENT: Render ZERO text, ZERO letters, ZERO Chinese characters, "
        f"ZERO numbers, ZERO math symbols, and ZERO titles or captions anywhere on the canvas. "
        f"Leave clean, uniform, empty interior space inside every card, container header, and arrow midpoint "
        f"so native vector Chinese typography and LaTeX formulas can be overlaid afterwards in professional software."
    )

    # Sub-Prompt B: Identical visual structure with short ASCII slot markers (Z1, N1, F1...) for downstream placement
    ref_w = int(plan.get("ref_width", 1344))
    ref_h = int(plan.get("ref_height", 756))
    slot_lines = []
    layout_texts = []

    def _bbox(x: float, y: float, w: float, h: float) -> list[int]:
        return [round(x * ref_w), round(y * ref_h), round(w * ref_w), round(h * ref_h)]

    for idx, z in enumerate(zones, 1):
        slot = f"Z{idx}"
        zx, zy, zw, zh = float(z.get("x", 0.05)), float(z.get("y", 0.04)), float(z.get("w", 0.25)), float(z.get("h", 0.05))
        slot_lines.append(f"{slot} at top header of zone {z['id']}")
        layout_texts.append({
            "slot": slot,
            "target_id": z["id"],
            "text": z.get("label_cn", z["id"]),
            "math": False,
            "x": zx, "y": zy, "w": zw, "h": zh,
            "source_bbox": _bbox(zx, zy, zw, zh),
            "size_px": 15,
            "bold": True,
            "color": "#334155",
            "align": "center",
            "valign": "middle",
            "font": figure_cn_font,
        })

    for idx, n in enumerate(nodes, 1):
        slot = f"N{idx}"
        nx, ny, nw, nh = float(n.get("x", 0.1)), float(n.get("y", 0.2)), float(n.get("w", 0.18)), float(n.get("h", 0.12))
        slot_lines.append(f"{slot} centered inside box {n['id']}")
        layout_texts.append({
            "slot": slot,
            "target_id": n["id"],
            "text": n.get("label_cn", n["id"]),
            "math": False,
            "x": nx, "y": ny, "w": nw, "h": nh,
            "source_bbox": _bbox(nx, ny, nw, nh),
            "size_px": 14,
            "bold": False,
            "color": "#1E293B",
            "align": "center",
            "valign": "middle",
            "font": figure_cn_font,
        })

    for idx, f_item in enumerate(formulas, 1):
        slot = str(f_item.get("id") or f"F{idx}")
        fx, fy, fw, fh = float(f_item.get("x", 0.35)), float(f_item.get("y", 0.78)), float(f_item.get("w", 0.30)), float(f_item.get("h", 0.08))
        placement = f_item.get("placement", "below target node").strip()
        slot_lines.append(f"{slot} ({placement})")
        layout_texts.append({
            "slot": slot,
            "target_id": f_item.get("id", slot),
            "text": f_item["latex"],
            "math": True,
            "x": fx, "y": fy, "w": fw, "h": fh,
            "source_bbox": _bbox(fx, fy, fw, fh),
            "size_px": 14,
            "bold": False,
            "color": "#1E293B",
            "align": "center",
            "valign": "middle",
            "font": "Times New Roman",
        })

    prompt_labeled = (
        f"Using the exact same layout, colors, boxes, and arrows as clean_bg.png ({style_desc}), "
        f"place ONLY tiny clean ASCII slot markers ({'; '.join(slot_lines)}) inside their exact target positions "
        f"as a placement blueprint for a downstream vector compositor. Do NOT render Chinese text or complex formulas; "
        f"only short ASCII slot IDs (Z1, N1, F1, etc.) centered where labels belong."
    )

    layout_skeleton = {
        "units": "fraction",
        "ref_width": ref_w,
        "ref_height": ref_h,
        "background": "clean_bg.png",
        "reference_labeled": "ref_labeled.png",
        "texts": layout_texts,
    }

    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "prompt_clean.txt"), "w", encoding="utf-8") as f:
        f.write(prompt_clean + "\n")
    with open(os.path.join(out_dir, "prompt_labeled.txt"), "w", encoding="utf-8") as f:
        f.write(prompt_labeled + "\n")
    with open(os.path.join(out_dir, "layout_skeleton.json"), "w", encoding="utf-8") as f:
        json.dump(layout_skeleton, f, ensure_ascii=False, indent=2)

    print(f"Compiled dual prompts + layout_skeleton.json ({len(layout_texts)} slots) -> {out_dir}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Compile figure_plan.json into decoupled clean + labeled prompts.")
    ap.add_argument("plan_json", help="Input figure_plan.json")
    ap.add_argument("out_dir", help="Output directory")
    ap.add_argument("--config", help="Optional ck.config.json path")
    args = ap.parse_args()

    plan = json.load(open(args.plan_json, encoding="utf-8"))
    cfg = json.load(open(args.config, encoding="utf-8")) if args.config and os.path.isfile(args.config) else None
    compile_prompts(plan, cfg, args.out_dir)
    return 0


if __name__ == "__main__":
    sys.exit(main())
