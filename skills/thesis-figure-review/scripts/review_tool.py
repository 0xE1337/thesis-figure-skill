#!/usr/bin/env python3
r"""
review_tool.py — Zero-LaTeX multi-format academic figure auditor for thesis-figure-review.

AUTO-GENERATED from core/ by tools/sync_skills.py — DO NOT EDIT DIRECTLY.
Subcommands: env | audit (.pdf/.drawio/.tex/.png/.jpg) | diff
"""
from __future__ import annotations

import argparse
import base64
import html as html_lib
import json
import math
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import xml.etree.ElementTree as ET
import zlib
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any

# =====================================================================
# MODULE: core/common.py
# =====================================================================

def configure_utf8_stdio() -> None:
    """Force UTF-8 output on Windows consoles when piped or redirected."""
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
            sys.stderr.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


PT_PER_CM = 28.3464567
CJK_RE = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf]")
SERIF_CJK_MARKERS = ("simsun", "nsimsun", "songti", "fandolsong", "stsong", "mingliu", "pmingliu")
MATH_FONT_PREFIXES = ("CMMI", "CMSY", "CMR", "CMEX", "MSAM", "MSBM", "LMMI", "LMSY", "LMR")

HARD_CATEGORIES = {
    "compile-error",
    "missing-char",
    "font-fallback-serif",
    "cjk-rotate",
    "cjk-texttt",
    "ucharclasses",
    "missing-bending",
    "raw-stealth-scale",
    "straight-rounded-corners",
    "fit-raw-coord",
    "micro-slope",
    "direction",
    "text-overlap",
    "text-overflow",
    "text-strikethrough",
    "node-outside-zone",
    "zone-overlap",
    "drawio-xml-error",
    "drawio-empty-graph",
    "drawio-missing-id",
    "drawio-duplicate-id",
    "drawio-broken-parent",
    "drawio-broken-edge",
    "drawio-zorder",
    "drawio-overlap",
    "drawio-child-overflow",
    "drawio-bad-vertical",
    "review-low-resolution",
    "review-empty-image",
}
CANDIDATE_CATEGORIES = {"line-through-node", "node-overlap"}


@dataclass
class Issue:
    level: str        # ERROR | WARN
    category: str
    message: str
    line: int = 0
    candidate: bool = False

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {
            "level": self.level,
            "category": self.category,
            "message": self.message,
        }
        if self.line:
            d["line"] = self.line
        if self.candidate:
            d["candidate"] = True
        return d


_SUBSET_PREFIX_RE = re.compile(r"^[A-Z]{6}\+")
_CJK_FONT_HINTS = (
    "pingfang", "sourcehansans", "notosanscjk", "yahei", "msyh",
    "harmonyos", "fandol", "simhei", "simsun", "songti", "heiti",
    "cjk", "hansans", "han", "kaiti", "fangsong", "mingliu",
)


def _is_math_font(font_name: str) -> bool:
    base = font_name.split("+")[-1].upper()
    return base.startswith(MATH_FONT_PREFIXES)


def _format_embedded_fonts(fonts: list[str], verbose: bool = False, limit: int = 6) -> str:
    """Strip 6-char subset prefixes, deduplicate, prioritize CJK/sans over math fonts."""
    cleaned: list[str] = []
    seen: set[str] = set()
    for fn in fonts:
        base = _SUBSET_PREFIX_RE.sub("", fn).strip()
        if base and base not in seen:
            seen.add(base)
            cleaned.append(base)

    def _font_rank(name: str) -> tuple[int, str]:
        nl = name.lower()
        if any(h in nl for h in _CJK_FONT_HINTS):
            return (0, nl)
        if not _is_math_font(name):
            return (1, nl)
        return (2, nl)

    cleaned.sort(key=_font_rank)
    if verbose or len(cleaned) <= limit:
        return ", ".join(cleaned)
    return f"{', '.join(cleaned[:limit])} (+{len(cleaned) - limit} more)"


def _format_report(
    file_label: str,
    issues: list[Issue],
    meta: dict[str, Any],
    png_path: Path | None,
    as_json: bool,
    verbose: bool = False,
) -> int:
    hard_errors = [i for i in issues if i.level == "ERROR" and not i.candidate]
    cand_errors = [i for i in issues if i.level == "ERROR" and i.candidate]
    warnings = [i for i in issues if i.level == "WARN"]

    status = "FAIL" if hard_errors else ("CHECK_CANDIDATES" if cand_errors else ("WARN" if warnings else "PASS"))

    if as_json:
        payload = {
            "status": status,
            "file": file_label,
            "png": str(png_path) if png_path else None,
            "meta": meta,
            "summary": {
                "hard_errors": len(hard_errors),
                "candidate_errors": len(cand_errors),
                "warnings": len(warnings),
            },
            "hard_errors": [i.to_dict() for i in hard_errors],
            "candidate_errors": [i.to_dict() for i in cand_errors],
            "warnings": [i.to_dict() for i in warnings],
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        if meta and "width_cm" in meta:
            dim = f"{meta.get('width_cm', '?')}×{meta.get('height_cm', '?')}cm"
        elif meta and "page_width" in meta and meta.get("page_width"):
            dim = f"{meta.get('page_width')}×{meta.get('page_height')}px"
        else:
            dim = ""
        print(f"[{status}] {file_label} {dim} | hard={len(hard_errors)} cand={len(cand_errors)} warn={len(warnings)}")
        if png_path:
            print(f"  PNG: {png_path}")
        if meta.get("embedded_fonts"):
            print(f"  Fonts: {_format_embedded_fonts(meta['embedded_fonts'], verbose=verbose)}")
        if meta.get("effective_dpi") is not None:
            m = meta.get("margins") or {}
            m_str = f" | Margins: L{m.get('left',0)*100:.1f}% R{m.get('right',0)*100:.1f}% T{m.get('top',0)*100:.1f}% B{m.get('bottom',0)*100:.1f}%" if m else ""
            ink_str = f" | DarkInk: {meta['dark_ink_p02']}/255" if meta.get("dark_ink_p02") is not None else ""
            print(f"  Raster: {meta['effective_dpi']} DPI (at {meta.get('print_width_cm', '?')}cm) | Aspect: {meta.get('aspect_ratio', '?')}{m_str}{ink_str}")
            if meta.get("audit_scope"):
                print(f"  Scope:  {meta['audit_scope']}")
        if meta.get("min_font_px") is not None:
            print(f"  draw.io: {meta.get('cells', '?')} cells | min_font: {meta['min_font_px']}px (ratio {meta.get('min_font_ratio', '?')})")
        if meta.get("min_print_equiv_pt") is not None:
            pw = meta.get("print_width_cm")
            pw_str = f" (at {pw:g}cm print width)" if pw else ""
            print(f"  min_print_equiv_pt: {meta['min_print_equiv_pt']}pt{pw_str}")
        for i in hard_errors:
            loc = f"L{i.line} " if i.line else ""
            print(f"  [ERROR:{i.category}] {loc}{i.message}")
        shown_cands = cand_errors if verbose else cand_errors[:10]
        for i in shown_cands:
            print(f"  [CAND:{i.category}] {i.message}")
        if not verbose and len(cand_errors) > 10:
            print(f"  ... ({len(cand_errors) - 10} more candidates; pass --verbose to list all)")
        shown_warns = warnings if verbose else warnings[:8]
        for i in shown_warns:
            loc = f"L{i.line} " if i.line else ""
            print(f"  [WARN:{i.category}] {loc}{i.message}")
        if not verbose and len(warnings) > 8:
            print(f"  ... ({len(warnings) - 8} more warnings; pass --verbose to list all)")

    if hard_errors:
        return 2
    if cand_errors:
        return 1
    return 0


# =====================================================================
# MODULE: core/env_probe.py
# =====================================================================

def _has_python_module(mod: str) -> bool:
    try:
        __import__(mod)
        return True
    except Exception:
        return False


def detect_os_fonts(truetype_only: bool = False) -> dict[str, list[str]]:
    """Scan standard OS font dirs for known high-quality static sans fonts.

    When truetype_only=True (for matplotlib pdf.fonttype=42), skip .otf CFF and -VF variable fonts.
    """
    sys_name = platform.system()
    font_dirs: list[Path] = []
    if sys_name == "Windows":
        windir = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
        local = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "Windows" / "Fonts"
        font_dirs = [windir, local]
    elif sys_name == "Darwin":
        font_dirs = [
            Path("/System/Library/Fonts"),
            Path("/Library/Fonts"),
            Path.home() / "Library" / "Fonts",
        ]
    else:
        font_dirs = [
            Path("/usr/share/fonts"),
            Path("/usr/local/share/fonts"),
            Path.home() / ".local" / "share" / "fonts",
            Path.home() / ".fonts",
        ]

    allowed_exts = {".ttf", ".ttc"} if truetype_only else {".ttf", ".otf", ".ttc"}
    names_lower: set[str] = set()
    for d in font_dirs:
        if not d.exists():
            continue
        try:
            for p in d.rglob("*"):
                if p.suffix.lower() in allowed_exts:
                    stem = p.stem.lower()
                    if truetype_only and ("-vf" in stem or stem.endswith("vf")):
                        continue
                    names_lower.add(stem)
        except OSError:
            pass

    cjk_rules = [
        ("PingFang SC", ("pingfang",)),
        ("Source Han Sans SC", ("sourcehansanssc", "sourcehansanscn")),
        ("Microsoft YaHei", ("msyh",)),
        ("DengXian", ("deng",)),
        ("Noto Sans CJK SC", ("notosanscjk",)),
        ("HarmonyOS Sans SC", ("harmonyos_sans_sc", "harmonyossanssc")),
        ("WenQuanYi Micro Hei", ("wqy-microhei",)),
        ("SimHei", ("simhei",)),
    ]
    latin_rules = [
        ("Helvetica Neue", ("helveticaneue",)),
        ("Arial", ("arial",)),
        ("Liberation Sans", ("liberationsans",)),
        ("DejaVu Sans", ("dejavusans",)),
    ]

    found_cjk = [
        label for label, keys in cjk_rules
        if any(any(k in fn for k in keys) for fn in names_lower)
    ]
    found_latin = [
        label for label, keys in latin_rules
        if any(any(k in fn for k in keys) for fn in names_lower)
    ]
    return {"cjk_sans": found_cjk, "latin_sans": found_latin}


def _find_headless_browser() -> str | None:
    """Locate local Microsoft Edge or Google Chrome / Chromium executable for headless SVG rendering."""
    sys_name = platform.system()
    candidates: list[str] = []
    if sys_name == "Windows":
        for name in ("msedge", "chrome"):
            found = shutil.which(name)
            if found:
                return found
        pf = os.environ.get("PROGRAMFILES", r"C:\Program Files")
        pf86 = os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)")
        local = os.environ.get("LOCALAPPDATA", "")
        candidates = [
            os.path.join(pf86, "Microsoft", "Edge", "Application", "msedge.exe"),
            os.path.join(pf, "Microsoft", "Edge", "Application", "msedge.exe"),
            os.path.join(pf, "Google", "Chrome", "Application", "chrome.exe"),
            os.path.join(pf86, "Google", "Chrome", "Application", "chrome.exe"),
            os.path.join(local, "Google", "Chrome", "Application", "chrome.exe"),
            os.path.join(local, "Microsoft", "Edge", "Application", "msedge.exe"),
        ]
    elif sys_name == "Darwin":
        candidates = [
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
            "/Applications/Chromium.app/Contents/MacOS/Chromium",
        ]
    else:
        for name in ("google-chrome", "chromium", "chromium-browser", "microsoft-edge"):
            found = shutil.which(name)
            if found:
                return found
    for p in candidates:
        if p and os.path.isfile(p):
            return p
    return None


def probe_env(mode: str = "tikz") -> tuple[bool, dict[str, Any]]:
    """Probe environment dependencies tailored to mode: 'tikz' | 'drawio' | 'review'."""
    fonts = detect_os_fonts()
    info: dict[str, Any] = {
        "os": platform.system(),
        "python": platform.python_version(),
        "mode": mode,
        "fonts": fonts,
    }
    if mode == "tikz":
        info["xelatex"] = shutil.which("xelatex")
        info["pymupdf"] = _has_python_module("pymupdf") or _has_python_module("fitz")
        info["pillow"] = _has_python_module("PIL")
        ok = bool(info["xelatex"] and info["pymupdf"])
    elif mode == "drawio":
        browser = _find_headless_browser()
        drawio_cli = shutil.which("drawio")
        info["browser"] = browser
        info["drawio"] = drawio_cli
        info["drawio_render_ready"] = bool(browser or drawio_cli)
        info["pillow"] = _has_python_module("PIL")
        ok = True  # XML check runs on stdlib; browser/drawio CLI enables --render
    elif mode == "review":
        info["pymupdf"] = _has_python_module("pymupdf") or _has_python_module("fitz")
        info["pillow"] = _has_python_module("PIL")
        info["browser"] = _find_headless_browser()
        ok = bool(info["pymupdf"] or info["pillow"])
    else:
        ok = True
    info["ready"] = ok
    return ok, info


def print_env_report(mode: str, as_json: bool = False) -> int:
    ok, info = probe_env(mode)
    if as_json:
        print(json.dumps(info, ensure_ascii=False, indent=2))
        return 0 if ok else 2

    print(f"OS: {info['os']} | Python: {info['python']}")
    if mode == "tikz":
        print(f"xelatex:  {'OK ' + str(info['xelatex']) if info['xelatex'] else 'MISSING (install TeX Live / MiKTeX)'}")
        print(f"pymupdf:  {'OK' if info['pymupdf'] else 'MISSING (pip install pymupdf)'}")
        print(f"pillow:   {'OK' if info['pillow'] else 'optional (for diff)'}")
    elif mode == "drawio":
        print(f"browser:  {'OK ' + str(info['browser']) if info['browser'] else 'MISSING (install Edge/Chrome for --render)'}")
        if info.get("drawio"):
            print(f"drawio:   OK {info['drawio']}")
        print(f"pillow:   {'OK' if info['pillow'] else 'optional (for diff)'}")
        print("latex:    not required (zero-LaTeX draw.io workflow)")
    elif mode == "review":
        print(f"pymupdf:  {'OK' if info['pymupdf'] else 'MISSING (pip install pymupdf for PDF auditing)'}")
        print(f"pillow:   {'OK' if info['pillow'] else 'MISSING (pip install pillow for PNG/diff auditing)'}")
        print(f"browser:  {'OK ' + str(info['browser']) if info.get('browser') else 'optional (for --render on .drawio)'}")
        print("latex:    not required (zero-LaTeX figure review workflow)")
    print(f"CJK sans: {', '.join(info['fonts']['cjk_sans']) or '(none detected)'}")
    print(f"Latin:    {', '.join(info['fonts']['latin_sans']) or '(none detected)'}")
    return 0 if ok else 2


def cmd_env_mode(mode: str):
    def _cmd(args: argparse.Namespace) -> int:
        return print_env_report(mode, as_json=getattr(args, "json", False))
    return _cmd


# =====================================================================
# MODULE: core/pdf_qa.py
# =====================================================================

@dataclass
class BBox:
    x0: float
    top: float
    x1: float
    bottom: float
    label: str = ""
    block_no: int = -1
    line_no: int = -1
    has_stroke: bool = False
    is_white_fill: bool = False

    @property
    def width(self) -> float:
        return self.x1 - self.x0

    @property
    def height(self) -> float:
        return self.bottom - self.top

    @property
    def cx(self) -> float:
        return (self.x0 + self.x1) / 2.0

    @property
    def cy(self) -> float:
        return (self.top + self.bottom) / 2.0


@dataclass
class Segment:
    x0: float
    y0: float
    x1: float
    y1: float
    dashed: bool = False
    path_id: int = -1
    closed: bool = False
    is_curve: bool = False
    is_box_border: bool = False
    line_width: float = 0.0

    def length(self) -> float:
        return math.hypot(self.x1 - self.x0, self.y1 - self.y0)


CMEX_FONT_PREFIXES = ("CMEX", "LMEX")



def _is_cmex_font(font_name: str) -> bool:
    base = font_name.split("+")[-1].upper()
    return base.startswith(CMEX_FONT_PREFIXES)


def _is_white_color(col: Any) -> bool:
    if not col or not isinstance(col, (tuple, list)):
        return False
    if len(col) == 1:
        return float(col[0]) >= 0.98
    if len(col) == 3:
        return all(float(c) >= 0.98 for c in col)
    if len(col) == 4:
        return all(float(c) <= 0.02 for c in col)
    return False


def _bbox_overlap(a: BBox, b: BBox) -> tuple[float, float]:
    return min(a.x1, b.x1) - max(a.x0, b.x0), min(a.bottom, b.bottom) - max(a.top, b.top)


def _bbox_iou(a: BBox, b: BBox) -> float:
    ox, oy = _bbox_overlap(a, b)
    if ox <= 0 or oy <= 0:
        return 0.0
    inter = ox * oy
    union = a.width * a.height + b.width * b.height - inter
    return inter / union if union > 0 else 0.0


def _is_inside(inner: BBox, outer: BBox, margin: float = 0.0) -> bool:
    return (
        inner.x0 >= outer.x0 - margin
        and inner.x1 <= outer.x1 + margin
        and inner.top >= outer.top - margin
        and inner.bottom <= outer.bottom + margin
    )


def _collapse_rects(rects: list[BBox]) -> list[BBox]:
    """Deduplicate fill+stroke twins and drop-shadow twins while merging stroke/white-fill flags."""
    uniq: list[BBox] = []
    for r in rects:
        merged = False
        for u in uniq:
            if (
                abs(r.width - u.width) < 3.0
                and abs(r.height - u.height) < 3.0
                and abs(r.cx - u.cx) <= 5.0
                and abs(r.cy - u.cy) <= 5.0
            ):
                u.has_stroke = u.has_stroke or r.has_stroke
                u.is_white_fill = u.is_white_fill or r.is_white_fill
                merged = True
                break
        if not merged:
            uniq.append(BBox(
                r.x0, r.top, r.x1, r.bottom,
                label=r.label,
                block_no=r.block_no,
                line_no=r.line_no,
                has_stroke=r.has_stroke,
                is_white_fill=r.is_white_fill,
            ))
    return uniq


