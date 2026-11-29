#!/usr/bin/env python3
"""
Regression Eval Harness for thesis-figure-skill (v3 — figtool.py powered).

Tests:
  1. All 8 Gold-Standard Skeletons (A-H) -> must compile with 0 hard_errors (A-G: 0 candidate_errors; H: <=9 verified benign micro-chart candidates)
  2. Negative lint fixtures (microslope, cjk-traps) -> figtool lint MUST exit 2
  3. Negative overlap fixtures (overlapping-nodes, node-outside-zone) -> figtool build MUST exit 2

Usage:
  python references/eval/runner.py                    # run full regression suite
  python references/eval/runner.py -k skeleton        # filter by substring
  python references/eval/runner.py --update-previews  # also refresh lightweight 120 DPI skeleton previews
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

EVAL_DIR = Path(__file__).resolve().parent
REFS_DIR = EVAL_DIR.parent
SKILL_DIR = REFS_DIR.parent
FIGTOOL = SKILL_DIR / "scripts" / "figtool.py"
FIXTURES = EVAL_DIR / "fixtures"
SNIPPETS = REFS_DIR / "tikz-snippets"
PREVIEWS = SNIPPETS / "previews"

# Skeletons with intentional multi-layer micro-chart primitives (radar polygons +
# shaded gain bands) have a pinned upper bound of verified benign candidate_errors
# so any new real overlap regression still fails the gate.
SKELETON_MAX_BENIGN_CAND: dict[str, int] = {
    "example-skeleton-H-multiagent-debate": 9,
}


def run_figtool(subcmd: list[str], timeout: int = 180) -> tuple[int, dict]:
    r = subprocess.run(
        [sys.executable, str(FIGTOOL), *subcmd, "--json"],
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
    # 1. All Gold-Standard Skeletons (A-H)
    for p in sorted(SNIPPETS.glob("example-skeleton-*.tex")):
        items.append(("skeleton__" + p.stem.replace("example-skeleton-", ""), "skeleton", p))
    # 2. Negative lint fixtures
    for p in sorted((FIXTURES / "negative" / "validator").glob("*.tex")):
        items.append(("neg_lint__" + p.stem, "neg-lint", p))
    # 3. Negative PDF overlap fixtures
    for p in sorted((FIXTURES / "negative" / "overlap").glob("*.tex")):
        items.append(("neg_pdf__" + p.stem, "neg-pdf", p))
    return items


def main() -> int:
    ap = argparse.ArgumentParser(description="thesis-figure-skill v3 regression harness")
    ap.add_argument("-k", "--filter", default="", help="Only run fixtures containing substring")
    ap.add_argument("--update-previews", action="store_true", help="Refresh skeleton preview PNGs (120 DPI)")
    args = ap.parse_args()

    if not FIGTOOL.exists():
        print(f"FATAL: missing {FIGTOOL}", file=sys.stderr)
        return 2

    items = [it for it in discover() if args.filter in it[0]]
    if not items:
        print("No matching fixtures.", file=sys.stderr)
        return 2

    tmp = Path(tempfile.mkdtemp(prefix="figeval2_"))
    passed = failed = 0
    failures: list[str] = []

    try:
        for name, kind, src in items:
            work = tmp / name
            work.mkdir(parents=True, exist_ok=True)
            tex = work / src.name
            shutil.copyfile(src, tex)

            if kind == "neg-lint":
                rc, data = run_figtool(["lint", str(tex)])
                he = data.get("summary", {}).get("hard_errors", 0)
                ok = rc == 2 and he >= 1
                detail = f"exit={rc} hard_errors={he}"
            elif kind == "neg-pdf":
                rc, data = run_figtool(["build", str(tex), "--no-render"])
                he = data.get("summary", {}).get("hard_errors", 0)
                ce = data.get("summary", {}).get("candidate_errors", 0)
                ok = rc == 2 and (he + ce) >= 1
                detail = f"exit={rc} hard={he} cand={ce}"
            else:
                cmd = ["build", str(tex)]
                if args.update_previews:
                    cmd.extend(["--dpi", "120", "-o", str(PREVIEWS / f"{src.stem}.png")])
                else:
                    cmd.append("--no-render")
                rc, data = run_figtool(cmd)
                summ = data.get("summary", {})
                he = summ.get("hard_errors", -1)
                ce = summ.get("candidate_errors", -1)
                w = summ.get("warnings", 0)
                max_cand = SKELETON_MAX_BENIGN_CAND.get(src.stem, 0)
                ok = (he == 0 and 0 <= ce <= max_cand)
                cand_label = f"cand={ce}/{max_cand}" if max_cand else f"cand={ce}"
                detail = f"status={data.get('status')} hard={he} {cand_label} warn={w}"
                if not ok:
                    errs = data.get("hard_errors", []) + data.get("candidate_errors", [])
                    detail += " | " + "; ".join(f"{e.get('category')}:{e.get('message','')[:60]}" for e in errs[:3])

            tag = "PASS" if ok else "FAIL"
            print(f"[{tag}] {name:38s} {detail}")
            if ok:
                passed += 1
            else:
                failed += 1
                failures.append(f"{name}: {detail}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    total = passed + failed
    print(f"\n{'='*60}\nResult: {passed}/{total} PASS" + (f" ({failed} FAILED)" if failed else " — ALL GREEN") + f"\n{'='*60}")
    if failures:
        for f in failures:
            print(f"  x {f}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
