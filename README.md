# thesis-figure-skill

**English | [简体中文](README.zh-CN.md)**

> Host-agnostic AI Agent Skill: Paste thesis prose or upload reference figures to generate publication-grade academic diagrams (LaTeX/TikZ primary, on-demand draw.io XML)

Works across **Claude Code, Antigravity, Codex, Cursor, and GPT** agents with native **Windows / macOS / Linux** support — producing clean, by-construction vector diagrams without manual coordinate guesswork.

> Thesis prose/screenshot → 4-line Figure Contract → By-Construction TikZ → Single-command lint/compile/overlap check → Exception-only visual polish → Delivery

## Gallery

### Full-Source Showcases (16/16 — 100% Ship with Compilable `.tex` or Editable `.drawio` Sources)

All 16 showcases below include complete reproducible sources (**13 LaTeX/TikZ `.tex` + 3 native `.drawio`**: Forest Green `03`, Slate Dark Mode D `04`, Academic Blue `18`).

| EvoMind Multi-Agent Debate (ZH Original · Skeleton H, [`.tex`](examples/11_evomind_multiagent.tex)) | GeoDiff-4D Geometry Diffusion (EN Original, [`.tex`](examples/12_geodiff_4d.tex)) | V2X Perception Architecture (Template Reuse, [`.tex`](examples/13_v2x_perception.tex)) |
|:---:|:---:|:---:|
| ![evomind_multiagent](examples/11_evomind_multiagent.png) | ![geodiff_4d](examples/12_geodiff_4d.png) | ![v2x_perception](examples/13_v2x_perception.png) |

| EvoFold-Bind SE(3) Protein-Ligand Co-Design (EN AI4Science Original, [`.tex`](examples/14_evofold_bind.tex)) | HetKV-Serve Heterogeneous KV-Cache System (ZH Systems Original, [`.tex`](examples/15_hetkv_serve.tex)) | FreqCD-Net Dual-Column Change Detection (ZH Skeleton A Reuse, [`.tex`](examples/16_freqcd_net.tex)) |
|:---:|:---:|:---:|
| ![evofold_bind](examples/14_evofold_bind.png) | ![hetkv_serve](examples/15_hetkv_serve.png) | ![freqcd_net](examples/16_freqcd_net.png) |

| ZK-BridgePay Cross-Chain Protocol Sequence Diagram (ZH Crypto Original, [`.tex`](examples/17_zk_bridgepay.tex)) | MedVault-TEE Healthcare Data Three-Column Mapping (ZH Original, [`.tex`](examples/19_medvault_tee.tex)) | CurateLM Web-Scale Corpus Pipeline (EN Medium-Tier Original, [`.tex`](examples/20_curatelm_pipeline.tex)) |
|:---:|:---:|:---:|
| ![zk_bridgepay](examples/17_zk_bridgepay.png) | ![medvault_tee](examples/19_medvault_tee.png) | ![curatelm_pipeline](examples/20_curatelm_pipeline.png) |

| Riemannian Gradient Descent & Vector Transport (Minimal 3D Math Original, [`.tex`](examples/21_riemannian_manifold.tex)) | AuthMesh Zero-Trust Protocol Sequence (EN Sequence, [`.tex`](examples/22_authmesh_seq.tex)) | ZKP Privacy-Preserving Crowdsensing Comparison (ZH Comparison, [`.tex`](examples/02_comparison.tex)) |
|:---:|:---:|:---:|
| ![riemannian_manifold](examples/21_riemannian_manifold.png) | ![authmesh_seq](examples/22_authmesh_seq.png) | ![comparison](examples/02_comparison.png) |

| zkSNARK Pipeline + Elliptic Curve (Vivid Academic / Theory Card Theme, [`.tex`](examples/07_zksnark.tex)) | Multi-Engine Cyber Threat Detection Framework (Landscape Slate Dark draw.io Mode D, [`.drawio`](examples/04_sidebar_center.drawio)) |
|:---:|:---:|
| ![zksnark](examples/07_zksnark.png) | ![sidebar_center](examples/04_sidebar_center.png) |