def _rect_text_label(
    r: BBox,
    words: list[BBox],
    is_zone_box: bool = False,
    exclude_rect: BBox | None = None,
) -> str:
    """Return a concise human-readable text snippet for a zone or node rect."""
    def _excluded(w: BBox) -> bool:
        if exclude_rect is None:
            return False
        return (
            exclude_rect.x0 - 1.5 <= w.cx <= exclude_rect.x1 + 1.5
            and exclude_rect.top - 1.5 <= w.cy <= exclude_rect.bottom + 1.5
        )

    def _join_line(seed: BBox, pool: list[BBox]) -> str:
        same_ln = [
            w for w in pool
            if w.block_no == seed.block_no and w.line_no == seed.line_no
            and w.x0 >= r.x0 - 8.0 and w.x1 <= r.x1 + 40.0
            and not _excluded(w)
        ]
        same_ln.sort(key=lambda w: w.x0)
        txt = " ".join(w.label for w in same_ln).strip()
        if len(txt) > 26:
            txt = txt[:25] + "…"
        return txt

    if is_zone_box:
        pills = [
            w for w in words
            if len(w.label) >= 2
            and not _excluded(w)
            and r.x0 - 6.0 <= w.x0 <= r.x0 + min(r.width * 0.65, 140.0)
            and r.top - 20.0 <= w.top <= r.top + 14.0
            and w.bottom <= r.top + 24.0
        ]
        if pills:
            pills.sort(key=lambda w: (0 if w.top <= r.top + 2.0 else 1, abs(w.top - r.top), w.x0))
            txt = _join_line(pills[0], words)
            if txt:
                return txt
        inside = [
            w for w in words
            if not _excluded(w)
            and r.x0 - 1.0 <= w.cx <= r.x1 + 1.0 and r.top - 1.0 <= w.cy <= r.bottom + 1.0
        ]
        if inside:
            meaningful = [w for w in inside if len(w.label) >= 3]
            pool = meaningful if meaningful else inside
            pool.sort(key=lambda w: (round(w.top / 4.0), w.x0))
            txt = _join_line(pool[0], inside)
            if txt:
                return txt
    else:
        inside = [
            w for w in words
            if not _excluded(w)
            and r.x0 - 1.5 <= w.cx <= r.x1 + 1.5 and r.top - 1.5 <= w.cy <= r.bottom + 1.5
        ]
        if inside:
            inside.sort(key=lambda w: (round(w.top / 4.0), w.x0))
            txt = _join_line(inside[0], inside)
            if txt:
                return txt
    return f"rect[{r.x0:.0f},{r.top:.0f},{r.x1:.0f},{r.bottom:.0f}]"


def _liang_barsky(seg: Segment, rect: BBox) -> tuple[float, float] | None:
    dx, dy = seg.x1 - seg.x0, seg.y1 - seg.y0
    p = [-dx, dx, -dy, dy]
    q = [seg.x0 - rect.x0, rect.x1 - seg.x0, seg.y0 - rect.top, rect.bottom - seg.y0]
    t0, t1 = 0.0, 1.0
    for pi, qi in zip(p, q):
        if pi == 0:
            if qi < 0:
                return None
        else:
            t = qi / pi
            if pi < 0:
                t0 = max(t0, t)
            else:
                t1 = min(t1, t)
    return (t0, t1) if t0 <= t1 else None


def _point_on_boundary(x: float, y: float, r: BBox, tol: float = 1.5) -> bool:
    on_h = (abs(y - r.top) <= tol or abs(y - r.bottom) <= tol) and (r.x0 - tol <= x <= r.x1 + tol)
    on_v = (abs(x - r.x0) <= tol or abs(x - r.x1) <= tol) and (r.top - tol <= y <= r.bottom + tol)
    return on_h or on_v


def _point_in_rect(x: float, y: float, r: BBox, margin: float = -2.0) -> bool:
    return (r.x0 - margin <= x <= r.x1 + margin) and (r.top - margin <= y <= r.bottom + margin)


def _seg_is_rect_edge(coord: float, s0: float, s1: float, rects: list[BBox], horizontal: bool) -> bool:
    tol = 3.5
    for r in rects:
        if horizontal:
            if min(abs(coord - r.top), abs(coord - r.bottom)) <= tol and s0 < r.x1 and s1 > r.x0:
                return True
        else:
            if min(abs(coord - r.x0), abs(coord - r.x1)) <= tol and s0 < r.bottom and s1 > r.top:
                return True
    return False


def _segments_intersect(a: Segment, b: Segment) -> bool:
    def cross(ox: float, oy: float, ax: float, ay: float, bx: float, by: float) -> float:
        return (ax - ox) * (by - oy) - (ay - oy) * (bx - ox)

    d1 = cross(b.x0, b.y0, b.x1, b.y1, a.x0, a.y0)
    d2 = cross(b.x0, b.y0, b.x1, b.y1, a.x1, a.y1)
    d3 = cross(a.x0, a.y0, a.x1, a.y1, b.x0, b.y0)
    d4 = cross(a.x0, a.y0, a.x1, a.y1, b.x1, b.y1)
    return ((d1 > 0 and d2 < 0) or (d1 < 0 and d2 > 0)) and ((d3 > 0 and d4 < 0) or (d3 < 0 and d4 > 0))


def _is_axis_aligned_rect_path(
    items: list[Any],
    x0: float,
    y0: float,
    x1: float,
    y1: float,
) -> tuple[bool, str]:
    """Return (is_rect_like, label) for a non-`re` PDF drawing path.

    Accepts genuine axis-aligned rectangles, rounded rectangles (straight H/V edges
    matching AABB bounds with corner Bezier arcs), stadium/pill capsules, and clean
    4-arc circles/ellipses. Rejects tilted parallelograms, 3D tangent planes, radar
    polygons, triangles, trapezoids, and curved manifold surfaces so their empty AABB
    corners never cause false-positive text-overflow or line-through-node hits.
    """
    w, h = x1 - x0, y1 - y0
    if w <= 0 or h <= 0:
        return False, ""

    l_items = [it for it in items if it[0] == "l"]
    c_items = [it for it in items if it[0] == "c"]
    tol_edge = 2.0

    if l_items:
        total_l = 0.0
        oblique_l = 0.0
        top_cov = bot_cov = left_cov = right_cov = 0.0
        for it in l_items:
            p1, p2 = it[1], it[2]
            dx, dy = abs(p2.x - p1.x), abs(p2.y - p1.y)
            seg_len = math.hypot(dx, dy)
            if seg_len < 0.5:
                continue
            total_l += seg_len
            if dy <= min(1.5, max(0.5, 0.03 * seg_len)):
                my = (p1.y + p2.y) / 2.0
                if abs(my - y0) <= tol_edge:
                    top_cov += dx
                elif abs(my - y1) <= tol_edge:
                    bot_cov += dx
            elif dx <= min(1.5, max(0.5, 0.03 * seg_len)):
                mx = (p1.x + p2.x) / 2.0
                if abs(mx - x0) <= tol_edge:
                    left_cov += dy
                elif abs(mx - x1) <= tol_edge:
                    right_cov += dy
            else:
                oblique_l += seg_len

        if total_l > 0.5:
            if oblique_l > max(2.0, 0.05 * total_l):
                return False, ""
            edge_cov = top_cov + bot_cov + left_cov + right_cov
            if edge_cov < 0.88 * total_l:
                return False, ""
            has_tb = (top_cov >= 0.15 * w and bot_cov >= 0.15 * w)
            has_lr = (left_cov >= 0.15 * h and right_cov >= 0.15 * h)
            if has_tb and has_lr:
                return True, "path-rect"
            # Stadium / pill capsule: straight top+bottom with semicircular curved left+right (or vice versa)
            if c_items:
                c_xs = [p.x for it in c_items for p in it[1:]]
                c_ys = [p.y for it in c_items for p in it[1:]]
                if has_tb and c_xs and (min(c_xs) <= x0 + tol_edge) and (max(c_xs) >= x1 - tol_edge):
                    return True, "path-rect"
                if has_lr and c_ys and (min(c_ys) <= y0 + tol_edge) and (max(c_ys) >= y1 - tol_edge):
                    return True, "path-rect"
            return False, ""

    # Pure curve path (no line segments): only accept clean 4-arc circles / ellipses
    if c_items and len(c_items) == 4:
        end_pts = [(it[1].x, it[1].y) for it in c_items] + [(it[-1].x, it[-1].y) for it in c_items]
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        touches_l = any(abs(px - x0) <= tol_edge and abs(py - cy) <= h * 0.25 for px, py in end_pts)
        touches_r = any(abs(px - x1) <= tol_edge and abs(py - cy) <= h * 0.25 for px, py in end_pts)
        touches_t = any(abs(py - y0) <= tol_edge and abs(px - cx) <= w * 0.25 for px, py in end_pts)
        touches_b = any(abs(py - y1) <= tol_edge and abs(px - cx) <= w * 0.25 for px, py in end_pts)
        if touches_l and touches_r and touches_t and touches_b:
            return True, "curve-path"

    return False, ""


