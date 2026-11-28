# thesis-figure-skill

**[中文](README.md) | English**

> Host-agnostic AI Agent Skill: Paste thesis prose or upload reference figures to generate publication-grade academic diagrams (LaTeX/TikZ primary, on-demand draw.io XML)

Works across **Claude Code, Antigravity, Codex, Cursor, and GPT** agents with native **Windows / macOS / Linux** support — producing clean, by-construction vector diagrams without manual coordinate guesswork.

> Thesis prose/screenshot → 4-line Figure Contract → By-Construction TikZ → Single-command zero-token lint/compile/overlap check → Exception-only visual polish → Delivery

## What's New in v3

- **Authentic draw.io Classic Academic Aesthetic**: Uses exact standard draw.io pastel pairs (`#DAE8FC/#6C8EBF`, `#D5E8D4/#82B366`, `#FFE6CC/#D79B00`, `#E1D5E7/#9673A6`, `#F8CECC/#B85450`) with crisp `#000000` ink, clear data-viz accents (`#3B82F6`/`#8B5CF6`/`#6D28D9`), and shadow-free borders.
- **Portable Static Sans-Serif Typography (Win / Mac / Linux / Overleaf)**: Every `.tex` ships with a native XeLaTeX `\IfFontExistsTF` font cascade (`PingFang SC` → `Source Han Sans SC` → `Noto Sans CJK SC` → `Microsoft YaHei` → `FandolHei`; Latin `Helvetica Neue` → `Arial` → `Liberation Sans`), while automatically blocking serif SimSun fallback and missing glyphs.
- **Pure By-Construction Layout + Orthogonal Routing**: Eliminated conflicting absolute-coordinate instructions; enforces `positioning` / `fit` / `matrix` / `calc` + canonical arrow styles (`arrow`, `arrow short`, `fan_trunk` + `fan_stub`) + `bending` library to prevent diagonal connectors, floating tips, and cascading layout breakage.
- **85%+ Token Reduction**: Consolidated into a single self-contained skill; core [SKILL.md](skills/thesis-figure-skill/SKILL.md) trimmed from 60.9 KB to 7.7 KB (-87%), upfront mandatory rules reduced from ~239 KB to 27.5 KB (-88.5%), pruned 21 obsolete micro-snippets, and replaced verbose 19-item essays + mandatory 4-subagent loops with deterministic script checks + exception-only visual review.
- **Single Cross-Platform Python CLI (Zero Heavy Dependencies)**: Unified [figtool.py](skills/thesis-figure-skill/scripts/figtool.py) runs static lint, XeLaTeX compile, font/glyph verification, pure-PyMuPDF geometric overlap checking, and PNG rendering in one command — requiring only `xelatex` + `pymupdf` (no `bash`, `fc-list`, `pdftoppm`, `pdfplumber`, `opencv`, or `scikit-image`).
- **7 Refurbished Gold-Standard Skeletons (A–G)**: Added the missing **Skeleton A (Dual-Column Symmetric Architecture)** and elevated **Skeletons E & G** as Chinese thesis typography benchmarks, all verified by an automated regression suite.

## Gallery

### v3 Blind Cold-Start Showcases (with Compilable `.tex` Sources)

| EvoMind Multi-Agent Debate (ZH Original, [`.tex`](examples/11_evomind_multiagent.tex)) | GeoDiff-4D Geometry Diffusion (EN Original, [`.tex`](examples/12_geodiff_4d.tex)) | V2X Perception Architecture (Template Reuse, [`.tex`](examples/13_v2x_perception.tex)) |
|:---:|:---:|:---:|
| ![evomind_multiagent](examples/11_evomind_multiagent.png) | ![geodiff_4d](examples/12_geodiff_4d.png) | ![v2x_perception](examples/13_v2x_perception.png) |

### Data Visualization Hybrid

| Transformer + Attention Heatmap | zkSNARK Pipeline + Elliptic Curve | Diffusion U-Net + Loss Curve |
|:---:|:---:|:---:|
| ![transformer](examples/06_transformer.png) | ![zksnark](examples/07_zksnark.png) | ![diffusion](examples/08_diffusion.png) |

| Federated Learning + Radar Chart | GAT + Scatter Plot |
|:---:|:---:|
| ![fl_crypto](examples/09_fl_crypto.png) | ![gat](examples/10_gat.png) |

