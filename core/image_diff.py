"""Lightweight 3x3 structural block SSIM diff (Pillow-only, zero OpenCV/skimage)."""
from __future__ import annotations

import argparse
import json
import sys
from typing import Any


def _block_ssim(a_vals: list[float], b_vals: list[float]) -> float:
    n = len(a_vals)
    if n == 0:
        return 1.0
    ma = sum(a_vals) / n
    mb = sum(b_vals) / n
    va = sum((x - ma) ** 2 for x in a_vals) / n
    vb = sum((y - mb) ** 2 for y in b_vals) / n
    cov = sum((x - ma) * (y - mb) for x, y in zip(a_vals, b_vals)) / n
    c1, c2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2
    denom = (ma * ma + mb * mb + c1) * (va + vb + c2)
    return ((2 * ma * mb + c1) * (2 * cov + c2)) / denom if denom else 1.0


def _image_pixels(im: Any) -> list[float]:
    if hasattr(im, "get_flattened_data"):
        return list(im.get_flattened_data())
    return list(im.getdata())


def cmd_diff(args: argparse.Namespace) -> int:
    try:
        from PIL import Image, ImageFilter
    except ImportError:
        print("ERROR: diff requires Pillow (pip install pillow)", file=sys.stderr)
        return 2

    ref = Image.open(args.ref).convert("L")
    out = Image.open(args.out).convert("L")

    ref_ratio = round(ref.width / ref.height, 4) if ref.height > 0 else 0.0
    out_ratio = round(out.width / out.height, 4) if out.height > 0 else 0.0
    ratio_diff_pct = round(abs(out_ratio - ref_ratio) / ref_ratio * 100.0, 2) if ref_ratio > 0 else 0.0
    aspect_warn = ratio_diff_pct > 10.0

    # Downsample to max 600px wide for fast pure-Python block SSIM
    w = min(600, ref.width)
    h = max(3, int(ref.height * (w / ref.width)))
    ref_s = ref.resize((w, h))
    out_s = out.resize((w, h))

    raw_ssim = _block_ssim(_image_pixels(ref_s), _image_pixels(out_s))

    # Structural SSIM on lightly Gaussian-smoothed images (radius=3) so clean vector remakes
    # with modern sans-serif typography, shadow removal, or 2px orthogonal shifts score accurately.
    blur = ImageFilter.GaussianBlur(radius=3)
    ref_b = ref_s.filter(blur)
    out_b = out_s.filter(blur)
    rp = _image_pixels(ref_b)
    op = _image_pixels(out_b)
    overall = _block_ssim(rp, op)

    labels = [
        "top-left", "top-center", "top-right",
        "mid-left", "mid-center", "mid-right",
        "bot-left", "bot-center", "bot-right",
    ]
    regions: dict[str, float] = {}
    for gy in range(3):
        y0, y1 = gy * h // 3, (gy + 1) * h // 3
        for gx in range(3):
            x0, x1 = gx * w // 3, (gx + 1) * w // 3
            ra, oa = [], []
            for y in range(y0, y1):
                row_off = y * w
                ra.extend(rp[row_off + x0 : row_off + x1])
                oa.extend(op[row_off + x0 : row_off + x1])
            regions[labels[gy * 3 + gx]] = round(_block_ssim(ra, oa), 4)

    low = {k: v for k, v in regions.items() if v < 0.85}
    res: dict[str, Any] = {
        "overall_ssim": round(overall, 4),
        "raw_pixel_ssim": round(raw_ssim, 4),
        "ref_ratio": ref_ratio,
        "out_ratio": out_ratio,
        "ratio_diff_pct": ratio_diff_pct,
        "aspect_ratio_warning": aspect_warn,
        "regions": regions,
        "low_regions": low,
    }
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(f"Overall SSIM: {res['overall_ssim']:.4f} (structural, blur r=3)")
        if getattr(args, "verbose", False):
            print(f"Raw pixel SSIM: {res['raw_pixel_ssim']:.4f}")
        ar_flag = "  [WARN: aspect ratio differs > 10%]" if aspect_warn else ""
        print(f"Aspect ratio: ref={ref_ratio:.4f} vs out={out_ratio:.4f} (diff={ratio_diff_pct:.2f}%){ar_flag}")
        for k, v in regions.items():
            flag = "  <-- CHECK" if v < 0.85 else ""
            print(f"  {k:11s}: {v:.4f}{flag}")
    return 0 if overall >= 0.85 else 1
