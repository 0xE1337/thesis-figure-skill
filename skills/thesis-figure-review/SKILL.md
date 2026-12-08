---
name: thesis-figure-review
description: |
  Independent reviewer-grade critique and quantitative audit for ANY academic figure (.png, .jpg, .pdf, .drawio, or .tex) — zero LaTeX required.
  Use standalone when the user asks to review, critique, audit, score, or diagnose an existing paper/thesis figure or screenshot, OR automatically during Step 4 of thesis-figure-skill / thesis-drawio on complex originals and reference replications — 论文配图评审、审图、检查配图质量、诊断重叠/字号/配色问题、独立审稿人复检。
  Read-only by default (never silently modifies source files); do NOT use for pre-draw design interviews (use thesis-figure-grill) or generating new diagrams from scratch (use thesis-figure-skill or thesis-drawio).
---

# Thesis Figure Review (Independent Academic Figure Referee)

Act as a demanding top-venue reviewer inspecting an academic figure with **quantitative measurements + 5-Lens visual rigor** — **zero LaTeX required** and **read-only by default**.

- **Dual-Use in the 4-Skill Workflow**:
  1. **Standalone Manual Review**: Audit ANY figure from ANY tool (PNG/JPG screenshot, PDF from TikZ/matplotlib/Illustrator/BioRender, `.drawio`, or `.tex`). Never silently edit files; deliver a crisp P0/P1/P2 report and let the user decide whether to apply fixes.
  2. **Automated Step 4 Gate**: Invoked on demand by `thesis-figure-skill` or `thesis-drawio` (ideally via a fresh-context reviewer subagent) for **Complex Originals** or **Reference Replications** (skip on routine template reuses to stay fast). Return actionable P0/P1 findings so the drawing pass fixes defects in one clean round.
