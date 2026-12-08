"""Shared constants, Issue model, and structured CLI report formatting."""
from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any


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
