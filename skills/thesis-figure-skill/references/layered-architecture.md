# Layered System Architecture — Specialized Rules

> **When to load**: User mentions "system architecture", "layered architecture", "device-edge-cloud", "N-layer stack", or a bottom-up multi-tier system.

## Core Layout Principles

- **Intra-layer hierarchy**: Never drop 3 flat peer boxes alone — pair primary modules (`base_box`) above sub-components (`small_box`, both in [`tikz-template.tex`](tikz-template.tex)) expanded by construction (e.g., "FL Coordinator" above "Parameter Server" + "GPU Worker Pool").
- **Inter-layer corridors & canvas width**:
  - Keep a `1.2–1.8cm` corridor between adjacent zones for protocol labels (`MQTT` / `gRPC` / `RESTful`) and orthogonal bends (never let horizontal zone borders slice labels).
  - For dense architectures (left tier pills + 3 columns + right expansion/outer rails), keep total width in **`20–24cm`** so text stays sharp after `--print-width 15.5` scaling.
- **Flush zone alignment (by construction — never hand-compute absolute coordinates)**: Lay out layer nodes via relative positioning first, then derive zero-size horizontal anchors `(anchor_L)` / `(anchor_R)` from the outermost content nodes and include them in every `background`-layer `fit`:
  ```latex
  % Derive flush horizontal anchors from outermost nodes (never hardcode (-2.5,0) / (16.5,0))
  \coordinate (anchor_L) at ($(leftmost_node.west)+(-0.35,0)$);
  \coordinate (anchor_R) at ($(rightmost_node.east)+(0.35,0)$);
  \node[zone_box, fill=acaBlueBg, draw=acaBlueLine, dashed,
        fit=(anchor_L |- l1_bot.south)(anchor_R |- l1_top.north)(l1_nodes...)] (z1_zone) {};
  ```
- **Tier title pills (shared x-anchor)**: Define `\coordinate (pill_x) at ($(anchor_L)+(-1.4,0)$);`, then anchor every tier pill at `(pill_x |- z1_zone.center)`, `(pill_x |- z2_zone.center)`, etc. (`anchor=east` or `anchor=center`) so labels auto-align and track width changes.

## Cross-Layer Connector Rules

1. **No upward lines piercing intermediate nodes**: Verify vertical lines clear all upper tiers; launch from inter-column midpoints `($(col1.east)!0.5!(col2.west)$)`.
2. **Parallel upward spacing (`>= 1.5–2.5cm`)**: Spread parallel connectors leaving the same spanning node via `calc` anchors.
3. **Protocol labels in corridors**: Keep labels clear of both vertical connectors and top/bottom zone borders.
4. **Bidirectional paths (model broadcast / gradient upload, metadata feedback) use outer rails**: Route outside all zones with **`>= 1.0cm`** clearance from zone borders (per [`tikz-engineering.md`](tikz-engineering.md)).
5. **Reverse connectors (Oracle, callbacks) use outer rails**: Exit from a node's side and run outside all zones; split multiple reverse paths across left/right rails or stagger inner-to-outer to prevent crossings.
6. **Short bends route through whitespace**: For diagonally adjacent nodes, exit horizontally into open space before bending `|-` instead of hugging a neighbor's edge.
7. **Uniform bend radius `rounded corners=5pt`**: Use `rounded corners=5pt` on multi-segment orthogonal paths; **never add `rounded corners` to a single straight `--` segment** (causes endpoint phantom arcs).

## Storage Layer Nodes (`cylinder` Pitfalls)

Use `cylinder` (`shape border rotate=90, aspect=0.25`) to distinguish storage (`HBM` / `DRAM` / `NVMe` / `HDFS` / `Redis`) from rectangular compute boxes.

**Hard rules for upright `cylinder` (`shape border rotate=90`)**:
- **Baseline alignment**: Align `cylinder` nodes horizontally with peer modules in the same tier.
- **Anchor geometry trap (`.west`/`.east` vs `.north west`)**:
  - Upright `.west` / `.east` sit squarely on the straight sidewall midpoints — ideal for horizontal bidirectional arrows across storage tiers (`L1 <-> L2 <-> L3`).
  - **`.north west` / `.north east` sit on the top ellipse arc and inset inward by `~15–20pt`**! **Never** mix `anchor=north west` on a left cylinder with `anchor=east` on a right cylinder (creates an unintended `~17pt` gap). Always align same-row cylinders via `anchor=west` / `anchor=east` or `center` (e.g., `right=\cylGap of l1_hbm.east, anchor=west`).
- **Uniform cylinder width**: Side-by-side `cylinder` nodes in a row MUST share identical `minimum width` and `text width` (e.g., `minimum width=4.2cm, text width=3.8cm`) so top-cap ellipses and heights match evenly.

## Same-x Cross-Layer Direct Connections

- **Adjacent layers at the same `x`**: Direct vertical connection (`.north` → `.south`, no `rounded corners`) is allowed across the `1.2–1.8cm` corridor without detouring to an outer rail.
- **Spanning `>= 2` layers** (`>= 1` intermediate zone between endpoints): Direct pass-through is forbidden — route via an outer rail.

## Security / Trust Domain Enclosures

- Frame multi-zone security domains with thicker dashes (`line width=1.4pt`) and larger radius (`rounded corners=8pt`) than regular zones.
- Place the domain title **above the outer top edge** (`anchor=south west` at `($(sec_zone.north west)+(0.4,0.15)$)`) to clear left tier pills.
- **No heavy dark header bars**: Pair canonical light-filled `zone_pill` tier labels (`acaBlueFill` + `acaBlueLine` + black `inkMain`) with a distinct semantic pill for security domains (`acaRedFill` + `acaRedLine` dashed).
- Keep `>= 0.5cm` clearance between the outer domain frame and inner zones; mark cross-domain boundaries (e.g., "Secure Channel") with a dashed divider and centered label.

## Outer Rail Labels & Canvas Border

- Keep `tikz-template.tex` default **`border=18pt`**. If long rail labels near the canvas edge risk clipping, widen `border` to `22–28pt` and prefer placing labels on the inner corridor side (or wrapped to 2 tight lines).

## Self-Check Checklist

- [ ] Zone left/right edges flush-aligned via `(anchor_L)` / `(anchor_R)` (no hardcoded absolute coordinates)
- [ ] Tier pills aligned via shared `(pill_x |- zone.center)`
- [ ] Tier vs security-domain labels visually distinct, shadow-free, and free of dark filled header bars
- [ ] Upward connectors pass through inter-column whitespace without piercing intermediate nodes
- [ ] Orthogonal bends use `rounded corners=5pt`; single `--` segments never carry `rounded corners`
- [ ] Reverse paths & multi-layer loops route on outer rails (`>= 1.0cm` from zones) without crossing zones
- [ ] Inter-layer protocol labels clear both vertical lines and horizontal zone borders
- [ ] Upright `cylinder` nodes align on peer baselines, share uniform `minimum width` / `text width`, and use `anchor=west`/`east` (avoiding `.north west` inset)
- [ ] Modules and connectors match the 4-line Figure Contract and paper dataflow
- [ ] Verified `hard=0` with `figtool.py build` and inspected PNG:
  - [ ] Crisp cross-layer lines on light washes; zero accidental slanted segments
  - [ ] Bends clear box edges by `>= 0.5cm`; outer-rail labels unclipped
  - [ ] Balanced tiers; total width fits print scaling (recommended `20–24cm`)
