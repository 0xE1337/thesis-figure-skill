"""Post-compile pure PyMuPDF geometric, typography, and print-size QA engine."""
from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from core.common import (
    CJK_RE,
    PT_PER_CM,
    SERIF_CJK_MARKERS,
    Issue,
    _is_math_font,
)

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
