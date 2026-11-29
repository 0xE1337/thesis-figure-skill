# Eval Regression Test Suite (v3)

Powered by [figtool.py](../../scripts/figtool.py), verifying:

1. **All 8 Gold-Standard Skeletons (A–H)**:
   - Skeletons A–G: must compile with `0` `hard_errors` and `0` `candidate_errors`.
   - Skeleton H: must compile with `0` `hard_errors` and `<= 9` verified benign micro-chart `candidate_errors`.
2. **4 Negative Safety-Gate Fixtures**:
   - `fixtures/negative/validator/microslope.tex`: micro-slope segment must trigger `lint` ERROR (exit `2`).
   - `fixtures/negative/validator/cjk-traps.tex`: rotated CJK / CJK in `\texttt` / raw `Stealth[scale=]` / single-segment `rounded corners` must trigger `lint` ERROR (exit `2`).
   - `fixtures/negative/overlap/overlapping-nodes.tex` & `node-outside-zone.tex`: overlaps and child-outside-zone violations must trigger `build` ERROR (exit `2`).

## Usage

```bash
python skills/thesis-figure-skill/references/eval/runner.py
# Filter by substring:
python skills/thesis-figure-skill/references/eval/runner.py -k skeleton
# Also refresh lightweight 120 DPI skeleton preview PNGs:
python skills/thesis-figure-skill/references/eval/runner.py --update-previews
```
