# Data Visualization Templates (Native TikZ)

Use these native TikZ templates for embedded waveforms, spectrum bars, heatmaps, and mini-plots — pure TikZ `\draw plot` and `\fill` deliver publication-grade charts without `pgfplots`.

> **Token unity law**: All styles (`axis_arr`, `base_box`, `small_box`, `zone_box`, `arrow short`) and tokens (`viz*`, `heat*`, `mask*`, `aca*`, `ink*`) come directly from [`tikz-template.tex`](tikz-template.tex). Never use undefined legacy names (`waveBlue`, `barBlue`, `heatDeep`, `boxBg`).

## Data Integrity Laws (Highest Priority)

Hardcoded plot geometry easily diverges from printed numbers — a semantic bug geometric checkers cannot catch:

1. **Real Data vs Illustrative Conceptual Data**:
   - When real experimental results / benchmark tables are provided, **never fabricate, alter, or pad numbers**; if real data is required but missing, insert `[TODO: value]` and ask the user.
   - For a **conceptual method overview** designed from scratch without a data table, mathematically self-consistent illustrative numbers are permitted — explicitly note in the delivery message that they are illustrative placeholders ready to be replaced with real results.
2. **Visual Encoding ∝ Value (Baseline Law)**:
   - Bar length ∝ value; heatmap shade ∝ value; scatter position = data point; confusion matrix = actual counts.
   - **Bar / column charts MUST strictly use a zero baseline (starting at 0)** — truncating bar baselines (e.g., starting at 50%) distorts magnitudes and is an immediate reviewer red flag.
   - **Dynamic non-zero axes apply ONLY to line / scatter plots** (e.g., narrow-band `80%–95%` convergence curves), and MUST label the starting tick clearly.
   - **Post-render audit**: Confirm the tallest bar matches the largest number and bar ratios match value ratios (e.g., `96.4%` vs `74.6%` ≈ `1.29:1`).
3. **Equation Consistency**: Coordinates labeled on mathematical schematics (elliptic curves, vectors, phase portraits) must satisfy their stated equations.

**Ownership**: Core check of Step 4's **Semantic & Data Self-Consistency Lens**.

## Bidirectional Font-Size Bounds (Floor & Ceiling)

Specifying only a floor creates a one-way ratchet that overflows fixed canvases. Enforce both bounds:

| Element | Floor (Min) | Ceiling (Max) |
|---------|-------------|---------------|
| Box title / module name | `\small\bfseries` | `>= 2` tiers smaller than main figure title |
| Axis label | `\footnotesize` | `<=` in-box body text |
| Data annotation (%, value) | `\footnotesize` | `<=` annotated object's title |
| Formula | `\footnotesize` | `<=` box title |
| Legend text | `\footnotesize` | `<=` in-box body text |

- **Hard ban on `\tiny`** — unreadable after scaling 300dpi PNG to `15.5cm`. Secondary ticks / `annot` may drop to `\scriptsize` only if scaled size remains `>= 6.5pt`; all templates below use `\footnotesize`.

| Canvas State | Correct Tight-Space Action | Forbidden |
|--------------|----------------------------|-----------|
| **Unfixed** (early design) | Enlarge box; let canvas grow | Shrinking text below floor |
| **Fixed** (most cases) | (1) Tighten copy (2) Wrap 2 lines (3) Reflow local zone | **Enlarging text or boxes** (crushes borders) |

> **Empirical lesson**: Treating "enlarge boxes, never shrink text" unconditionally on a fixed canvas inflated body text `+23%` and titles `+38%` while locking canvas bounds — causing border collisions everywhere.

## Axis Labels & Mini-Plot Pitfalls (Top 5)

