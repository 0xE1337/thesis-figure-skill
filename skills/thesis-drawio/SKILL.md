---
name: thesis-drawio
description: |
  Generate editable publication-grade draw.io (.drawio XML) technical roadmaps, grant/proposal frameworks, and research showcase diagrams — zero LaTeX required.
  Use for editable .drawio diagrams, layered technical roadmaps (Mode F), landscape multi-engine frameworks (Mode D), Word/PPT-editable flowcharts, or replicating roadmaps into draw.io — draw.io 技术路线图、基金/开题报告框图、可编辑架构图、汇报流程图 XML、复刻为 draw.io。
  Do NOT use for LaTeX/TikZ vector diagrams (use thesis-figure-skill), pre-draw brainstorming interviews (use thesis-figure-grill), or standalone critiques of existing figures (use thesis-figure-review).
---

# Thesis draw.io Skill

Produce crisp, natively editable `.drawio` diagrams (editable at [app.diagrams.net](https://app.diagrams.net)) with **zero LaTeX dependency**: **strict Canvas-to-Font ratio + anti-monotony tier rhythm + 3-layer Z-order + headless-browser 2× PNG verification**.

- **Zero LaTeX**: Requires only Python 3.9+ (stdlib) + Microsoft Edge / Google Chrome (or `drawio` CLI) for 2× PNG preview; optional Pillow for `diff`.
- **4-Skill Workflow**: Optional pre-draw alignment via **`thesis-figure-grill`** -> build in **`thesis-drawio`** (editable `.drawio`) or **`thesis-figure-skill`** (LaTeX/TikZ) -> on-demand or standalone audit via **`thesis-figure-review`**.
- **Paths**: `scripts/...` and `references/...` resolve from `<SKILL_DIR>` (this file's folder).

## Workflow (Step 0 -> Step 4)

### Step 0: Environment Probe (once/session)
```bash
python <SKILL_DIR>/scripts/drawio_tool.py env
```
XML validation runs on Python stdlib alone; local Edge/Chrome (or `drawio` CLI) enables 2× headless PNG rendering.

### Step 1: Pick Mode, Scheme & Language
*(If a Locked Figure Contract from `thesis-figure-grill` is already present, follow it directly; for very vague drafts, optionally suggest `thesis-figure-grill` first.)*
- **Layout Mode**:
  - **Portrait Mode F (Default for roadmaps)**: `1000–1160px` width (recommended `1060px`), top dark banner + dual upright nav rails + 5–6 heterogeneous tiers (white driver cards -> amber challenge tier -> dashed process chain -> dark bridge -> 3-col Hero with 1 orange innovation column -> 2-col outlook).
  - **Landscape Mode D (Frameworks / platforms)**: `1160–1260px` width (recommended `1260px`), soft `#ECEFF1` backdrop + 4 cage-free tinted floating cards per side + short outer vertical tabs (`>= 14px` gap) -> 3-tier nested center (`24–30px` large radii) + dark slate-teal core.
  - **Other Modes (A/B/C/E)**: 3-column split, 3D/concentric pyramid, pipeline chain, or overview-expand-synthesize.
- **Color Scheme** (pick 1, global `shadow="0"`): **Scheme A** Academic Blue-Grey (default), **Scheme B** Forest Green (IoT/eco), **Scheme C** Quiet Slate + Indigo + Mint Teal (Mode D security/fusion), **Scheme D** Indigo-Purple (AI/bio).
- **Language parity**: **Match diagram labels strictly to the user's input language** (Simplified Chinese prose -> Simplified Chinese labels; English prose -> English labels).

### Step 2: Author Uncompressed Native `.drawio` XML
Load `references/drawio-modes.md` once/session for exact XML skeletons, Table A/B styles, and copy budgets.

**Hard Invariants**:
1. **Canvas & Typography Floor**: Width strictly `1000–1260px`; **zero text `< 12px`** AND **`fontSize / pageWidth >= 0.0095`** (`20–24px` title, `14–16px` headings/rails, `13–14px` body, `12–13px` keywords). Cards must be `65–80%` full (`12–16px` padding).
2. **Upright CJK Sidebars**: **NEVER** set `horizontal=0` or `rotation=-90/90` on CJK nodes (`ERROR:drawio-bad-vertical`). Always stack upright CJK with `html=1;whiteSpace=wrap;` + `<br>` (`&lt;br&gt;`) between characters. Pure-English side tabs may use `horizontal=0;`.
3. **Strict 3-Layer Z-Order**: Emit `<mxCell>` in exact paint order: **Layer 1** `*_bg` background containers (outer before inner, `parent="1"`) `<` **Layer 2** `edge="1"` connectors `<` **Layer 3** foreground banners, nav rails, cards, arrows, pills.
4. **Native Shapes & Clean Gaps**: Use `shape=mxgraph.arrows2.arrow;dy=0.45;dx=14;notch=0;` (`shaft_h = h * (1 - dy)`) for block arrows, `sourcePerimeterSpacing=4;targetPerimeterSpacing=4;` on straight connectors, `curved=1` for Mode D inner S-curves, and `absoluteArcSize=1;arcSize=D;` (`r = D/2`). Never mix CSS `linear-gradient` into XML.

### Step 3: Validate & Render 2× PNG
```bash
python <SKILL_DIR>/scripts/drawio_tool.py check <file.drawio> --render <out.png>
```
Runs 7 deterministic audits (`drawio-xml-error`, `missing/duplicate-id`, `broken-parent/edge`, `drawio-zorder`, `drawio-overlap`, `drawio-child-overflow`, `drawio-tiny-font`, `drawio-bad-vertical`) and renders a crisp 2× SVG-via-browser PNG.
- **Badges & exit codes**: POSIX `0`=`PASS/WARN`, `2`=`FAIL` (`hard>0`, fix to 0). **PowerShell collapses non-zero exits to `1`** — judge by header badge `[PASS]` & `hard=0` (or `--json`).

### Step 4: Visual Review & Delivery
`drawio_tool.py check` verifies XML geometry and font sizes, **not actual HTML line wrapping inside narrow cells** — ALWAYS inspect `<out.png>` via `read_file` across 5 lenses (`references/drawio-modes.md` §1.8: rhythm, font scale & fullness, alignment & zero border touch, orientation & HTML wrapping, palette & editability):
- **Replication**: `python <SKILL_DIR>/scripts/drawio_tool.py diff <ref.png> <out.png>` (`--json`; refine regions `< 0.85` or ratio drift `> 10%`).
- **Independent Review & Delivery**: For complex roadmaps/frameworks or reference replications, optionally invoke **`thesis-figure-review`** (fresh-context reviewer) before final delivery and resolve any P0/P1 findings. Deliver both native `.drawio` XML and rendered `.png` once `[PASS] ... | hard=0 cand=0 warn=0` and visually spotless.
- **Beginner Handoff Note**: End delivery with a 2-line practical tip in the user's language: the 2× `.png` can be inserted directly into Word / NSFC proposals / PowerPoint, and the `.drawio` file can be opened anytime at [app.diagrams.net](https://app.diagrams.net) or draw.io Desktop to drag boxes or tweak text freely.

## Reference Index
- `references/drawio-modes.md` — Full Mode A–F standards, Table A/B XML style palettes, CJK budgets, and optional HTML/SVG appendix.

> **Maintainers**: `python <SKILL_DIR>/references/eval/runner.py` | `python tools/sync_skills.py --check`
