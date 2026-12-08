#!/usr/bin/env python3
"""Regression Eval Harness for thesis-figure-review (zero-LaTeX review_tool.py powered).

Tests:
  1. Positive audits across formats (.png, .drawio, .tex) -> PASS/WARN with hard=0
  2. Negative audits (low-res raster PNG, bad-vertical CJK draw.io, bad TikZ lint) -> MUST exit 2 with hard>=1
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

EVAL_DIR = Path(__file__).resolve().parent
REFS_DIR = EVAL_DIR.parent
SKILL_DIR = REFS_DIR.parent
TOOL = SKILL_DIR / "scripts" / "review_tool.py"
FIXTURES = EVAL_DIR / "fixtures"
REPO_EXAMPLES = SKILL_DIR.parent.parent / "examples"


def run_tool(subcmd: list[str], timeout: int = 60) -> tuple[int, dict]:
    r = subprocess.run(
        [sys.executable, str(TOOL), *subcmd, "--json"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )
    try:
        data = json.loads(r.stdout)
    except json.JSONDecodeError:
        data = {"status": "PARSE_ERROR", "raw": (r.stdout + "\n" + r.stderr)[-400:]}
    return r.returncode, data


def discover() -> list[tuple[str, str, Path]]:
    items: list[tuple[str, str, Path]] = []
    for p in sorted((FIXTURES / "positive").glob("*")):
        if p.is_file():
            items.append(("pos__" + p.name, "positive", p))
    if REPO_EXAMPLES.exists():
        for name in ("07_zksnark.png", "03_layered_roadmap.drawio", "07_zksnark.tex"):
            p = REPO_EXAMPLES / name
            if p.exists():
                items.append(("example__" + name, "positive", p))
    for p in sorted((FIXTURES / "negative").glob("*")):
        if p.is_file():
            items.append(("neg__" + p.name, "negative", p))
    return items


def main() -> int:
    ap = argparse.ArgumentParser(description="thesis-figure-review regression harness")
    ap.add_argument("-k", "--filter", default="", help="Only run fixtures containing substring")
    args = ap.parse_args()

    if not TOOL.exists():
        print(f"FATAL: missing {TOOL}", file=sys.stderr)
        return 2

    items = [it for it in discover() if args.filter in it[0]]
    if not items:
        print("No matching fixtures.", file=sys.stderr)
        return 2

    passed = failed = 0
    failures: list[str] = []

    for name, kind, src in items:
        rc, data = run_tool(["audit", str(src), "--print-width", "15.5"])
        summ = data.get("summary", {})
        he = summ.get("hard_errors", -1)
        w = summ.get("warnings", 0)
        if kind == "negative":
            ok = rc == 2 and he >= 1
            cats = [e.get("category") for e in data.get("hard_errors", [])]
            detail = f"exit={rc} hard={he} cats={cats}"
        else:
            ok = rc == 0 and he == 0
            detail = f"status={data.get('status')} hard={he} warn={w}"
        tag = "PASS" if ok else "FAIL"
        print(f"[{tag}] {name:38s} {detail}")
        if ok:
            passed += 1
        else:
            failed += 1
            failures.append(f"{name}: {detail}")

    total = passed + failed
    print(f"\n{'='*60}\nResult: {passed}/{total} PASS" + (f" ({failed} FAILED)" if failed else " — ALL GREEN") + f"\n{'='*60}")
    for f in failures:
        print(f"  x {f}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
