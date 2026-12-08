<div align="center">

# thesis-figure-skill

**A Composable 4-Skill Academic Figure Workflow Suite for AI Agents**

Design grilling · By-construction LaTeX/TikZ · Zero-LaTeX editable draw.io · Independent quantitative review

**English** · [简体中文](README.zh-CN.md)

[Workflow](#workflow) · [Quick Start](#quick-start) · [Gallery (16/16)](#gallery) · [Palettes](#built-in-academic-palettes) · [Requirements](#requirements) · [Releases](https://github.com/0xE1337/thesis-figure-skill/releases)

Works with **Claude Code · Antigravity · Codex · Copilot CLI · Cursor · Claude.ai** on **Windows · macOS · Linux**

</div>

---

## Workflow

Use any single skill directly, or chain the complete pipeline from rough draft to reviewer-ready figure:

```mermaid
flowchart LR
    draft(["Paper Draft / Idea"])
    grill["thesis-figure-grill<br/>Pre-Draw Design Interview<br/>Optional · Zero Deps"]
    route{"Format"}
    tikz["thesis-figure-skill<br/>LaTeX / TikZ Vector<br/>Architectures · Pipelines · Math"]
    drawio["thesis-drawio<br/>Editable draw.io XML<br/>Roadmaps · Frameworks · Zero LaTeX"]
    review["thesis-figure-review<br/>Independent Figure Referee<br/>Audit + 5-Lens QA · Zero LaTeX"]
    existing(["Any Existing Figure<br/>.png · .pdf · .drawio · .tex"])

    draft -.->|"Vague / Dense"| grill
    grill -->|"Locked Contract"| route
    draft -->|"Direct"| route
    route -->|"LaTeX / Paper"| tikz
    route -->|"Word / PPT"| drawio
    tikz -->|"Auto on Complex"| review
    drawio -->|"Auto on Complex"| review
    existing -->|"Standalone"| review

    classDef ioStyle fill:#F5F5F5,stroke:#666666,stroke-width:1.2px,color:#111827
    classDef routeStyle fill:#FFFFFF,stroke:#666666,stroke-width:1.2px,color:#111827
    classDef grillStyle fill:#FFF2CC,stroke:#D6B656,stroke-width:1.5px,color:#111827
    classDef tikzStyle fill:#DAE8FC,stroke:#6C8EBF,stroke-width:1.5px,color:#111827
    classDef drawioStyle fill:#D5E8D4,stroke:#82B366,stroke-width:1.5px,color:#111827
    classDef reviewStyle fill:#E1D5E7,stroke:#9673A6,stroke-width:1.5px,color:#111827

    class draft,existing ioStyle
    class route routeStyle
    class grill grillStyle
    class tikz tikzStyle
    class drawio drawioStyle
    class review reviewStyle
```

### Which Skill Fits Your Task?

| Your Goal | Skill | What You Get | LaTeX Needed? |
|---|---|---|---|
| *"My draft is messy — help me plan what to show & cut before drawing."* | **[`thesis-figure-grill`](skills/thesis-figure-grill/SKILL.md)** | Locked **Figure Contract** (5s claim, deletion list, focal core, engine, palette) | **No** (zero deps) |
| *"Draw a crisp publication vector diagram for LaTeX / NeurIPS / thesis."* | **[`thesis-figure-skill`](skills/thesis-figure-skill/SKILL.md)** | Compilable `.tex` + 300 DPI `.png` (Skeletons A–H, originals, TikZ replication) | **Yes** (XeLaTeX) |
| *"Draw a grant/PPT roadmap I can drag-and-edit in draw.io or Word."* | **[`thesis-drawio`](skills/thesis-drawio/SKILL.md)** | Native editable `.drawio` XML + 2× `.png` (portrait Mode F & landscape Mode D) | **No** (Python + browser) |
| *"Critique an existing figure for overlaps, print font size & hierarchy."* | **[`thesis-figure-review`](skills/thesis-figure-review/SKILL.md)** | Read-only **P0/P1/P2** referee report + surgical fix list (never silently edits files) | **No** (Python) |

> Every folder under `skills/` is **100% self-contained** (zero cross-skill dependencies) and automatically matches diagram labels to your prompt language (**English or Simplified Chinese**).

---

## Quick Start

> **No CLI commands required.** After installing, just describe your figure in plain chat — your AI agent automatically selects the right skill, runs validation, and renders preview images.

### 1. Install

Pick your platform (install all 4 skills or only the subset you need):

#### Antigravity / Cursor / Universal (`skills.sh`)
```bash
npx skills add 0xE1337/thesis-figure-skill
```
*Antigravity also supports loading this repository directly as a single 4-skill plugin via the root [`plugin.json`](plugin.json).*

#### Claude Code / Codex / GitHub Copilot CLI (Auto-Updating Plugin)
```bash
# Claude Code
claude plugin marketplace add 0xE1337/thesis-figure-skill
claude plugin install thesis-figure-skill@thesis-figure-skill

# Codex
codex plugin marketplace add 0xE1337/thesis-figure-skill
codex plugin add thesis-figure-skill@thesis-figure-skill

# GitHub Copilot CLI
copilot plugin marketplace add 0xE1337/thesis-figure-skill
copilot plugin install thesis-figure-skill@thesis-figure-skill
```

#### Claude.ai / No Node.js (`.skill` Upload or Manual Copy)
- **Claude.ai**: Download any `.skill` bundle (`thesis-figure-skill.skill`, `thesis-drawio.skill`, `thesis-figure-grill.skill`, `thesis-figure-review.skill`) from [GitHub Releases](https://github.com/0xE1337/thesis-figure-skill/releases) and upload under **Settings -> Capabilities -> Skills**.
- **Manual copy**: Download this repo and copy any folder under `skills/` into your agent's skills directory (`.claude/skills/`, `.agents/skills/`, etc.).

### 2. Talk to Your Agent

Naming a skill explicitly guarantees exact routing; otherwise the agent routes automatically from intent:

```text
# Full chain: plan -> draw editable roadmap -> independent review
Use thesis-figure-grill to plan a vertical grant-proposal roadmap from this draft,
then build it with thesis-drawio and audit it with thesis-figure-review before delivery.

# Direct LaTeX/TikZ vector diagram
Draw a publication-grade architecture diagram for our dual-path conflict-gated medical LLM
(Original Design, Complex tier, 15.5cm print width).

# Direct editable draw.io roadmap (zero LaTeX)
Create an editable draw.io layered technical roadmap (portrait A4, Academic Blue-Grey)
for our microgrid resilience grant proposal.

# Standalone critique on ANY existing figure (zero LaTeX)
Use thesis-figure-review to audit fig2.pdf / screenshot.png at 15.5cm print width
for overlaps, print legibility, routing, and visual hierarchy.
```

---

## Gallery

All **16/16** showcases ship with complete, reproducible sources (**13 compilable `.tex` + 3 editable `.drawio`**).

### Architectures, Systems & Pipelines (`thesis-figure-skill` · LaTeX/TikZ)

| EvoMind Multi-Agent Debate<br>ZH Original · Skeleton H ([`.tex`](examples/11_evomind_multiagent.tex)) | GeoDiff-4D Geometry Diffusion<br>EN Original ([`.tex`](examples/12_geodiff_4d.tex)) | V2X Cooperative Perception<br>Template Reuse ([`.tex`](examples/13_v2x_perception.tex)) |
|:---:|:---:|:---:|
| ![evomind_multiagent](examples/11_evomind_multiagent.png) | ![geodiff_4d](examples/12_geodiff_4d.png) | ![v2x_perception](examples/13_v2x_perception.png) |

| EvoFold-Bind SE(3) Co-Design<br>EN AI4Science Original ([`.tex`](examples/14_evofold_bind.tex)) | HetKV-Serve KV-Cache System<br>ZH Systems Original ([`.tex`](examples/15_hetkv_serve.tex)) | FreqCD-Net Change Detection<br>ZH Skeleton A Reuse ([`.tex`](examples/16_freqcd_net.tex)) |
|:---:|:---:|:---:|
| ![evofold_bind](examples/14_evofold_bind.png) | ![hetkv_serve](examples/15_hetkv_serve.png) | ![freqcd_net](examples/16_freqcd_net.png) |

| MedVault-TEE Three-Column Mapping<br>ZH Original ([`.tex`](examples/19_medvault_tee.tex)) | CurateLM Web-Scale Pipeline<br>EN Medium-Tier Original ([`.tex`](examples/20_curatelm_pipeline.tex)) | ZKP Crowdsensing Comparison<br>ZH Comparison ([`.tex`](examples/02_comparison.tex)) |
|:---:|:---:|:---:|
| ![medvault_tee](examples/19_medvault_tee.png) | ![curatelm_pipeline](examples/20_curatelm_pipeline.png) | ![comparison](examples/02_comparison.png) |

### Protocols, 3D Math & Theory Cards (`thesis-figure-skill` · LaTeX/TikZ)

| ZK-BridgePay Cross-Chain Protocol<br>ZH Sequence Original ([`.tex`](examples/17_zk_bridgepay.tex)) | AuthMesh Zero-Trust Protocol<br>EN Sequence ([`.tex`](examples/22_authmesh_seq.tex)) |
|:---:|:---:|
| ![zk_bridgepay](examples/17_zk_bridgepay.png) | ![authmesh_seq](examples/22_authmesh_seq.png) |

| Riemannian Manifold & Vector Transport<br>Minimal 3D Math ([`.tex`](examples/21_riemannian_manifold.tex)) | zkSNARK Pipeline + Elliptic Curve<br>Vivid Academic / Theory Card ([`.tex`](examples/07_zksnark.tex)) |
|:---:|:---:|
| ![riemannian_manifold](examples/21_riemannian_manifold.png) | ![zksnark](examples/07_zksnark.png) |

### Editable Technical Roadmaps & Frameworks (`thesis-drawio` · Zero LaTeX)

**Mode F** = portrait A4 layered roadmaps for grant proposals & Word docs (`03`, `18`); **Mode D** = widescreen multi-engine framework for slides & system overviews (`04`). Open any `.drawio` file directly at [app.diagrams.net](https://app.diagrams.net) or draw.io Desktop to drag and edit freely.

| Smart Agriculture IoT Roadmap<br>Portrait Mode F · Forest Green ([`.drawio`](examples/03_layered_roadmap.drawio)) | Urban Low-Altitude UAV Swarm<br>Portrait Mode F · Academic Blue ([`.drawio`](examples/18_low_altitude_roadmap.drawio)) | Multi-Engine Threat Detection<br>Landscape Mode D · Quiet Slate ([`.drawio`](examples/04_sidebar_center.drawio)) |
|:---:|:---:|:---:|
| ![layered_roadmap](examples/03_layered_roadmap.png) | ![low_altitude_roadmap](examples/18_low_altitude_roadmap.png) | ![sidebar_center](examples/04_sidebar_center.png) |

---

## Built-In Academic Palettes

### TikZ Classic Palette (draw.io-Inspired)

Defined in [`skills/thesis-figure-skill/references/tikz-template.tex`](skills/thesis-figure-skill/references/tikz-template.tex) — crisp `#000000` body text, zero drop shadows, paired with high-contrast embedded chart accents (`#3B82F6` `#8B5CF6` `#6D28D9`):

| Semantic Role | Border (`Line`) | Card (`Fill`) | Zone (`Bg`) | Typical Usage |
|---|---|---|---|---|
| Blue (`acaBlue`) | `#6C8EBF` | `#DAE8FC` | `#F5F9FF` | General modules, inputs |
| Green (`acaGreen`) | `#82B366` | `#D5E8D4` | `#F4FAF4` | Outputs, contributions, gains |
| Orange (`acaOrange`) | `#D79B00` | `#FFE6CC` | `#FFFBF4` | Data flow, gating, emphasis |
| Purple (`acaPurple`) | `#9673A6` | `#E1D5E7` | `#F9F6FB` | Core Hero module, decision layer |
| Red (`acaRed`) | `#B85450` | `#F8CECC` | `#FEF6F6` | Warnings, loss, feedback loops |
| Gold (`acaGold`) | `#D6B656` | `#FFF2CC` | `#FFFDF5` | Annotations, stages, helper cards |
| Teal (`acaTeal`) | `#4D9E93` | `#D4F0EC` | `#F4FBFA` | Security, verification, auxiliary |
| Grey (`acaGrey`) | `#666666` | `#F5F5F5` | `#FAFAFA` | Storage, infra, baselines |

> **Alternate TikZ Theme**: For cryptography, math, or theory papers needing pure-white cards + jewel borders, switch to **Vivid Academic / Theory Card** in [`tikz-colors.md`](skills/thesis-figure-skill/references/tikz-colors.md) (see [`examples/07_zksnark.tex`](examples/07_zksnark.tex)).

### draw.io Color Schemes (`thesis-drawio`)

Defined in [`skills/thesis-drawio/references/drawio-modes.md`](skills/thesis-drawio/references/drawio-modes.md):

| Scheme | Palette Tone | Best For |
|---|---|---|
| **Scheme A** *(Default)* | Academic Blue-Grey | Grant proposals, CS/engineering roadmaps |
| **Scheme B** | Forest Green | IoT, agriculture, sustainability, ecology |
| **Scheme C** | Quiet Slate + Indigo + Mint | Landscape Mode D platforms, security & multi-engine frameworks |
| **Scheme D** | Indigo-Purple | AI/ML, bioinformatics, cognitive systems |

---

## Requirements

Only install prerequisites for the specific skill(s) you use — **3 of 4 skills require zero LaTeX**:

| Skill | LaTeX Needed? | Prerequisites |
|---|---|---|
| `thesis-figure-grill` | No | **None** |
| `thesis-drawio` | No | Python 3.9+ · Microsoft Edge / Google Chrome (or `drawio` CLI) · optional `pillow` for `diff` |
| `thesis-figure-review` | No | Python 3.9+ · `pip install pymupdf pillow` |
| `thesis-figure-skill` | Yes | TeX distribution with `xelatex` & `ctex` (MiKTeX / TeX Live / MacTeX) · `pip install pymupdf pillow` |

<details>
<summary><strong>CLI Reference (Invoked Automatically by Agents & Maintainer Eval Harness)</strong></summary>

```bash
# 1. TikZ diagrams (invoked automatically by thesis-figure-skill)
python skills/thesis-figure-skill/scripts/figtool.py env
python skills/thesis-figure-skill/scripts/figtool.py build figure.tex --print-width 15.5

# 2. Editable draw.io roadmaps (zero LaTeX)
python skills/thesis-drawio/scripts/drawio_tool.py env
python skills/thesis-drawio/scripts/drawio_tool.py check roadmap.drawio --render preview.png

# 3. Independent figure review (zero LaTeX; supports .pdf, .drawio, .tex, .png/.jpg)
python skills/thesis-figure-review/scripts/review_tool.py env
python skills/thesis-figure-review/scripts/review_tool.py audit figure.pdf --print-width 15.5

# Maintainers: sync core/ -> standalone scripts, check zero drift, run all 3 eval suites, pack dist/*.skill
python tools/sync_skills.py --sync --check --pack
python skills/thesis-figure-skill/references/eval/runner.py
python skills/thesis-drawio/references/eval/runner.py
python skills/thesis-figure-review/references/eval/runner.py
```

</details>

---

## License

MIT License