- **Language parity & readability**: Write the entire review report in the **user's input language** (Simplified Chinese for Chinese prompts; English for English prompts). Lead with a **1-sentence plain-language conclusion** before technical tables, and translate status/verdict labels cleanly instead of dumping raw English enums (`READY`, `MAJOR_REVISION`) alone in Chinese reports.
- **Paths**: `scripts/...` and `references/...` resolve from `<SKILL_DIR>` (this file's folder).

## Workflow (Step 0 -> Step 3)

### Step 0: Environment Probe (once/session)
```bash
python <SKILL_DIR>/scripts/review_tool.py env
```
Zero LaTeX needed. Uses PyMuPDF (`pymupdf`) for `.pdf` geometry/font auditing and Pillow (`pillow`) for `.png`/`.jpg` resolution/margin/contrast auditing & `diff`; `.drawio` XML & `.tex` static lint run on Python stdlib alone.

### Step 1: Quantitative Measurement (Zero-Token Hard Facts)
Run the unified auditor before eyeballing pixels:
```bash
python <SKILL_DIR>/scripts/review_tool.py audit <file> --print-width 15.5
```
- `--print-width`: `15.5` for Chinese thesis, `8.5–11.0` for single-column English, `14.0–17.0` for double-column/NeurIPS, `22.0–25.0` for widescreen slide / landscape draw.io Mode D showcases. Add `--geometry` for 3D/manifold math PDFs.
- **Auto-dispatch by extension**:
  - `.pdf` -> PyMuPDF real print-equivalent font size, embedded font/Songti fallback, text overlap, text-border clash, node-outside-zone, line-through-node (add `--render <preview.png>` if no PNG exists yet).
  - `.drawio` -> 7-rule XML/ID/link/Z-order/overlap/font/upright-CJK check (add `--render <preview.png>` for 2× browser SVG preview).
  - `.tex` -> Read-only static lint (and automatically audits sibling `<stem>.pdf` if present, without compiling).
  - `.png`/`.jpg`/`.webp` -> Effective print DPI at `--print-width`, outer margin waste / tight crop, light-bg ink contrast, and aspect ratio.
- **Replication check (when reviewing against a reference image)**:
  ```bash
  python <SKILL_DIR>/scripts/review_tool.py diff <ref.png> <out.png>
  ```
- **PowerShell exit-code note**: Judge strictly by the header badge (`[PASS]`/`[WARN]`/`[CHECK_CANDIDATES]`/`[FAIL]`) and `hard=0` (or `--json`).

### Step 2: 5-Lens Visual Inspection (`read_file`)
Load `references/review-rubric.md` once/session and inspect the PNG (or rendered preview) with `read_file` across all **5 Lenses**:
1. **5-Second Claim & Hierarchy**: Instant focal Hero, clear reading direction, zero meta-jargon (`Module A` / `Phase 1: ...` filler), deletion-test discipline.
2. **Routing, Alignment & Topology**: Clean 90° orthogonal corridors (or deliberate smooth S-curves), zero arrow piercing boxes/text, symmetric baselines, clean breathing gaps (`4px` / `>= 0.25cm`).
3. **Typography, Scale & Wrapping**: Readable at target print width (`>= 6.0pt` / `>= 150–250 DPI`), zero clipped text, zero awkward English hyphenation or 1-char CJK orphan wraps, upright CJK vertical rails, zero Songti fallback.
4. **Semantic, Math & Data Consistency**: Symbols match formulas, mathematical plots/curves are geometrically accurate (points sit *on* curves), no redundant summary strips duplicating the main diagram.
5. **Aesthetic Conservation & Contrast**: Restrained palette (`<= 4–5` hues + 1 Hero), crisp high-contrast ink (`#000000` body, darkened colored headings), zero muddy `drop shadow` clutter, clean figure-ground contrast.

### Step 3: Deliver Severity-Ranked Report (Read-Only)
Classify every real defect strictly by impact (do NOT pad trivial nitpicks):
- **P0 (Blocker — must fix before submission)**: Text/box overlaps, clipped labels, missing/Songti glyphs, unreadable font `< 6pt` or `< 120 DPI` blurry raster, broken arrows/topology, mathematical contradictions. *(Do **not** escalate verbatim user-supplied domain terms or stylistic wording preferences to P0 — treat questionable naming/abbreviations as P1/P2 advisories unless they directly contradict equations or labels inside the figure.)*
- **P1 (Major — noticeably hurts publication polish)**: Weak focal hierarchy, cramped corridors, `120–199 DPI` borderline raster sharpness (`>= 200` PASS, `>= 300`/PDF recommended), inconsistent hues, uneven row heights, hyphenation/orphan wraps, excess blank margins, low-contrast text.
- **P2 (Optional Polish)**: Minor spacing symmetry or concise wording upgrades.

End with:
1. **Verdict**: Plain 1-sentence conclusion + status (`READY` / 可直接投稿 | `MINOR_REVISION` / 建议小修 | `MAJOR_REVISION` / 需大修后投稿).
2. **Concrete Surgical Fix List**: Exact node/label/parameter change per P0/P1 item (one defect class per line).
3. **Optional Handoff** *(standalone mode only)*:
   - If `.tex` or `.drawio` source is present: tell the user they can reply to apply P0/P1 fixes directly via **`thesis-figure-skill`** (`.tex`) or **`thesis-drawio`** (`.drawio`).
   - If auditing an external screenshot / exported `.png`/`.jpg`/`.pdf` without editable source: offer two clear paths — fix in their original authoring tool using the surgical list above, OR reply to redraw it cleanly from scratch as a crisp LaTeX/TikZ vector diagram (`thesis-figure-skill`) or editable `.drawio` file (`thesis-drawio`).

## Reference Index
- `references/review-rubric.md` — Full 5-Lens diagnostic rubric, severity calibration, format-specific traps, and output template.

> **Maintainers**: `python <SKILL_DIR>/references/eval/runner.py` | `python tools/sync_skills.py --check`
