"""Zero-LaTeX multi-format academic figure audit engine for thesis-figure-review.

Dispatches quantitative checks by file type:
  - .pdf   -> PyMuPDF geometric, overlap, CJK serif fallback & print-width font audit (+ optional --render)
  - .drawio -> 7-rule XML, Z-order, overlap, font & upright CJK audit (+ optional --render)
  - .tex   -> read-only static lint (+ sibling .pdf PyMuPDF audit if already compiled)
  - .png/.jpg/.jpeg/.webp -> Pillow effective print DPI, crop/margin balance, contrast & aspect audit
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

from core.common import PT_PER_CM, Issue, _format_report
from core.drawio_engine import check_drawio, render_drawio_to_png
from core.pdf_qa import check_pdf, render_pdf_to_png
from core.tikz_engine import lint_tex


def audit_raster_image(
    img_path: Path,
    print_width_cm: float = 15.5,
) -> tuple[list[Issue], dict[str, Any]]:
    """Quantitative raster audit (effective print DPI, whitespace margins, contrast, aspect)."""
    try:
        from PIL import Image
    except ImportError:
        return [Issue("ERROR", "missing-pillow", "Pillow is required to audit raster images (pip install pillow)")], {}

    issues: list[Issue] = []
    try:
        with Image.open(img_path) as raw:
            rgb = raw.convert("RGB")
            w, h = rgb.size
            gray = rgb.convert("L")
            pixels = list(gray.get_flattened_data()) if hasattr(gray, "get_flattened_data") else list(gray.getdata())
    except Exception as e:
        return [Issue("ERROR", "review-empty-image", f"Cannot open image: {e}")], {}

    if w <= 0 or h <= 0 or not pixels:
        return [Issue("ERROR", "review-empty-image", "Image has zero dimensions")], {}

    eff_dpi = round(w / (print_width_cm / 2.54), 1) if print_width_cm > 0 else 0.0
    aspect = round(w / h, 3)

    if eff_dpi < 120.0:
        issues.append(Issue(
            "ERROR", "review-low-resolution",
            f"Low print resolution: {w}×{h}px -> only {eff_dpi:.0f} DPI at {print_width_cm:g}cm width "
            "(hard floor 120 DPI; recommended >= 200-300 DPI or vector PDF)",
        ))
    elif eff_dpi < 200.0:
        issues.append(Issue(
            "WARN", "review-moderate-resolution",
            f"Moderate print resolution: {w}×{h}px ({eff_dpi:.0f} DPI at {print_width_cm:g}cm); "
            "recommended >= 200-300 DPI or vector PDF for publication sharpness",
        ))

    if aspect > 4.2 or aspect < 0.35:
        issues.append(Issue(
            "WARN", "review-extreme-aspect",
            f"Extreme aspect ratio ({aspect:.2f}:1, {w}×{h}px); check print column legibility",
        ))

    # Estimate outer background brightness from the 4 corners
    corners = [pixels[0], pixels[w - 1], pixels[(h - 1) * w], pixels[h * w - 1]]
    bg_lum = sorted(corners)[2]
    is_light_bg = bg_lum >= 230

    # Find content bounding box (pixels differing from background by > 14 luminance)
    min_x, min_y, max_x, max_y = w, h, -1, -1
    step = max(1, min(w, h) // 400)
    non_bg_lums: list[int] = []
    for y in range(0, h, step):
        row = y * w
        for x in range(0, w, step):
            v = pixels[row + x]
            if abs(v - bg_lum) > 14:
                if x < min_x:
                    min_x = x
                if x > max_x:
                    max_x = x
                if y < min_y:
                    min_y = y
                if y > max_y:
                    max_y = y
                non_bg_lums.append(v)

    if max_x < 0:
        issues.append(Issue("ERROR", "review-empty-image", "Image appears completely blank / uniform color"))
        return issues, {"page_width": w, "page_height": h, "effective_dpi": eff_dpi, "aspect_ratio": aspect}

    margins = {
        "left": round(min_x / w, 3),
        "right": round((w - 1 - max_x) / w, 3),
        "top": round(min_y / h, 3),
        "bottom": round((h - 1 - max_y) / h, 3),
    }
    worst_side, worst_frac = max(margins.items(), key=lambda kv: kv[1])
    if worst_frac > 0.18:
        issues.append(Issue(
            "WARN", "review-excess-margin",
            f"Excessive blank {worst_side} margin ({worst_frac*100:.0f}% of image); tighten outer whitespace/border",
        ))
    tightest_px = min(min_x, w - 1 - max_x, min_y, h - 1 - max_y)
    if tightest_px <= 1 and min(w, h) >= 300:
        issues.append(Issue(
            "WARN", "review-tight-crop",
            "Content touches image edge (<=1px margin); verify no border or label is clipped",
        ))

    # Contrast hygiene on light academic backgrounds
    dark_p02: int | None = None
    if is_light_bg and non_bg_lums:
        non_bg_lums.sort()
        dark_p02 = non_bg_lums[max(0, int(len(non_bg_lums) * 0.02))]
        if dark_p02 > 115:
            issues.append(Issue(
                "WARN", "review-low-contrast",
                f"Washed-out text/stroke contrast (darkest ink luminance={dark_p02}/255 on white bg); "
                "darken body ink toward #000000-#222222 for print clarity",
            ))

    meta = {
        "page_width": w,
        "page_height": h,
        "print_width_cm": round(print_width_cm, 2),
        "effective_dpi": eff_dpi,
        "aspect_ratio": aspect,
        "light_background": is_light_bg,
        "dark_ink_p02": dark_p02,
        "margins": margins,
        "audit_scope": "raster-only (DPI/margins/contrast); text pt size, fonts & overlaps require .pdf or visual inspection",
    }
    return issues, meta


def cmd_review_audit(args: argparse.Namespace) -> int:
    target = Path(args.file)
    if not target.exists():
        print(f"ERROR: file not found: {target}", file=sys.stderr)
        return 2

    ext = target.suffix.lower()
    issues: list[Issue] = []
    meta: dict[str, Any] = {"file_type": ext.lstrip(".")}
    png_out: Path | None = None

    if ext == ".pdf":
        issues, pdf_meta = check_pdf(
            target,
            print_width_cm=args.print_width,
            min_print_pt=args.min_print_pt,
            geometry=getattr(args, "geometry", False),
        )
        meta.update(pdf_meta)
        if getattr(args, "render", None):
            out_p = Path(args.render).resolve()
            render_pdf_to_png(target, out_p, dpi=getattr(args, "dpi", 250))
            png_out = out_p
    elif ext == ".drawio":
        issues, dio_meta = check_drawio(target)
        meta.update(dio_meta)
        try:
            pw_px = float(dio_meta.get("page_width") or 0)
            ph_px = float(dio_meta.get("page_height") or 0)
        except (TypeError, ValueError):
            pw_px, ph_px = 0.0, 0.0
        min_fpx = dio_meta.get("min_font_px")
        if pw_px > 0 and min_fpx and args.print_width > 0:
            min_pt = round(float(min_fpx) * (args.print_width * PT_PER_CM / pw_px), 2)
            meta["print_width_cm"] = round(args.print_width, 2)
            meta["min_print_equiv_pt"] = min_pt
            is_portrait = ph_px > pw_px
            warn_floor = min(5.0, args.min_print_pt) if is_portrait else args.min_print_pt
            if min_pt < warn_floor:
                hint = (
                    "enlarge fontSize (portrait A4 roadmaps target >= 13px body / >= 12px tags)"
                    if is_portrait
                    else "pass --print-width 22 for widescreen slides or enlarge fontSize"
                )
                issues.append(Issue(
                    "WARN",
                    "drawio-print-font-small",
                    f"Smallest draw.io text ({min_fpx}px on {int(pw_px)}px canvas) scales to {min_pt}pt (< {warn_floor:g}pt at {args.print_width:g}cm print width); {hint}",
                ))
        if getattr(args, "render", None):
            has_xml_err = any(i.category in ("drawio-xml-error", "drawio-empty-graph") for i in issues)
            if not has_xml_err:
                out_p = Path(args.render).resolve()
                ok, msg = render_drawio_to_png(target, out_p, scale=2)
                if ok:
                    png_out = out_p
                else:
                    print(f"NOTE: {msg}", file=sys.stderr)
                meta["render_info"] = msg
    elif ext == ".tex":
        issues = lint_tex(target)
        sibling_pdf = target.with_suffix(".pdf")
        if sibling_pdf.exists():
            pdf_issues, pdf_meta = check_pdf(
                sibling_pdf,
                print_width_cm=args.print_width,
                min_print_pt=args.min_print_pt,
                geometry=getattr(args, "geometry", False),
            )
            issues.extend(pdf_issues)
            meta.update(pdf_meta)
            meta["audited_sibling_pdf"] = sibling_pdf.name
    elif ext in {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}:
        issues, img_meta = audit_raster_image(target, print_width_cm=args.print_width)
        meta.update(img_meta)
    else:
        print(f"ERROR: unsupported figure format '{ext}' (expected .pdf, .drawio, .tex, or .png/.jpg/.webp)", file=sys.stderr)
        return 2

    return _format_report(str(target), issues, meta, png_out, args.json, verbose=args.verbose)