def check_pdf(
    pdf_path: Path,
    print_width_cm: float = 15.5,
    min_print_pt: float = 6.0,
    geometry: bool = False,
) -> tuple[list[Issue], dict[str, Any]]:
    """Run all geometric, typography, and font-hygiene checks via PyMuPDF."""
    try:
        import pymupdf
    except ImportError:
        try:
            import fitz as pymupdf  # type: ignore
        except ImportError:
            return [Issue("ERROR", "missing-pymupdf", "pymupdf is not installed; run: pip install pymupdf")], {}

    issues: list[Issue] = []
    try:
        doc = pymupdf.open(str(pdf_path))
    except Exception as e:
        return [Issue("ERROR", "compile-error", f"Corrupted PDF cannot be opened: {e}")], {}

    if doc.page_count == 0:
        doc.close()
        return [Issue("ERROR", "compile-error", "PDF contains zero pages")], {}

    page = doc[0]
    page_w_pt, page_h_pt = float(page.rect.width), float(page.rect.height)
    page_w_cm, page_h_cm = page_w_pt / PT_PER_CM, page_h_pt / PT_PER_CM

    # --- 3.1 Embedded fonts & typography metrics ---
    embedded_fonts = sorted({f[3] for f in page.get_fonts() if len(f) > 3 and f[3]})
    text_dict = page.get_text("dict")
    cjk_sizes: Counter[float] = Counter()
    latin_sizes: Counter[float] = Counter()
    body_sizes_counter: Counter[float] = Counter()
    math_span_boxes: list[BBox] = []
    cmex_span_boxes: list[BBox] = []
    all_span_boxes: list[BBox] = []
    span_records: list[tuple[float, str, bool, int, BBox | None]] = []
    has_cjk_text = False
    line_boxes: list[BBox] = []

    for b_idx, block in enumerate(text_dict.get("blocks", [])):
        if block.get("type") != 0:
            continue
        for l_idx, line in enumerate(block.get("lines", [])):
            spans = line.get("spans", [])
            line_text = "".join(s.get("text", "") for s in spans).strip()
            if not line_text:
                continue
            bx0, by0, bx1, by1 = line["bbox"]
            line_boxes.append(BBox(bx0, by0, bx1, by1, label=line_text[:30], block_no=b_idx, line_no=l_idx))
            for s in spans:
                txt = s.get("text", "").strip()
                if not txt:
                    continue
                sz = round(float(s.get("size", 0.0)), 1)
                font_name = str(s.get("font", ""))
                is_math = _is_math_font(font_name)
                is_cmex = _is_cmex_font(font_name)
                sbox: BBox | None = None
                if "bbox" in s:
                    sx0, sy0, sx1, sy1 = s["bbox"]
                    sbox = BBox(float(sx0), float(sy0), float(sx1), float(sy1))
                    all_span_boxes.append(sbox)
                    if is_math:
                        math_span_boxes.append(sbox)
                    if is_cmex:
                        cmex_span_boxes.append(sbox)
                cjk_cnt = len(CJK_RE.findall(txt))
                span_records.append((sz, txt, is_math, cjk_cnt, sbox))

    def _near_math_span(box: BBox | None, pad_x: float = 3.5, pad_y: float = 2.5) -> bool:
        if box is None:
            return False
        for ms in math_span_boxes:
            if (
                box.x0 <= ms.x1 + pad_x
                and box.x1 >= ms.x0 - pad_x
                and box.top <= ms.bottom + pad_y
                and box.bottom >= ms.top - pad_y
            ):
                return True
        return False

    for sz, txt, is_math, cjk_cnt, sbox in span_records:
        # Exclude <=6.5pt math glyphs AND \text{}/\mathrm{} subscripts overlapping or tightly adjacent to math spans
        is_small_math_sub = sz <= 6.5 and (is_math or _near_math_span(sbox))
        if cjk_cnt:
            has_cjk_text = True
            cjk_sizes[sz] += cjk_cnt
            if not is_small_math_sub:
                body_sizes_counter[sz] += cjk_cnt
        else:
            latin_sizes[sz] += len(txt)
            if not is_small_math_sub:
                body_sizes_counter[sz] += len(txt)

    if has_cjk_text:
        for fn in embedded_fonts:
            fl = fn.lower()
            if any(m in fl for m in SERIF_CJK_MARKERS):
                issues.append(Issue(
                    "ERROR", "font-fallback-serif",
                    f"CJK text fell back to serif Songti/SimSun ({fn}); use the template static sans-serif stack (PingFang SC / Source Han Sans SC / Noto Sans CJK SC / Microsoft YaHei)",
                ))
                break

    all_sizes = list(cjk_sizes.keys()) + list(latin_sizes.keys())
    body_all_sizes = list(body_sizes_counter.keys())
    min_pt = min(body_all_sizes) if body_all_sizes else (min(all_sizes) if all_sizes else 0.0)
    scale = min(1.0, print_width_cm / page_w_cm) if page_w_cm > 0 else 1.0
    eff_min_pt = round(min_pt * scale, 2) if min_pt > 0 else 0.0
    if min_pt > 0 and eff_min_pt < min_print_pt:
        # Check body text (ignore tiny <=5.5pt chart tick/subscript fragments & <=6.5pt math sub/superscripts)
        body_sizes = [sz for sz, cnt in body_sizes_counter.items() if sz >= 6.0 and cnt >= 10]
        if body_sizes:
            body_min = min(body_sizes)
            eff_body = round(body_min * scale, 2)
            if eff_body < min_print_pt:
                issues.append(Issue(
                    "WARN", "font-too-small-at-print",
                    f"At {print_width_cm:.1f}cm print width (canvas {page_w_cm:.1f}cm), min body font scales {body_min}pt->{eff_body}pt (< {min_print_pt:.1f}pt); shrink canvas or trim text",
                ))

    # --- 3.2 Extract words (PyMuPDF native) ---
    raw_words = page.get_text("words")
    words: list[BBox] = []
    for rw in raw_words:
        x0, y0, x1, y1, txt, b_no, l_no, _w_no = rw
        txt = str(txt).strip()
        if not txt:
            continue
        words.append(BBox(float(x0), float(y0), float(x1), float(y1), label=txt[:25], block_no=int(b_no), line_no=int(l_no)))

    # --- 3.3 Extract vector geometry from page.get_drawings() ---
    drawings = page.get_drawings()
    segments: list[Segment] = []
    rects_filled: list[BBox] = []
    rects_filled_pids: list[int] = []
    rects_stroke: list[BBox] = []
    path_geo_closed: set[int] = set()
    path_has_orth: set[int] = set()
    path_line_count: Counter[int] = Counter()
    path_endpoints: dict[int, tuple[tuple[float, float], tuple[float, float]]] = {}
    arrow_centers: list[tuple[float, float]] = []

    for pid, d in enumerate(drawings):
        dashes = d.get("dashes")
        is_dashed = bool(dashes and dashes != "[] 0")
        is_closed = bool(d.get("closePath"))
        fill = d.get("fill")
        stroke = d.get("color")
        has_st = stroke is not None
        is_white = _is_white_color(fill)
        lw = float(d.get("width") or 0.0)
        path_xs: list[float] = []
        path_ys: list[float] = []
        path_seq_pts: list[tuple[float, float]] = []
        has_re = False
        has_l = False
        d_rect = d.get("rect")
        is_2d_box_path = bool(
            d_rect is not None and d_rect.width >= 16.0 and d_rect.height >= 10.0
            and not (d_rect.width > page_w_pt * 0.96 and d_rect.height > page_h_pt * 0.96)
        )
        if fill is not None and d_rect is not None:
            if (
                1.5 <= d_rect.width <= 12.0
                and 1.5 <= d_rect.height <= 12.0
                and max(d_rect.width, d_rect.height) >= 2.0
                and any(it[0] == "l" for it in d.get("items", []))
            ):
                arrow_centers.append(((float(d_rect.x0) + float(d_rect.x1)) / 2.0, (float(d_rect.y0) + float(d_rect.y1)) / 2.0))

        for it in d.get("items", []):
            op = it[0]
            if op == "l":
                has_l = True
                p1, p2 = it[1], it[2]
                path_seq_pts.extend([(p1.x, p1.y), (p2.x, p2.y)])
                if stroke is not None:
                    path_line_count[pid] += 1
                    if abs(p2.x - p1.x) < 1.5 or abs(p2.y - p1.y) < 1.5:
                        path_has_orth.add(pid)
                    on_box_edge = False
                    if is_2d_box_path and d_rect is not None:
                        if abs(p2.y - p1.y) < 1.5:
                            sy_e = (p1.y + p2.y) / 2.0
                            if min(abs(sy_e - d_rect.y0), abs(sy_e - d_rect.y1)) <= 2.0 and abs(p2.x - p1.x) >= d_rect.width * 0.50:
                                on_box_edge = True
                        elif abs(p2.x - p1.x) < 1.5:
                            sx_e = (p1.x + p2.x) / 2.0
                            if min(abs(sx_e - d_rect.x0), abs(sx_e - d_rect.x1)) <= 2.0 and abs(p2.y - p1.y) >= d_rect.height * 0.50:
                                on_box_edge = True
                    segments.append(Segment(p1.x, p1.y, p2.x, p2.y, dashed=is_dashed, path_id=pid, closed=is_closed, is_box_border=on_box_edge, line_width=lw))
                path_xs.extend([p1.x, p2.x])
                path_ys.extend([p1.y, p2.y])
            elif op == "c":
                pts = [it[1], it[2], it[3], it[4]] if len(it) > 4 else list(it[1:])
                if pts:
                    path_seq_pts.extend([(pts[0].x, pts[0].y), (pts[-1].x, pts[-1].y)])
                    xs = [p.x for p in pts]
                    ys = [p.y for p in pts]
                    path_xs.extend(xs)
                    path_ys.extend(ys)
                    if stroke is not None:
                        for k in range(len(pts) - 1):
                            segments.append(Segment(pts[k].x, pts[k].y, pts[k + 1].x, pts[k + 1].y, dashed=is_dashed, path_id=pid, closed=is_closed, is_curve=True, line_width=lw))
            elif op == "re":
                has_re = True
                r = it[1]
                bb = BBox(float(r.x0), float(r.y0), float(r.x1), float(r.y1), label="rect", has_stroke=has_st, is_white_fill=is_white)
                if fill is not None:
                    rects_filled.append(bb)
                    rects_filled_pids.append(pid)
                else:
                    rects_stroke.append(bb)
                path_xs.extend([r.x0, r.x1])
                path_ys.extend([r.y0, r.y1])

        if len(path_seq_pts) >= 2:
            path_endpoints[pid] = (path_seq_pts[0], path_seq_pts[-1])
            if len(path_seq_pts) >= 4 and abs(path_seq_pts[0][0] - path_seq_pts[-1][0]) < 1.5 and abs(path_seq_pts[0][1] - path_seq_pts[-1][1]) < 1.5:
                path_geo_closed.add(pid)

        if not has_re and path_xs and path_ys:
            x0, x1 = min(path_xs), max(path_xs)
            y0, y1 = min(path_ys), max(path_ys)
            w, h = x1 - x0, y1 - y0
            is_page_bg = (w > page_w_pt * 0.96 and h > page_h_pt * 0.96)
            if w >= 4 and h >= 4 and not is_page_bg:
                is_rect_like, rect_label = _is_axis_aligned_rect_path(d.get("items", []), float(x0), float(y0), float(x1), float(y1))
                if is_rect_like:
                    bb = BBox(float(x0), float(y0), float(x1), float(y1), label=rect_label, has_stroke=has_st, is_white_fill=is_white)
                    if fill is not None:
                        rects_filled.append(bb)
                        rects_filled_pids.append(pid)
                    elif stroke is not None and d.get("closePath"):
                        rects_stroke.append(bb)

    doc.close()

    path_has_arrow: set[int] = set()
    for pid, (ep0, ep1) in path_endpoints.items():
        for ep in (ep0, ep1):
            if any(abs(ep[0] - ax) <= 6.0 and abs(ep[1] - ay) <= 6.0 for ax, ay in arrow_centers):
                path_has_arrow.add(pid)
                break

    all_rects = _collapse_rects(rects_filled + rects_stroke)

    # --- 3.4 Check 1: text-overlap (ERROR) ---
    math_accents = {"˜", "ˆ", "¯", "˙", "¨", "˘", "ˇ", "˚", "~", "^", "√", "′", "⊤", "→", "←", "↓", "↑", "⃗"}
    accent_edge_chars = {"˜", "ˆ", "¯", "˙", "¨", "˘", "ˇ", "˚", "~", "^", "′", "⃗"}

    def _overlaps_boxes(box: BBox, boxes: list[BBox]) -> bool:
        for ms in boxes:
            mox, moy = _bbox_overlap(box, ms)
            if mox > 0.2 and moy > 0.2:
                return True
        return False

    def _overlaps_math_span(box: BBox) -> bool:
        return _overlaps_boxes(box, math_span_boxes)

    def _has_real_span_overlap(a: BBox, b: BBox) -> bool:
        """Check whether individual non-empty spans inside word AABBs a and b actually collide."""
        a_sp = [sb for sb in all_span_boxes if _bbox_overlap(a, sb)[0] > 0.5 and _bbox_overlap(a, sb)[1] > 0.5]
        b_sp = [sb for sb in all_span_boxes if _bbox_overlap(b, sb)[0] > 0.5 and _bbox_overlap(b, sb)[1] > 0.5]
        if not a_sp or not b_sp:
            return True
        for sa in a_sp:
            for sb in b_sp:
                if sa is sb:
                    continue
                sox, soy = _bbox_overlap(sa, sb)
                if sox > 1.0 and soy > 1.0:
                    return True
        return False

    def _is_glued_accent_pair(glued: BBox, base: BBox, ov_x: float) -> bool:
        if len(glued.label) <= 1 or CJK_RE.search(base.label):
            return False
        if ov_x > min(base.width, 12.0) + 1.5:
            return False
        if glued.label[-1] in accent_edge_chars and base.x0 >= glued.x1 - max(base.width, 10.0) - 3.0:
            return True
        if glued.label[0] in accent_edge_chars and base.x1 <= glued.x0 + max(base.width, 10.0) + 3.0:
            return True
        return False

    seen_text_pairs: set[tuple[str, str]] = set()
    for i in range(len(words)):
        a = words[i]
        for j in range(i + 1, len(words)):
            b = words[j]
            if abs(a.cx - b.cx) > 60 + (a.width + b.width) / 2:
                continue
            if abs(a.cy - b.cy) > 40 + (a.height + b.height) / 2:
                continue
            if (abs(a.x0 - b.x0) < 1.0 and abs(a.top - b.top) < 1.0
                    and abs(a.x1 - b.x1) < 1.0 and abs(a.bottom - b.bottom) < 1.0):
                continue
            if a.width < 6 and b.width < 6 and len(a.label) <= 1 and len(b.label) <= 1:
                continue
            ox, oy = _bbox_overlap(a, b)
            if ox > 0 and oy > 0:
                # Filter LaTeX math accents/radicals/nested sub-superscripts (e.g. \tilde{C}, w_k^{t+1}, R_q^2)
                same_block = (a.block_no >= 0 and a.block_no == b.block_no)
                if a.label in math_accents or b.label in math_accents:
                    if min(a.width, b.width) < 10.0:
                        continue
                # Same-block CJK/text + glued math accent string (e.g. "CJKtext^" vs "M")
                if same_block and (_is_glued_accent_pair(a, b, ox) or _is_glued_accent_pair(b, a, ox)):
                    continue
                # Tiny single-char math subscript/superscript horizontally nested inside parent math token
                if ((len(a.label) <= 1 and a.width < 7.5 and a.height < 8.5 and b.x0 - 2 <= a.cx <= b.x1 + 2)
                        or (len(b.label) <= 1 and b.width < 7.5 and b.height < 8.5 and a.x0 - 2 <= b.cx <= a.x1 + 2)):
                    continue
                if same_block and ("√" in a.label or "√" in b.label) and min(a.height, b.height) < 10.0:
                    continue
                # Same-block CMEX extensible pieces (\displaystyle \sqrt / tall delimiters) and \sum/\int limit adjacency
                a_cmex = _overlaps_boxes(a, cmex_span_boxes)
                b_cmex = _overlaps_boxes(b, cmex_span_boxes)
                if same_block and a_cmex and b_cmex:
                    continue
                if same_block and (a_cmex or b_cmex) and min(a.height, b.height) <= 6.5 and not (CJK_RE.search(a.label) or CJK_RE.search(b.label)):
                    continue
                # Multi-char math subscripts/superscripts (require same_block so cross-node collisions like $t_{\mathrm{pred}}$ vs 0.6 are caught)
                inter_box = BBox(max(a.x0, b.x0), max(a.top, b.top), min(a.x1, b.x1), min(a.bottom, b.bottom))
                is_math_ov = _overlaps_math_span(inter_box)
                if same_block and is_math_ov:
                    for sub, host in ((a, b), (b, a)):
                        if (sub.height <= 6.2 and sub.width <= 28.0 and len(sub.label) <= 10
                                and not CJK_RE.search(sub.label)
                                and (abs(sub.cy - host.cy) >= 1.5 or ox <= 6.5)):
                            break
                    else:
                        sub = None
                    if sub is not None:
                        continue
                # Exempt PyMuPDF word-AABB empty-corner union artifacts in math (e.g. \sum_{i=1}^N, \}_{k=1}^3)
                # where word boxes overlap but individual non-empty glyph spans do not collide
                if _overlaps_math_span(a) and _overlaps_math_span(b) and not _has_real_span_overlap(a, b):
                    continue
                # Filter intra-line math/kerning tight adjacency (require same_block)
                y_share = min(a.bottom, b.bottom) - max(a.top, b.top)
                y_min_h = min(a.height, b.height)
                if same_block and y_min_h > 0 and y_share / y_min_h >= 0.85 and ox < 2.2:
                    continue
                if same_block and is_math_ov and y_min_h > 0 and y_share / y_min_h >= 0.70 and ox <= 5.5 and ox < min(a.width, b.width) * 0.45:
                    continue
                if same_block and a.line_no == b.line_no and ox < 3.0:
                    continue
                iou = _bbox_iou(a, b)
                if iou > 0.04 and ox > 1.0 and oy > 1.0:
                    key = (min(a.label, b.label), max(a.label, b.label))
                    if key not in seen_text_pairs:
                        seen_text_pairs.add(key)
                        issues.append(Issue(
                            "ERROR", "text-overlap",
                            f"Text overlap: \"{a.label}\" vs \"{b.label}\" IoU={iou:.3f} (overlap {ox:.1f}x{oy:.1f}pt @ {a.cx:.0f},{a.cy:.0f})",
                        ))

    # --- 3.5 Check 2: text-overflow (ERROR / WARN) ---
    # Only test against node-sized rects (exclude full-page backdrops and tiny chips <10pt)
    container_rects = [
        r for r in all_rects
        if r.width >= 16 and r.height >= 10
        and not (r.width > page_w_pt * 0.92 and r.height > page_h_pt * 0.92)
    ]
    for w in words:
        best = None
        best_area = float("inf")
        for r in container_rects:
            if r.x0 <= w.cx <= r.x1 and r.top <= w.cy <= r.bottom:
                area = r.width * r.height
                if area < best_area:
                    best = r
                    best_area = area
        if best is None:
            continue
        tol = 2.0
        overs = []
        if w.x0 < best.x0 - tol:
            overs.append(("left", best.x0 - w.x0))
        if w.x1 > best.x1 + tol:
            overs.append(("right", w.x1 - best.x1))
        if w.top < best.top - tol:
            overs.append(("top", best.top - w.top))
        if w.bottom > best.bottom + tol:
            overs.append(("bottom", w.bottom - best.bottom))
        if overs:
            max_ov = max(v for _, v in overs)
            lvl = "ERROR" if max_ov > 4.5 else "WARN"
            desc = ", ".join(f"{side} +{v:.1f}pt" for side, v in overs)
            issues.append(Issue(lvl, "text-overflow", f"Text overflows container: \"{w.label}\" ({desc})"))

    # --- 3.6 Check 3: text-strikethrough (ERROR) ---
    for w in words:
        if w.width < 10.0 or w.height < 4.0:
            continue
        # Find highest path_id of any opaque box enclosing this word (e.g. boxed legend / pill)
        cover_pid = -1
        for r, rpid in zip(rects_filled, rects_filled_pids):
            if ((r.width < 220 and r.height < 110) or (r.height < 45 and r.width < 450)) and _is_inside(w, r, margin=1.5):
                if rpid > cover_pid:
                    cover_pid = rpid
        for s in segments:
            if s.path_id >= 0 and cover_pid > s.path_id:
                continue  # line was painted underneath an opaque box holding the word
            is_h = abs(s.y1 - s.y0) < 2.0
            is_v = abs(s.x1 - s.x0) < 2.0
            if is_h:
                sy = (s.y0 + s.y1) / 2.0
                if not (w.top + 2.0 < sy < w.bottom - 2.0):
                    continue
                sx0, sx1 = min(s.x0, s.x1), max(s.x0, s.x1)
                if not (sx0 <= w.x0 - 8.0 and sx1 >= w.x1 + 8.0):
                    continue
                if _seg_is_rect_edge(sy, sx0, sx1, all_rects, horizontal=True):
                    continue
                # Exempt thin solid LaTeX math rules (radical vinculum \sqrt{...}, \overline{...})
                if not s.dashed and 0.0 < s.line_width <= 0.65 and (sx1 - sx0) <= 150.0:
                    if any(
                        abs(sx0 - cx.x1) <= 3.0 and (cx.top - 3.0 <= sy <= cx.bottom + 3.0)
                        for cx in cmex_span_boxes
                    ):
                        continue
                    if _overlaps_math_span(w) and sy <= w.top + 3.5:
                        continue
                tag = "Dashed line" if s.dashed else "Line"
                issues.append(Issue(
                    "ERROR", "text-strikethrough",
                    f"{tag} strikes through text: \"{w.label}\" (horizontal at y={sy:.0f})",
                ))
                break
            elif is_v:
                sx = (s.x0 + s.x1) / 2.0
                if not (w.x0 + 2.0 < sx < w.x1 - 2.0):
                    continue
                sy0, sy1 = min(s.y0, s.y1), max(s.y0, s.y1)
                if not (sy0 <= w.top - 8.0 and sy1 >= w.bottom + 8.0):
                    continue
                if _seg_is_rect_edge(sx, sy0, sy1, all_rects, horizontal=False):
                    continue
                tag = "Dashed line" if s.dashed else "Line"
                issues.append(Issue(
                    "ERROR", "text-strikethrough",
                    f"{tag} strikes through text: \"{w.label}\" (vertical at x={sx:.0f})",
                ))
                break

    # --- 3.7 Check 4: line-through-node (ERROR, candidate) ---
    node_rects = rects_filled if rects_filled else all_rects
    node_pids = rects_filled_pids if rects_filled else [-1] * len(all_rects)

    # Identify parent container cards (holding >=1 smaller distinct filled rect)
    # so internal connections between child boxes don't trigger false positives.
    is_parent_card = [False] * len(node_rects)
    for i, r in enumerate(node_rects):
        r_area = r.width * r.height
        for j, ch in enumerate(node_rects):
            if i == j:
                continue
            ch_area = ch.width * ch.height
            if ch.width >= 8 and ch.height >= 8 and ch_area < r_area * 0.65:
                if _is_inside(ch, r, margin=1.5):
                    is_parent_card[i] = True
                    break

    cand_rects = [
        (ri, r) for ri, r in enumerate(node_rects)
        if not is_parent_card[ri]
        and 6 <= r.width <= 140 and 6 <= r.height <= 90 and r.width * r.height <= 12500
    ]
    raw_ltn: list[tuple[int, Issue]] = []
    seen_ltn: set[tuple[int, int, int, int, int]] = set()

    for seg in segments:
        if seg.length() < 15.0:
            continue
        for ri, rect in cand_rects:
            if seg.path_id >= 0 and node_pids[ri] >= 0:
                # Skip same path AND skip segments painted BEFORE (behind) the filled box
                # (e.g., chart gridlines occluded behind solid bars).
                if seg.path_id <= node_pids[ri]:
                    continue
            both_inside = False
            ep0_b = _point_on_boundary(seg.x0, seg.y0, rect)
            ep1_b = _point_on_boundary(seg.x1, seg.y1, rect)
            if ep0_b and ep1_b:
                tol = 2.0
                if (
                    (abs(seg.y0 - rect.top) <= tol and abs(seg.y1 - rect.top) <= tol)
                    or (abs(seg.y0 - rect.bottom) <= tol and abs(seg.y1 - rect.bottom) <= tol)
                    or (abs(seg.x0 - rect.x0) <= tol and abs(seg.x1 - rect.x0) <= tol)
                    or (abs(seg.x0 - rect.x1) <= tol and abs(seg.x1 - rect.x1) <= tol)
                ):
                    continue
            elif ep0_b or ep1_b:
                ox, oy = (seg.x1, seg.y1) if ep0_b else (seg.x0, seg.y0)
                if _point_in_rect(ox, oy, rect, margin=-3.0):
                    continue
                chk = _liang_barsky(seg, rect)
                if chk is None or (chk[1] - chk[0]) < 0.3:
                    continue
            else:
                ep0_in = _point_in_rect(seg.x0, seg.y0, rect, margin=-3.0)
                ep1_in = _point_in_rect(seg.x1, seg.y1, rect, margin=-3.0)
                if ep0_in and ep1_in:
                    # Skip short horizontal math fraction bars inside formula cards
                    if abs(seg.y1 - seg.y0) < 1.5 and seg.length() < max(24.0, rect.width * 0.35):
                        continue
                    both_inside = True
                elif ep0_in or ep1_in:
                    continue

            # Spine filter
            is_v = abs(seg.x1 - seg.x0) < 1.0
            is_h = abs(seg.y1 - seg.y0) < 1.0
            if is_v and abs(seg.x0 - rect.cx) <= 3.0 and seg.length() > rect.height * 3.0:
                continue
            if is_h and abs(seg.y0 - rect.cy) <= 3.0 and seg.length() > rect.width * 3.0:
                continue

            # Edge-coincident border suppression
            edge_band = max(3.5, 0.40 * min(rect.width, rect.height))
            if abs(seg.y1 - seg.y0) < 2.0:
                sy = (seg.y0 + seg.y1) / 2.0
                if min(abs(sy - rect.top), abs(sy - rect.bottom)) <= edge_band:
                    continue
            elif abs(seg.x1 - seg.x0) < 2.0:
                sx = (seg.x0 + seg.x1) / 2.0
                if min(abs(sx - rect.x0), abs(sx - rect.x1)) <= edge_band:
                    continue

            clip = _liang_barsky(seg, rect)
            if clip is None:
                continue
            t_in, t_out = clip
            if not (ep0_b or ep1_b or both_inside):
                if t_in <= 0.05 or t_out >= 0.95:
                    continue
            if (t_out - t_in) * seg.length() < 3.0:
                continue

            key = (round(seg.x0), round(seg.y0), round(seg.x1), round(seg.y1), ri)
            if key in seen_ltn:
                continue
            seen_ltn.add(key)
            tag = "dashed " if seg.dashed else ""
            raw_ltn.append((ri, Issue(
                "ERROR", "line-through-node",
                f"{tag}line through node: ({seg.x0:.0f},{seg.y0:.0f})->({seg.x1:.0f},{seg.y1:.0f}) crosses rect[{rect.x0:.0f},{rect.top:.0f},{rect.x1:.0f},{rect.bottom:.0f}]",
                candidate=True,
            )))

    hits_per_rect: Counter[int] = Counter(ri for ri, _ in raw_ltn)
    for ri, iss in raw_ltn:
        if hits_per_rect[ri] < 4:
            issues.append(iss)

    # --- 3.8 Check 5: node-overlap (ERROR, candidate) ---
    ov_nodes = [
        (i, r, node_pids[i]) for i, r in enumerate(node_rects)
        if 10 <= r.width <= 140 and 10 <= r.height <= 90
    ]
    seen_ov: set[tuple[int, ...]] = set()
    for i in range(len(ov_nodes)):
        _, a, pi = ov_nodes[i]
        for j in range(i + 1, len(ov_nodes)):
            _, b, pj = ov_nodes[j]
            if pi >= 0 and pi == pj:
                continue
            if abs(a.x0 - b.x0) < 1 and abs(a.x1 - b.x1) < 1 and abs(a.top - b.top) < 1 and abs(a.bottom - b.bottom) < 1:
                continue
            if abs(a.width - b.width) < 3 and abs(a.height - b.height) < 3 and abs(a.cx - b.cx) <= 5 and abs(a.cy - b.cy) <= 5:
                continue
            if _is_inside(a, b, margin=2.0) or _is_inside(b, a, margin=2.0):
                continue
            iou = _bbox_iou(a, b)
            ox, oy = _bbox_overlap(a, b)
            min_area = max(1.0, min(a.width * a.height, b.width * b.height))
            small_frac = (ox * oy) / min_area if (ox > 0 and oy > 0) else 0.0
            if iou < 0.05 and not (ox >= 2.5 and oy >= 2.5 and small_frac >= 0.08):
                continue
            key = (round(a.x0), round(a.top), round(a.x1), round(a.bottom), round(b.x0), round(b.top), round(b.x1), round(b.bottom))
            if key in seen_ov:
                continue
            seen_ov.add(key)
            issues.append(Issue(
                "ERROR", "node-overlap",
                f"Node overlap: rect[{a.x0:.0f},{a.top:.0f},{a.x1:.0f},{a.bottom:.0f}] vs rect[{b.x0:.0f},{b.top:.0f},{b.x1:.0f},{b.bottom:.0f}] IoU={iou:.3f} ({ox:.1f}x{oy:.1f}pt)",
                candidate=True,
            ))

    # --- 3.9 Check 6: node-outside-zone (ERROR/WARN, FP-safe) ---
    zrects = _collapse_rects(node_rects)
    if len(zrects) >= 3:
        tol, err_pt, eps = 2.5, 5.0, 0.5
        is_zone = []
        for i, outer in enumerate(zrects):
            if outer.label == "curve-path" or outer.width < 45.0 or outer.height < 30.0:
                is_zone.append(False)
                continue
            cnt = sum(
                1 for j, ch in enumerate(zrects)
                if i != j and (outer.x0 - eps < ch.cx < outer.x1 + eps and outer.top - eps < ch.cy < outer.bottom + eps)
            )
            is_zone.append(cnt >= 2)
        if any(is_zone):
            # --- 3.9a Sibling zone-overlap (HARD ERROR) ---
            zone_indices = [i for i, flag in enumerate(is_zone) if flag]
            seen_zov: set[tuple[int, int]] = set()
            for zi in range(len(zone_indices)):
                ia = zone_indices[zi]
                za = zrects[ia]
                for zj in range(zi + 1, len(zone_indices)):
                    ib = zone_indices[zj]
                    zb = zrects[ib]
                    if _is_inside(za, zb, margin=2.0) or _is_inside(zb, za, margin=2.0):
                        continue
                    ox, oy = _bbox_overlap(za, zb)
                    if ox > 4.0 and oy > 4.0:
                        if (ia, ib) in seen_zov:
                            continue
                        seen_zov.add((ia, ib))
                        la = _rect_text_label(za, words, is_zone_box=True)
                        lb = _rect_text_label(zb, words, is_zone_box=True)
                        issues.append(Issue(
                            "ERROR", "zone-overlap",
                            f'Sibling zones overlap: "{la}" and "{lb}" (overlap {ox:.1f}x{oy:.1f}pt); use positioning right=of / below=of with >=0.7cm corridor',
                        ))

            for j, ch in enumerate(zrects):
                if is_zone[j] or ch.label == "curve-path" or (ch.width < 6 and ch.height < 6):
                    continue
                enclosing = [
                    outer for i, outer in enumerate(zrects)
                    if is_zone[i] and i != j
                    and (
                        (outer.x0 - eps < ch.cx < outer.x1 + eps and outer.top - eps < ch.cy < outer.bottom + eps)
                        # Also match child chips straddling parent bottom/side borders by >50% of chip size
                        or (
                            outer.width * outer.height > ch.width * ch.height * 1.2
                            and outer.x0 + 2.0 <= ch.x0 and ch.x1 <= outer.x1 - 2.0
                            and ch.top <= outer.bottom - 3.0 and ch.bottom > outer.bottom + tol
                            and ch.top >= outer.top - tol
                        )
                        or (
                            outer.width * outer.height > ch.width * ch.height * 1.2
                            and outer.top + 2.0 <= ch.top and ch.bottom <= outer.bottom - 2.0
                            and (
                                (ch.x1 >= outer.x0 + 3.0 and ch.x0 < outer.x0 - tol and ch.x1 <= outer.x1 + tol)
                                or (ch.x0 <= outer.x1 - 3.0 and ch.x1 > outer.x1 + tol and ch.x0 >= outer.x0 - tol)
                            )
                        )
                    )
                ]
                if not enclosing:
                    continue
                # Check immediate (smallest) enclosing zone/card so inner chips crossing card borders are caught
                parent = min(enclosing, key=lambda r: r.width * r.height)
                largest_parent = max(enclosing, key=lambda r: r.width * r.height)

                # Skip narrow vertical activation bars passing cleanly through an inner fragment box (par/alt)
                if (
                    parent is not largest_parent
                    and ch.width <= 16.0
                    and ch.height >= ch.width * 4.0
                    and ch.top < parent.top - tol
                    and ch.bottom > parent.bottom + tol
                    and _is_inside(ch, largest_parent, margin=tol)
                ):
                    continue

                too_w = ch.width > parent.width - 2 * tol
                too_h = ch.height > parent.height - 2 * tol
                p_much_bigger = parent.width * parent.height > ch.width * ch.height * 1.2

                overs = []
                if ch.x0 < parent.x0 - tol:
                    if too_w or (p_much_bigger and (ch.cx > parent.x0 + 1.5 or (parent.top + 2.0 <= ch.top and ch.bottom <= parent.bottom - 2.0 and ch.x1 >= parent.x0 + 3.0))):
                        overs.append(("left", parent.x0 - ch.x0))
                if ch.x1 > parent.x1 + tol:
                    if too_w or (p_much_bigger and (ch.cx < parent.x1 - 1.5 or (parent.top + 2.0 <= ch.top and ch.bottom <= parent.bottom - 2.0 and ch.x0 <= parent.x1 - 3.0))):
                        overs.append(("right", ch.x1 - parent.x1))
                # Top edge: require center strictly inside top (>2.0pt) unless too_h, so top-edge zone_pills don't FP
                if ch.top < parent.top - tol:
                    if too_h or (p_much_bigger and ch.cy > parent.top + 2.0):
                        overs.append(("top", parent.top - ch.top))
                # Bottom edge: catch child chips crossing card/zone bottom without requiring ch.height > parent.height,
                # while ignoring tiny corner zone_pills of an adjacent lower zone grazing parent.bottom
                if ch.bottom > parent.bottom + tol:
                    is_adj_corner_pill = (
                        ch.height <= 14.0
                        and ch.width < parent.width * 0.25
                        and ch.cy >= parent.bottom - 2.0
                    )
                    bottom_straddle = (
                        parent.x0 + 2.0 <= ch.x0 and ch.x1 <= parent.x1 - 2.0
                        and ch.top <= parent.bottom - 3.0
                    )
                    if too_h or (p_much_bigger and not is_adj_corner_pill and (ch.cy < parent.bottom - 0.5 or bottom_straddle)):
                        overs.append(("bottom", ch.bottom - parent.bottom))

                if overs:
                    mx = max(v for _, v in overs)
                    lvl = "ERROR" if mx > err_pt else "WARN"
                    desc = ", ".join(f"{s} +{v:.1f}pt" for s, v in overs)
                    ch_lbl = _rect_text_label(ch, words, is_zone_box=False)
                    parent_lbl = _rect_text_label(parent, words, is_zone_box=True, exclude_rect=ch)
                    is_adj_pill = (ch.height <= 22.0 and ch.cy > parent.cy)
                    hint = (
                        "if this is an adjacent lower zone pill, increase vertical zone spacing >=0.7cm"
                        if is_adj_pill
                        else "include this child node in fit= or widen its enclosing zone"
                    )
                    issues.append(Issue(
                        lvl, "node-outside-zone",
                        f'Child node "{ch_lbl}" exceeds enclosing zone "{parent_lbl}" ({desc}; {hint})',
                    ))

    # --- 3.10 Check 7: line-crossing & accidental tilted connectors (WARN; relaxed under --geometry) ---
    if not geometry:
        long_segs = [
            s for s in segments
            if s.length() >= 18.0
            and not (
                (abs(s.y1 - s.y0) < 2.0 and _seg_is_rect_edge((s.y0 + s.y1) / 2, min(s.x0, s.x1), max(s.x0, s.x1), all_rects, True))
                or (abs(s.x1 - s.x0) < 2.0 and _seg_is_rect_edge((s.x0 + s.x1) / 2, min(s.y0, s.y1), max(s.y0, s.y1), all_rects, False))
            )
        ]
        crossings = 0
        for i in range(len(long_segs)):
            for j in range(i + 1, len(long_segs)):
                if long_segs[i].path_id != long_segs[j].path_id and _segments_intersect(long_segs[i], long_segs[j]):
                    crossings += 1
        if crossings > 0:
            issues.append(Issue("WARN", "line-crossing", f"Detected {crossings} non-border line crossing(s); check if avoidable"))

        # Accidental slightly-tilted open connector arrows & steep non-orthogonal open arrow stubs
        # (skip closed polygons, Bezier curves, and local micro-plot / chart containers)
        microplot_rects = [
            r for r in rects_filled
            if 16.0 <= r.width <= 135.0 and 10.0 <= r.height <= 95.0
        ]

        def _in_microplot(seg: Segment) -> bool:
            for r in microplot_rects:
                if (
                    r.x0 - 1.5 <= seg.x0 <= r.x1 + 1.5
                    and r.top - 1.5 <= seg.y0 <= r.bottom + 1.5
                    and r.x0 - 1.5 <= seg.x1 <= r.x1 + 1.5
                    and r.top - 1.5 <= seg.y1 <= r.bottom + 1.5
                ):
                    return True
            return False

        tilted_seen: set[tuple[int, int]] = set()
        for s in long_segs:
            if s.closed or s.is_curve or s.length() < 22.0:
                continue
            dx, dy = abs(s.x1 - s.x0), abs(s.y1 - s.y0)
            lo, hi = min(dx, dy), max(dx, dy)
            if lo >= 2.5 and hi > 0 and (lo / hi) < 0.25:
                key = (round((s.x0 + s.x1) / 20), round((s.y0 + s.y1) / 20))
                if key not in tilted_seen:
                    tilted_seen.add(key)
                    issues.append(Issue(
                        "WARN", "tilted-connector",
                        f"Suspected tilted connector: ({s.x0:.0f},{s.y0:.0f})->({s.x1:.0f},{s.y1:.0f}) dx={dx:.1f}pt dy={dy:.1f}pt; align nodes or use orthogonal L/Z routing",
                    ))

        for s in segments:
            if s.closed or s.is_curve or s.is_box_border or s.path_id in path_geo_closed:
                continue
            if s.path_id not in path_has_arrow or s.path_id not in path_has_orth:
                continue
            dx, dy = abs(s.x1 - s.x0), abs(s.y1 - s.y0)
            lo = min(dx, dy)
            if lo >= 3.0 and s.length() >= 8.0 and not _in_microplot(s):
                key = (round((s.x0 + s.x1) / 20), round((s.y0 + s.y1) / 20))
                if key not in tilted_seen:
                    tilted_seen.add(key)
                    issues.append(Issue(
                        "WARN", "tilted-connector",
                        f"Suspected slanted short connector: ({s.x0:.0f},{s.y0:.0f})->({s.x1:.0f},{s.y1:.0f}) dx={dx:.1f}pt dy={dy:.1f}pt; align anchors or use orthogonal |- / -| routing",
                    ))

    # Text colliding with box/zone border lines (catches labels sliced by vertical or horizontal borders,
    # while respecting opaque fill=white label boxes painted over earlier lines via cover_pid)
    border_clash_seen: set[str] = set()
    cjk_trail_punct = "：，。）】》、；"
    for w in words:
        if w.width < 10.0 or w.height < 5.0 or w.label in border_clash_seen:
            continue
        cover_pid = -1
        for r, rpid in zip(rects_filled, rects_filled_pids):
            if ((r.width < 220 and r.height < 110) or (r.height < 45 and r.width < 450)) and _is_inside(w, r, margin=1.5):
                if rpid > cover_pid:
                    cover_pid = rpid
        x_inset_l = 1.0
        x_inset_r = 2.5 if (w.label and w.label[-1] in cjk_trail_punct) else 1.0
        for s in segments:
            if s.path_id >= 0 and cover_pid > s.path_id:
                continue  # line is occluded underneath an opaque box holding the word
            if abs(s.x1 - s.x0) < 1.5 and s.length() >= max(20.0, w.height * 2.2):
                sx = (s.x0 + s.x1) / 2.0
                sy0, sy1 = min(s.y0, s.y1), max(s.y0, s.y1)
                if w.x0 + x_inset_l < sx < w.x1 - x_inset_r and sy0 < w.cy < sy1:
                    border_clash_seen.add(w.label)
                    issues.append(Issue(
                        "WARN", "text-border-clash",
                        f"Text clashes with vertical line/border: \"{w.label}\" cut by x={sx:.0f}; move label into clear space",
                    ))
                    break
            elif s.is_box_border and abs(s.y1 - s.y0) < 1.5 and s.length() >= max(28.0, w.width + 10.0):
                sy = (s.y0 + s.y1) / 2.0
                sx0, sx1 = min(s.x0, s.x1), max(s.x0, s.x1)
                if w.top + 1.8 < sy < w.bottom - 1.8 and sx0 < w.cx < sx1:
                    border_clash_seen.add(w.label)
                    issues.append(Issue(
                        "WARN", "text-border-clash",
                        f"Text clashes with horizontal border: \"{w.label}\" cut by y={sy:.0f}; move label into clear space",
                    ))
                    break

    # --- 3.11 Check 8: Box text fill ratio ceiling (T5a WARN) ---
    for lb in line_boxes:
        if lb.width < 12:
            continue
        best = None
        best_area = float("inf")
        for r in container_rects:
            if r.width > 180 or r.height > 90:
                continue
            # Skip stroke-less pure-white label masks (fill=white, inner sep=1.5pt over lines)
            if not r.has_stroke and r.is_white_fill and r.height < 22.0:
                continue
            if r.x0 <= lb.cx <= r.x1 and r.top <= lb.cy <= r.bottom:
                area = r.width * r.height
                if area < best_area:
                    best, best_area = r, area
        if best is not None and best.width > 0:
            ratio = lb.width / best.width
            if ratio > 0.92 and lb.x0 >= best.x0 - 2 and lb.x1 <= best.x1 + 2:
                issues.append(Issue(
                    "WARN", "text-tight-box",
                    f"Text fills box tightly ({ratio*100:.0f}%): \"{lb.label}\"; shorten text, wrap lines, or widen box slightly",
                ))

    meta = {
        "width_cm": round(page_w_cm, 2),
        "height_cm": round(page_h_cm, 2),
        "print_width_cm": round(print_width_cm, 2),
        "embedded_fonts": embedded_fonts,
        "cjk_font_sizes_pt": dict(sorted(cjk_sizes.items(), reverse=True)),
        "latin_font_sizes_pt": dict(sorted(latin_sizes.items(), reverse=True)),
        "effective_min_print_pt": eff_min_pt,
        "min_print_equiv_pt": eff_min_pt,
    }
    return issues, meta