| Pitfall | Symptom | Fix |
|---------|---------|-----|
| x-title vs x-ticks | `"Iterations (×10³)"` hits `"400"` | Add `below=5pt` or `yshift=-6pt` |
| y-title vs y-ticks / CJK rotation | `"Loss"` hits `"0.5"` or CJK rotates badly | **Place horizontally above y-axis tip** (`anchor=south`, safe for EN & CJK; **never CJK `rotate=90`**) |
| Mini-plot x-label vs external text | In-box `"Epoch"` hits outside `"Local SGD"` | Shift `scope` up `0.3cm` or increase box height |
| **Bar-top values cut by gridlines** | Full-height gridlines cross labels (`ERROR:text-strikethrough`) | **Omit full-height gridlines across direct-labeled bar zones**; keep ticks only or stop short of labels |
| **Square marker mixed-unit collapse** | `\fill (\px-2.2pt,\py-2.2pt) rectangle ...` degrades unitless `\px` to `pt`, clumping at `(0,0)` | Always draw via node: `\node[rectangle, fill=vizRose, draw=white, line width=0.5pt, minimum size=4.4pt, inner sep=0pt] at (\px,\py) {};` |

**Mandatory habit**: Default every axis to `node[below=5pt, font=\footnotesize]` (x-axis) and horizontal `node[above=2pt, font=\footnotesize]` at the y-axis tip.

## Scale, Container Bounds & Horizontal Centering

- **Fill `>= 60%` of container area**: Center embedded plots cleanly — never drop a `1×1cm` plot in the corner of a `5×4cm` box.
- **Container bounds (`>= 0.3cm` padding on all sides)**:
  ```text
  Box y-range:    [center_y - height/2, center_y + height/2]
  Usable y-range: [center_y - height/2 + 0.3, center_y + height/2 - 0.8]  (top ~0.5cm title + pad)
  Content bottom: scope_shift_y - rows * row_height - label_height  >  usable_y_min
  ```
  Top overflow culprits: heatmap bottom captions (`~0.3cm`) and bar-chart x-axis labels (near `y ≈ -0.25`). Sum mandatory vertical budget before setting height:
  ```text
  Title (0.5cm) + Top pad (0.3cm) + Plot body + x-labels (0.4cm) + Bottom pad (0.5cm)
  -> Round box height up to 0.5cm; verify in comment:
  % Box: [y_bottom, y_top], label bottom: y_label, padding: y_label - y_bottom = Xcm OK
  ```
- **Horizontal centering**: `scope_shift_x = box_center_x - viz_width / 2` where `viz_width` includes y-labels, category labels (e.g., SHAP horizontal bars), right value labels, and endpoint thresholds. Keep error `<= 0.2cm` (`> 0.3cm` looks skewed).

## Waveform (Time-Domain Signal)

```latex
% Canonical axis_arr (never hand-write Stealth[scale=...])
\draw[axis_arr] (0.6,0.5) -- (0.6,4.0)
  node[above=2pt, font=\footnotesize] {Amplitude};
\draw[axis_arr] (0.6,0.5) -- (5.2,0.5)
  node[below=5pt, font=\footnotesize, pos=0.5] {Time};

% Superimposed waveforms (canonical viz* tokens)
\draw[vizBlue, thick, smooth, samples=80, domain=0.8:5.0]
  plot (\x, {2.2 + 0.85*sin((\x-0.8)*200) + 0.3*sin((\x-0.8)*500)});
\draw[vizPurple, thick, smooth, samples=80, domain=0.8:5.0]
  plot (\x, {2.2 + 0.65*sin((\x-0.8)*280+40) + 0.35*sin((\x-0.8)*150)});
```
- `samples=80` (`120` for dense waves) + `smooth`; stack high-frequency `sin` terms for noisy "Before" vs 1–2 low-frequency terms for smooth "After".

## Bar Chart / Frequency Spectrum

```latex
\draw[axis_arr] (0.6,0.5) -- (0.6,4.0)
  node[above=2pt, font=\footnotesize] {Magnitude};
\draw[axis_arr] (0.6,0.5) -- (5.2,0.5)
  node[below=5pt, font=\footnotesize, pos=0.5] {Frequency};

% Strict zero baseline (y=0.5); height proportional to value
\fill[vizBlue]            (0.90,0.5) rectangle (1.35,1.7);  % Low freq
\fill[vizPurple]          (1.50,0.5) rectangle (1.95,2.5);  % Mid freq
\fill[vizPurple!75!black] (2.10,0.5) rectangle (2.55,3.6);  % Dominant peak
\fill[vizBlue!60]         (2.70,0.5) rectangle (3.15,2.0);  % Mid freq

\draw[arrow short, color=vizPurple] (3.3,3.9) -- (2.4,3.65);
\node[font=\footnotesize, text=vizPurple!75!black] at (3.6,4.02) {Peak};
```
- **Zero baseline mandatory**; uniform bar width (`0.45cm`) and gap (`0.15cm`); omit full-height gridlines across direct-labeled values; strong accent (`vizPurple`/`vizBlue`) for proposed/peak vs neutral (`acaGreyFill`/`acaGreyLine` or `vizBlue!45`) for baselines.

