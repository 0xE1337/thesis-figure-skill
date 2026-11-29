# TikZ Color Palettes & Contrast Reference

> **When to load**: `references/tikz-template.tex` already ships **Theme 1 (Classic draw.io)** out of the box, so standard diagrams do not need this file. Load it when reviewing contrast discipline or switching to **Theme 2 (Vivid Academic / Theory Card)**.

---

## Core Visual & Contrast Discipline

1. **Zero muddy gray, zero harsh neon**: Stick to calibrated academic hex pairs instead of ad-hoc RGB guesses.
2. **High-contrast ink (no washed-out text)**:
   - Body copy inside cards uses pure black `inkMain` (`#000000`); subtitles and connectors use dark charcoal `inkSub` (`#333333`).
   - **Never** use light border hexes (e.g. `#9673A6`, `#82B366`, `#6C8EBF`) directly as text color on tinted fills — darken colored titles/pills (`!65!black` or a dedicated deep heading token) or use pure black.
3. **Separate structure from data**: Use calm architectural palettes for system blocks, clear data-visualization hues (`#3B82F6` / `#8B5CF6` / `#6D28D9`) for embedded charts, and crisp white (`fill=white`) for large metric panels.
4. **Semantic consistency & grayscale legibility**: Keep the same entity in the same hue across main diagram, legend, and plots; cap at **4–5 primary hues + 1 Hero accent**; reserve red/green for negative/positive semantics; **zero `drop shadow`**.

---

## Theme 1 (Default): Classic draw.io Academic Palette

Built directly into `references/tikz-template.tex`. Ideal for system architectures, multi-stage ML/NLP/CV pipelines, federated/distributed frameworks, and Chinese/English theses.

| Semantic Role | Token Prefix | Border (`Line`) | Card Fill (`Fill`) | Zone Wash (`Bg`) |
|---|---|---|---|---|
| General module / input | `acaBlue` / `drawBlue` | `#6C8EBF` | `#DAE8FC` | `#F5F9FF` |
| Core output / innovation / positive | `acaGreen` / `drawGreen` | `#82B366` | `#D5E8D4` | `#F4FAF4` |
| Data flow / routing / highlight | `acaOrange` / `drawOrange` | `#D79B00` | `#FFE6CC` | `#FFFBF4` |
| Hero / high-level abstraction / decision | `acaPurple` / `drawPurple` | `#9673A6` | `#E1D5E7` | `#F9F6FB` |
| Critical op / warning / negative feedback | `acaRed` / `drawRed` | `#B85450` | `#F8CECC` | `#FEF6F6` |
| Annotation / stage / auxiliary card | `acaGold` / `drawGold` | `#D6B656` | `#FFF2CC` | `#FFFDF5` |
| Security / verification / aux feature | `acaTeal` | `#4D9E93` | `#D4F0EC` | `#F4FBFA` |
| Infrastructure / storage / baseline | `acaGrey` / `drawGrey` | `#666666` | `#F5F5F5` | `#FAFAFA` |

### Ink & Embedded Data-Visualization Tokens (Theme 1)

| Token | Hex | Usage |
|---|---|---|
| `inkMain` / `inkSub` / `inkMuted` | `#000000` / `#333333` / `#555555` | Pure-black body text / dark connectors & subtitles / axis ticks & notes |
| `vizBlue` / `vizPurple` / `vizGreen` | `#3B82F6` / `#8B5CF6` / `#22C55E` | Bar, line, and radar data series |
| `vizTeal` / `vizAmber` / `vizRose` | `#14B8A6` / `#F59E0B` / `#EF4444` | Secondary series & delta highlights |
| `heatLo` -> `heatMid` -> `heatHi` | `#DBEAFE` -> `#93C5FD` -> `#3B82F6` | Blue heatmap ramp |
| `maskLo` -> `maskHi` | `#EDE9FE` -> `#6D28D9` | Purple attention/mask ramp |

---

## Theme 2 (Optional): Vivid Academic / Theory Card Palette

Inspired by the repository showcase `07_zksnark.tex` (airy phase washes + crisp white equation/protocol cards + jewel-toned borders & headings).

- **When to use**: Cryptography, theoretical CS, math proofs, formal verification, and ICML / CRYPTO / IEEE S&P theory figures — especially when the user requests *"vivid academic"*, *"theory card"*, or *"zkSNARK style"*.
- **Visual signature**:
  - **Airy pastel zone washes** (`#F3F0FF` violet bg, `#EFF6FF` blue bg, `#ECFDF5` emerald bg) with subtle dashed inner container frames.
  - **Crisp pure-white (`#FFFFFF`) inner cards** (optionally paired with light jewel-tinted callout cards/pills like `#D1FAE5`, `#EDE9FE`, `#DBEAFE`, `#FEE2E2` for highlighted roles, equation badges, or warnings).
  - **Vivid high-contrast jewel borders & matching colored headings** (`#6D28D9` electric violet, `#2563EB` royal blue, `#059669` emerald, `#DC2626` crimson, `#D97706` amber), with deep heading inks (`#4C1D95`, `#1E40AF`, `#047857`, `#B91C1C`, `#B45309`) for effortless legibility.
  - **Optional serif math typography**: Pure-English theory figures may omit `\sffamily` / `ctex` to pair classic Latin Modern / Computer Modern serif text with math formulas (`figtool.py` only blocks CJK Songti/serif fallback; Latin serif passes cleanly). Keep the static CJK sans-serif font stack whenever Chinese labels appear.
  - **Zero `drop shadow`**: Pure-white cards resting on airy pastel zone washes provide crisp figure-ground separation without muddy shadows.

