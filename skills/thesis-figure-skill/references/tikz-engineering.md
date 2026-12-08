# TikZ Engineering Spec: By-Construction Layout, Canonical Arrows & Traps

> **Single engineering source of truth**: Every TikZ figure starts from [tikz-template.tex](tikz-template.tex) and follows all rules below.

---

## 1. Five Laws of By-Construction Layout

**Core principle**: Write a constraint graph and let TikZ compute positions; never hand-compute macro `(x,y)` coordinates. One spacing tweak reflows the entire diagram cleanly.

1. **Centralize rhythm constants**: Declare column widths, row heights, and gaps once at the top (`\newlength{\colw}`, `\def\gap{...}`, `node distance=...`) and reference them everywhere downstream.
2. **Position macro modules relatively**: Anchor only the first node at `(0,0)`; build the rest with `right=of`, `below=of`, `\matrix`, or `chains`.
   - **Multi-stage by-construction anchors (reserve `>= 0.7cm` corridors between sibling zones; never fall back to overlapping manual coordinates)**:
     ```latex
     \node[box] (s1_a) at (0,0) {...};                                   % Only first node anchored; use below=of inside zone
     \begin{pgfonlayer}{background}\node[zone, fit=(s1_a)(s1_b)] (zone1) {};\end{pgfonlayer}
     \node[box, right=1.1cm of zone1.east, anchor=west] (s2_a) {...};    % Horizontal sibling zone >=0.7cm corridor
     \node[box, below=0.9cm of zone3.south, anchor=north] (s4_a) {...};  % Lower row relative to zone3.south
     ```
   - **Local embedded micro-chart exception** (heatmap grids, bar charts, curves): local coordinates are permitted inside `\begin{scope}[shift={(parent.center)}]` so the chart moves automatically with its parent card.
3. **Attach connectors only to node anchors**: Route with `(A.east) -- (B.west)`, `(A.south) |- (B.west)`, or `($(A.south)+(0,-0.6)$)` — never copy raw border coordinates.
4. **Use `fit` for containers and `text width` for wrapping**:
   - Place zone frames on `\begin{pgfonlayer}{background}` using `fit=(n1)(n2)...`. For equal-width stacked layers, place two zero-size horizontal reference points `(L_ref)`/`(R_ref)` and include both in every layer's `fit`.
   - **`fit=` accepts ONLY named nodes or `\coordinate` (e.g. `fit=(n1)(p_br)`), NEVER raw numeric coordinates `(x,y)`** (which crashes XeLaTeX; define `\coordinate (p_br) at (...);` first and pass `(p_br)`).
   - Wrap long labels with `text width=...cm, align=center` so overflowing text cannot blow past `minimum width` into neighbors. **Warning**: `text width=X` renders at **`X + 2×inner xsep`** (`base_box` defaults to `inner xsep=8pt`, adding `~0.56cm`) and **resets/overrides `base_box`'s preset `align=center`**. Always budget the `2×inner xsep` margin and explicitly write `align=center` (or `align=flush left` / `align=flush right`) **after** `text width=...`!
5. **Center titles with `calc` midpoints**:
   ```latex
   \coordinate (mid) at ($(left_node.north west)!0.5!(right_node.north east)$);
   \node[font=\sffamily\large\bfseries, anchor=south] at ($(mid)+(0,0.65)$) {Figure Title};
   ```

---

## 2. Canonical Arrows & Pure Orthogonal Routing

Use only the predefined styles from `tikz-template.tex`. **Never hand-write `-{Stealth[scale=X]}`**, and **always load `\usetikzlibrary{bending}`**.

| Scenario | Required Style | Key Rule |
|---|---|---|
| Standard connector (gap `>= 1.2cm`) | `arrow` / `arrow thick` / `arrow thin` | Vary line weight by priority (`1.4 / 0.95 / 0.65pt`, matching `tikz-template.tex`); tip scales automatically |
| Short connector (gap `< 1.2cm`) | **`arrow short`** | Compact `3.2pt` tip prevents "arrowhead with no shaft" |
| Math / 3D geometric vectors | **`vec_arrow`** | `shorten <=0pt, shorten >=0pt` so tips touch perpendicular feet / right-angle marks with zero gap |
| Bidirectional / symmetric link | `biarrow` | Never use one-way arrows for symmetric links, nor double-headed arrows for 1-to-N broadcasts |
| Feedback / residual skip | `residual` | Route on an outer rail `>= 1.0cm` outside all zones; never coincide with dashed zone borders |
| Annotation callout | `leader` | Any explanation or step label spaced `> 0.3cm` from its target needs a leader line |
| 1->N fan-out / N->1 fan-in | `fan_trunk` + `fan_stub` | Draw trunk and crossbar with `fan_trunk` (no tip, no shorten) and terminal drops with `fan_stub` (`shorten <=0pt` joins crossbar seamlessly); keep trunk and branches the same color |

### Routing Geometry Laws

- **Keep aligned links straight**: Nodes sharing x or y connect directly via `(A.east) -- (B.west)` with no unnecessary bends; **never add `rounded corners` to a single-segment `--` path** (creates ghost arcs at endpoints).
- **Strict 90° orthogonal bends**: Route non-aligned links strictly orthogonally (`|-`, `-|`, or shared x/y waypoints) with `rounded corners=5pt`; forbid accidental shallow slopes.
- **`|-` / `-|` obstacle-avoidance rule**: Only use `(A.south) |- (B.west)` when `A.x` lies outside `B`'s horizontal span; otherwise the horizontal leg pierces `B`. Use an explicit exterior waypoint instead:
  ```latex
  \coordinate (wp) at ($(B.west)+(-0.6,0)$);
  \draw[arrow, rounded corners=5pt] (A.south) |- (wp) -- (B.west);
  ```