## Line / Scatter Plot & Square Markers

```latex
% Dynamic non-zero y-axis allowed ONLY on line/scatter (narrow-band e.g. 80%-95%) with labeled start tick
\draw[vizBlue, line width=1.1pt]
  plot coordinates {(0.8,1.2) (1.8,1.9) (2.8,2.6) (3.8,3.1)};
% Square markers via \node[minimum size=...]; never mix unitless \px with pt arithmetic
\foreach \px/\py in {0.8/1.2, 1.8/1.9, 2.8/2.6, 3.8/3.1} {
  \node[rectangle, fill=vizBlue, draw=white, line width=0.5pt,
        minimum size=4.4pt, inner sep=0pt] at (\px,\py) {};
}
```

## Heatmap Matrix (Attention Weights)

```latex
% N x N diagonal-dominant heatmap (all-letter macros + built-in mask*/viz* ramp)
\pgfmathsetmacro{\hmX}{0.0}
\pgfmathsetmacro{\hmY}{0.0}
\foreach \row in {0,...,7} {
  \foreach \col in {0,...,7} {
    \pgfmathsetmacro{\dist}{abs(\row-\col)}
    \pgfmathsetmacro{\noise}{int(mod(\row*5+\col*3+\row*\col,4))}
    \pgfmathtruncatemacro{\score}{min(4, int(\dist + \noise/2))}
    \ifnum\score=0 \def\cellcol{maskHi}\fi            % Diagonal: #6D28D9
    \ifnum\score=1 \def\cellcol{vizPurple}\fi         % Tier 2: #8B5CF6
    \ifnum\score=2 \def\cellcol{vizPurple!55!white}\fi
    \ifnum\score=3 \def\cellcol{vizPurple!25!white}\fi
    \ifnum\score=4 \def\cellcol{maskLo}\fi            % Off-diagonal: #EDE9FE
    \fill[\cellcol] ({\hmX+\col*0.38},{\hmY+\row*0.35})
      rectangle ({\hmX+\col*0.38+0.36},{\hmY+\row*0.35+0.33});
    \draw[white, very thin] ({\hmX+\col*0.38},{\hmY+\row*0.35})
      rectangle ({\hmX+\col*0.38+0.36},{\hmY+\row*0.35+0.33});
  }
}
```
- Cell `0.36×0.33cm` with white `very thin` gridlines; recommended `6×6` to `10×10`.
- 5-step purple scale: `maskHi` → `vizPurple` → `vizPurple!55!white` → `vizPurple!25!white` → `maskLo`.
- 5-step blue scale: `heatHi!80!black` → `heatHi` → `heatMid` → `heatLo` → `acaBlueBg`.

## Before/After Mini-Plots

```latex
% Self-contained 8.4 x 3.4cm local scope (compilable drop-in)
\begin{scope}
  \pgfmathsetmacro{\waveY}{1.28}

  \fill[acaBlueBg, rounded corners=6pt, draw=acaBlueLine, line width=0.85pt]
    (0,0) rectangle (8.4,3.4);
  \node[font=\small\bfseries, text=inkMain] at (4.2,3.02) {SAB Effect Comparison};

  % Before (noisy multi-frequency)
  \fill[white, rounded corners=3pt, draw=acaGreyLine!50] (0.35,0.32) rectangle (4.00,2.62);
  \node[font=\footnotesize\bfseries, text=inkMain] at (2.175,2.34) {Before SAB};
  \draw[vizBlue, thick, smooth, samples=70, domain=0.55:3.80]
    plot (\x, {\waveY + 0.40*sin((\x-0.55)*380) + 0.20*sin((\x-0.55)*850) + 0.12*sin((\x-0.55)*1400)});

  % After (smooth fundamental only)
  \fill[white, rounded corners=3pt, draw=acaGreyLine!50] (4.40,0.32) rectangle (8.05,2.62);
  \node[font=\footnotesize\bfseries, text=inkMain] at (6.225,2.34) {After SAB};
  \draw[vizPurple, thick, smooth, samples=70, domain=4.60:7.85]
    plot (\x, {\waveY + 0.40*sin((\x-4.60)*380)});
\end{scope}
```
- Equal panel widths and amplitudes; "Before" mixes `3+` `sin` harmonics while "After" retains only the fundamental.

