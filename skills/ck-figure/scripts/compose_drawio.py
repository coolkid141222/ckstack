#!/usr/bin/env python3
"""Compose clean_bg.png + crisp native Chinese text & LaTeX formulas into an editable .drawio file,
and optionally export a 3x Retina PNG via draw.io Desktop CLI.
"""

from __future__ import annotations

import argparse
import base64
import html
import json
import os
import shutil
import subprocess
import sys


def _detect_image_meta(img_path: str) -> tuple[int, int, str]:
    with open(img_path, "rb") as f:
        hdr = f.read(24)
    if hdr[:8] == b"\x89PNG\r\n\x1a\n":
        w = int.from_bytes(hdr[16:20], "big")
        h = int.from_bytes(hdr[20:24], "big")
        return w, h, "image/png"
    try:
        from PIL import Image
        with Image.open(img_path) as im:
            w, h = im.size
            fmt = (im.format or "PNG").upper()
            mime = "image/jpeg" if fmt in ("JPEG", "JPG") else f"image/{fmt.lower()}"
            return w, h, mime
    except Exception:
        return 1344, 756, "image/png"


def build_drawio_xml(layout: dict, layout_dir: str) -> str:
    bg_rel = layout.get("background", "clean_bg.png")
    bg_path = bg_rel if os.path.isabs(bg_rel) else os.path.join(layout_dir, bg_rel)

    bg_mime = "image/png"
    if os.path.isfile(bg_path):
        ref_w, ref_h, bg_mime = _detect_image_meta(bg_path)
    else:
        ref_w = int(layout.get("ref_width") or 1344)
        ref_h = int(layout.get("ref_height") or 756)

    has_math = any(bool(t.get("math")) for t in layout.get("texts", []))
    math_flag = "1" if has_math else "0"

    cells: list[str] = [
        '        <mxCell id="0"/>',
        '        <mxCell id="bg_layer" value="Background" parent="0"/>',
        '        <mxCell id="txt_layer" value="Chinese Text &amp; Formulas" parent="0"/>',
    ]

    if os.path.isfile(bg_path):
        b64 = base64.b64encode(open(bg_path, "rb").read()).decode("ascii")
        img_style = (
            f"shape=image;verticalLabelPosition=bottom;verticalAlign=top;imageAspect=0;aspect=fixed;"
            f"image=data:{bg_mime},{b64};movable=0;resizable=0;rotatable=0;deletable=0;locked=1;"
        )
        cells.append(
            f'        <mxCell id="bg_img" value="" style="{img_style}" vertex="1" parent="bg_layer">'
            f'<mxGeometry x="0" y="0" width="{ref_w}" height="{ref_h}" as="geometry"/></mxCell>'
        )

    units = layout.get("units", "fraction")
    for idx, item in enumerate(layout.get("texts", []), 1):
        x = float(item["x"]) * ref_w if units == "fraction" else float(item["x"])
        y = float(item["y"]) * ref_h if units == "fraction" else float(item["y"])
        w = float(item["w"]) * ref_w if units == "fraction" else float(item["w"])
        h = float(item["h"]) * ref_h if units == "fraction" else float(item["h"])

        is_math = bool(item.get("math", False))
        raw_text = str(item.get("text", ""))
        if is_math:
            display_val = raw_text if raw_text.startswith(("$$", "\\(", "$")) else f"$${raw_text}$$"
            escaped_val = html.escape(display_val, quote=True)
        else:
            escaped_val = html.escape(raw_text, quote=True).replace("\n", "&#xa;")

        font = item.get("font", "Hiragino Sans GB" if not is_math else "Times New Roman")
        size_px = int(item.get("size_px", 15))
        bold = "1" if item.get("bold") else "0"
        color = item.get("color", "#1E293B")
        align = item.get("align", "center")
        valign = item.get("valign", "middle")
        bg_fill = item.get("fillColor", "none")

        style = (
            f"text;html=1;whiteSpace=wrap;strokeColor=none;fillColor={bg_fill};"
            f"align={align};verticalAlign={valign};fontFamily={font};fontSize={size_px};"
            f"fontStyle={bold};fontColor={color};"
        )
        cells.append(
            f'        <mxCell id="t_{idx}" value="{escaped_val}" style="{style}" vertex="1" parent="txt_layer">'
            f'<mxGeometry x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" as="geometry"/></mxCell>'
        )

    return (
        '<mxfile host="app.diagrams.net">\n'
        '  <diagram name="Figure" id="ckfig">\n'
        f'    <mxGraphModel dx="{ref_w}" dy="{ref_h}" grid="1" gridSize="10" guides="1" '
        f'tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" '
        f'pageWidth="{ref_w}" pageHeight="{ref_h}" math="{math_flag}" shadow="0">\n'
        '      <root>\n'
        + "\n".join(cells) + "\n"
        '      </root>\n'
        '    </mxGraphModel>\n'
        '  </diagram>\n'
        '</mxfile>\n'
    )


def find_drawio_bin() -> str | None:
    for cand in (shutil.which("drawio"), "/opt/homebrew/bin/drawio", "/Applications/draw.io.app/Contents/MacOS/draw.io"):
        if cand and os.path.isfile(cand):
            return cand
    return None


def main() -> int:
    ap = argparse.ArgumentParser(description="Compose clean_bg.png + Chinese text/LaTeX math into .drawio (and 3x PNG).")
    ap.add_argument("layout_json", help="Input layout.json")
    ap.add_argument("out_drawio", help="Output .drawio file path")
    ap.add_argument("--export-png", help="Optional output PNG path rendered via draw.io Desktop CLI")
    ap.add_argument("--scale", type=int, default=3, help="PNG export scale factor (default: 3)")
    args = ap.parse_args()

    layout_abs = os.path.abspath(args.layout_json)
    layout = json.load(open(layout_abs, encoding="utf-8"))
    xml = build_drawio_xml(layout, os.path.dirname(layout_abs))

    os.makedirs(os.path.dirname(os.path.abspath(args.out_drawio)), exist_ok=True)
    with open(args.out_drawio, "w", encoding="utf-8") as f:
        f.write(xml)
    print(f"Wrote editable draw.io file -> {args.out_drawio}")

    if args.export_png:
        drawio_bin = find_drawio_bin()
        if not drawio_bin:
            print("draw.io Desktop CLI not found; install via `brew install --cask drawio`.", file=sys.stderr)
            return 2
        subprocess.run(
            [drawio_bin, "--export", "--format", "png", "--scale", str(args.scale), "--border", "0", "--theme", "light", "-o", args.export_png, args.out_drawio],
            check=True,
        )
        print(f"Exported {args.scale}x PNG -> {args.export_png}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