### Classic Diagram Types

| Compiler Pipeline | Sequence Interaction | Comparison Diagram |
|:---:|:---:|:---:|
| ![compiler_pipeline](examples/05_compiler_pipeline.png) | ![sequence_interaction](examples/01_sequence_interaction.png) | ![comparison](examples/02_comparison.png) |

| Layered Roadmap (draw.io) | Sidebar + Center Nested (draw.io) |
|:---:|:---:|
| ![layered_roadmap](examples/03_layered_roadmap.png) | ![sidebar_center](examples/04_sidebar_center.png) |

> Full version history available in [Releases](https://github.com/0xE1337/thesis-figure-skill/releases)

## Installation

### Method 1: CLI (Recommended)

```bash
npx skills add 0xE1337/thesis-figure-skill
```

### Method 2: `.skill` Archive

Download the self-contained [`thesis-figure-skill.skill`](thesis-figure-skill.skill) bundle from the repo root and upload it in any client supporting `.skill` imports.

### Method 3: Manual

Copy `skills/thesis-figure-skill/` into your AI agent's skills directory.

## Usage

### 3 Clear Modes

| Mode | Trigger | Description |
|------|---------|-------------|
| **Template Reuse** | "use a template" / matches skeletons A–G | Copy one of 7 regression-tested by-construction skeletons (including A Dual-Column and E/G Chinese benchmarks), replace content, and adapt topology cleanly |
| **Original Design** | "original layout", "design from scratch", "recreate this image" | Build from `tikz-template.tex` using by-construction idioms with embedded formulas and micro-charts |
| **Save to Library** | "save this `.tex` as a new skeleton" | Validate, standardize, render preview, and register a new reusable skeleton |

## Built-In Authentic draw.io Classic Palette

Predefined in `references/tikz-template.tex` (crisp `#000000` ink, shadow-free borders, paired with clear `#3B82F6`/`#8B5CF6`/`#6D28D9` embedded data-viz accents):

| Role | Border (`Line`) | Card (`Fill`) | Zone (`Bg`) | Typical Usage |
|------|-----------------|---------------|-------------|---------------|
| Blue (`acaBlue`) | `#6C8EBF` | `#DAE8FC` | `#F2F6FC` | General modules, inputs |
| Green (`acaGreen`) | `#82B366` | `#D5E8D4` | `#F2F8F1` | Outputs, contributions, gains |
| Orange (`acaOrange`) | `#D79B00` | `#FFE6CC` | `#FFF8EE` | Data flow, gating, emphasis |
| Purple (`acaPurple`) | `#9673A6` | `#E1D5E7` | `#F6F2F8` | Central Hero, core mechanism |
| Red (`acaRed`) | `#B85450` | `#F8CECC` | `#FDF3F2` | Warnings, loss, feedback loops |
| Gold (`acaGold`) | `#D6B656` | `#FFF2CC` | `#FFFBF0` | Annotations, stages, helper cards |
| Teal (`acaTeal`) | `#5A938E` | `#D6ECE9` | `#F2F9F8` | Security, verification, auxiliary |
| Grey (`acaGrey`) | `#666666` | `#F5F5F5` | `#F8F8F8` | Storage, infra, baselines |

## Requirements (Minimal & Cross-Platform)

Only two prerequisites on **Windows, macOS, and Linux**:

1. **TeX distribution** with `xelatex` & `ctex` (MiKTeX / TeX Live / MacTeX)
2. **Python 3.9+ & PyMuPDF**:
   ```bash
   pip install pymupdf pillow
   ```

Verify environment, build a figure, or run the regression suite:

```bash
# Check xelatex, PyMuPDF, and installed sans-serif fonts
python skills/thesis-figure-skill/scripts/figtool.py env

# All-in-one static lint + XeLaTeX build + glyph/font check + PyMuPDF overlap check + PNG render
python skills/thesis-figure-skill/scripts/figtool.py build figure.tex

# Run maintainer regression harness (7 skeletons A-G + negative gates)
python skills/thesis-figure-skill/references/eval/runner.py
```

draw.io XML files can be opened and edited directly at [app.diagrams.net](https://app.diagrams.net).

## License

MIT License
