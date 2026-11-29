# Save-to-Library Channel (Promote an Existing `.tex` to a Skeleton)

> **When to load**: Only when the user explicitly asks to save an existing `.tex` figure into the template library as a reusable skeleton. `<SKILL_DIR>` refers to the directory containing `SKILL.md`.

## Procedure

1. **Compile & Hard-Gate Audit**: Run `python <SKILL_DIR>/scripts/figtool.py build <file.tex>`. Require **`hard=0`** and visually inspect the PNG for layout/aesthetic soundness; ask the user to fix issues first if any exist.
   - **Cross-platform status rule**: Windows PowerShell collapses all non-zero exit codes to `1`. Always judge pass/fail by the header status badge (`[PASS]` / `[WARN]` / `[CHECK_CANDIDATES]` / `[FAIL]`) and `hard=0` (or `--json`), never by exit code alone.
   - **Accepting `CHECK_CANDIDATES`**: Figures containing multi-layer embedded micro-charts (radar polygons, multi-series curves + shaded bands, contours) often emit `[CHECK_CANDIDATES]` (`hard=0`, POSIX exit `1`). Neither `WARN` nor benign `CAND` blocks promotion — if `hard=0` and visual inspection confirms every candidate is a benign micro-chart overlap with zero real overlap/strikethrough/aesthetic flaws, proceed.
2. **Structural Fingerprint Check**: Compare zone topology and visual structure against `<SKILL_DIR>/references/tikz-snippets/example-skeleton-*.tex` (currently A–H):
   - **`> 90%` identical**: Suggest reusing existing Skeleton `X`; if the user still wants to store it, save as `example-skeleton-{X}-variant-{topic}.tex` (do not consume a new letter).
   - **`50%–90%` similar**: Ask whether to save as a variant or a new skeleton.
   - **`< 50%` novel topology**: Assign the next free letter (`I–Z`), ask for a short kebab-case topic slug, and save as `example-skeleton-{letter}-{topic}.tex`.
3. **Standardize Preamble & Skeleton Header**: Verify the file uses `references/tikz-template.tex`'s cross-platform static sans-serif stack, Classic draw.io palette (or documented Theme 2 block if intentionally a theory-card skeleton), canonical arrow styles, `bending` library, and `border=18pt` (`18–20pt`), with zero `(Hero)` meta-jargon in visible text. **Replace the 4-line Figure Contract header with the standard skeleton header**:
   ```latex
   % =====================================================================
   % Skeleton <Letter> — <Concise Layout Archetype Name>
   % =====================================================================
   % LAYOUT MODEL (By-Construction):
   %   <Summarize macro topology by zone/row and key feedback loops>
   %
   % WHEN TO USE: <Target paper types, structural traits, and tasks>
   % CONSTRAINTS:
   % - Replace all node labels, equations, metrics, and dataset names; never let old edges hijack semantics.
   % - Keep cross-zone connectors strictly orthogonal; never put rounded corners on single-segment --; keep outer loops >= 1.0cm from zones.
   % - Keep all CJK labels horizontal, zero drop shadow, and zero meta-jargon like (Hero).
   % - <Add layout-specific pitfalls to watch out for>
   % =====================================================================
   ```
4. **Write, Render Preview, Sync Index & Verify Zero Regressions**:
   - Write to `<SKILL_DIR>/references/tikz-snippets/example-skeleton-*.tex`.
   - Render a lightweight preview and auto-clean temporary `.pdf`/`.aux`/`.log` artifacts:
     ```bash
     python <SKILL_DIR>/scripts/figtool.py build <path> --dpi 120 --clean -o <SKILL_DIR>/references/tikz-snippets/previews/<stem>.png
     ```
     (When micro-charts trigger `CHECK_CANDIDATES` / exit `1`, `--clean` still removes all temp files cleanly; `hard=0` means success.)
   - Append a row to the table in `<SKILL_DIR>/references/tikz-snippets/README.md`, and sync the skeleton letter range and count in both that file and `<SKILL_DIR>/SKILL.md` (Step 1 table & On-Demand Index).
   - Remind the user to customize layout-specific `CONSTRAINTS` as needed, then run the maintainer regression suite to confirm zero regressions:
     ```bash
     python <SKILL_DIR>/references/eval/runner.py
     ```
