# Geometry & Mathematical Schematic — Specialized Rules

> **When to load**: User mentions "schematic", "principle diagram", "coordinate system", "manifold / geometric derivation", "math visualization", or combines geometric constructions with equations.

## Core Layout Principles

**Multi-zone composite vs Minimal single-canvas figure**:
- **Minimal single-canvas pure math/geometry figures** (e.g., a single manifold $\mathcal{M}\subset\mathbb{R}^3$, or one coordinate derivation + compact bottom `formula_box`): **exempt from `zone_box` / `zone_pill` and Hero cards** — keep an uncluttered white geometric canvas.
- **Multi-zone composite figures (by construction — never hand-compute macro zone coordinates)**:
  - Use local `\begin{scope}[shift={(panel.center)}]` coordinates only inside individual micro-plots/axes; position macro panels strictly by construction:
    ```latex
    % Left panel wrapped into left_zone via fit; right panel offset relative to left_zone
    \begin{scope}[shift={($(left_zone.east)+(1.0,0)$)}]
      % Local coordinates for right tree / geometric panel
    \end{scope}
    % Bottom formula bar centered on calc midpoint of upper zone bottoms
    \node[formula_box, anchor=north] (main_eq)
      at ($($(left_zone.south)!0.5!(right_zone.south)$)+(0,-0.8)$) {$...$};
    ```
  - Leave `0.8–1.2cm` gaps between regions, tinted with `acaBlueBg` / `acaPurpleBg` / `acaGreenBg`.
  - **Multi-zone composites only**: title each zone at the top with a bordered `zone_pill`, never bare unframed text.

**3D local-basis `scope` & label separation law (top pitfall)**:
- Projected 3D scopes (`\begin{scope}[x={(1.0cm,0.04cm)}, y={(-0.42cm,0.50cm)}, z={(0cm,1.02cm)}]`) transform unitless offsets like `+(0.1,-0.1)` through the skewed basis, causing severe label drift and collisions.
- **Hard rule**: Inside a 3D `scope`, **draw geometry and define named `\coordinate` anchors ONLY** (e.g., `(xk)`, `(gEuc)`, `(TaTR)`). Close the 3D `scope`, then place ALL labels outside in pure 2D paper coordinates with explicit `cm` offsets:
  ```latex
  \begin{scope}[x={(1.00cm,0.04cm)}, y={(-0.42cm,0.50cm)}, z={(0cm,1.02cm)}]
    \coordinate (xk)   at (-1.45, 0.45, -0.30);
    \coordinate (gEuc) at (-1.85, 0.72,  1.25);
    \draw[vec_arrow, color=acaRedLine!85!black] (xk) -- (gEuc);
  \end{scope}
  % ALL labels outside 3D scope in pure 2D cm coordinates (zero skew drift)
  \node[font=\sffamily\footnotesize, text=acaRedLine!85!black, anchor=south west]
    at ($(xk)!0.58!(gEuc)+(0.12cm, 0.12cm)$) {$\nabla f(x_k)$};
  ```

**Vector arrow precision (`vec_arrow` & zero `shorten`)**:
- Flowchart styles `arrow` / `arrow thick` carry `shorten >=2pt, shorten <=1pt`, detaching arrowheads by `2pt` from projection feet and 3D right-angle marks.
- Use [`tikz-template.tex`](tikz-template.tex)'s built-in **`vec_arrow`** (`shorten <=0pt, shorten >=0pt`), or explicitly pass `shorten <=0pt, shorten >=0pt` on custom-width vectors so tails and tips meet exact geometric points seamlessly.

**Geometry-mode verification (`--geometry`)**:
- Build 3D/geometric figures with **`python <SKILL_DIR>/scripts/figtool.py build <file.tex> --geometry --print-width 11.0`** (single-column / Minimal figures typically span `8.5–11cm`). `--geometry` relaxes flowchart-only `tilted-connector` and `line-crossing` warnings while keeping all overlap and overflow hard checks active.

**Coordinate axes & curves**:
- Use canonical **`axis_arr`** (never hand-write `Stealth[scale=...]`); put auxiliary grids (`acaGreyLine!15, thin`) on `background` so foreground curves and labels stay crisp.
- Use `smooth, samples=80` with tightly bounded `domain` so curves stay inside their panel.

**Tree structures**:
- Regular edges: `inkMuted!60, line width=0.75pt`; highlighted paths: `line width=1.4pt` colored arrows (`vizRose` / `acaPurpleLine!80!black`).
- **Distinct anchors for highlighted paths**: When regular and highlighted edges connect the same node pair, use distinct anchors (e.g., regular `h23.south west`, highlight `h23.south`) so thick strokes do not bury thin edges.
- **Mirror symmetry**: Left child from `.south west`, right child from `.south east`. Label siblings with lateral badges (`anchor=west/east`, light fill) rather than extra arrows; place verification callouts in side whitespace.
- **Dashed-box padding**: Keep points/labels `>= 0.3cm` inside dashed borders; favor lateral `anchor=west/east` placement.

## Cross-Region Connectors

- **Forbidden**: Long diagonal dashed lines from upper zones to a shared lower block (cluttered + triggers slanted-line warnings).
- **Correct**: Drop straight down `0.3–0.5cm` from the upper anchor, then bend orthogonally (`-|` or `|-`) with **`rounded corners=5pt`** into `.north west` / `.north east` (never add `rounded corners` to single `--` segments).
- Use muted strokes (`acaBlueLine!75` / `inkMuted`) and place labels ("Pairing", "Public Input") in open space beside the initial drop.

## Formula Boxes, Legends & Point Labels

- **Formula boxes**: Always use canonical **`formula_box`** (`inner sep=8pt`, core equations `\normalsize`/`\small`); place semantic term breakdowns below with short `leader` or `arrow short` pointers, spaced evenly.
- **Legends**: Never occlude formulas, axes, curves, or labels; keep `>= 0.3cm` between info boxes and `>= 0.5cm` from nearest content (open panel corner or centered bottom row).
- **Point labels**: Place coordinates (`(1, -1)`) and point names (`R'`) on the **outer side** of curves (away from convexity/trajectory), never riding curves or vector arrows; use short `leader` lines when tight; keep font `>= \footnotesize`.

## Self-Check Checklist

- [ ] Macro panels & formula bars positioned by construction (no hardcoded macro coordinates); local coordinates confined to micro-plot `scope`s
- [ ] Any 3D local-basis `scope` contains ONLY geometry and `\coordinate`; ALL labels sit outside in 2D `cm` coordinates
- [ ] Minimal single-canvas pure math figures omit `zone_box`/`zone_pill` & Hero cards; multi-zone composites include `zone_pill` titles
- [ ] Math vectors use `vec_arrow` (or explicit `shorten <=0pt, shorten >=0pt`) with seamless tips at projection feet / right-angle marks
- [ ] Curve `domain`s stay within panels; `border=18pt` preserved (`22–25pt` only if outer labels sit close to edges)
- [ ] Cross-region connectors use orthogonal routing + `rounded corners=5pt` (never on single `--`), zero long diagonal dashed lines
- [ ] Canonical `axis_arr` & `formula_box` used; highlighted tree paths differ in width, color, and anchor
- [ ] Point labels, vectors, curves, and legends are overlap-free; 3D geometry figures verified via `figtool.py build --geometry`