| Smart Agriculture IoT Layered Roadmap (Portrait Forest Green draw.io Mode F, [`.drawio`](examples/03_layered_roadmap.drawio)) | Urban Low-Altitude UAV Swarm Roadmap (Portrait Academic Blue draw.io Mode F, [`.drawio`](examples/18_low_altitude_roadmap.drawio)) |
|:---:|:---:|
| ![layered_roadmap](examples/03_layered_roadmap.png) | ![low_altitude_roadmap](examples/18_low_altitude_roadmap.png) |

> Version history available in [Releases](https://github.com/0xE1337/thesis-figure-skill/releases)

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
| **Template Reuse** | "use a template" / matches skeletons A–H | Copy one of 8 regression-tested by-construction skeletons (including A Dual-Column and E/G/H Chinese benchmarks), replace content, and adapt topology cleanly |
| **Original Design** | "original layout", "design from scratch", "recreate this image" | Build from `tikz-template.tex` using by-construction idioms with embedded formulas and micro-charts |
| **Save to Library** | "save this `.tex` as a new skeleton" | Validate, standardize, render preview, and register a new reusable skeleton |

> If your intent is unspecified, the agent checks skeleton fit first and asks one brief question combining **Template Reuse vs Original Design** and complexity tier (**Minimal / Medium / Complex**); explicit requests start immediately. Diagram language automatically matches your prompt language (English or Chinese).

Paste a paper excerpt or upload a reference screenshot directly in chat:

```text
Draw an architecture figure for the following method (original design, complex tier):

We propose a knowledge-graph-augmented medical LLM framework with dual-path conflict gating... (paste paper excerpt)
```

## Built-In Authentic draw.io Classic Palette

Predefined in `references/tikz-template.tex` (crisp `#000000` ink, shadow-free borders, paired with clear `#3B82F6`/`#8B5CF6`/`#6D28D9` embedded data-viz accents):

| Role | Border (`Line`) | Card (`Fill`) | Zone (`Bg`) | Typical Usage |
|------|-----------------|---------------|-------------|---------------|
| Blue (`acaBlue`) | `#6C8EBF` | `#DAE8FC` | `#F5F9FF` | General modules, inputs |
| Green (`acaGreen`) | `#82B366` | `#D5E8D4` | `#F4FAF4` | Outputs, contributions, gains |
| Orange (`acaOrange`) | `#D79B00` | `#FFE6CC` | `#FFFBF4` | Data flow, gating, emphasis |
| Purple (`acaPurple`) | `#9673A6` | `#E1D5E7` | `#F9F6FB` | Core module, decision layer |
| Red (`acaRed`) | `#B85450` | `#F8CECC` | `#FEF6F6` | Warnings, loss, feedback loops |
| Gold (`acaGold`) | `#D6B656` | `#FFF2CC` | `#FFFDF5` | Annotations, stages, helper cards |
| Teal (`acaTeal`) | `#4D9E93` | `#D4F0EC` | `#F4FBFA` | Security, verification, auxiliary |
| Grey (`acaGrey`) | `#666666` | `#F5F5F5` | `#FAFAFA` | Storage, infra, baselines |

> **Optional Alternate Theme**: Need crisp pure-white cards with vivid jewel borders for cryptography, math, or theory papers? Switch to the **Vivid Academic / Theory Card** palette documented in [`references/tikz-colors.md`](skills/thesis-figure-skill/references/tikz-colors.md) (see [`examples/07_zksnark.tex`](examples/07_zksnark.tex)).

## Requirements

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

# Cross-platform draw.io XML validation (syntax, IDs, edges, Z-order, overlaps, font/vertical checks) + 2x PNG preview
python skills/thesis-figure-skill/scripts/figtool.py drawio-check diagram.drawio --render preview.png

# Run maintainer regression harness (8 skeletons A-H + negative gates)
python skills/thesis-figure-skill/references/eval/runner.py
```

draw.io XML files can be opened and edited directly at [app.diagrams.net](https://app.diagrams.net).

## License

MIT License
