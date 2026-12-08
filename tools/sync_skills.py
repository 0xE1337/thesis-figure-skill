#!/usr/bin/env python3
"""Single-source-of-truth bundler, drift checker, and .skill packager.

Maintainers edit modules under core/ and run:
    python tools/sync_skills.py --sync   # regenerate standalone skills/*/scripts/*.py
    python tools/sync_skills.py --check  # verify zero drift + zero cross-skill ../ refs
    python tools/sync_skills.py --pack   # build dist/<skill>.skill ZIP archives
"""
from __future__ import annotations

import argparse
import ast
import re
import sys
import zipfile
from dataclasses import dataclass
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

REPO_ROOT = Path(__file__).resolve().parent.parent
CORE_DIR = REPO_ROOT / "core"
SKILLS_DIR = REPO_ROOT / "skills"
DIST_DIR = REPO_ROOT / "dist"


@dataclass(frozen=True)
class BundleTarget:
    skill_name: str
    script_rel: str
    docstring: str
    modules: tuple[str, ...]
    cli_code: str


FIGTOOL_CLI = '''
# =====================================================================
# CLI ENTRYPOINT
# =====================================================================

def main() -> int:
    configure_utf8_stdio()
    ap = argparse.ArgumentParser(prog="figtool", description="Unified LaTeX/TikZ CLI for thesis-figure-skill")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_env = sub.add_parser("env", help="Check xelatex, PyMuPDF, and system sans-serif fonts")
    p_env.add_argument("--json", action="store_true")
    p_env.set_defaults(func=cmd_env_mode("tikz"))

    p_lint = sub.add_parser("lint", help="Pre-compile static check on .tex")
    p_lint.add_argument("file")
    p_lint.add_argument("-v", "--verbose", action="store_true", help="Show all warnings/candidates without truncation")
    p_lint.add_argument("--json", action="store_true")
    p_lint.set_defaults(func=cmd_lint)

    p_chk = sub.add_parser("check", help="Post-compile PyMuPDF geometric & font check on .pdf")
    p_chk.add_argument("file")
    p_chk.add_argument("--print-width", type=float, default=15.5)
    p_chk.add_argument("--min-print-pt", type=float, default=6.0)
    p_chk.add_argument("--geometry", action="store_true", help="Relax tilted-connector and line-crossing warnings for 3D/manifold math figures")
    p_chk.add_argument("-v", "--verbose", action="store_true", help="Show all warnings/candidates without truncation")
    p_chk.add_argument("--json", action="store_true")
    p_chk.set_defaults(func=cmd_check)

    p_bld = sub.add_parser("build", help="All-in-one: lint -> xelatex -> check -> PNG render")
    p_bld.add_argument("file")
    p_bld.add_argument("-o", "--out", help="Output PNG path (default: <stem>.png)")
    p_bld.add_argument("--dpi", type=int, default=250)
    p_bld.add_argument("--print-width", type=float, default=15.5)
    p_bld.add_argument("--min-print-pt", type=float, default=6.0)
    p_bld.add_argument("--geometry", action="store_true", help="Relax tilted-connector and line-crossing warnings for 3D/manifold math figures")
    p_bld.add_argument("--no-render", action="store_true")
    p_bld.add_argument("--clean", action="store_true", help="Delete temp .aux/.log/.out beside .tex (keeps vector .pdf; use --clean-pdf to also remove .pdf)")
    p_bld.add_argument("--clean-pdf", action="store_true", help="Delete temp files AND compiled .pdf beside .tex after rendering PNG")
    p_bld.add_argument("-v", "--verbose", action="store_true", help="Show all warnings/candidates without truncation")
    p_bld.add_argument("--json", action="store_true")
    p_bld.set_defaults(func=cmd_build)

    p_dif = sub.add_parser("diff", help="3x3 structural block SSIM diff for figure replication")
    p_dif.add_argument("ref")
    p_dif.add_argument("out")
    p_dif.add_argument("-v", "--verbose", action="store_true", help="Also show raw pixel SSIM")
    p_dif.add_argument("--json", action="store_true")
    p_dif.set_defaults(func=cmd_diff)

    args = ap.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
'''

DRAWIO_CLI = '''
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
'''

REVIEW_CLI = '''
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
'''


