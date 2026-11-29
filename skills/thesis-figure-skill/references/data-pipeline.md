# Data Pipeline Diagram — Specialized Rules

> **When to load**: User mentions "pipeline", "data flow", "data cleaning / filtering", "multi-stage processing", or progressive transformation, volume shrinkage, and branch-merge stages.

> **Engineering baseline**: All node, connector, and zone styles (`base_box`, `hero_box`, `small_box`, `blue_node`, `green_node`, `orange_node`, `purple_node`, `grey_node`, `zone_box`, `zone_pill`, `arrow`, `arrow thick`, `arrow short`, `residual`, `fan_trunk`, `fan_stub`) and tokens (`aca*`, `ink*`, `viz*`) inherit directly from [`tikz-template.tex`](tikz-template.tex). Never invent undefined names or reuse legacy aliases (`proc`, `arrow_data`, `drawOrangeLine`).

---

## 1. Layout Topology & Row Wrapping (No "Same-Direction Direct-Connect" Contradictions)

Exceeding 6 primary stages on one row creates a flat banner whose text shrinks below legibility. Pick one of **3 valid topologies**:

1. **Single-row compact backbone (`<= 6` stages, preferred)**:
   - Lay out source + 4–5 core stages via `right=\gap of ...`. Use **`arrow short`** (`color=inkMain` or `inkSub`) whenever gap `< 1.2cm` to avoid headless arrowheads.
   - Pair quantitative panels directly underneath, flush left/right with the backbone (§4), for a **1.7:1–2.0:1 venue-grade landscape ratio**.
2. **Multi-row True S-Curve (`7–12` chained stages)**:
   - Row 1 runs L→R (4–5 nodes), drops **straight vertically** from last `.south` to Row 2 rightmost `.north`, and runs Row 2 R→L (Row 3 drops from Row 2 leftmost, resuming L→R). Shortest connectors, zero detours, zero crossings.
3. **Two-row same-direction L→R (only when strict L→R reading is required on both rows)**:
   - Row 1's right output and Row 2's left input sit diagonally opposite — **never straight vertical**. Reserve a **`>= 1.2cm` unobstructed horizontal return corridor** between rows for a 4-segment `rounded corners=5pt` path:
   ```latex
   % Two L->R rows: dedicated clean horizontal return corridor between row zones
   \coordinate (ret_y) at ($(row1_zone.south)!0.5!(row2_zone.north)$);
   \coordinate (r2_in) at ($(row2_first.west)+(-0.65, 0)$);
   \draw[arrow, rounded corners=5pt]
     (row1_last.south) |- (r2_in |- ret_y) -- (r2_in) -- (row2_first.west);
   ```
   - Route cross-row shared parameters/inputs along an **outer corridor `>= 0.8cm` outside zones** (`residual` / `densely dashed` into target `.west`), never across intermediate zones.

---

## 2. Node Uniformity & Restrained Hierarchy (No Legacy Visio Shape Mix)

Top venues (NeurIPS / ICML / ACL / SOSP) reward clean rhythm — **never assign arbitrary shapes to every step**:

- **Regular stages**: Uniform rounded rectangles (`blue_node` / `orange_node` / `green_node`, based on `base_box`, `rounded corners=4pt`, `line width=0.85pt`), equal row height (`\stageH`), title + 1–2 method lines + 1 metric/throughput line.
- **Single Focal / Hero stage**: Pick **exactly 1** bottleneck or core innovation as **`hero_box`** (`line width=1.3–1.4pt`, taller `\heroH`, sole accent e.g. `acaPurpleFill`/`acaPurpleLine`) for 5-second reviewer lock-on.
- **Special shapes only when semantically justified**: `cylinder` (`shape border rotate=90, aspect=0.18, fill=acaGreyFill, draw=acaGreyLine`) for raw data lakes / persistent corpora; `diamond` or lightweight gated card only for genuine binary branch gates.
- **No ugly English hyphenation**: Add `\hyphenpenalty=10000 \exhyphenpenalty=10000` in preamble paired with sensible `text width` (before `align=center`).

---

## 3. Connectors, Medium-Tier Zones & On-Demand Legends

