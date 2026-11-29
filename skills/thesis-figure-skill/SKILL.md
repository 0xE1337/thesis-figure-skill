---
name: thesis-figure-skill
description: |
  Generate publication-grade academic figures: cross-platform, by-construction LaTeX/TikZ (optional draw.io XML).
  Use for academic architectures, pipelines, protocols, math/geometry figures, reference replication, draw.io roadmaps, or saving .tex skeletons — 论文配图、学术架构图、流程图、复刻参考图、draw.io 技术路线图，或把已有 .tex 沉淀为新骨架。
---

# Thesis Figure Skill

Produce vector figures reviewers grasp in **5 seconds**: **by-construction layout + Classic draw.io shadow-free aesthetic + static sans-serif fonts + zero-token geometric gate**.

- **Default: LaTeX/TikZ** (vector, exact math). **Never** use matplotlib or HTML/SVG.
- **draw.io**: Load `references/drawio-modes.md` only for editable draw.io / gradient roadmaps; validate via `figtool.py drawio-check --render`.
- **Paths**: `scripts/...` and `references/...` resolve from `<SKILL_DIR>` (this file's folder); pass `<SKILL_DIR>/scripts/figtool.py` cross-directory.

## Workflow (Step 0 -> Step 4)

### Step 0: Environment Probe (once/session)
```bash
python <SKILL_DIR>/scripts/figtool.py env
```
Missing `xelatex`: ask user to install TeX Live (macOS/Linux) or MiKTeX (Windows) — never auto-install. Missing `pymupdf`: `pip install pymupdf`.

### Step 1: Routing & 4-Line Contract

| Mode | Trigger | Path |
|---|---|---|
| **Template Reuse** | Reuse / fits Skeleton A–H | Pick skeleton -> copy verbatim -> replace semantics & rewire |
| **Original Design** | Scratch / bespoke / replicate / >= 3 edits | Start from `tikz-template.tex`, build by construction, embed charts/math |
| **Save to Library** | Store `.tex` as skeleton | Skip below; load `references/save-skeleton.md` |

- **Clarify once**: Start if mode/tier is clear; else check `references/tikz-snippets/README.md` (Reuse if <= 2 edits, else Original) and ask **one brief question** combining **route** + **tier** (Minimal 5–12 / Medium 12–25 / Complex with Hero & charts).
- **4-Line Contract** (top `.tex` comment): Core claim, archetype & print width (Chinese default `15.5cm`), Hero vs supporting, deletion test (`references/design-and-review.md` §1).

### Step 2: Author By-Construction TikZ

Load once/session (**never** re-read on fixes): `references/tikz-engineering.md`, `references/design-and-review.md`.

**Core Invariants**:
1. **Theme & Language**: Default **Classic draw.io** (`references/tikz-template.tex`: static sans-serif stack, `#000000` `inkMain`, `aca*` palette, `viz*` charts, `bending`; white bg, zero `drop shadow`, darkened headings, <= 4–5 hues + 1 Hero).
   - Optional alternate theme: **Vivid Academic / Theory Card** (crisp white cards + vivid jewel borders for math/crypto/theory papers; load `references/tikz-colors.md` on demand).
   - **Match diagram language strictly to the user's input language** (Chinese prose -> Chinese labels + static CJK sans-serif font cascade; English prose -> English labels).
2. **By-Construction**: Centralize spacing constants; position macro blocks via `positioning`/`matrix`/`chains`; wrap zones on `background` with `fit=` (named nodes/coords only); put `align=center` **after** `text width=...`; center titles with `calc` midpoint; local coords only inside `scope[shift={(parent.center)}]` for micro-charts.
3. **Arrows & Routing**: Use only template styles (`arrow`, `arrow thick`, `arrow thin`, `arrow short`, `vec_arrow`, `biarrow`, `residual`, `leader`, `fan_trunk`+`fan_stub`); forbid `Stealth[scale=...]`. Use `arrow short` for gaps `< 1.2cm`; forbid `rounded corners` on single-segment `--`; route non-aligned links 90° orthogonal and avoid `|-` piercing boxes.
4. **No Topology Hijacking**: In Reuse, rewire conflicting edges by construction and purge stale labels.
5. **Zero Redundancy**: Expand Hero with sub-blocks/math; each micro-chart/panel must answer a unique question (no duplicate bottom strip).
6. **XeLaTeX Traps**: Forbid CJK `rotate=`, CJK in `\texttt`, `ucharclasses`, variable fonts; pure-English figures may omit `ctex`.

### Step 3: Build & Hard Gate
```bash
python <SKILL_DIR>/scripts/figtool.py build <file.tex> --print-width 15.5
```
`--print-width`: Chinese `15.5cm`; English single-col `8.5–11cm`; NeurIPS/ACL full-width `14–17cm`. Add `--geometry` for 3D/manifold math.

Zero-token pipeline: `lint -> xelatex -> Missing char & serif -> PyMuPDF geometry -> PNG`.
- **Badges & exit codes**: POSIX `0`=`PASS/WARN`, `1`=`CHECK_CANDIDATES` (`hard=0`, inspect visually, `--verbose`), `2`=`FAIL` (`hard>0`, fix to 0). **PowerShell collapses non-zero exits to `1`** — judge by header status badge & `hard=0` (or `--json`).
- **draw.io**: `python <SKILL_DIR>/scripts/figtool.py drawio-check <file.drawio> --render <out.png>` (XML/IDs/links/Z-order/overlaps/font/upright CJK vertical + 2x PNG).

### Step 4: Visual Review & Delivery

At `hard=0`, audit PNG via **5 Lenses** (`references/design-and-review.md` §3: hierarchy, routing, breathing room, semantic/math consistency, aesthetic conservation) + `candidate_errors`:
- **Surgical fixes**: List real defects + minimal edits; fix one class/round, re-run `build` (pivot after 2 failed rounds).
- **Replication**: `python <SKILL_DIR>/scripts/figtool.py diff <ref.png> <out.png>` (`--json`; structural SSIM, raw pixel SSIM, ratio drift; POSIX `0`=pass, `1`=low block); refine blocks `< 0.85` or drift `> 10%`.
- **Delivery**: Optionally dispatch 1 fresh-context reviewer for complex originals; deliver PNG & `.tex` paths at zero defects.

## On-Demand Reference Index

| Scenario | File |
|---|---|
| Layout, routing & XeLaTeX traps | `references/tikz-engineering.md` |
| Contract, aesthetics & 5-lens review | `references/design-and-review.md` |
| Preamble, fonts & canonical styles | `references/tikz-template.tex` |
| Skeleton library A–H & previews | `references/tikz-snippets/README.md` |
| Classic draw.io + Vivid Theory Card | `references/tikz-colors.md` |
| Layered architectures | `references/layered-architecture.md` |
| Sequence / protocol diagrams | `references/sequence-diagram.md` |
| Data pipelines | `references/data-pipeline.md` |
| Three-column mappings | `references/three-column-mapping.md` |
| Geometry & math figures | `references/geometry-math.md` |
| Embedded data visualizations | `references/data-visualization.md` |
| draw.io XML / roadmaps | `references/drawio-modes.md` |
| Save `.tex` as skeleton | `references/save-skeleton.md` |

> **Maintainers**: `python <SKILL_DIR>/references/eval/runner.py` | `python <SKILL_DIR>/scripts/figtool.py pack`