def _active_targets() -> list[BundleTarget]:
    return [
        BundleTarget(
            skill_name="thesis-figure-skill",
            script_rel="skills/thesis-figure-skill/scripts/figtool.py",
            docstring=(
                "figtool.py — Unified cross-platform LaTeX/TikZ CLI for thesis-figure-skill.\n\n"
                "AUTO-GENERATED from core/ by tools/sync_skills.py — DO NOT EDIT DIRECTLY.\n"
                "Subcommands: env | lint | check | build | diff"
            ),
            modules=("common.py", "env_probe.py", "pdf_qa.py", "image_diff.py", "tikz_engine.py"),
            cli_code=FIGTOOL_CLI,
        ),
        BundleTarget(
            skill_name="thesis-drawio",
            script_rel="skills/thesis-drawio/scripts/drawio_tool.py",
            docstring=(
                "drawio_tool.py — Zero-LaTeX draw.io XML checker & 2x browser renderer for thesis-drawio.\n\n"
                "AUTO-GENERATED from core/ by tools/sync_skills.py — DO NOT EDIT DIRECTLY.\n"
                "Subcommands: env | check (alias: drawio-check) | diff"
            ),
            modules=("common.py", "env_probe.py", "image_diff.py", "drawio_engine.py"),
            cli_code=DRAWIO_CLI,
        ),
        BundleTarget(
            skill_name="thesis-figure-review",
            script_rel="skills/thesis-figure-review/scripts/review_tool.py",
            docstring=(
                "review_tool.py — Zero-LaTeX multi-format academic figure auditor for thesis-figure-review.\n\n"
                "AUTO-GENERATED from core/ by tools/sync_skills.py — DO NOT EDIT DIRECTLY.\n"
                "Subcommands: env | audit (.pdf/.drawio/.tex/.png/.jpg) | diff"
            ),
            modules=("common.py", "env_probe.py", "pdf_qa.py", "image_diff.py", "tikz_engine.py", "drawio_engine.py", "review_engine.py"),
            cli_code=REVIEW_CLI,
        ),
    ]


def _extract_module_imports_and_body(mod_path: Path) -> tuple[list[str], str]:
    """Return (top-level non-core stdlib import statements, stripped module body)."""
    raw = mod_path.read_text(encoding="utf-8")
    lines = raw.splitlines()
    tree = ast.parse(raw, filename=str(mod_path))

    skip_ranges: list[tuple[int, int]] = []
    imports: list[str] = []

    for idx, node in enumerate(tree.body):
        if idx == 0 and isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            skip_ranges.append((node.lineno, node.end_lineno or node.lineno))
            continue
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            start = node.lineno
            end = node.end_lineno or node.lineno
            skip_ranges.append((start, end))
            if isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                if mod == "__future__" or mod == "core" or mod.startswith("core."):
                    continue
            stmt = "\n".join(lines[start - 1 : end]).strip()
            imports.append(stmt)

    kept_lines: list[str] = []
    for lineno, line in enumerate(lines, 1):
        if any(s <= lineno <= e for s, e in skip_ranges):
            continue
        kept_lines.append(line)

    body = "\n".join(kept_lines).strip("\n")
    return imports, body


def _merge_imports(import_stmts: list[str]) -> list[str]:
    """Deduplicate and cleanly sort top-level imports."""
    plain: set[str] = set()
    from_map: dict[str, set[str]] = {}
    passthrough: list[str] = []

    for stmt in import_stmts:
        node = ast.parse(stmt).body[0]
        if isinstance(node, ast.Import):
            for alias in node.names:
                key = f"import {alias.name} as {alias.asname}" if alias.asname else f"import {alias.name}"
                plain.add(key)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            bucket = from_map.setdefault(node.module, set())
            for alias in node.names:
                bucket.add(f"{alias.name} as {alias.asname}" if alias.asname else alias.name)
        else:
            if stmt not in passthrough:
                passthrough.append(stmt)

    out = sorted(plain)
    for mod in sorted(from_map):
        names = ", ".join(sorted(from_map[mod]))
        out.append(f"from {mod} import {names}")
    out.extend(passthrough)
    return out


def render_bundle(target: BundleTarget) -> str:
    all_imports: list[str] = []
    sections: list[str] = []

    for mod_name in target.modules:
        mod_path = CORE_DIR / mod_name
        if not mod_path.exists():
            raise FileNotFoundError(f"Missing core module: {mod_path}")
        imps, body = _extract_module_imports_and_body(mod_path)
        all_imports.extend(imps)
        sections.append(
            f"# =====================================================================\n"
            f"# MODULE: core/{mod_name}\n"
            f"# =====================================================================\n\n"
            f"{body}"
        )

    merged_imports = "\n".join(_merge_imports(all_imports))
    doc = target.docstring.strip()
    assembled = (
        f"#!/usr/bin/env python3\n"
        f'r"""\n{doc}\n"""\n'
        f"from __future__ import annotations\n\n"
        f"{merged_imports}\n\n"
        + "\n\n\n".join(sections)
        + "\n\n"
        + target.cli_code.lstrip("\n")
    )
    if not assembled.endswith("\n"):
        assembled += "\n"
    compile(assembled, target.script_rel, "exec")
    return assembled