def render_pdf_to_png(pdf_path: Path, png_path: Path, dpi: int = 250) -> None:
    try:
        import pymupdf
    except ImportError:
        import fitz as pymupdf  # type: ignore
    with pymupdf.open(str(pdf_path)) as doc:
        pix = doc[0].get_pixmap(dpi=dpi, alpha=False)
        pix.save(str(png_path))


# =====================================================================
# MODULE: core/image_diff.py
# =====================================================================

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


# =====================================================================
# MODULE: core/tikz_engine.py
# =====================================================================

COORD_RE = re.compile(r"(?<!\+)\((-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\)")
REL_OFFSET_RE = re.compile(r"\+\+?\s*\([^)]*\)")
FIT_VAL_RE = re.compile(r"\bfit\s*=\s*(?:\{([^}]*)\}|((?:\s*\([^)]*\))+))")
RAW_NUM_COORD_RE = re.compile(
    r"(?<!\+)\(\s*-?\d+(?:\.\d+)?\s*(?:cm|pt|mm|in|em|ex)?\s*,\s*-?\d+(?:\.\d+)?"
)
NODE_AT_RE = re.compile(
    r"\\node\b(?:\s*\[([^\]]*)\])?\s*(?:\(([^)]*)\)\s*)?(?:\[([^\]]*)\]\s*)?at\s*\((-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\)"
)
FILL_RECT_RE = re.compile(
    r"\\fill\s*\[([^\]]*)\]\s*\((-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\)\s*rectangle\s*\((-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\)"
)
TEXTTT_RE = re.compile(r"\\texttt\s*\{([^}]*)\}")


