#!/usr/bin/env python3
r"""
drawio_tool.py — Zero-LaTeX draw.io XML checker & 2x browser renderer for thesis-drawio.

AUTO-GENERATED from core/ by tools/sync_skills.py — DO NOT EDIT DIRECTLY.
Subcommands: env | check (alias: drawio-check) | diff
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
# CLI ENTRYPOINT
# =====================================================================

def main() -> int:
    configure_utf8_stdio()
    ap = argparse.ArgumentParser(prog="drawio_tool", description="Zero-LaTeX draw.io XML checker and 2x browser renderer for thesis-drawio")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_env = sub.add_parser("env", help="Check headless browser, draw.io CLI, Pillow, and system fonts")
    p_env.add_argument("--json", action="store_true")
    p_env.set_defaults(func=cmd_env_mode("drawio"))

    for alias in ("check", "drawio-check"):
        p_dio = sub.add_parser(alias, help="XML/Z-order/overlap/typography check on .drawio (+ optional --render PNG)")
        p_dio.add_argument("file")
        p_dio.add_argument("--render", metavar="OUT_PNG", help="Render crisp 2x DPI preview PNG via standalone HTML+SVG + headless Edge/Chrome")
        p_dio.add_argument("--scale", type=int, default=2, help="Device scale factor for --render (default: 2)")
        p_dio.add_argument("-v", "--verbose", action="store_true", help="Show all warnings/candidates without truncation")
        p_dio.add_argument("--json", action="store_true")
        p_dio.set_defaults(func=cmd_drawio_check)

    p_dif = sub.add_parser("diff", help="3x3 structural block SSIM diff for roadmap replication")
    p_dif.add_argument("ref")
    p_dif.add_argument("out")
    p_dif.add_argument("-v", "--verbose", action="store_true", help="Also show raw pixel SSIM")
    p_dif.add_argument("--json", action="store_true")
    p_dif.set_defaults(func=cmd_diff)

    args = ap.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
