# Three-Column Mapping / Transformation Architecture — Specialized Rules

> **When to load**: User mentions "three-column", "mapping", "transformation", "adapter", "source→hub→target", "data circulation", "cross-system gateway", or a left–center–right three-domain flow with closed-loop feedback.

> **Engineering baseline**: All styles (`base_box`, `hero_box`, `formula_box`, `blue_node`, `green_node`, `teal_node`, `red_node`, `zone_box`, `zone_pill`, `arrow`, `arrow short`, `residual`, `fan_trunk`, `fan_stub`, `tag`) and tokens (`aca*`, `ink*`) inherit directly from [`tikz-template.tex`](tikz-template.tex), following the by-construction laws in [`tikz-engineering.md`](tikz-engineering.md).

---

## 1. By-Construction Three-Column Skeleton (Never Hardcode `x=0/7/14` or `aBot (0,-9.0)`)

Hardcoded macro coordinates (`x=0/7/14`, `y=-1.8..-7.2`, `(aBot) at (0,-9.0)`) break whenever the center column expands. **Build the center Hero hub from sole origin `(0,0)`, then derive symmetric side columns and equal-height zones via `calc`**:

1. **Center hub first (`(0,0)` origin)**: Anchor center header or top module at `(0,0)`, stack sub-modules (`formula_box`, policy bars) via `below=\centerGapY of ...`, and wrap on `midground` via `fit` into `core_box`. Centralize rhythm constants (`\sideW`, `\centerW`, `\colCorridor`, `\botRailDrop`).
2. **Derive equal-height side columns from `core_box` (zero manual `y`)**: Flush-align `L1.north` with `core_box.north` and `L4.south` with `core_box.south`; interpolate middle cards via `calc` (`0.3333` / `0.6667`); lock right cards row-by-row via orthogonal projection `at (L1 -| R_x_ref)`:
   ```latex
   % 1. Center hub (core_box) already built via fit
   \coordinate (L_top_ref) at ($(core_box.north west)+(-\colCorridor, 0)$);
   \coordinate (L_bot_ref) at ($(core_box.south west)+(-\colCorridor, 0)$);
   \node[blue_node, anchor=north east, text width=\sideW, align=center] (L1) at (L_top_ref) {...};
   \node[teal_node, anchor=south east, text width=\sideW, align=center] (L4) at (L_bot_ref) {...};
   \node[blue_node, anchor=center, text width=\sideW, align=center] (L2) at ($(L1.center)!0.3333!(L4.center)$) {...};
   \node[blue_node, anchor=center, text width=\sideW, align=center] (L3) at ($(L1.center)!0.6667!(L4.center)$) {...};

   % 2. Right column locks horizontally row-by-row to left column
   \coordinate (R_x_ref) at ($(core_box.east)+(\colCorridor, 0)$);
   \node[green_node, anchor=west, text width=\sideW, align=center] (R1) at (L1 -| R_x_ref) {...};
   % R2..R4 follow via (L2 -| R_x_ref) .. (L4 -| R_x_ref)
   ```
3. **Equal-height three-column `zone_box` by construction (zero hardcoded height)**: Wrap all main elements on `background` with a zero-sep helper `(all_inner)`, offset `zone_top` (`+0.72cm` for pills) and `zone_bot` (`-0.10cm`), and include `(zone_top -| ...)` / `(zone_bot -| ...)` in all three `fit`s:
   ```latex
   \begin{pgfonlayer}{background}
     \node[inner sep=0pt, fit=(L1)(L4)(core_box)(R1)(R4)] (all_inner) {};
     \coordinate (zone_top) at ($(all_inner.north)+(0, 0.72cm)$);
     \coordinate (zone_bot) at ($(all_inner.south)+(0, -0.10cm)$);

     \node[zone_box, fill=acaBlueBg, draw=acaBlueLine, densely dashed,
           fit=(L1)(L2)(L3)(L4)(zone_top -| L1)(zone_bot -| L1)] (zoneL) {};
     \node[zone_box, fill=acaPurpleBg!55!white, draw=acaPurpleLine, densely dashed,
           fit=(core_box)(zone_top -| core_box)(zone_bot -| core_box)] (zoneC) {};
     \node[zone_box, fill=acaGreenBg, draw=acaGreenLine, densely dashed,
           fit=(R1)(R2)(R3)(R4)(zone_top -| R1)(zone_bot -| R1)] (zoneR) {};
   \end{pgfonlayer}
   ```
4. **Cohesive in-card descriptions (NO floating below-node captions)**: Never float standalone captions `0.65–0.7cm` below a card (pierced by vertical lines; violates `tikz-engineering.md` §2). Keep sub-notes inside lines 2–3 (`{\small\bfseries Title}\\[2.5pt]{\footnotesize\color{inkSub} Subtitle}`), darkening colored ink (e.g., `acaBlueLine!60!black`).
5. **Optional inter-column middleware**: Include queues/gateways/caches in corridors only when explicitly required by the paper; keep symmetry or absorb into the owning domain.

---

## 2. Zero-Crossing Cross-Column Buses (`fan_trunk` + `fan_stub`)

Never draw crisscrossing diagonals or colliding L-bends for Left `N→1` Center fan-in or Center `1→N` Right fan-out — use `fan_trunk` + `fan_stub`:

