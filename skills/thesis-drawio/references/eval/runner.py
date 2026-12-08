#!/usr/bin/env python3
"""Regression Eval Harness for thesis-drawio (zero-LaTeX drawio_tool.py powered).

Tests:
  1. Bundled positive fixture (standalone-safe) + repo showcase .drawio files (03, 04, 18 when present) -> PASS (hard=0, warn=0)
  2. Negative XML fixtures (bad-vertical-cjk, overlapping-cards) -> check MUST exit 2 with hard>=1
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
TOOL = SKILL_DIR / "scripts" / "drawio_tool.py"
FIXTURES = EVAL_DIR / "fixtures"
REPO_EXAMPLES = SKILL_DIR.parent.parent / "examples"


def run_tool(subcmd: list[str], timeout: int = 90) -> tuple[int, dict]:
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
    for p in sorted((FIXTURES / "positive").glob("*.drawio")):
        items.append(("pos__" + p.stem, "positive", p))
    if REPO_EXAMPLES.exists():
        for p in sorted(REPO_EXAMPLES.glob("*.drawio")):
            items.append(("example__" + p.stem, "positive", p))
    for p in sorted((FIXTURES / "negative").glob("*.drawio")):
        items.append(("neg__" + p.stem, "negative", p))
    return items


def main() -> int:
    ap = argparse.ArgumentParser(description="thesis-drawio regression harness")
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
        rc, data = run_tool(["check", str(src)])
        summ = data.get("summary", {})
        he = summ.get("hard_errors", -1)
        ce = summ.get("candidate_errors", 0)
        w = summ.get("warnings", 0)
        if kind == "negative":
            ok = rc == 2 and he >= 1
            detail = f"exit={rc} hard={he}"
        else:
            ok = rc == 0 and he == 0 and ce == 0 and w == 0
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
