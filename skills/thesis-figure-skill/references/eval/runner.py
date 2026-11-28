#!/usr/bin/env python3
"""
Regression Eval Harness for thesis-figure-skill (v2 — figtool.py powered).

Tests:
  1. All Gold-Standard Skeletons (A-G) -> must compile with 0 hard_errors & 0 candidate_errors
  2. Representative library snippets -> must compile with 0 hard_errors
  3. Negative lint fixtures (microslope, cjk-traps) -> figtool lint MUST exit 2
  4. Negative overlap fixtures (overlapping-nodes, node-outside-zone) -> figtool build MUST exit 2

Usage:
  python references/eval/runner.py                    # run full regression suite
  python references/eval/runner.py -k skeleton        # filter by substring
  python references/eval/runner.py --update-previews  # also refresh skeleton preview PNGs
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
    # 1. All Gold-Standard Skeletons (A-G)
    for p in sorted(SNIPPETS.glob("example-skeleton-*.tex")):
        items.append(("skeleton__" + p.stem.replace("example-skeleton-", ""), "skeleton", p))
    # 2. Library snippets from library.txt
    manifest = FIXTURES / "library.txt"
    if manifest.exists():
        for line in manifest.read_text(encoding="utf-8").splitlines():
            line = line.split("#", 1)[0].strip()
            if not line:
                continue
            sp = SNIPPETS / line
            if sp.exists():
                items.append(("snippet__" + sp.stem, "snippet", sp))
    # 3. Negative lint fixtures
    for p in sorted((FIXTURES / "negative" / "validator").glob("*.tex")):
        items.append(("neg_lint__" + p.stem, "neg-lint", p))
    # 4. Negative PDF overlap fixtures
    for p in sorted((FIXTURES / "negative" / "overlap").glob("*.tex")):
        items.append(("neg_pdf__" + p.stem, "neg-pdf", p))
    return items


def main() -> int:
    ap = argparse.ArgumentParser(description="thesis-figure-skill v2 regression harness")
    ap.add_argument("-k", "--filter", default="", help="Only run fixtures containing substring")
    ap.add_argument("--update-previews", action="store_true", help="Refresh skeleton preview PNGs")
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
                if kind == "skeleton" and args.update_previews:
                    cmd.extend(["--dpi", "180", "-o", str(PREVIEWS / f"{src.stem}.png")])
                else:
                    cmd.append("--no-render")
                rc, data = run_figtool(cmd)
                summ = data.get("summary", {})
                he = summ.get("hard_errors", -1)
                ce = summ.get("candidate_errors", -1)
                w = summ.get("warnings", 0)
                if kind == "skeleton":
                    ok = (he == 0 and ce == 0)
                else:
                    ok = (he == 0)
                detail = f"status={data.get('status')} hard={he} cand={ce} warn={w}"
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