### Semantic Palette Table (Theme 2)

| Semantic Role | Token Prefix | Jewel Border (`Line`) | Heading Ink (`Head`) | Soft Pill / Fill (`Tint`) | Airy Zone Wash (`Bg`) |
|---|---|---|---|---|---|
| Circuit / primary phase / Hero | `vivViolet` | `#6D28D9` | `#4C1D95` | `#EDE9FE` | `#F3F0FF` |
| Commitment / protocol / math | `vivBlue` | `#2563EB` | `#1E40AF` | `#DBEAFE` | `#EFF6FF` |
| Prover / valid proof / positive | `vivEmerald` | `#059669` | `#047857` | `#D1FAE5` | `#ECFDF5` |
| Verifier / critical check / warning | `vivCrimson` | `#DC2626` | `#B91C1C` | `#FEE2E2` | `#FEF2F2` |
| Setup / parameter / accent badge | `vivAmber` | `#D97706` | `#B45309` | `#FEF3C7` | `#FFFBEB` |

### Copy-Paste Drop-In Block (Paste into `tikz-template.tex` Preamble)

```latex
% --- Theme 2: Vivid Academic / Theory Card Palette (zkSNARK-inspired, zero shadow) ---
\definecolor{vivVioletLine}{HTML}{6D28D9}  \definecolor{vivVioletHead}{HTML}{4C1D95}  \definecolor{vivVioletTint}{HTML}{EDE9FE}  \definecolor{vivVioletBg}{HTML}{F3F0FF}
\definecolor{vivBlueLine}{HTML}{2563EB}    \definecolor{vivBlueHead}{HTML}{1E40AF}    \definecolor{vivBlueTint}{HTML}{DBEAFE}    \definecolor{vivBlueBg}{HTML}{EFF6FF}
\definecolor{vivEmeraldLine}{HTML}{059669} \definecolor{vivEmeraldHead}{HTML}{047857} \definecolor{vivEmeraldTint}{HTML}{D1FAE5} \definecolor{vivEmeraldBg}{HTML}{ECFDF5}
\definecolor{vivCrimsonLine}{HTML}{DC2626} \definecolor{vivCrimsonHead}{HTML}{B91C1C} \definecolor{vivCrimsonTint}{HTML}{FEE2E2} \definecolor{vivCrimsonBg}{HTML}{FEF2F2}
\definecolor{vivAmberLine}{HTML}{D97706}   \definecolor{vivAmberHead}{HTML}{B45309}   \definecolor{vivAmberTint}{HTML}{FEF3C7}   \definecolor{vivAmberBg}{HTML}{FFFBEB}
\definecolor{vivRule}{HTML}{CBD5E1}        % Subtle dashed inner container stroke

% 4-layer stack: pastel phase wash -> dashed frame -> white card -> text/equations/plots
\pgfdeclarelayer{midground}
\pgfdeclarelayer{cards}
\pgfsetlayers{background,midground,cards,main}

% Unified prefix parameter #1 (pass vivViolet | vivBlue | vivEmerald | vivCrimson | vivAmber)
\tikzset{
    viv_zone/.style={rectangle, rounded corners=8pt, draw=none, fill=#1Bg, inner sep=12pt},
    viv_frame/.style={rectangle, rounded corners=6pt, draw=#1Line!45, dashed, line width=0.7pt, fill=none, inner sep=8pt},
    viv_card/.style={rectangle, rounded corners=6pt, fill=white, draw=#1Line, line width=1.15pt, inner sep=8pt, align=center, text=inkMain},
    viv_card_tint/.style={rectangle, rounded corners=6pt, fill=#1Tint, draw=#1Line, line width=1.15pt, inner sep=8pt, align=center, text=inkMain},
    viv_eq/.style={rectangle, rounded corners=3pt, fill=#1Tint, draw=#1Line!65, line width=0.65pt, inner xsep=6pt, inner ysep=5pt, font=\footnotesize, text=inkMain},
}
```

- **By-construction card rule**: **Never** nest `\tikz\node[viv_eq=...]` inside a `viv_card` node (nested `tikzpicture` inherits parent `text width`/`minimum height`). Instead, place headings, `viv_eq` pills, and micro-plots as sibling nodes on `main`, then wrap them via `fit=` on `cards` (`viv_card`), `midground` (`viv_frame`), and `background` (`viv_zone`).
- **Embedded lattices / plots**: Pass `--geometry` to `figtool.py build` when embedding 2D lattice grids or skewed coordinate plots so non-orthogonal lattice strokes/balls are not flagged as tilted diagram connectors.