def _strip_comment(line: str) -> str:
    """Remove unescaped % comment from a LaTeX line."""
    out = []
    esc = False
    for ch in line:
        if ch == "%" and not esc:
            break
        esc = (ch == "\\") and not esc
        out.append(ch)
    return "".join(out)


def _join_logical_statements(raw_lines: list[str]) -> list[tuple[int, str]]:
    """Join multi-line TikZ commands ending in ';' while tracking start line numbers."""
    stmts: list[tuple[int, str]] = []
    buf: list[str] = []
    start_ln = 0
    for idx, raw in enumerate(raw_lines, 1):
        code = _strip_comment(raw).strip()
        if not code:
            continue
        if not buf:
            start_ln = idx
        buf.append(code)
        if code.endswith(";") or code.startswith("\\begin") or code.startswith("\\end") or code.startswith("\\usepackage") or code.startswith("\\usetikzlibrary"):
            stmts.append((start_ln, " ".join(buf)))
            buf = []
    if buf:
        stmts.append((start_ln, " ".join(buf)))
    return stmts


def lint_tex(filepath: Path) -> list[Issue]:
    content = filepath.read_text(encoding="utf-8", errors="replace")
    raw_lines = content.splitlines()
    code_lines = [_strip_comment(l) for l in raw_lines]
    full_code = "\n".join(code_lines)
    issues: list[Issue] = []

    # --- 2.1 Preamble & global hard traps ---
    if re.search(r"\\usepackage(?:\[[^\]]*\])?\{ucharclasses\}", full_code):
        issues.append(Issue("ERROR", "ucharclasses", "Disable ucharclasses (causes frequent Missing character errors in mixed CJK/Latin TikZ); use ctex + fontspec instead"))

    has_bending = bool(re.search(r"\\usetikzlibrary\{[^}]*\bbending\b[^}]*\}", full_code))
    has_curved_arrow = bool(re.search(
        r"\\draw\s*\[[^\]]*(?:arrow|residual|fan_stub|Stealth|->)[^\]]*\].*(?:bend\s+(?:left|right)|controls|rounded\s+corners|\|-|-\|)",
        full_code,
    ))
    if has_curved_arrow and not has_bending:
        issues.append(Issue("ERROR", "missing-bending", "Bent/curved arrow detected without \\usetikzlibrary{bending}; arrowheads will misalign"))

    # --- 2.2 Line-by-line hard checks ---
    scope_depth = 0
    bg_depth = 0
    in_tikz = False
    macro_abs_nodes = 0
    has_drop_shadow = False

    for ln, raw in enumerate(raw_lines, 1):
        line = _strip_comment(raw)
        if not line.strip():
            continue
        if "\\begin{tikzpicture}" in line:
            in_tikz = True
        elif "\\end{tikzpicture}" in line:
            in_tikz = False
        if "\\begin{scope}" in line:
            scope_depth += 1
        if "\\end{scope}" in line:
            scope_depth = max(0, scope_depth - 1)
        if "\\begin{pgfonlayer}" in line:
            bg_depth += 1
        if "\\end{pgfonlayer}" in line:
            bg_depth = max(0, bg_depth - 1)

        # CJK inside \texttt{...}
        for m in TEXTTT_RE.finditer(line):
            if CJK_RE.search(m.group(1)):
                issues.append(Issue("ERROR", "cjk-texttt", f"CJK inside \\texttt: '{m.group(1)[:20]}' triggers Missing character", line=ln))

        # Raw Stealth[scale=...]
        if re.search(r"Stealth\s*\[[^\]]*\bscale\s*=", line):
            issues.append(Issue("ERROR", "raw-stealth-scale", "Do not hand-write Stealth[scale=...]; use template canonical styles (arrow / arrow short / fan_stub)", line=ln))

        # Drop shadow advisory
        if "drop shadow" in line and not has_drop_shadow:
            has_drop_shadow = True
            issues.append(Issue("WARN", "drop-shadow", "drop shadow detected; modern publication style recommends shadow-free cards for visual clarity", line=ln))

        # Explicit coordinate micro-slope & direction reversal (outside scope/plot)
        # Skip TikZ relative offsets ++(dx,dy) / +(dx,dy) and calc offsets +(dx,dy)
        if scope_depth == 0 and "\\draw" in line and "plot" not in line and "controls" not in line and "rectangle" not in line:
            if not ("node" in line and "--" not in line):
                clean_chunks = REL_OFFSET_RE.sub(" __REL__ ", line).split("__REL__")
                for chunk in clean_chunks:
                    if "--" not in chunk:
                        continue
                    coords = [(float(m.group(1)), float(m.group(2))) for m in COORD_RE.finditer(chunk)]
                    if len(coords) >= 2:
                        for j in range(len(coords) - 1):
                            (x1, y1), (x2, y2) = coords[j], coords[j + 1]
                            dx, dy = abs(x1 - x2), abs(y1 - y2)
                            if dx > 0.05 and dy > 0.05 and not (dx > 2.0 and dy > 2.0):
                                issues.append(Issue(
                                    "ERROR", "micro-slope",
                                    f"Micro-slope segment: ({x1},{y1})->({x2},{y2}) dx={dx:.2f} dy={dy:.2f}; share x or y",
                                    line=ln,
                                ))
                    if len(coords) >= 3 and ("arrow" in line.lower() or "stealth" in line.lower() or "->" in line):
                        tx, ty = coords[-1]
                        for j in range(1, len(coords) - 1):
                            px, py = coords[j - 1]
                            mx, my = coords[j]
                            if abs(mx - px) < 0.05:
                                if (py < ty and my > ty + 0.1) or (py > ty and my < ty - 0.1):
                                    issues.append(Issue("ERROR", "direction", f"Direction reversal: intermediate y={my} overshoots target y={ty}", line=ln))
                            if abs(my - py) < 0.05:
                                if (px < tx and mx > tx + 0.1) or (px > tx and mx < tx - 0.1):
                                    issues.append(Issue("ERROR", "direction", f"Direction reversal: intermediate x={mx} overshoots target x={tx}", line=ln))

        # Count raw macro absolute coordinates outside scopes/background
        if in_tikz and scope_depth == 0 and bg_depth == 0 and "\\foreach" not in line:
            for m in NODE_AT_RE.finditer(line):
                x, y = float(m.group(4)), float(m.group(5))
                if not (abs(x) < 1e-6 and abs(y) < 1e-6):
                    macro_abs_nodes += 1

    if macro_abs_nodes >= 6:
        issues.append(Issue(
            "WARN", "absolute-coords",
            f"Found {macro_abs_nodes} macro absolute coordinates `\\node at (x,y)`; prefer by-construction positioning / matrix / fit",
        ))

    # --- 2.3 Statement-level checks (handles multi-line \node / \draw) ---
    for ln, stmt in _join_logical_statements(raw_lines):
        # CJK node with rotate= (exclude cylinder's `shape border rotate=90`, which rotates geometry, not text)
        if stmt.startswith("\\node") and re.search(r"(?<!shape border )\brotate\s*=", stmt) and CJK_RE.search(stmt):
            issues.append(Issue("ERROR", "cjk-rotate", "CJK \\node uses rotate=, which XeLaTeX renders as illegible blocks; keep CJK text horizontal", line=ln))

        # Raw numeric coordinates inside fit=... (crashes xelatex with extra } / PGF error)
        if "fit=" in stmt or "fit =" in stmt:
            for fm in FIT_VAL_RE.finditer(stmt):
                fit_val = fm.group(1) if fm.group(1) is not None else (fm.group(2) or "")
                mc = RAW_NUM_COORD_RE.search(fit_val)
                if mc:
                    issues.append(Issue(
                        "ERROR", "fit-raw-coord",
                        f"fit= contains raw numeric coordinate {mc.group(0)}...); fit= only accepts named nodes/coordinates — define \\coordinate (p) at (x,y); first, then fit=(p)",
                        line=ln,
                    ))

        # Straight single-segment \draw with rounded corners (causes ghost arcs)
        if stmt.startswith("\\draw") and "rounded corners" in stmt:
            # Must have at least 2 segments or |- / -| / rectangle / cycle / controls / to
            has_corner = (
                "|-" in stmt
                or "-|" in stmt
                or "rectangle" in stmt
                or "cycle" in stmt
                or "controls" in stmt
                or stmt.count("--") >= 2
            )
            if not has_corner and stmt.count("--") == 1:
                issues.append(Issue(
                    "ERROR", "straight-rounded-corners",
                    "Never add rounded corners to a single-segment `--` path (creates ghost endpoint arcs); remove rounded corners",
                    line=ln,
                ))

    # --- 2.4 Explicit-coord node collision / overflow (global scope only) ---
    nodes: list[tuple[str, float, float, float, float]] = []
    zones: list[tuple[float, float, float, float]] = []
    s_depth = 0
    for line in code_lines:
        if "\\begin{scope}" in line:
            s_depth += 1
            continue
        if "\\end{scope}" in line:
            s_depth = max(0, s_depth - 1)
            continue
        if s_depth > 0:
            continue
        for m in FILL_RECT_RE.finditer(line):
            x1, y1, x2, y2 = map(float, m.groups()[1:])
            zones.append((min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)))
        for m in NODE_AT_RE.finditer(line):
            opts = (m.group(1) or "") + " " + (m.group(3) or "")
            name = (m.group(2) or "").strip()
            x, y = float(m.group(4)), float(m.group(5))
            if not name:
                continue
            w = 2.8
            h = 0.9
            mw = re.search(r"minimum\s+width\s*=\s*(\d+(?:\.\d+)?)", opts)
            mh = re.search(r"minimum\s+height\s*=\s*(\d+(?:\.\d+)?)", opts)
            tw = re.search(r"text\s+width\s*=\s*(\d+(?:\.\d+)?)", opts)
            if mw:
                w = float(mw.group(1))
            if tw:
                w = max(w, float(tw.group(1)) + 0.5)
            if mh:
                h = float(mh.group(1))
            nodes.append((name, x, y, w, h))

    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            n1, x1, y1, w1, h1 = nodes[i]
            n2, x2, y2, w2, h2 = nodes[j]
            if abs(x1 - x2) < 0.01 and abs(y1 - y2) < 0.01:
                continue
            if (x1 - w1 / 2 - 0.15 < x2 + w2 / 2 and x1 + w1 / 2 + 0.15 > x2 - w2 / 2 and
                    y1 - h1 / 2 - 0.15 < y2 + h2 / 2 and y1 + h1 / 2 + 0.15 > y2 - h2 / 2):
                issues.append(Issue("WARN", "collision", f"Estimated node collision: '{n1}' and '{n2}' are too close"))

    return issues


def compile_xelatex(tex_path: Path, timeout: int = 180) -> tuple[bool, list[Issue]]:
    issues: list[Issue] = []
    if not shutil.which("xelatex"):
        return False, [Issue("ERROR", "compile-error", "xelatex not found; install TeX Live (macOS/Linux) or MiKTeX (Windows)")]

    workdir = tex_path.parent.resolve()
    pdf_path = workdir / f"{tex_path.stem}.pdf"
    log_path = workdir / f"{tex_path.stem}.log"
    if pdf_path.exists():
        try:
            pdf_path.unlink()
        except OSError:
            pass

    proc = subprocess.run(
        ["xelatex", "-interaction=nonstopmode", "-halt-on-error", tex_path.name],
        cwd=str(workdir),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )

    combined = (proc.stdout or "") + "\n" + (proc.stderr or "")
    log_text = log_path.read_text(encoding="utf-8", errors="replace") if log_path.exists() else ""

    # Catch silent Windows MiKTeX dvipdfmx fatal (e.g. variable fonts) where xelatex still exits 0
    if "dvipdfmx:fatal" in combined.lower() or "no output pdf file written" in combined.lower():
        fatal_lines = [l.strip() for l in combined.splitlines() if "fatal" in l.lower() or "error" in l.lower()]
        issues.append(Issue("ERROR", "compile-error", f"PDF driver fatal error: {'; '.join(fatal_lines[-3:])}"))
        return False, issues

    if proc.returncode != 0 or not pdf_path.exists() or pdf_path.stat().st_size < 100:
        diag_text = log_text if (log_text and "!" in log_text) else (combined or log_text)
        src_lines = diag_text.splitlines()
        err_entries: list[str] = []
        first_line = 0
        loc_re = re.compile(r"^l\.(\d+)\b(.*)$")
        for idx, raw_l in enumerate(src_lines):
            s = raw_l.strip()
            if not s.startswith("!"):
                continue
            loc_str = ""
            for k in range(idx + 1, min(len(src_lines), idx + 15)):
                nxt = src_lines[k].strip()
                if nxt.startswith("!"):
                    break
                m_loc = loc_re.match(nxt)
                if m_loc:
                    if not first_line:
                        first_line = int(m_loc.group(1))
                    loc_str = nxt
                    break
            entry = f"{s} ({loc_str})" if loc_str else s
            err_entries.append(entry)
            if len(err_entries) >= 3:
                break
        detail = "; ".join(err_entries) if err_entries else f"exit={proc.returncode}"
        issues.append(Issue("ERROR", "compile-error", f"xelatex compilation failed: {detail}", line=first_line))
        return False, issues

    missing = [l.strip() for l in log_text.splitlines() if "Missing character" in l]
    if missing:
        sample = "; ".join(missing[:3])
        issues.append(Issue("ERROR", "missing-char", f"Detected {len(missing)} Missing character warning(s): {sample}"))

    return True, issues


def cmd_lint(args: argparse.Namespace) -> int:
    tex = Path(args.file)
    if not tex.exists():
        print(f"ERROR: file not found: {tex}", file=sys.stderr)
        return 2
    issues = lint_tex(tex)
    return _format_report(str(tex), issues, {}, None, args.json, verbose=args.verbose)


def cmd_check(args: argparse.Namespace) -> int:
    pdf = Path(args.file)
    if not pdf.exists():
        print(f"ERROR: file not found: {pdf}", file=sys.stderr)
        return 2
    issues, meta = check_pdf(
        pdf,
        print_width_cm=args.print_width,
        min_print_pt=args.min_print_pt,
        geometry=getattr(args, "geometry", False),
    )
    return _format_report(str(pdf), issues, meta, None, args.json, verbose=args.verbose)


def cmd_build(args: argparse.Namespace) -> int:
    tex = Path(args.file).resolve()
    if not tex.exists():
        print(f"ERROR: file not found: {tex}", file=sys.stderr)
        return 2

    all_issues = lint_tex(tex)
    ok, comp_issues = compile_xelatex(tex)
    all_issues.extend(comp_issues)

    meta: dict[str, Any] = {}
    png_out: Path | None = None
    pdf_path = tex.with_suffix(".pdf")

    if ok and pdf_path.exists():
        pdf_issues, meta = check_pdf(
            pdf_path,
            print_width_cm=args.print_width,
            min_print_pt=args.min_print_pt,
            geometry=getattr(args, "geometry", False),
        )
        all_issues.extend(pdf_issues)
        if not args.no_render:
            png_out = Path(args.out).resolve() if args.out else tex.with_suffix(".png")
            render_pdf_to_png(pdf_path, png_out, dpi=args.dpi)

    if args.clean or getattr(args, "clean_pdf", False):
        clean_exts = (".aux", ".log", ".out", ".fls", ".fdb_latexmk", ".pdf") if getattr(args, "clean_pdf", False) else (".aux", ".log", ".out", ".fls", ".fdb_latexmk")
        for ext in clean_exts:
            tmp_f = tex.with_suffix(ext)
            if tmp_f.exists():
                try:
                    tmp_f.unlink()
                except OSError:
                    pass

    return _format_report(tex.name, all_issues, meta, png_out, args.json, verbose=args.verbose)


# =====================================================================
# MODULE: core/drawio_engine.py
# =====================================================================

_INLINE_FONT_SIZE_RE = re.compile(r"font-size\s*:\s*(\d+(?:\.\d+)?)\s*(px|pt)?", re.IGNORECASE)
_HTML_TAG_RE = re.compile(r"<[^>]+>")


def _parse_drawio_style(style_str: str) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for part in style_str.split(";"):
        part = part.strip()
        if not part:
            continue
        if "=" in part:
            k, v = part.split("=", 1)
            out[k.strip()] = v.strip()
        else:
            out[part] = True
    return out


def _strip_html_text(val: str) -> str:
    if not val:
        return ""
    return html_lib.unescape(_HTML_TAG_RE.sub(" ", val)).strip()


def _extract_drawio_font_sizes(style: dict[str, Any], value: str) -> list[float]:
    sizes: list[float] = []
    if "fontSize" in style:
        try:
            sz = float(style["fontSize"])
            if sz > 0:
                sizes.append(sz)
        except (TypeError, ValueError):
            pass
    for m in _INLINE_FONT_SIZE_RE.finditer(value or ""):
        try:
            sz = float(m.group(1))
            unit = (m.group(2) or "px").lower()
            if unit == "pt":
                sz = round(sz * 1.3333, 2)
            if sz > 0:
                sizes.append(sz)
        except ValueError:
            pass
    return sizes


def _decode_diagram_model(diag: ET.Element) -> ET.Element | None:
    """Return <mxGraphModel> from either uncompressed XML or draw.io default base64+deflate compressed XML."""
    m = diag.find("mxGraphModel")
    if m is not None:
        return m
    raw = (diag.text or "").strip()
    if not raw:
        return None
    try:
        compressed = base64.b64decode(raw)
        try:
            xml_bytes = zlib.decompress(compressed, -15)
        except zlib.error:
            xml_bytes = zlib.decompress(compressed)
        xml_str = urllib.parse.unquote(xml_bytes.decode("utf-8"))
        parsed = ET.fromstring(xml_str)
        return parsed if parsed.tag == "mxGraphModel" else parsed.find(".//mxGraphModel")
    except Exception:
        return None