def do_sync() -> int:
    for t in _active_targets():
        out_path = REPO_ROOT / t.script_rel
        out_path.parent.mkdir(parents=True, exist_ok=True)
        content = render_bundle(t)
        out_path.write_text(content, encoding="utf-8", newline="\n")
        size_kb = out_path.stat().st_size / 1024
        print(f"[SYNC] {t.script_rel} ({size_kb:.1f} KB)")
    return 0


_CROSS_SKILL_REF_RE = re.compile(r"\.\./(?:thesis-|core/|tools/)")
_FRONTMATTER_NAME_RE = re.compile(r"^name:\s*([A-Za-z0-9_-]+)\s*$", re.MULTILINE)


def do_check() -> int:
    errors: list[str] = []

    # 1. Zero drift between core/ and generated scripts
    for t in _active_targets():
        out_path = REPO_ROOT / t.script_rel
        expected = render_bundle(t)
        if not out_path.exists():
            errors.append(f"MISSING bundled script: {t.script_rel} (run --sync)")
            continue
        actual = out_path.read_text(encoding="utf-8")
        if actual != expected:
            errors.append(f"DRIFT detected in {t.script_rel} (run: python tools/sync_skills.py --sync)")
        else:
            print(f"[OK]   {t.script_rel} matches core/ ({len(actual)/1024:.1f} KB)")

    # 2. Standalone isolation audit across every skills/<skill>/ directory
    for skill_dir in sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir()):
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.exists():
            errors.append(f"MISSING {skill_dir.relative_to(REPO_ROOT)}/SKILL.md")
        else:
            text = skill_md.read_text(encoding="utf-8")
            m = _FRONTMATTER_NAME_RE.search(text[:600])
            if not m or m.group(1) != skill_dir.name:
                errors.append(f"YAML name mismatch in {skill_md.relative_to(REPO_ROOT)}: expected '{skill_dir.name}'")
        for f in sorted(skill_dir.rglob("*")):
            if not f.is_file() or f.suffix.lower() not in {".md", ".py", ".tex"}:
                continue
            if "__pycache__" in f.parts:
                continue
            txt = f.read_text(encoding="utf-8", errors="replace")
            if _CROSS_SKILL_REF_RE.search(txt):
                errors.append(f"CROSS-SKILL RELATIVE REF found in {f.relative_to(REPO_ROOT)}")

    if errors:
        print("\nCHECK FAILED:", file=sys.stderr)
        for e in errors:
            print(f"  x {e}", file=sys.stderr)
        return 2
    print("\nALL CHECKS PASSED (0 drift, 0 cross-skill refs, valid frontmatter)")
    return 0


def do_pack() -> int:
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    skip_dirs = {"__pycache__", ".git", ".pytest_cache", "tmp"}
    skip_exts = {".pyc", ".aux", ".log", ".out", ".fls", ".fdb_latexmk", ".synctex.gz", ".pdf"}

    for skill_dir in sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir() and (p / "SKILL.md").exists()):
        out_path = DIST_DIR / f"{skill_dir.name}.skill"
        count = 0
        with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for p in sorted(skill_dir.rglob("*")):
                if any(part in skip_dirs for part in p.parts):
                    continue
                if p.is_dir() or p.suffix.lower() in skip_exts:
                    continue
                rel = p.relative_to(skill_dir).as_posix()
                zf.write(p, rel)
                count += 1
        with zipfile.ZipFile(out_path, "r") as zf:
            bad = zf.testzip()
            if bad is not None:
                print(f"ERROR: corrupted entry {bad} in {out_path}", file=sys.stderr)
                return 2
        size_kb = out_path.stat().st_size / 1024
        print(f"[PACK] {skill_dir.name}: {count} files -> {out_path.relative_to(REPO_ROOT)} ({size_kb:.1f} KB)")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Sync core/ into standalone skill scripts, check drift, and pack .skill bundles")
    ap.add_argument("--sync", action="store_true", help="Regenerate standalone skills/*/scripts/*.py from core/")
    ap.add_argument("--check", action="store_true", help="Verify zero drift and zero cross-skill ../ references")
    ap.add_argument("--pack", action="store_true", help="Package all skills/* into dist/<skill>.skill")
    args = ap.parse_args()

    if not (args.sync or args.check or args.pack):
        ap.print_help()
        return 1

    if args.sync:
        rc = do_sync()
        if rc:
            return rc
    if args.check:
        rc = do_check()
        if rc:
            return rc
    if args.pack:
        rc = do_pack()
        if rc:
            return rc
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
