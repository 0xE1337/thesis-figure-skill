"""LaTeX/TikZ pre-compile static linter, XeLaTeX compiler, and build CLI."""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

from core.common import CJK_RE, Issue, _format_report
from core.pdf_qa import check_pdf, render_pdf_to_png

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