def check_drawio(drawio_path: Path) -> tuple[list[Issue], dict[str, Any]]:
    """Zero-dependency stdlib XML checker for .drawio files (supports both uncompressed and compressed XML).

    Checks:
      1. XML well-formedness
      2. Missing / duplicate mxCell IDs
      3. Broken parent / edge source & target references
      4. 3-layer Z-order (background containers < edges < foreground vertices)
      5. Sibling / foreground bounding-box overlaps & child-box containment
      6. Typography floor (drawio-tiny-font: fontSize < 12px or ratio < 0.0095)
      7. CJK vertical orientation safety (drawio-bad-vertical: horizontal=0 / rotation on CJK)
    """
    issues: list[Issue] = []
    try:
        tree = ET.parse(str(drawio_path))
    except ET.ParseError as e:
        ln = e.position[0] if getattr(e, "position", None) else 0
        issues.append(Issue("ERROR", "drawio-xml-error", f"XML parse error: {e}", line=ln))
        return issues, {}
    except OSError as e:
        issues.append(Issue("ERROR", "drawio-xml-error", f"Cannot read file: {e}"))
        return issues, {}

    root_el = tree.getroot()
    models: list[tuple[str, ET.Element]] = []
    if root_el.tag == "mxGraphModel":
        models.append(("", root_el))
    else:
        diagrams = root_el.findall(".//diagram")
        if diagrams:
            for d_idx, diag in enumerate(diagrams):
                d_name = diag.get("name") or diag.get("id") or f"diagram-{d_idx + 1}"
                m = _decode_diagram_model(diag)
                if m is None:
                    issues.append(Issue(
                        "ERROR", "drawio-empty-graph",
                        f"Page '{d_name}' lacks a valid <mxGraphModel> (corrupted or unsupported draw.io XML)",
                    ))
                else:
                    models.append((d_name, m))
        else:
            for m in root_el.findall(".//mxGraphModel"):
                models.append(("", m))

    if not models:
        if not issues:
            issues.append(Issue("ERROR", "drawio-empty-graph", "No <mxGraphModel> found; not a valid draw.io XML file"))
        return issues, {}

    total_cells = 0
    total_verts = 0
    total_edges = 0
    total_bgs = 0
    page_w = models[0][1].get("pageWidth") or models[0][1].get("dx") or ""
    page_h = models[0][1].get("pageHeight") or models[0][1].get("dy") or ""
    global_min_font: float | None = None
    global_min_ratio: float | None = None

    multi = len(models) > 1
    for d_name, model in models:
        prefix = f"[{d_name}] " if (multi and d_name) else ""
        graph_root = model.find("root")
        if graph_root is None:
            issues.append(Issue("ERROR", "drawio-empty-graph", f"{prefix}<mxGraphModel> is missing <root>"))
            continue

        # Collect cells in XML document order (supports both <mxCell> and <object>/<UserObject> wrappers)
        cell_records: list[dict[str, Any]] = []
        for el in list(graph_root):
            if el.tag == "mxCell":
                cell_records.append({
                    "id": el.get("id"),
                    "parent": el.get("parent"),
                    "value": el.get("value", ""),
                    "style_str": el.get("style", ""),
                    "vertex": el.get("vertex") == "1",
                    "edge": el.get("edge") == "1",
                    "source": el.get("source"),
                    "target": el.get("target"),
                    "geom": el.find("mxGeometry"),
                })
            elif el.tag in ("object", "UserObject"):
                inner = el.find("mxCell")
                if inner is not None:
                    cell_records.append({
                        "id": el.get("id") or inner.get("id"),
                        "parent": inner.get("parent"),
                        "value": el.get("label", inner.get("value", "")),
                        "style_str": inner.get("style", ""),
                        "vertex": inner.get("vertex") == "1",
                        "edge": inner.get("edge") == "1",
                        "source": inner.get("source"),
                        "target": inner.get("target"),
                        "geom": inner.find("mxGeometry"),
                    })

        if not cell_records:
            issues.append(Issue("ERROR", "drawio-empty-graph", f"{prefix}<root> contains no <mxCell> elements"))
            continue

        total_cells += len(cell_records)

        # 1. Missing / Duplicate IDs
        seen_ids: set[str] = set()
        dup_ids: set[str] = set()
        cell_map: dict[str, dict[str, Any]] = {}
        cell_idx: dict[str, int] = {}
        for idx, rec in enumerate(cell_records):
            cid = rec["id"]
            if not cid:
                issues.append(Issue("ERROR", "drawio-missing-id", f"{prefix}mxCell #{idx} is missing an id attribute"))
                continue
            if cid in seen_ids:
                if cid not in dup_ids:
                    dup_ids.add(cid)
                    issues.append(Issue("ERROR", "drawio-duplicate-id", f"{prefix}Duplicate mxCell id: '{cid}'"))
            else:
                seen_ids.add(cid)
                cell_map[cid] = rec
                cell_idx[cid] = idx

        # 2. Broken parent & edge source/target refs
        edge_indices: list[int] = []
        for idx, rec in enumerate(cell_records):
            cid = rec["id"] or f"#{idx}"
            parent = rec["parent"]
            if cid != "0" and parent is not None and parent not in cell_map:
                issues.append(Issue("ERROR", "drawio-broken-parent", f"{prefix}Cell '{cid}' references non-existent parent='{parent}'"))

            if rec["edge"]:
                edge_indices.append(idx)
                src, tgt = rec["source"], rec["target"]
                geom = rec["geom"]
                has_src_pt = geom is not None and geom.find("mxPoint[@as='sourcePoint']") is not None
                has_tgt_pt = geom is not None and geom.find("mxPoint[@as='targetPoint']") is not None
                if src is not None:
                    if src not in cell_map:
                        issues.append(Issue("ERROR", "drawio-broken-edge", f"{prefix}Edge '{cid}' references non-existent source='{src}'"))
                elif not has_src_pt:
                    issues.append(Issue("ERROR", "drawio-broken-edge", f"{prefix}Edge '{cid}' is missing source reference or sourcePoint"))
                if tgt is not None:
                    if tgt not in cell_map:
                        issues.append(Issue("ERROR", "drawio-broken-edge", f"{prefix}Edge '{cid}' references non-existent target='{tgt}'"))
                elif not has_tgt_pt:
                    issues.append(Issue("ERROR", "drawio-broken-edge", f"{prefix}Edge '{cid}' is missing target reference or targetPoint"))

        total_edges += len(edge_indices)

        # Build vertex geometry & absolute bounding boxes
        verts: dict[str, dict[str, Any]] = {}
        for idx, rec in enumerate(cell_records):
            cid = rec["id"]
            if not cid or not rec["vertex"] or rec["geom"] is None:
                continue
            g = rec["geom"]
            try:
                x = float(g.get("x", 0) or 0)
                y = float(g.get("y", 0) or 0)
                w = float(g.get("width", 0) or 0)
                h = float(g.get("height", 0) or 0)
            except ValueError:
                continue
            verts[cid] = {
                "idx": idx,
                "parent": rec["parent"],
                "x": x,
                "y": y,
                "w": w,
                "h": h,
                "value": rec["value"] or "",
                "style": _parse_drawio_style(rec["style_str"]),
            }

        total_verts += len(verts)

        def _abs_bbox(vid: str) -> tuple[float, float, float, float]:
            v = verts[vid]
            ax, ay = v["x"], v["y"]
            p = v["parent"]
            visited = {vid}
            while p in verts and p not in visited:
                visited.add(p)
                ax += verts[p]["x"]
                ay += verts[p]["y"]
                p = verts[p]["parent"]
            w, h = v["w"], v["h"]
            rot_raw = v["style"].get("rotation")
            if rot_raw is not None:
                try:
                    rot_deg = float(rot_raw)
                    if abs(rot_deg % 360.0) > 0.01:
                        rad = math.radians(rot_deg)
                        cos_a, sin_a = abs(math.cos(rad)), abs(math.sin(rad))
                        rw = w * cos_a + h * sin_a
                        rh = w * sin_a + h * cos_a
                        cx, cy = ax + w / 2.0, ay + h / 2.0
                        return (cx - rw / 2.0, cy - rh / 2.0, cx + rw / 2.0, cy + rh / 2.0)
                except ValueError:
                    pass
            return (ax, ay, ax + w, ay + h)

        def _is_ancestor(anc: str, node: str) -> bool:
            p = verts[node]["parent"]
            visited = {node}
            while p in verts and p not in visited:
                if p == anc:
                    return True
                visited.add(p)
                p = verts[p]["parent"]
            return False

        bboxes = {vid: _abs_bbox(vid) for vid in verts}

        def _contains(outer: tuple[float, float, float, float], inner: tuple[float, float, float, float], tol: float = 0.5) -> bool:
            return (
                inner[0] >= outer[0] - tol
                and inner[1] >= outer[1] - tol
                and inner[2] <= outer[2] + tol
                and inner[3] <= outer[3] + tol
            )

        def _overlap_dims(b1: tuple[float, float, float, float], b2: tuple[float, float, float, float]) -> tuple[float, float]:
            return min(b1[2], b2[2]) - max(b1[0], b2[0]), min(b1[3], b2[3]) - max(b1[1], b2[1])

        # Classify invisible anchor dots & background containers
        anchor_ids: set[str] = set()
        for vid, v in verts.items():
            st = v["style"]
            if (
                v["w"] <= 6.0 and v["h"] <= 6.0
                and st.get("fillColor") == "none"
                and st.get("strokeColor") == "none"
                and not v["value"].strip()
            ):
                anchor_ids.add(vid)

        bg_ids: set[str] = set()
        for vid, v in verts.items():
            if vid in anchor_ids or v["parent"] in verts:
                continue
            vl = vid.lower()
            st = v["style"]
            if vl.endswith("_bg") or "_bg_" in vl or vl.startswith("bg_") or "background" in vl:
                bg_ids.add(vid)
                continue
            if (not v["value"].strip() or st.get("dashed") == "1" or "swimlane" in st or "group" in st):
                vb = bboxes[vid]
                enclosed = sum(
                    1 for other in verts
                    if other != vid and other not in anchor_ids
                    and not _is_ancestor(vid, other)
                    and _contains(vb, bboxes[other], tol=1.0)
                    and (bboxes[other][2] - bboxes[other][0]) * (bboxes[other][3] - bboxes[other][1]) < v["w"] * v["h"] * 0.95
                )
                if enclosed >= 2:
                    bg_ids.add(vid)

        total_bgs += len(bg_ids)

        # 3. Z-order check: backgrounds < edges < foreground vertices
        if edge_indices:
            first_edge, last_edge = min(edge_indices), max(edge_indices)
            for vid in sorted(bg_ids, key=lambda k: verts[k]["idx"]):
                vidx = verts[vid]["idx"]
                if vidx > first_edge:
                    issues.append(Issue(
                        "ERROR", "drawio-zorder",
                        f"{prefix}Z-order violation: background container '{vid}' (idx={vidx}) appears after edges (first_edge={first_edge}); move before edges",
                    ))
            fg_ids_ordered = [vid for vid in verts if vid not in bg_ids and vid not in anchor_ids]
            fg_ids_ordered.sort(key=lambda k: verts[k]["idx"])
            for vid in fg_ids_ordered:
                vidx = verts[vid]["idx"]
                if vidx < last_edge:
                    issues.append(Issue(
                        "ERROR", "drawio-zorder",
                        f"{prefix}Z-order violation: foreground vertex '{vid}' (idx={vidx}) appears before edges (last_edge={last_edge}); move after edges",
                    ))

        # 4. Sibling & foreground bounding-box overlaps
        tol = 0.5
        bg_list = sorted(bg_ids)
        for i in range(len(bg_list)):
            for j in range(i + 1, len(bg_list)):
                a, b = bg_list[i], bg_list[j]
                if verts[a]["parent"] != verts[b]["parent"]:
                    continue
                ba, bb = bboxes[a], bboxes[b]
                ox, oy = _overlap_dims(ba, bb)
                if ox > tol and oy > tol:
                    # Allow cleanly nested outer/inner background containers
                    if _contains(ba, bb, tol=1.0) or _contains(bb, ba, tol=1.0):
                        continue
                    issues.append(Issue(
                        "ERROR", "drawio-overlap",
                        f"{prefix}Background containers overlap: '{a}' and '{b}' (overlap {ox:.1f}x{oy:.1f}px)",
                    ))

        fg_list = sorted(vid for vid in verts if vid not in bg_ids and vid not in anchor_ids)
        for i in range(len(fg_list)):
            for j in range(i + 1, len(fg_list)):
                a, b = fg_list[i], fg_list[j]
                if _is_ancestor(a, b) or _is_ancestor(b, a):
                    continue
                ba, bb = bboxes[a], bboxes[b]
                if verts[a]["w"] <= 0 or verts[a]["h"] <= 0 or verts[b]["w"] <= 0 or verts[b]["h"] <= 0:
                    continue
                ox, oy = _overlap_dims(ba, bb)
                if ox > tol and oy > tol:
                    # Allow transparent decorative frame enclosing another element
                    a_frame = verts[a]["style"].get("fillColor") == "none" and not verts[a]["value"].strip() and _contains(ba, bb, tol=1.0)
                    b_frame = verts[b]["style"].get("fillColor") == "none" and not verts[b]["value"].strip() and _contains(bb, ba, tol=1.0)
                    if a_frame or b_frame:
                        continue
                    issues.append(Issue(
                        "ERROR", "drawio-overlap",
                        f"{prefix}Foreground/sibling vertices overlap: '{a}' and '{b}' (overlap {ox:.1f}x{oy:.1f}px)",
                    ))

        # 5. Child containment (parent-child vertices)
        for vid, v in verts.items():
            pid = v["parent"]
            if pid in verts and vid not in anchor_ids:
                cb, pb = bboxes[vid], bboxes[pid]
                if cb[0] < pb[0] - tol or cb[1] < pb[1] - tol or cb[2] > pb[2] + tol or cb[3] > pb[3] + tol:
                    issues.append(Issue(
                        "ERROR", "drawio-child-overflow",
                        f"{prefix}Child vertex overflows parent: '{vid}' exceeds bounds of parent '{pid}'",
                    ))

        # 6 & 7. Typography floor (drawio-tiny-font) & CJK vertical safety (drawio-bad-vertical)
        try:
            declared_w = float(model.get("pageWidth") or model.get("dx") or 0)
        except ValueError:
            declared_w = 0.0
        content_max_x = max((bb[2] for bb in bboxes.values()), default=0.0)
        canvas_w = max(declared_w, content_max_x) if declared_w > 0 else content_max_x

        for idx, rec in enumerate(cell_records):
            cid = rec["id"] or f"#{idx}"
            raw_val = rec["value"] or ""
            plain_txt = _strip_html_text(raw_val)
            if not plain_txt:
                continue
            st = _parse_drawio_style(rec["style_str"])

            # 6. Tiny font / micro font-to-canvas ratio check
            explicit_sizes = _extract_drawio_font_sizes(st, raw_val)
            if explicit_sizes:
                min_sz = min(explicit_sizes)
                ratio = (min_sz / canvas_w) if canvas_w > 0 else 1.0
                if global_min_font is None or min_sz < global_min_font:
                    global_min_font = min_sz
                if canvas_w > 0 and (global_min_ratio is None or ratio < global_min_ratio):
                    global_min_ratio = ratio
                if min_sz < 12.0 or (canvas_w > 0 and ratio < 0.0095):
                    reasons: list[str] = []
                    if min_sz < 12.0:
                        reasons.append(f"fontSize={min_sz:g}px < 12px")
                    if canvas_w > 0 and ratio < 0.0095:
                        reasons.append(f"font/canvas_w={min_sz:g}/{canvas_w:.0f}={ratio:.4f} < 0.0095")
                    issues.append(Issue(
                        "WARN", "drawio-tiny-font",
                        f"{prefix}Font too small: cell '{cid}' ({'; '.join(reasons)}); keep canvas width <=1280px and body font >=12px",
                    ))

            # 7. CJK bad vertical orientation check (horizontal=0 / rotation=-90 etc.)
            if CJK_RE.search(plain_txt):
                if st.get("horizontal") == "0":
                    issues.append(Issue(
                        "ERROR", "drawio-bad-vertical",
                        f"{prefix}Disallowed horizontal=0 on CJK cell '{cid}' (rotates CJK sideways bottom-to-top); use html=1; with per-character <br> for upright vertical text",
                    ))
                if "rotation" in st:
                    try:
                        rot = float(st["rotation"])
                        norm_rot = rot % 360.0
                        if 1.0 < norm_rot < 359.0:
                            issues.append(Issue(
                                "ERROR", "drawio-bad-vertical",
                                f"{prefix}Disallowed rotation={st['rotation']} on CJK cell '{cid}' (tilts/inverts CJK); use html=1; with per-character <br> for upright vertical text",
                            ))
                    except ValueError:
                        pass

    meta: dict[str, Any] = {
        "cells": total_cells,
        "vertices": total_verts,
        "edges": total_edges,
        "backgrounds": total_bgs,
        "page_width": page_w,
        "page_height": page_h,
    }
    if global_min_font is not None:
        meta["min_font_px"] = global_min_font
    if global_min_ratio is not None:
        meta["min_font_ratio"] = round(global_min_ratio, 4)
    return issues, meta