## Translucent Filter Overlay

```latex
% Overlaid on spectrum bar axes (x in [0.90, 3.15], baseline y=0.5)
\fill[vizPurple, opacity=0.18]
  (0.90,0.5) -- (0.90,3.4)
  .. controls (1.60,3.3) and (2.20,1.6) ..
  (3.15,0.9) -- (3.15,0.5) -- cycle;
```

## Canonical Palette (`tikz-template.tex` Single Source of Truth)

| Built-in Token | Hex | Purpose |
|----------------|-----|---------|
| `vizBlue` | `#3B82F6` | Primary wave / bars / Series 1 |
| `vizPurple` | `#8B5CF6` | Secondary wave / highlight bar / Series 2 |
| `vizGreen` | `#22C55E` | Positive gain / Series 3 |
| `vizTeal` | `#14B8A6` | Auxiliary series / Series 4 |
| `vizAmber` | `#F59E0B` | Baseline comparison / Series 5 |
| `vizRose` | `#EF4444` | Emphasis / drop / anomaly / Series 6 |
| `heatLo` / `heatMid` / `heatHi` | `#DBEAFE` / `#93C5FD` / `#3B82F6` | Blue heatmap ramp (light → deep) |
| `maskLo` / `maskHi` | `#EDE9FE` / `#6D28D9` | Purple attention ramp (light → deep) |
| `acaBlueBg` / `acaBlueFill` / `acaBlueLine` | `#F5F9FF` / `#DAE8FC` / `#6C8EBF` | Outer frame wash / header fill / border |
| `acaGreyFill` / `acaGreyLine` | `#F5F5F5` / `#666666` | Baseline fill / grid & secondary border |

**Multi-series fixed sequence** (zero extra `\definecolor`): `1. vizBlue (#3B82F6)` → `2. vizPurple (#8B5CF6)` → `3. vizGreen (#22C55E)` → `4. vizAmber (#F59E0B)` → `5. vizRose (#EF4444)` → `6. vizTeal (#14B8A6)` → `7. acaGreyLine (#666666, dashed classical baseline)`.

## Hybrid Figures (Architecture + Embedded Plots)

Embed mini-plots **only in modules carrying quantitative signals** (target **`30–50%`** of modules; `< 20%` looks plain, `> 60%` crowds out legibility):

```latex
\begin{tikzpicture}[node distance=0.8cm and 1.2cm]
  \node[base_box, fill=white, draw=acaBlueLine,
        minimum width=5.2cm, minimum height=4.2cm] (moduleA) at (0,0) {};
  \node[small_box, fill=acaGreenFill, draw=acaGreenLine,
        right=1.4cm of moduleA] (moduleB) {Text-Only Logic Module};

  \begin{scope}[shift={(moduleA.center)}]
    % Local coordinates for embedded axes, bars, heatmaps, etc.
  \end{scope}

  \draw[arrow] (moduleA.east) -- (moduleB.west);
\end{tikzpicture}
```

| Box Type | Min Size | Role |
|----------|----------|------|
| Standard (`base_box` / `small_box`) | `3.0 × 1.0cm` | Title + 1–2 description lines |
| Visualization container | `5.0 × 4.0cm` | Title + mini-plot + labels (`1.5–2×` larger for visual hierarchy) |

Keep soft `aca*Fill`/`aca*Line` for structural blocks, pure `fill=white` for large statistical panels, and vivid `viz*`/`heat*`/`mask*` for plotted data.