- **Tree fan-out template (1->N downward/rightward)**:
  ```latex
  \coordinate (sp) at ($(src.south)+(0,-0.6)$);
  \draw[fan_trunk] (src.south) -- (sp);
  \draw[fan_trunk] (sp -| tgt1.north) -- (sp -| tgt3.north);
  \foreach \t in {tgt1,tgt2,tgt3} {
    \draw[fan_stub] (sp -| \t.north) -- (\t.north);
  }
  ```
- **Junction dots**: When drawing a junction dot, no segment entering or leaving the dot carries a tip — only the final segment reaching a target box carries an arrowhead.
- **Long U-loops (`> 10cm`)**: Split into three segments (`tipless exit` + `tipless long rail` + `arrowed entry`) sharing named `\coordinate`s so a single long path with `rounded corners` never distorts.
- **Edge-label placement**: Place labels in open space beside straight segments (`above=2pt` / `right=3pt`); place cross-column labels inside the origin column (`pos=0.22`) away from borders. **Place outer vertical rail labels in the empty corridor between the rail and zone (`left=3pt` / `right=3pt`)** for zero border clashes; add `fill=white, fill opacity=0.92, inner sep=1.5pt` only when forced to sit directly over a line.
- **Sub-notes inside boxes**: Put secondary descriptions on a second line inside the box (`\\ {\scriptsize\color{inkSub} note}`) rather than floating below the box where downward arrows pierce them.

---

## 3. Typography, Fonts & Print Sizing

- **Cross-platform static sans-serif stack**: Use `tikz-template.tex`'s `\IfFontExistsTF` cascade (CJK: `PingFang SC` -> `Source Han Sans SC` -> `Noto Sans CJK SC` -> `Microsoft YaHei` -> `FandolHei`; Latin: `Helvetica Neue` -> `Arial` -> `Liberation Sans` -> `DejaVu Sans`).
  - **Never use variable fonts** (e.g. `Inter`, `NotoSansSC-VF`): Windows MiKTeX `dvipdfmx` silently fails with a fatal error and writes a corrupted PDF.
  - **Never fall back to serif Songti/SimSun**: `figtool.py` blocks this automatically.
- **Strict language parity**: Match the user's input language (Chinese prose -> Chinese UI labels + standard English acronyms/math; English prose -> English labels). Avoid gratuitous parenthetical bilingual duplication.
- **Print-equivalent font size & box fill ceiling**:
  - Fix target print width `W_print` upfront (`15–16cm` Chinese thesis body, `8.5–11cm` English single-column/minimal, `14–17cm` NeurIPS/ACL full-width, `~22cm` landscape).
  - Keep print-equivalent minimum body text `>= 6.0–6.5pt` (`figtool.py build --verbose` prints `min_print_equiv_pt` excluding math subscripts). Note exact `ctex` (`c5size`) defaults: `\footnotesize = 7.5pt` and `\scriptsize = 6.5pt`, so keeping the TikZ canvas compact (`<= 19.0cm` wide) guarantees `\footnotesize` stays `>= 6.0pt` at `15.5cm` print width! Preserve refined publication typography: **card titles at `\small\bfseries` (`9pt`) and subtitles/body at `\footnotesize` (`7.5–8pt`)** (matching our `11_evomind` and `15_hetkv_serve` benchmarks), reserving `\scriptsize` only for compact axes/sub-tags. If text looks small at `15.5cm` print width, **keep the canvas compact (`<= 19.0–20.5cm`) or trim copy** — **NEVER globally inflate all cards to chunky `\normalsize\bfseries` (`10.5pt`) + `\small` (`9pt`)**.
  - Keep single-line text width `<= 80%–85%` of its box's inner width; otherwise shorten wording, wrap lines, or widen the box slightly.

---

## 4. Silent XeLaTeX & PGF Traps Quick Reference

| Trap | Symptom | Fix |
|---|---|---|
| `rotate=90` on a CJK node | Renders as unreadable solid blocks | Keep all CJK horizontal; stack characters on separate lines or place horizontally in a sidebar |
| `\texttt{...CJK...}` | Compile error or Missing character | Use `\texttt` only for pure ASCII identifiers/code |
| Bold Unicode circled digits `①②③` | Windows `Arial Bold` throws Missing character | Use `(1)(2)` or TikZ `circle` numbered badge nodes |
| `\usepackage{ucharclasses}` | Missing characters in mixed CJK/Latin TikZ nodes | Never load it; use `ctex` + `fontspec` |
| Incrementing `\pgfmathsetmacro` in `\foreach` | Value resets outside loop iteration | Use `\foreach [count=\i] \v in {...}` |
| `plot coordinates {\foreach ...}` | PGF does not expand loops inside coordinate lists | Create named `\coordinate (p\i)` in `\foreach` first, or write explicit coordinates |
| Unbraced `(\xA + 0.1, \y)` | Parser misplaces coordinate | Write `({\xA + 0.1}, \y)` or use `calc` `($...$)` |
| Macro name with digit+letter (`\v1x`) | Parsed as `1*x` | Use all-letter camelCase (`\vOneX`) |
| Double brackets `⟦ ⟧` (`\llbracket`) | Undefined control sequence | Load `\usepackage{stmaryrd}` |
| Long CJK y-axis label (`>= 4` chars) | Rotated label collides with ticks | Place horizontally above the top of the y-axis (`anchor=south`) |
| `text width=X` widens box & resets `align=center` | Actual width is `X + 2×inner xsep` (`+0.4–0.56cm`), expanding `fit` zones; `text width=` overrides `base_box`'s `align=center`, stretching CJK full-justification | Subtract `2×inner xsep` when budgeting width, and write `align=center` (or `align=flush left` / `align=flush right`) **after** `text width=...` |