def _drawio_to_html(drawio_path: Path) -> tuple[str, int, int]:
    """Convert an uncompressed or compressed .drawio XML file into a crisp standalone HTML+SVG document."""
    tree = ET.parse(str(drawio_path))
    root_el = tree.getroot()
    model = root_el if root_el.tag == "mxGraphModel" else root_el.find(".//mxGraphModel")
    if model is None:
        first_diag = root_el.find(".//diagram")
        if first_diag is not None:
            model = _decode_diagram_model(first_diag)
    if model is None:
        raise ValueError("Valid <mxGraphModel> element not found")
    graph_root = model.find("root")
    if graph_root is None:
        raise ValueError("<mxGraphModel> is missing <root>")

    model_shadow = model.get("shadow") == "1"

    # Collect cells in XML document order
    cells: list[dict[str, Any]] = []
    for el in list(graph_root):
        if el.tag == "mxCell":
            cells.append({
                "id": el.get("id") or "",
                "parent": el.get("parent") or "",
                "value": el.get("value", ""),
                "style": _parse_drawio_style(el.get("style", "")),
                "vertex": el.get("vertex") == "1",
                "edge": el.get("edge") == "1",
                "source": el.get("source"),
                "target": el.get("target"),
                "geom": el.find("mxGeometry"),
            })
        elif el.tag in ("object", "UserObject"):
            inner = el.find("mxCell")
            if inner is not None:
                cells.append({
                    "id": el.get("id") or inner.get("id") or "",
                    "parent": inner.get("parent") or "",
                    "value": el.get("label", inner.get("value", "")),
                    "style": _parse_drawio_style(inner.get("style", "")),
                    "vertex": inner.get("vertex") == "1",
                    "edge": inner.get("edge") == "1",
                    "source": inner.get("source"),
                    "target": inner.get("target"),
                    "geom": inner.find("mxGeometry"),
                })

    # Resolve vertex geometry & absolute coordinates
    verts: dict[str, dict[str, Any]] = {}
    for c in cells:
        if not c["vertex"] or c["geom"] is None or not c["id"]:
            continue
        g = c["geom"]
        if g.get("relative") == "1":
            continue
        try:
            x = float(g.get("x", 0) or 0)
            y = float(g.get("y", 0) or 0)
            w = float(g.get("width", 0) or 0)
            h = float(g.get("height", 0) or 0)
        except ValueError:
            continue
        verts[c["id"]] = {"parent": c["parent"], "x": x, "y": y, "w": w, "h": h}

    abs_boxes: dict[str, tuple[float, float, float, float]] = {}
    for vid in verts:
        ax, ay = verts[vid]["x"], verts[vid]["y"]
        p = verts[vid]["parent"]
        seen = {vid}
        while p in verts and p not in seen:
            seen.add(p)
            ax += verts[p]["x"]
            ay += verts[p]["y"]
            p = verts[p]["parent"]
        abs_boxes[vid] = (ax, ay, verts[vid]["w"], verts[vid]["h"])

    # Determine canvas dimensions
    try:
        pw = float(model.get("pageWidth") or 0)
        ph = float(model.get("pageHeight") or 0)
    except ValueError:
        pw, ph = 0.0, 0.0

    max_x, max_y = pw, ph
    for ax, ay, w, h in abs_boxes.values():
        max_x = max(max_x, ax + w + 20.0)
        max_y = max(max_y, ay + h + 20.0)
    for c in cells:
        if c["edge"] and c["geom"] is not None:
            for pt in c["geom"].findall(".//mxPoint"):
                try:
                    max_x = max(max_x, float(pt.get("x", 0) or 0) + 20.0)
                    max_y = max(max_y, float(pt.get("y", 0) or 0) + 20.0)
                except ValueError:
                    pass

    canvas_w = int(math.ceil(pw if pw >= max_x - 20.0 and pw > 0 else max(max_x, 400.0)))
    canvas_h = int(math.ceil(ph if ph >= max_y - 20.0 and ph > 0 else max(max_y, 300.0)))

    defs_parts: list[str] = [
        '<filter id="dio-shadow" x="-12%" y="-12%" width="128%" height="132%">'
        '<feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#0F172A" flood-opacity="0.16"/>'
        '</filter>'
    ]
    marker_cache: dict[tuple[str, str, bool, float, float], str] = {}
    svg_elements: list[str] = []

    def _safe_id(raw: str) -> str:
        return re.sub(r"[^a-zA-Z0-9_-]", "_", raw) or "cell"

    def _ensure_marker(arrow: str, color: str, filled: bool, size: float, sw: float) -> tuple[str, float]:
        key = (arrow, color, filled, round(size, 1), round(sw, 1))
        length = max(size * 1.45, sw * 4.4, 7.5)
        half_w = max(size * 0.72, sw * 2.3, 4.2)
        h_box = half_w * 2.0
        trim = 0.0 if arrow in ("open", "openThin", "oval") else length * 0.28
        if key in marker_cache:
            return marker_cache[key], trim
        mid = f"mk_{len(marker_cache) + 1}"
        marker_cache[key] = mid
        fill_attr = color if filled else "#FFFFFF"
        if arrow == "open" or arrow == "openThin":
            body = (
                f'<path d="M 1,1 L {length - 1:.2f},{half_w:.2f} L 1,{h_box - 1:.2f}" '
                f'fill="none" stroke="{color}" stroke-width="{max(sw, 1.3):.2f}" stroke-linecap="round" stroke-linejoin="round"/>'
            )
            ref_x = length - 1.0
        elif arrow == "oval":
            r = max(size * 0.45, 3.0)
            body = f'<circle cx="{r:.2f}" cy="{r:.2f}" r="{r - 0.5:.2f}" fill="{fill_attr}" stroke="{color}" stroke-width="1"/>'
            length, h_box, half_w, ref_x = r * 2.0, r * 2.0, r, r
        elif arrow == "diamond" or arrow == "diamondThin":
            body = (
                f'<polygon points="0,{half_w:.2f} {length/2:.2f},0 {length:.2f},{half_w:.2f} {length/2:.2f},{h_box:.2f}" '
                f'fill="{fill_attr}" stroke="{color}" stroke-width="1"/>'
            )
            ref_x = length - trim
        elif arrow == "classic" or arrow == "classicThin":
            notch = length * 0.26
            body = (
                f'<polygon points="0,0 {length:.2f},{half_w:.2f} 0,{h_box:.2f} {notch:.2f},{half_w:.2f}" '
                f'fill="{fill_attr}" stroke="{color}" stroke-width="0.5" stroke-linejoin="round"/>'
            )
            ref_x = length - trim
        else:  # block / blockThin / default
            body = (
                f'<polygon points="0,0 {length:.2f},{half_w:.2f} 0,{h_box:.2f}" '
                f'fill="{fill_attr}" stroke="{color}" stroke-width="0.5" stroke-linejoin="round"/>'
            )
            ref_x = length - trim
        defs_parts.append(
            f'<marker id="{mid}" markerWidth="{length:.2f}" markerHeight="{h_box:.2f}" '
            f'refX="{ref_x:.2f}" refY="{half_w:.2f}" orient="auto-start-reverse" markerUnits="userSpaceOnUse">'
            f'{body}</marker>'
        )
        return mid, trim

    def _font_stack(st: dict[str, Any]) -> str:
        base = "'PingFang SC', 'Source Han Sans SC', 'Noto Sans CJK SC', 'Microsoft YaHei', 'Helvetica Neue', Arial, sans-serif"
        ff = st.get("fontFamily")
        if ff and isinstance(ff, str) and ff.lower() not in ("default", "none"):
            if ff.lower() in ("helvetica", "helvetica neue"):
                return f"'Helvetica Neue', Helvetica, Arial, {base}"
            q = f"'{ff}'" if (" " in ff and "'" not in ff) else ff
            return f"{q}, {base}"
        return base

    def _render_label_fo(ax: float, ay: float, w: float, h: float, val: str, st: dict[str, Any]) -> str:
        if not val or not str(val).strip():
            return ""
        is_html = st.get("html") == "1"
        font_sz = st.get("fontSize", "12")
        try:
            font_sz_f = float(font_sz)
        except (TypeError, ValueError):
            font_sz_f = 12.0
        font_color = st.get("fontColor", "#1E293B")
        if font_color in ("default", "none", True):
            font_color = "#1E293B"
        try:
            fstyle = int(st.get("fontStyle", 0))
        except (TypeError, ValueError):
            fstyle = 0
        fw = "700" if (fstyle & 1) else "400"
        fs = "italic" if (fstyle & 2) else "normal"
        td = "underline" if (fstyle & 4) else "none"
        align = st.get("align", "center")
        if align not in ("left", "center", "right"):
            align = "center"
        valign = st.get("verticalAlign", "middle")
        justify = {"top": "flex-start", "middle": "center", "bottom": "flex-end"}.get(valign, "center")
        vert_label = st.get("horizontal") == "0"
        box_x, box_y, box_w, box_h = ax, ay, w, h
        if vert_label:
            cx, cy = ax + w / 2.0, ay + h / 2.0
            box_w, box_h = h, w
            box_x, box_y = cx - box_w / 2.0, cy - box_h / 2.0
        try:
            sp = float(st.get("spacing", 2))
        except ValueError:
            sp = 2.0
        try:
            pt = sp + float(st.get("spacingTop", 0))
            pb = sp + float(st.get("spacingBottom", 0))
            pl = max(sp + float(st.get("spacingLeft", 0)), 4.0 if box_w >= 40 else 1.0)
            pr = max(sp + float(st.get("spacingRight", 0)), 4.0 if box_w >= 40 else 1.0)
        except ValueError:
            pt = pb = 2.0
            pl = pr = 4.0

        inner_html = val if is_html else html_lib.escape(val).replace("\n", "<br/>")
        ff_css = _font_stack(st).replace('"', "'")
        style_css = (
            f"width:100%;height:100%;box-sizing:border-box;display:flex;flex-direction:column;"
            f"justify-content:{justify};text-align:{align};"
            f"padding:{pt:.1f}px {pr:.1f}px {pb:.1f}px {pl:.1f}px;"
            f"font-family:{ff_css};font-size:{font_sz_f:g}px;font-weight:{fw};"
            f"font-style:{fs};text-decoration:{td};color:{font_color};"
            f"line-height:1.4;word-break:break-word;overflow-wrap:break-word;"
        )
        fo = (
            f'<foreignObject x="{box_x:.2f}" y="{box_y:.2f}" width="{box_w:.2f}" height="{box_h:.2f}" overflow="visible">'
            f'<div xmlns="http://www.w3.org/1999/xhtml" class="dio-lbl" style="{style_css}">'
            f'<div>{inner_html}</div></div></foreignObject>'
        )
        if vert_label:
            cx, cy = ax + w / 2.0, ay + h / 2.0
            return f'<g transform="rotate(-90 {cx:.2f} {cy:.2f})">{fo}</g>'
        return fo

    def _anchor_point(
        box: tuple[float, float, float, float],
        other_cx: float,
        other_cy: float,
        px_key: str,
        py_key: str,
        dx_key: str,
        dy_key: str,
        perim_spacing: float,
        st: dict[str, Any],
    ) -> tuple[float, float, str]:
        bx, by, bw, bh = box
        cx, cy = bx + bw / 2.0, by + bh / 2.0
        if px_key in st or py_key in st:
            rx = float(st.get(px_key, 0.5))
            ry = float(st.get(py_key, 0.5))
            odx = float(st.get(dx_key, 0) or 0)
            ody = float(st.get(dy_key, 0) or 0)
            x = bx + rx * bw + odx
            y = by + ry * bh + ody
            if ry <= 0.01:
                return x, y - perim_spacing, "top"
            if ry >= 0.99:
                return x, y + perim_spacing, "bottom"
            if rx <= 0.01:
                return x - perim_spacing, y, "left"
            if rx >= 0.99:
                return x + perim_spacing, y, "right"
            return x, y, "center"
        dx = other_cx - cx
        dy = other_cy - cy
        if abs(dy) >= abs(dx):
            if dy >= 0:
                return cx, by + bh + perim_spacing, "bottom"
            return cx, by - perim_spacing, "top"
        if dx >= 0:
            return bx + bw + perim_spacing, cy, "right"
        return bx - perim_spacing, cy, "left"

    def _edge_path_d(pts: list[tuple[float, float]], rounded: bool, curved: bool = False) -> str:
        if len(pts) < 2:
            return ""
        if curved and len(pts) >= 3:
            # Native mxGraph mxConnector.paintCurvedLine quadratic spline through midpoints
            cmds = [f"M {pts[0][0]:.2f},{pts[0][1]:.2f}"]
            for i in range(1, len(pts) - 2):
                p1, p2 = pts[i], pts[i + 1]
                mx, my = (p1[0] + p2[0]) / 2.0, (p1[1] + p2[1]) / 2.0
                cmds.append(f"Q {p1[0]:.2f},{p1[1]:.2f} {mx:.2f},{my:.2f}")
            p_pen, p_end = pts[-2], pts[-1]
            cmds.append(f"Q {p_pen[0]:.2f},{p_pen[1]:.2f} {p_end[0]:.2f},{p_end[1]:.2f}")
            return " ".join(cmds)
        if not rounded or len(pts) == 2:
            cmds = [f"M {pts[0][0]:.2f},{pts[0][1]:.2f}"]
            cmds.extend(f"L {x:.2f},{y:.2f}" for x, y in pts[1:])
            return " ".join(cmds)
        cmds = [f"M {pts[0][0]:.2f},{pts[0][1]:.2f}"]
        for i in range(1, len(pts) - 1):
            p0, p1, p2 = pts[i - 1], pts[i], pts[i + 1]
            v1x, v1y = p1[0] - p0[0], p1[1] - p0[1]
            v2x, v2y = p2[0] - p1[0], p2[1] - p1[1]
            l1, l2 = math.hypot(v1x, v1y), math.hypot(v2x, v2y)
            if l1 < 1e-3 or l2 < 1e-3:
                cmds.append(f"L {p1[0]:.2f},{p1[1]:.2f}")
                continue
            r = min(8.0, l1 * 0.45, l2 * 0.45)
            ax = p1[0] - (v1x / l1) * r
            ay = p1[1] - (v1y / l1) * r
            bx = p1[0] + (v2x / l2) * r
            by = p1[1] + (v2y / l2) * r
            cmds.append(f"L {ax:.2f},{ay:.2f} Q {p1[0]:.2f},{p1[1]:.2f} {bx:.2f},{by:.2f}")
        cmds.append(f"L {pts[-1][0]:.2f},{pts[-1][1]:.2f}")
        return " ".join(cmds)

    # Render cells in exact XML document order (preserves Z-order)
    for c in cells:
        cid = c["id"]
        st = c["style"]

        if c["vertex"] and cid in abs_boxes:
            ax, ay, w, h = abs_boxes[cid]
            if w <= 0 or h <= 0:
                continue
            is_text = bool(st.get("text"))
            fill = st.get("fillColor", "none" if is_text else "#FFFFFF")
            stroke = st.get("strokeColor", "none" if is_text else "#000000")
            if fill == "default":
                fill = "#FFFFFF"
            if stroke == "default":
                stroke = "#000000"
            if fill == "none" and stroke == "none" and not str(c["value"]).strip():
                continue

            try:
                sw = float(st.get("strokeWidth", 1))
            except ValueError:
                sw = 1.0
            try:
                op = float(st.get("opacity", 100)) / 100.0
            except ValueError:
                op = 1.0
            try:
                fop = float(st.get("fillOpacity", 100)) / 100.0
            except ValueError:
                fop = 1.0

            fill_ref = fill
            grad = st.get("gradientColor")
            if grad and grad not in ("none", "default") and fill != "none":
                gid = f"grad_{_safe_id(cid)}"
                gdir = str(st.get("gradientDirection", "south")).lower()
                coords = {
                    "south": ("0%", "0%", "0%", "100%"),
                    "north": ("0%", "100%", "0%", "0%"),
                    "east": ("0%", "0%", "100%", "0%"),
                    "west": ("100%", "0%", "0%", "0%"),
                }.get(gdir, ("0%", "0%", "0%", "100%"))
                defs_parts.append(
                    f'<linearGradient id="{gid}" x1="{coords[0]}" y1="{coords[1]}" x2="{coords[2]}" y2="{coords[3]}">'
                    f'<stop offset="0%" stop-color="{fill}"/><stop offset="100%" stop-color="{grad}"/></linearGradient>'
                )
                fill_ref = f"url(#{gid})"

            dash_attr = ""
            if st.get("dashed") == "1":
                dp = str(st.get("dashPattern", "6 4")).replace(" ", ",")
                dash_attr = f' stroke-dasharray="{dp}"'

            use_shadow = (st.get("shadow") == "1") or (model_shadow and st.get("shadow") != "0")
            filter_attr = ' filter="url(#dio-shadow)"' if (use_shadow and fill != "none") else ""
            op_attr = f' opacity="{op:.3f}"' if op < 0.999 else ""
            fop_attr = f' fill-opacity="{fop:.3f}"' if fop < 0.999 else ""
            stroke_attrs = (
                f'stroke="{stroke}" stroke-width="{sw:g}"{dash_attr}'
                if stroke != "none" and sw > 0
                else 'stroke="none"'
            )
            common = f'fill="{fill_ref}"{fop_attr} {stroke_attrs}{filter_attr}'

            shape = str(st.get("shape", ""))
            shape_svg = ""
            if st.get("ellipse") or shape == "ellipse":
                shape_svg = f'<ellipse cx="{ax + w/2:.2f}" cy="{ay + h/2:.2f}" rx="{w/2:.2f}" ry="{h/2:.2f}" {common}/>'
            elif st.get("rhombus") or shape == "rhombus":
                pts = f"{ax+w/2:.2f},{ay:.2f} {ax+w:.2f},{ay+h/2:.2f} {ax+w/2:.2f},{ay+h:.2f} {ax:.2f},{ay+h/2:.2f}"
                shape_svg = f'<polygon points="{pts}" {common}/>'
            elif st.get("triangle") or shape == "triangle":
                pts = f"{ax:.2f},{ay:.2f} {ax+w:.2f},{ay+h/2:.2f} {ax:.2f},{ay+h:.2f}"
                shape_svg = f'<polygon points="{pts}" {common}/>'
            elif shape == "cylinder3":
                try:
                    cap = min(float(st.get("size", 15)), h * 0.45)
                except ValueError:
                    cap = min(15.0, h * 0.45)
                ry, rx = cap / 2.0, w / 2.0
                d_body = (
                    f"M {ax:.2f},{ay+ry:.2f} A {rx:.2f},{ry:.2f} 0 0,1 {ax+w:.2f},{ay+ry:.2f} "
                    f"L {ax+w:.2f},{ay+h-ry:.2f} A {rx:.2f},{ry:.2f} 0 0,1 {ax:.2f},{ay+h-ry:.2f} Z"
                )
                d_rim = f"M {ax:.2f},{ay+ry:.2f} A {rx:.2f},{ry:.2f} 0 0,0 {ax+w:.2f},{ay+ry:.2f}"
                shape_svg = f'<path d="{d_body}" {common}/><path d="{d_rim}" fill="none" {stroke_attrs}/>'
            elif shape == "mxgraph.arrows2.arrow":
                try:
                    dy_f = float(st.get("dy", 0.6))
                    dx_px = float(st.get("dx", 20))
                    notch = float(st.get("notch", 0))
                except ValueError:
                    dy_f, dx_px, notch = 0.6, 20.0, 0.0
                # Native mxArrows2.js Arrow2Shape semantics: dy is the combined wing inset fraction
                # (y0 = h * dy * 0.5 on top and bottom -> shaft height = h * (1 - dy)).
                dy_f = max(0.0, min(1.0, dy_f))
                dx_px = max(0.0, min(w, dx_px))
                notch = max(0.0, min(w, notch))
                y0 = h * dy_f * 0.5
                yt = ay + y0
                yb = ay + h - y0
                xh = ax + w - dx_px
                poly_pts = [
                    (ax, yt), (xh, yt), (xh, ay), (ax + w, ay + h / 2.0),
                    (xh, ay + h), (xh, yb), (ax, yb),
                ]
                if notch > 0:
                    poly_pts.append((ax + notch, ay + h / 2.0))
                pts_str = " ".join(f"{px:.2f},{py:.2f}" for px, py in poly_pts)
                shape_svg = f'<polygon points="{pts_str}" stroke-linejoin="round" {common}/>'
            elif not (fill == "none" and stroke == "none"):
                r = 0.0
                if st.get("rounded") == "1":
                    if st.get("absoluteArcSize") == "1":
                        try:
                            r = min(float(st.get("arcSize", 20)) / 2.0, min(w, h) / 2.0)
                        except ValueError:
                            r = min(10.0, min(w, h) / 2.0)
                    elif "arcSize" in st:
                        try:
                            arc = float(st["arcSize"])
                            r = min(w * arc / 100.0, h * arc / 100.0, min(w, h) / 2.0)
                        except ValueError:
                            r = min(w * 0.15, h * 0.15, 12.0)
                    else:
                        r = min(w * 0.15, h * 0.15, 12.0)
                rx_attr = f' rx="{r:.2f}" ry="{r:.2f}"' if r > 0 else ""
                shape_svg = f'<rect x="{ax:.2f}" y="{ay:.2f}" width="{w:.2f}" height="{h:.2f}"{rx_attr} {common}/>'

            lbl_svg = _render_label_fo(ax, ay, w, h, c["value"], st)
            rot_attr = ""
            if "rotation" in st:
                try:
                    rot = float(st["rotation"])
                    if abs(rot) > 0.01:
                        rot_attr = f' transform="rotate({rot:g} {ax+w/2:.2f} {ay+h/2:.2f})"'
                except ValueError:
                    pass
            svg_elements.append(f'<g id="cell_{_safe_id(cid)}"{op_attr}{rot_attr}>{shape_svg}{lbl_svg}</g>')

        elif c["edge"]:
            g = c["geom"]
            waypoints: list[tuple[float, float]] = []
            src_pt: tuple[float, float] | None = None
            tgt_pt: tuple[float, float] | None = None
            if g is not None:
                sp_el = g.find("mxPoint[@as='sourcePoint']")
                tp_el = g.find("mxPoint[@as='targetPoint']")
                if sp_el is not None:
                    src_pt = (float(sp_el.get("x", 0) or 0), float(sp_el.get("y", 0) or 0))
                if tp_el is not None:
                    tgt_pt = (float(tp_el.get("x", 0) or 0), float(tp_el.get("y", 0) or 0))
                arr = g.find("Array[@as='points']")
                if arr is not None:
                    for mp in arr.findall("mxPoint"):
                        try:
                            waypoints.append((float(mp.get("x", 0) or 0), float(mp.get("y", 0) or 0)))
                        except ValueError:
                            pass

            src_box = abs_boxes.get(c["source"]) if c["source"] else None
            tgt_box = abs_boxes.get(c["target"]) if c["target"] else None
            if (src_box is None and src_pt is None) or (tgt_box is None and tgt_pt is None):
                continue

            try:
                sp_pad = float(st.get("sourcePerimeterSpacing", 0) or 0)
                tp_pad = float(st.get("targetPerimeterSpacing", 0) or 0)
            except ValueError:
                sp_pad, tp_pad = 0.0, 0.0

            tgt_ref_x = waypoints[0][0] if waypoints else (tgt_pt[0] if tgt_pt else tgt_box[0] + tgt_box[2] / 2.0)
            tgt_ref_y = waypoints[0][1] if waypoints else (tgt_pt[1] if tgt_pt else tgt_box[1] + tgt_box[3] / 2.0)
            src_ref_x = waypoints[-1][0] if waypoints else (src_pt[0] if src_pt else src_box[0] + src_box[2] / 2.0)
            src_ref_y = waypoints[-1][1] if waypoints else (src_pt[1] if src_pt else src_box[1] + src_box[3] / 2.0)

            if src_box is not None:
                sx, sy, s_side = _anchor_point(src_box, tgt_ref_x, tgt_ref_y, "exitX", "exitY", "exitDx", "exitDy", 0.0, st)
            else:
                sx, sy, s_side = src_pt[0], src_pt[1], "center"
            if tgt_box is not None:
                tx, ty, t_side = _anchor_point(tgt_box, src_ref_x, src_ref_y, "entryX", "entryY", "entryDx", "entryDy", 0.0, st)
            else:
                tx, ty, t_side = tgt_pt[0], tgt_pt[1], "center"

            pts: list[tuple[float, float]] = [(sx, sy)]
            if waypoints:
                pts.extend(waypoints)
            elif st.get("edgeStyle") in ("orthogonalEdgeStyle", "elbowEdgeStyle") and abs(sx - tx) > 1.0 and abs(sy - ty) > 1.0:
                if s_side in ("top", "bottom"):
                    mid_y = (sy + ty) / 2.0
                    pts.extend([(sx, mid_y), (tx, mid_y)])
                else:
                    mid_x = (sx + tx) / 2.0
                    pts.extend([(mid_x, sy), (mid_x, ty)])
            pts.append((tx, ty))

            # Respect sourcePerimeterSpacing / targetPerimeterSpacing uniformly on straight & orthogonal edges
            # by retracting start/end points inward along the outgoing/incoming segment direction.
            if len(pts) >= 2 and (sp_pad > 0 or tp_pad > 0):
                if len(pts) == 2:
                    vx, vy = pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]
                    seg_l = math.hypot(vx, vy)
                    if seg_l > 2.0:
                        ux, uy = vx / seg_l, vy / seg_l
                        req = max(0.0, sp_pad) + max(0.0, tp_pad)
                        scale_pad = min(1.0, (seg_l - 2.0) / req) if req > 0 else 0.0
                        if sp_pad > 0:
                            d0 = sp_pad * scale_pad
                            pts[0] = (pts[0][0] + ux * d0, pts[0][1] + uy * d0)
                        if tp_pad > 0:
                            d1 = tp_pad * scale_pad
                            pts[-1] = (pts[-1][0] - ux * d1, pts[-1][1] - uy * d1)
                else:
                    if sp_pad > 0:
                        vx, vy = pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]
                        seg_l = math.hypot(vx, vy)
                        if seg_l > 2.0:
                            d0 = min(sp_pad, seg_l - 1.0)
                            pts[0] = (pts[0][0] + (vx / seg_l) * d0, pts[0][1] + (vy / seg_l) * d0)
                    if tp_pad > 0:
                        vx, vy = pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1]
                        seg_l = math.hypot(vx, vy)
                        if seg_l > 2.0:
                            d1 = min(tp_pad, seg_l - 1.0)
                            pts[-1] = (pts[-1][0] - (vx / seg_l) * d1, pts[-1][1] - (vy / seg_l) * d1)

            stroke = st.get("strokeColor", "#334155")
            if stroke in ("default", "none", True):
                stroke = "#334155"
            try:
                sw = float(st.get("strokeWidth", 1.5))
            except ValueError:
                sw = 1.5
            dash_attr = ""
            if st.get("dashed") == "1":
                dp = str(st.get("dashPattern", "6 4")).replace(" ", ",")
                dash_attr = f' stroke-dasharray="{dp}"'

            end_arrow = str(st.get("endArrow", "classic"))
            start_arrow = str(st.get("startArrow", "none"))
            end_fill = st.get("endFill", "1") != "0"
            start_fill = st.get("startFill", "1") != "0"
            try:
                end_sz = float(st.get("endSize", 6))
                start_sz = float(st.get("startSize", 6))
            except ValueError:
                end_sz, start_sz = 6.0, 6.0

            mk_attrs = ""
            end_trim = 0.0
            start_trim = 0.0
            if end_arrow != "none":
                mid, end_trim = _ensure_marker(end_arrow, stroke, end_fill, end_sz, sw)
                mk_attrs += f' marker-end="url(#{mid})"'
            if start_arrow != "none":
                mid, start_trim = _ensure_marker(start_arrow, stroke, start_fill, start_sz, sw)
                mk_attrs += f' marker-start="url(#{mid})"'

            draw_pts = list(pts)
            if end_trim > 0 and len(draw_pts) >= 2:
                p_prev, p_last = draw_pts[-2], draw_pts[-1]
                vx, vy = p_last[0] - p_prev[0], p_last[1] - p_prev[1]
                seg_l = math.hypot(vx, vy)
                if seg_l > end_trim + 1.0:
                    draw_pts[-1] = (p_last[0] - (vx / seg_l) * end_trim, p_last[1] - (vy / seg_l) * end_trim)
            if start_trim > 0 and len(draw_pts) >= 2:
                p_first, p_next = draw_pts[0], draw_pts[1]
                vx, vy = p_next[0] - p_first[0], p_next[1] - p_first[1]
                seg_l = math.hypot(vx, vy)
                if seg_l > start_trim + 1.0:
                    draw_pts[0] = (p_first[0] + (vx / seg_l) * start_trim, p_first[1] + (vy / seg_l) * start_trim)

            d_path = _edge_path_d(draw_pts, rounded=(st.get("rounded") == "1"), curved=(st.get("curved") == "1"))
            linecap = "butt" if (end_trim > 0 or start_trim > 0) else "round"
            edge_svg = (
                f'<path d="{d_path}" fill="none" stroke="{stroke}" stroke-width="{sw:g}" '
                f'stroke-linecap="{linecap}" stroke-linejoin="round"{dash_attr}{mk_attrs}/>'
            )
            if str(c["value"]).strip():
                mid_i = len(pts) // 2
                mx = (pts[mid_i - 1][0] + pts[mid_i][0]) / 2.0
                my = (pts[mid_i - 1][1] + pts[mid_i][1]) / 2.0
                lbl_bg = st.get("labelBackgroundColor", "#FFFFFF")
                bg_css = f"background:{lbl_bg};padding:1px 6px;border-radius:4px;" if lbl_bg != "none" else ""
                inner = c["value"] if st.get("html") == "1" else html_lib.escape(c["value"])
                fsize = st.get("fontSize", "12")
                fcol = st.get("fontColor", "#334155")
                edge_svg += (
                    f'<foreignObject x="{mx - 90:.2f}" y="{my - 14:.2f}" width="180" height="28" overflow="visible">'
                    f'<div xmlns="http://www.w3.org/1999/xhtml" style="width:100%;height:100%;display:flex;align-items:center;'
                    f'justify-content:center;font-family:{_font_stack(st).replace(chr(34), chr(39))};font-size:{fsize}px;color:{fcol};">'
                    f'<span style="{bg_css}">{inner}</span></div></foreignObject>'
                )
            svg_elements.append(f'<g id="edge_{_safe_id(cid)}">{edge_svg}</g>')

    html_doc = (
        "<!DOCTYPE html>\n<html><head><meta charset=\"utf-8\"/>\n"
        "<style>\n"
        f"html, body {{ margin:0; padding:0; width:{canvas_w}px; height:{canvas_h}px; overflow:hidden; background:#FFFFFF; "
        "-webkit-font-smoothing:antialiased; text-rendering:geometricPrecision; }\n"
        ".dio-lbl p, .dio-lbl div { margin:0; padding:0; }\n"
        "</style></head><body>\n"
        f"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"{canvas_w}\" height=\"{canvas_h}\" "
        f"viewBox=\"0 0 {canvas_w} {canvas_h}\" style=\"display:block;background:#FFFFFF;\">\n"
        f"<defs>{''.join(defs_parts)}</defs>\n"
        f"<rect x=\"0\" y=\"0\" width=\"{canvas_w}\" height=\"{canvas_h}\" fill=\"#FFFFFF\"/>\n"
        f"{''.join(svg_elements)}\n"
        "</svg></body></html>\n"
    )
    return html_doc, canvas_w, canvas_h