- **Canonical connectors only (zero `arrow_data` / `arrow_green`)**:
  - Primary flow: neutral **`arrow`** (`0.95pt inkSub`); emphasized output: **`arrow thick`** (`1.4pt inkMain` or `color=acaGreenLine!75!black`); short spans (`< 1.2cm`): mandatory **`arrow short`** (`0.8pt`). Never force thick orange arrows as the default backbone.
  - Fan-out / fan-in (`1→N`, `N→1`): **`fan_trunk` + `fan_stub`** zero-crossing buses; bends use **`rounded corners=5pt`** (never on single `--` segments).
  - Feedback / discard / bypass: **`residual`** (`densely dashed, rounded corners=5pt`) or `arrow, densely dashed, color=acaRedLine!85!black`.
- **Medium-tier zone restraint (`zone_box` + `zone_pill`)**:
  - Per [`design-and-review.md`](design-and-review.md) §1, group related stages into **2–3 soft equal-height zones** (`acaBlueBg`/`acaPurpleBg`/`acaGreenBg`) on `background` via `fit` (solid by default, optional `densely dashed`). **Never wrap each individual node in its own dashed box.**
- **On-demand legend (deletion test)**:
  - Omit bottom legends on single-flow Medium pipelines; add a compact centered legend (`fill=acaGreyBg, draw=acaGreyLine!65`, **`>= \footnotesize`**, never `\scriptsize`) only when `>= 3` distinct line/branch semantics appear.

---

## 4. Modern ML / LLM Pattern (Shrinkage Funnel + Domain-Mix Panels)

For LLM corpus curation and multimodal filtering, pair a **top filtering backbone** with **bottom flush-aligned dual quantitative panels** (Medium-tier high density; zero redundant summary strips):

1. **Pixel-exact flush alignment with the top backbone via `calc let`**:
   ```latex
   % Align bottom dual-panel width strictly flush with top row raw.west .. s5.east
   \path let \p1 = (raw.west), \p2 = (s5.east),
             \n1 = {\x2 - \x1},
             \n2 = {0.595*\n1 - 0.5*\mixGap},
             \n3 = {0.405*\n1 - 0.5*\mixGap}
         in
         node[base_box, fill=white, draw=acaBlueLine, minimum width=\n2,
              minimum height=\panelH, anchor=north west]
           (panelRet) at ($(raw.west |- z1.south)+(0,-\rowGap)$) {}
         node[base_box, fill=white, draw=acaGreenLine, minimum width=\n3,
              minimum height=\panelH, right=\mixGap of panelRet]
           (panelMix) {};
   ```
2. **Embedded Volume Retention & Shrinkage Funnel**:
   - Strict **zero baseline** per [`data-visualization.md`](data-visualization.md) (bar heights ∝ TB / token counts), mapping bar colors 1-to-1 to top stages (`acaGreyLine` → `vizBlue` → `vizPurple` → `vizAmber` → `vizGreen`).
   - Connect adjacent bars with **translucent filled trapezoids** (`\fill[acaBlueFill, opacity=0.65] ... -- cycle;`) **without dashed sloped top edges** (smoother look + avoids `CAND:line-through-node`); omit full-height gridlines across bar-top labels (prevents `ERROR:text-strikethrough`).
   - Put 1 compact summary callout in the natural upper-right whitespace above the decaying curve (net retention, total filtered, largest single-step drop).
3. **Final Corpus Domain-Mix Composition**:
   - Top **100% stacked horizontal bar** (thin white dividers + high-contrast `%` labels) + 4 detail rows below (swatch + domain + zero-baseline mini progress bar + `%` & absolute volume). Percentages MUST sum to **100%** and absolute volumes MUST sum to the final corpus total.

---

## 5. Self-Check Checklist

- [ ] `<= 6` major stages/row; multi-row uses True S-Curve or L→R with `>= 1.2cm` clean horizontal return corridor (zero cross-zone diagonals)
- [ ] 100% canonical `tikz-template.tex` styles/tokens (zero legacy `proc`/`arrow_data`/`drawOrangeLine`); bends use `rounded corners=5pt`
- [ ] Uniform rounded-rect stages (`cylinder` only for data lakes), exactly 1 Hero focal stage, 2–3 equal-height soft zones
- [ ] Short spans (`< 1.2cm`) use `arrow short`; single `--` segments never carry `rounded corners`
- [ ] Embedded funnel/domain-mix panels use zero-baseline scaling, zero label-piercing gridlines, 100% consistent math, and flush `calc let` alignment
- [ ] Legend included only for `>= 3` connector types (`>= \footnotesize`); no redundant summary strip