1. **Corridor width**: Reserve **`\colCorridor ≈ 2.4–2.8cm`** of clean white space between outer zone borders.
2. **20% / 80% offset trunks + centered pure-whitespace labels**:
   - **Left→Center fan-in**: Vertical trunk `busL_x` at **20%** across the left corridor (`($(zoneL.east)!0.20!(zoneC.west)$)`), solid junction dot `circle (1.8pt)`, horizontal `fan_stub` straight into the aligned center target; center the label above the midpoint of the remaining **80% pure whitespace** between `busL_x` and `zoneC.west`.
   - **Center→Right fan-out (mirror)**: Vertical trunk `busR_x` at **80%** across the right corridor (`($(zoneC.east)!0.80!(zoneR.west)$)`); center label above the whitespace midpoint between `zoneC.east` and `busR_x`.
   ```latex
   % Left -> Center 3->1 zero-crossing orthogonal fan-in bus
   \coordinate (busL_x) at ($(zoneL.east)!0.20!(zoneC.west)$);
   \foreach \src in {L1, L2, L3} {
     \draw[fan_trunk, color=acaBlueLine!60!black] (\src.east) -- (busL_x |- \src.east);
   }
   \draw[fan_trunk, color=acaBlueLine!60!black] (busL_x |- L1.east) -- (busL_x |- L3.east);
   \fill[acaBlueLine!60!black] (busL_x |- L2.east) circle (1.8pt);
   \draw[fan_stub, color=acaBlueLine!60!black] (busL_x |- L2.east) -- (C2.west |- L2.east);

   % Label centered above pure whitespace, clear of dashed borders and vertical trunk
   \coordinate (lblL_pos) at ($(busL_x |- L2.east)!0.50!(zoneC.west |- L2.east)$);
   \node[tag, text=acaBlueLine!60!black, align=center, anchor=south]
     at ($(lblL_pos)+(0, 0.12cm)$) {Encrypted Bundles\\$C_1 \!\sim\! C_3$};
   ```
3. **Non-aligned secondary paths (bypass attestation / exceptions)**: Stagger exit anchors in `y` (`C3_out` vs `C3_aud`), place the vertical jog on the opposite corridor side (e.g., `22%` away from the `80%` primary trunk), and route 3 orthogonal segments with **`rounded corners=5pt`** (never on single `--` segments).
4. **Intra-column collector/distributor sub-rails**: Reserve a `0.35cm` inner-edge rail (`L_rail_x` / `R_rail_x`, inside that column's `fit`) using `fan_trunk` + `arrow short` (`shorten <=0pt`).

---

## 3. Closed-Loop Feedback, Audit Write-Back & Rollback

- **Never cross zones or the center column**: Route beneath all three columns along an outer horizontal rail with **`\botRailDrop >= 1.0cm`** below `zone.south`.
- **Segment long U-loops (`> 10cm`)**: Per `tikz-engineering.md` §2, split into arrowhead-free trunk + junction dot + short `residual` terminal to prevent `rounded corners` distortion.
- **Dual-track vertical stagger**: Separate normal feedback/audit (`residual`) and error rollback (`acaRedLine!80!black, densely dashed`) vertically by **`>= 0.9–1.0cm`** with distinct entry anchors.

---

## 4. On-Demand Bottom Legend (Zero Nested `tikzpicture`)

Add a single-row legend below the bottom rail **only when `>= 3` semantic connector types exist** (otherwise omit via deletion test). Build with `\matrix[matrix of nodes]` + `acaGreyBg` / `acaGreyLine!65` at **`>= \footnotesize`** (never `\scriptsize`, never nested `tikzpicture`):

```latex
\matrix[matrix of nodes, nodes={anchor=center, inner sep=2pt, font=\sffamily\footnotesize},
        column sep=0.22cm, anchor=center] (leg_mat) at ($(rail_C)+(0,-0.78cm)$) {
  \node[minimum width=0.8cm] (lg1a) {}; & \node {Input Dataflow}; &
  \node[minimum width=0.3cm] {}; &
  \node[minimum width=0.8cm] (lg2a) {}; & \node {Controlled Hub Output}; &
  \node[minimum width=0.3cm] {}; &
  \node[minimum width=0.8cm] (lg3a) {}; & \node {Closed-Loop Audit / Feedback}; \\
};
\draw[arrow, color=acaBlueLine!60!black]  (lg1a.west) -- (lg1a.east);
\draw[arrow, color=acaGreenLine!55!black] (lg2a.west) -- (lg2a.east);
\draw[residual]                           (lg3a.west) -- (lg3a.east);
\begin{pgfonlayer}{background}
  \node[rectangle, rounded corners=4pt, fill=acaGreyBg, draw=acaGreyLine!65,
        line width=0.75pt, inner xsep=10pt, inner ysep=4.5pt, fit=(leg_mat)] {};
\end{pgfonlayer}
```

---

## 5. Self-Check Checklist

- [ ] Zero hardcoded macro coordinates (sole `(0,0)` anchor); left/right columns derived from `core_box` via `calc` and locked row-by-row horizontally
- [ ] All three `zone_box` enclosures equal-height via `background` `fit=(all_inner)`; top `zone_pill` titles clear inner cards
- [ ] All descriptions sit inside cards (zero floating below-node captions); colored sub-text darkened
- [ ] Cross-column fan-in/fan-out uses `fan_trunk` + `fan_stub` zero-crossing buses at 20% / 80%, labels centered in pure whitespace
- [ ] Non-aligned bends use orthogonal routing + `rounded corners=5pt` (never on single `--`); 100% canonical `tikz-template.tex` styles and `aca*` tokens
- [ ] Closed-loop rails clear zone bottoms by `>= 1.0cm`, dual rails stagger `>= 0.9–1.0cm`, long U-loops segmented on shared coordinates
- [ ] Legend included only when `>= 3` connector types exist, built with `\matrix` + `\footnotesize` (no nested `tikzpicture`)