def render_drawio_to_png(drawio_path: Path, png_path: Path, scale: int = 2) -> tuple[bool, str]:
    """Render .drawio XML to a crisp high-DPI PNG via standalone HTML+SVG + headless Edge/Chrome (or draw.io CLI)."""
    png_path.parent.mkdir(parents=True, exist_ok=True)
    browser = _find_headless_browser()
    if browser:
        try:
            html_doc, cw, ch = _drawio_to_html(drawio_path)
        except Exception as e:
            return False, f"Failed to convert XML to HTML+SVG: {e}"
        with tempfile.TemporaryDirectory(prefix="figtool_drawio_") as td:
            html_file = Path(td) / "preview.html"
            html_file.write_text(html_doc, encoding="utf-8")
            cmd = [
                browser,
                "--headless=new",
                "--disable-gpu",
                "--hide-scrollbars",
                "--no-sandbox",
                f"--force-device-scale-factor={max(1, int(scale))}",
                f"--window-size={cw},{ch}",
                f"--screenshot={png_path.resolve()}",
                html_file.resolve().as_uri(),
            ]
            try:
                proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
                if proc.returncode == 0 and png_path.exists() and png_path.stat().st_size > 0:
                    return True, f"Rendered {cw * scale}×{ch * scale}px via {Path(browser).name}"
                # Retry with legacy --headless flag if --headless=new isn't supported
                cmd[1] = "--headless"
                proc2 = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
                if proc2.returncode == 0 and png_path.exists() and png_path.stat().st_size > 0:
                    return True, f"Rendered {cw * scale}×{ch * scale}px via {Path(browser).name}"
                err_txt = (proc2.stderr or proc.stderr or "").strip()[:240]
                return False, f"Headless browser screenshot failed ({Path(browser).name}): {err_txt}"
            except Exception as e:
                return False, f"Failed to invoke headless browser: {e}"

    # Fallback: draw.io desktop CLI if installed
    dio_cli = shutil.which("drawio")
    if dio_cli:
        try:
            proc = subprocess.run(
                [dio_cli, "-x", "-f", "png", "-s", str(max(1, int(scale))), "-o", str(png_path.resolve()), str(drawio_path.resolve())],
                capture_output=True,
                text=True,
                timeout=90,
            )
            if proc.returncode == 0 and png_path.exists() and png_path.stat().st_size > 0:
                return True, f"Rendered via draw.io CLI ({dio_cli})"
        except Exception as e:
            return False, f"draw.io CLI render failed: {e}"

    return False, (
        "Local Microsoft Edge / Google Chrome or draw.io CLI not found; skipped PNG render. "
        "Install Edge/Chrome or draw.io CLI, or open the .drawio file at https://app.diagrams.net to export."
    )


def cmd_drawio_check(args: argparse.Namespace) -> int:
    path = Path(args.file)
    if not path.exists():
        print(f"ERROR: file not found: {path}", file=sys.stderr)
        return 2
    issues, meta = check_drawio(path)
    png_out: Path | None = None
    if getattr(args, "render", None):
        has_xml_err = any(i.category in ("drawio-xml-error", "drawio-empty-graph") for i in issues)
        if not has_xml_err:
            target_png = Path(args.render).resolve()
            ok, msg = render_drawio_to_png(path, target_png, scale=getattr(args, "scale", 2))
            if ok:
                png_out = target_png
                meta["render_info"] = msg
            else:
                print(f"NOTE: {msg}", file=sys.stderr)
                meta["render_info"] = msg
    return _format_report(str(path), issues, meta, png_out, args.json, verbose=args.verbose)


# =====================================================================
# MODULE: core/review_engine.py
# =====================================================================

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

# =====================================================================
# CLI ENTRYPOINT
# =====================================================================

def main() -> int:
    configure_utf8_stdio()
    ap = argparse.ArgumentParser(prog="review_tool", description="Zero-LaTeX quantitative figure auditor for thesis-figure-review")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_env = sub.add_parser("env", help="Check PyMuPDF, Pillow, headless browser, and system fonts")
    p_env.add_argument("--json", action="store_true")
    p_env.set_defaults(func=cmd_env_mode("review"))

    p_aud = sub.add_parser("audit", help="Quantitative figure audit on .pdf, .drawio, .tex, or .png/.jpg/.webp")
    p_aud.add_argument("file")
    p_aud.add_argument("--print-width", type=float, default=15.5, help="Target printed width in cm (8.5 single-col, 15.5 ZH thesis, 17.0 double-col)")
    p_aud.add_argument("--min-print-pt", type=float, default=6.0)
    p_aud.add_argument("--geometry", action="store_true", help="Relax tilted-connector/crossing warnings for 3D/manifold math PDFs")
    p_aud.add_argument("--render", metavar="OUT_PNG", help="Optionally render .pdf or .drawio to PNG for visual inspection")
    p_aud.add_argument("--dpi", type=int, default=250)
    p_aud.add_argument("-v", "--verbose", action="store_true")
    p_aud.add_argument("--json", action="store_true")
    p_aud.set_defaults(func=cmd_review_audit)

    p_dif = sub.add_parser("diff", help="3x3 structural block SSIM diff against a reference image")
    p_dif.add_argument("ref")
    p_dif.add_argument("out")
    p_dif.add_argument("-v", "--verbose", action="store_true")
    p_dif.add_argument("--json", action="store_true")
    p_dif.set_defaults(func=cmd_diff)

    args = ap.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
