# draw.io Research Showcase & Technical Roadmap Rules

> **When to load**: ONLY when the user explicitly requests an editable `.drawio` diagram, gradient presentation roadmap, or research showcase figure, or when a reference image uses multi-tier roadmaps, 3D perspective trapezoids, concentric rings, or inverted pyramids. `<SKILL_DIR>` denotes the directory containing `SKILL.md`.
>
> **Structure**:
> - **Part 1 (Primary workflow, default)**: Native `.drawio` XML publication standards (Canvas-to-Font ratio, anti-monotony rhythm, palettes, 6 layout modes, 3-layer Z-order, and `drawio_tool.py check --render`).
> - **Part 2 (Optional appendix)**: HTML + CSS + SVG snippets ONLY when an extra browser `.html` preview or draw.io-unfriendly primitives (3D trapezoids, hollow stroked glyphs) are needed. **Never mix CSS properties into native draw.io XML.**

---

## Part 1: Native draw.io XML Publication Standards (Primary Workflow)

> **Benchmarks** (in the repository's top-level `examples/` gallery, not bundled inside standalone `.skill` installs): Portrait layered roadmaps (Mode F) match `03_layered_roadmap.{drawio,png}` and `18_low_altitude_roadmap.{drawio,png}`; landscape floating-sidebar + nested-center architectures (Mode D) match `04_sidebar_center.{drawio,png}`. For minimal bundled positive XML samples inside this skill, see `references/eval/fixtures/positive/minimal-mode-f.drawio` (Mode F portrait) and `references/eval/fixtures/positive/minimal-mode-d.drawio` (Mode D landscape).

### 1.1 Canvas-to-Font Ratio & Typography Laws

Cheap-looking draw.io diagrams stem from **oversized canvases (`1500px+`) paired with `11px` text, giant empty cards, identical cookie-cutter tiers, and heavy outer cages around sidebars**. Enforce these hard rules:

1. **Canvas width ceiling (locks print legibility)**:
   - **Portrait Mode F** (`examples/03_layered_roadmap.png` / `examples/18_low_altitude_roadmap.png`): `pageWidth` strictly **`1000–1160px`** (recommended `1060px`), height `~1200–1500px` (ratio `1:1.15–1:1.45`).
   - **Landscape Mode D** (`examples/04_sidebar_center.drawio` / `examples/04_sidebar_center.png`): `pageWidth` **`1160–1260px`** (recommended `1260px` so `12px / 1260 >= 0.0095`; up to `1280px` only if min `fontSize >= 13px`), height `~740–840px`; wrap in a soft cool-grey rounded backdrop (`#ECEFF1`, `arcSize=44`, `10–12px` margin).
   - **Forbidden**: `1500px+` canvases with `11–12px` text (unreadable once scaled to A4).
2. **Font hierarchy & floor (HARD BAN `< 12px`)**:
   | Role | Required `fontSize` | Style |
   |------|---------------------|-------|
   | Top main title banner | **`20–24px`** | Bold (`fontStyle=1`), centered white |
   | Transition bridge / section bar | **`15–16px`** | Bold (`fontStyle=1`) |
   | Card title / vertical side nav | **`14–16px`** | Bold (`fontStyle=1`) |
   | Card body / sub-module items | **`13–14px`** | Regular, `line-height: 1.4–1.5` |
   | Bottom keywords / pill tags | **`12–13px`** | Regular or SemiBold |
   - **Hard floor**: Zero text **`< 12px`**, AND every label MUST satisfy **`fontSize / pageWidth >= 0.0095`** (audited by `drawio-tiny-font`).
3. **Card fullness & Mode F copy budgets**:
   - Content MUST fill **65–80%** of card area with **`12–16px`** padding. Typical heights: title (`15px`) + 2 lines (`13.5px`) = **`88–104px`**; sidebar card w/ divider + 2 lines + metric pill = **`128–138px`**; Hero 2-line sub-card = **`52–62px`** (never 2 lines in a `140px` shell).
   - **Mode F single-line CJK char budgets** (prevents orphan-char wraps): `244px@13.5px` sub-card **`<= 16 CJK chars`**, `260px` footer keywords `@12.5px` **`<= 19 equiv. CJK chars`**, `418px` bottom card `@13px` **`<= 28 CJK chars`** (Latin/digits count as `0.55` CJK chars).
   - **Complementary right-nav framing**: Name the right light-grey nav rail from a complementary angle (e.g., Strategy Driver / Bottleneck Analysis / Top-Level Design / Key Breakthrough / Validation) rather than echoing left-rail labels verbatim.
4. **Anti-monotony visual rhythm (never clone identical grids across tiers)**:
   - **Portrait Mode F (`examples/03_layered_roadmap.png` / `examples/18_low_altitude_roadmap.png`)**:
     1. *Background/Driver*: Soft primary container + 3 crisp **white thin-bordered cards**.
     2. *Pain-point/Challenge*: **Warm amber container** (`#FFFBEB` / `#F59E0B`) + `#C2410C` titles to break monotony and spotlight problems.
     3. *Architecture/Workflow*: **Dashed container** + 3 **light-filled process cards** chained L→R by **solid block arrows** (`shape=mxgraph.arrows2.arrow`).
     4. *Transition Bridge*: Full-width **solid dark bridge banner** (white centered text).
     5. *Core Methodology (Hero)*: Centered cool-grey/white outer frame + bold primary header + **3 dashed sub-columns** (solid column header + 3 compact white sub-cards + 1 centered `12.5–13px` keyword footer); highlight **1 core innovation column in bright orange** (`#EA580C` header + `#FFF7ED` dashed column).
     6. *Demonstration & Outlook*: Soft primary container + **2 balanced wide cards** for a crisp finish.
   - **Landscape Mode D (`examples/04_sidebar_center.{drawio,png}`)**:
     1. **NO heavy sidebar outer cages — floating soft-tinted cards + compact dark tabs**: Float 4 soft-indigo cards directly on the left (`#E8EAF6` / `#7986CB` `2px`, `r=16–18px` `arcSize=34`) and 4 soft-mint-teal cards on the right (`#E0F2F1` / `#00897B` `2px`, `arcSize=34`) over `#ECEFF1` canvas (left-aligned charcoal title, `#546E7A` copy, thin bottom accent line). Float short charcoal vertical tabs (`#263238`, white text) outside far-left/far-right spanning only cards 2–3 with **`>= 14px` horizontal clearance** from the cards.
     2. **Center 3-tier nested depth (`24–30px` large radii)**: Outer cool-slate (`#D3DBDF` / `#607D8B` `2.2px`, **`r=28–30px`** `arcSize=56–60`; dark header + 3 top / 4 bottom grey pills, zero noisy vertical arrows) ⊃ Middle soft-indigo (`#E5E8F3` / `#5C6BC0` `2.2px`, **`r=24–26px`** `arcSize=48–52`; indigo header + 4 white feature cards linked via **smooth S-curves** `edgeStyle=orthogonalEdgeStyle;curved=1;`) ⊃ Inner dark slate-teal core (`#2C383E` / `#00897B` `3px`, **`r=24–26px`** `arcSize=48–52`; optional restrained `shadow=1` ONLY here; teal header + 3 dark-teal modules + crimson `#D32F2F` output pill).
     3. **Equal-width bottom scale bar & clean feedback gap**: Dark slate bar (`#37474F`) flush with center outer frame; for a local `Feedback Loop`, leave `32–36px` between middle frame bottom and bottom pills with a short dashed red arrow (zero border touch).
5. **Clean macro flow**:
   - Mode F: Top-down (`↓`) single centered short arrows (`24–32px` gap) flanked by `36–42px` vertical nav strips.
   - Mode D: Left-to-right (`→`) `#B0BEC5` block arrows (`30×20px`, `dy=0.55;dx=13;`) with italic `Input`/`Output` labels centered above; smooth curves inside the middle tier. Avoid multi-track feedback corridors consuming 20–30% width unless explicitly requested.

---

### 1.2 Color Schemes (Default Scheme A, Global `shadow="0"`)

Pick **1 scheme** in Step 1 (default **Scheme A**); never mix schemes or default every figure to purple:

- **Scheme A: Academic Blue-Grey (Default)** (networks, systems, aerospace/low-altitude, general engineering)
  - Primary `#1565C0` / `#0D47A1`; soft wash `#EFF6FF` / `#DBEAFE`; amber challenge `#FFFBEB` / `#F59E0B` / `#C2410C`; 1 orange Hero column `#EA580C` / `#FFF7ED` / `#FB923C`; neutrals `#F8FAFC` / `#F1F5F9` / `#CBD5E1`; ink `#0F172A`/`#1E293B` (titles), `#334155`/`#475569` (body).
- **Scheme B: Forest Green** (`examples/03_layered_roadmap.png`; IoT, agriculture, environment, eco-energy)
  - Primary `#2E7D32` / `#1B5E20`; soft wash `#EDF7ED` / `#C8E6C9`; amber challenge `#FFFBEB` / `#F59E0B` / `#C2410C`; orange Hero `#E65100` / `#FFF3E0`; right nav `#EFEBE9` / `#795548`.
- **Scheme C: Quiet Slate + Indigo + Mint Teal** (`examples/04_sidebar_center.{drawio,png}`; security, fusion, embodied AI, crypto, platforms)
  - Canvas `#ECEFF1`; charcoal `#263238` / `#313F47`, core `#2C383E`, modules/bar `#37474F`; left cards `#E8EAF6`/`#7986CB`, right cards `#E0F2F1`/`#00897B`; outer `#D3DBDF`/`#607D8B` + `#B0BEC5` pills; middle `#E5E8F3`/`#5C6BC0` + white cards; accents `#00897B` + crimson `#D32F2F`.
- **Scheme D: Elegant Indigo-Purple** (AI/LLMs, deep learning, bioinformatics)
  - Primary `#4338CA` / `#5B21B6`; soft wash `#EEF2FF` / `#F5F3FF`; accent `#DB2777` or `#EA580C`.
- **Concentric / onion diagrams**: Use monochrome ColorBrewer sequential ramps (light outer → dark core; dark text outside, white inside):
  - Blues: `#eff3ff → #bdd7e7 → #6baed6 → #3182bd → #08519c`
  - Greens: `#edf8e9 → #bae4b3 → #74c476 → #31a354 → #006d2c`
  - Purples: `#f2f0f7 → #cbc9e2 → #9e9ac8 → #756bb1 → #54278f`

---

### 1.3 Six Layout Modes (A–F)

| Mode | Structure | `pageWidth` | Best Fit |
|------|-----------|-------------|----------|
| **A: 3-Column Split** | 3 horizontal columns split by numbered badges or block arrows | `1100–1200px` | 3 parallel research pillars |
| **B: 3D Inverted Pyramid / Concentric** | Nested layers tapering inward (ring band `>= 40px`) | `1000–1160px` | Layered abstraction, onion/security models |
| **C: Pipeline Chain** | Compact modules + solid block arrows horizontally | `1100–1240px` | Linear component pipelines |
| **D: Floating Sidebars + 3-Tier Center (★ Landscape)** | `examples/04_sidebar_center.{drawio,png}`: `#ECEFF1` canvas + outer tabs + 4 cage-free cards/side → `24–30px` nested core (Scheme C) | **`1160–1260px`** | **Security detection, multi-engine fusion, platform frameworks** |
| **E: Overview–Expand–Synthesize** | Top title → left vertical column + right 3-col cards → bottom dual summary | `1040–1160px` | Proposals & grant overviews |
| **F: Layered Technical Roadmap (★ Portrait)** | `examples/03_layered_roadmap.png` / `examples/18_low_altitude_roadmap.png`: banner + dual nav rails + 5–6 heterogeneous tiers (Scheme A) | **`1000–1160px`** | **Thesis roadmaps & project master plans (top choice)** |

---

### 1.4 Native XML Hard Layout Rules

1. **Top title banner**: Full-width dark banner (`height=54–68px`, `fontSize=20–22px` bold white, optional `13–14px` subtitle) flush with the stack below.
2. **Upright CJK vertical sidebars (enforced by `ERROR:drawio-bad-vertical`)**:
   - **NEVER apply `horizontal=0;` or `rotation=-90;` / `rotation=90;` to any node with CJK text** — draw.io lays CJK sideways/bottom-up and `drawio_tool.py check` rejects it! (**Pure-English** side tabs may legally use native `horizontal=0;`, e.g., showcase `04_sidebar_center.drawio`.)
   - **Only bulletproof CJK upright pattern**: `html=1;whiteSpace=wrap;align=center;verticalAlign=middle;` with `<br>` (`&lt;br&gt;`) between characters (for tall rails, wrap in `&lt;div style=&quot;line-height:1.6;&quot;&gt;...&lt;/div&gt;`):
     ```xml
     <mxCell id="nav_l1" value="研&lt;br&gt;究&lt;br&gt;背&lt;br&gt;景"
       style="rounded=1;arcSize=24;whiteSpace=wrap;html=1;align=center;verticalAlign=middle;fillColor=#1565C0;strokeColor=#0D47A1;strokeWidth=1;fontColor=#FFFFFF;fontSize=15;fontStyle=1;shadow=0;"
       vertex="1" parent="1">
       <mxGeometry x="28" y="106" width="38" height="114" as="geometry"/>
     </mxCell>
     ```
3. **Strict alignment**: Mode F tiers share identical `x` and `width` (e.g., `x="84" width="892"`), paired with equal-height symmetric side rails. Mode D left/right 4 floating cards mirror strictly (equal size & `y`), far side tabs span cards 2–3 with **`>= 14px` gap**, block arrows + `Input`/`Output` share one horizontal axis, and the dark bottom bar matches the center outer frame width.
4. **Breathing-room spacing**: Pure `↓` single-arrow gap **`24–32px`**; local labeled feedback **`32–36px`**; cross-zone bent routing **`56–72px`**; container padding `14–18px`; sibling card gap `16–20px`; sidebar vertical card gap `18–22px`; side-tab gap **`>= 14px`**.
5. **No floating text fragments**: Anchor keywords as (a) centered Hero sub-column footers (`12.5–13px`), (b) outer-frame pill rows, or (c) card-embedded HTML pills / child cells (`parent="<card_id>"`, `fontSize >= 12px`).
6. **Native shapes, `mxArrows2.js` `dy` & gradients**:
   - **Block arrows**: `shape=mxgraph.arrows2.arrow;dy=0.45;dx=14;notch=0;` (`dx=11;` compact; `28×24` or `32×24`). Per native `mxArrows2.js` (`Arrow2Shape`) and `drawio_tool.py check --render`, `dy` is total top+bottom wing inset, so **`shaft_h = h * (1 - dy)`** (`h * dy / 2` per wing): `dy=0.45` → **55% shaft**, `dy=0.35` → 65% shaft, `dy=0.50` → 50% shaft.
   - **3D DB**: `shape=cylinder3;size=14;`.
   - **Native gradient** (never CSS `linear-gradient`): `fillColor=#0D47A1;gradientColor=#1976D2;gradientDirection=south;`.

---

### 1.5 Native XML Skeleton & Style Reference (`shadow="0"`)

```xml
<?xml version="1.0" encoding="utf-8"?>
<mxfile host="app.diagrams.net">
  <diagram name="Technical Roadmap" id="roadmap">
    <mxGraphModel dx="1060" dy="1380" grid="1" gridSize="10"
        guides="1" tooltips="1" connect="1" arrows="1"
        fold="1" page="1" pageScale="1"
        pageWidth="1060" pageHeight="1380" math="0" shadow="0">
      <root>
        <mxCell id="0"/>
        <mxCell id="1" parent="0"/>
        <!-- Layer 1: Background containers (*_bg first, parent="1", outer before inner) -->
        <!-- Layer 2: All connectors edge="1" (above backgrounds, below foreground) -->
        <!-- Layer 3: Foreground banners, nav rails, cards, block arrows, keywords -->
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
```

#### Table A: Mode F Portrait Layered Roadmap (Scheme A, `1060×1380px`, `examples/18_low_altitude_roadmap.drawio`)

| Element | Native XML `style` (`fontSize >= 12.5px`, `shadow=0`) |
|---------|-------------------------------------------------------|
| Top title banner | `x="28" width="1004"` (full width) or `x="84" width="892"` (center column): `rounded=1;absoluteArcSize=1;arcSize=16;whiteSpace=wrap;html=1;fillColor=#1565C0;gradientColor=#0D47A1;gradientDirection=south;strokeColor=#0D47A1;strokeWidth=1;fontColor=#FFFFFF;fontSize=21;fontStyle=1;shadow=0;` |
| Bridge banner | `x="84" width="892"` (matches center tiers; Layer 2 spine edges may target this Layer 3 cell safely): `rounded=1;absoluteArcSize=1;arcSize=14;whiteSpace=wrap;html=1;fillColor=#0D47A1;strokeColor=#0D47A1;strokeWidth=1;fontColor=#FFFFFF;fontSize=16;fontStyle=1;shadow=0;` |
| Primary tier bg | `rounded=1;absoluteArcSize=1;arcSize=18;whiteSpace=wrap;html=1;fillColor=#EFF6FF;strokeColor=#93C5FD;strokeWidth=1.5;shadow=0;` |
| Amber challenge bg | `rounded=1;absoluteArcSize=1;arcSize=18;whiteSpace=wrap;html=1;fillColor=#FFFBEB;strokeColor=#F59E0B;strokeWidth=1.5;shadow=0;` |
| Dashed sub-column | `rounded=1;absoluteArcSize=1;arcSize=18;whiteSpace=wrap;html=1;fillColor=#EFF6FF;strokeColor=#60A5FA;strokeWidth=1.5;dashed=1;dashPattern=6 4;shadow=0;` |
| Orange Hero column | `rounded=1;absoluteArcSize=1;arcSize=18;whiteSpace=wrap;html=1;fillColor=#FFF7ED;strokeColor=#FB923C;strokeWidth=1.5;dashed=1;dashPattern=6 4;shadow=0;` |
| White content card | `rounded=1;absoluteArcSize=1;arcSize=14;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#60A5FA;strokeWidth=1.4;fontColor=#1E293B;fontSize=14;spacing=6;shadow=0;` |
| Amber challenge card | `rounded=1;absoluteArcSize=1;arcSize=14;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#FBBF24;strokeWidth=1.4;fontColor=#1E293B;fontSize=14;spacing=6;shadow=0;` |
| Filled process card | `rounded=1;absoluteArcSize=1;arcSize=14;whiteSpace=wrap;html=1;fillColor=#DBEAFE;strokeColor=#3B82F6;strokeWidth=1.5;fontColor=#1E3A8A;fontSize=14;spacing=6;shadow=0;` |
| Hero column header | Blue: `fillColor=#1565C0;strokeColor=#0D47A1;fontColor=#FFFFFF;fontSize=15;fontStyle=1;` / Orange: `fillColor=#EA580C;strokeColor=#C2410C;fontColor=#FFFFFF;fontSize=15;fontStyle=1;` |
| Hero sub-module card | `rounded=1;absoluteArcSize=1;arcSize=10;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#93C5FD;strokeWidth=1.2;fontColor=#1E293B;fontSize=13.5;spacing=6;shadow=0;` |
| Column keywords | `text;html=1;whiteSpace=wrap;align=center;verticalAlign=middle;fillColor=none;strokeColor=none;fontColor=#2563EB;fontSize=12.5;fontStyle=1;` (orange col: `#EA580C`) |
| Left dark nav rail | `rounded=1;absoluteArcSize=1;arcSize=14;whiteSpace=wrap;html=1;align=center;verticalAlign=middle;fillColor=#1565C0;strokeColor=#0D47A1;strokeWidth=1;fontColor=#FFFFFF;fontSize=15;fontStyle=1;shadow=0;` (`<br>` per CJK char) |
| Right grey nav rail | `rounded=1;absoluteArcSize=1;arcSize=14;whiteSpace=wrap;html=1;align=center;verticalAlign=middle;fillColor=#F1F5F9;strokeColor=#CBD5E1;strokeWidth=1;fontColor=#64748B;fontSize=14;fontStyle=1;shadow=0;` (`<br>` per CJK char) |
| Block flow arrow | `shape=mxgraph.arrows2.arrow;dy=0.45;dx=14;notch=0;whiteSpace=wrap;html=1;fillColor=#3B82F6;strokeColor=none;shadow=0;` (`dy=0.45` → 55% shaft) |
| Centered spine arrow | `edgeStyle=none;rounded=0;html=1;exitX=0.5;exitY=1;entryX=0.5;entryY=0;sourcePerimeterSpacing=4;targetPerimeterSpacing=4;strokeColor=#1565C0;strokeWidth=2.4;endArrow=classic;endFill=1;endSize=8;` |

#### Table B: Mode D Landscape Floating Sidebars + Nested Center (Scheme C, `1260×796px`, `examples/04_sidebar_center.drawio`)

> **Radius formula**: In `absoluteArcSize=1;arcSize=D;`, `D` is corner **diameter** (`r = D / 2`): `r=30px` → `arcSize=60`, `r=26px` → `arcSize=52`, `r=17px` → `arcSize=34`.

| Element | Ref Size (`1260×796`) | Native XML `style` (Scheme C) |
|---------|-----------------------|-------------------------------|
| Soft backdrop (`canvas_bg`) | `1240×776` (`10px` margin) | `rounded=1;absoluteArcSize=1;arcSize=44;fillColor=#ECEFF1;strokeColor=none;shadow=0;` (`r=22px`) |
| Title bar + subtitle | `960×52` / `800×24` | Bar: `rounded=1;absoluteArcSize=1;arcSize=22;fillColor=#313F47;gradientColor=#253036;gradientDirection=south;strokeColor=none;fontColor=#FFFFFF;fontSize=20.5;fontStyle=1;` / Sub: `text;fontColor=#455A64;fontSize=13;fontStyle=2;` |
| Vertical side tabs (L/R) | `30×202` (cards 2–3, gap **`>=14px`**) | `rounded=1;absoluteArcSize=1;arcSize=18;whiteSpace=wrap;html=1;fillColor=#263238;strokeColor=none;fontColor=#FFFFFF;fontSize=13.5;fontStyle=1;` (EN: `horizontal=0;`; CJK: `<br>`) |
| Floating sidebar cards (×4/side) | `220×122` (`20px` gap, `184×2.5` accent) | Left: `rounded=1;absoluteArcSize=1;arcSize=34;align=left;verticalAlign=top;fillColor=#E8EAF6;strokeColor=#7986CB;strokeWidth=2;fontSize=12.5;` / Right: `fillColor=#E0F2F1;strokeColor=#00897B;strokeWidth=2;` |
| Macro block arrow + label | `30×20` + `Input`/`Output` | Arrow: `shape=mxgraph.arrows2.arrow;dy=0.55;dx=13;notch=0;fillColor=#B0BEC5;strokeColor=none;` / Label: `text;fontColor=#607D8B;fontSize=12.5;fontStyle=2;` |
| Center outer frame (L1) | `568×594` (**`r=30px`**) | `rounded=1;absoluteArcSize=1;arcSize=60;fillColor=#D3DBDF;strokeColor=#607D8B;strokeWidth=2.2;shadow=0;` |
| Outer header + top 3 / bot 4 pills | `400×34` / `30px` tall | Head: `fillColor=#263238;fontColor=#FFFFFF;fontSize=15;fontStyle=1;` / Pills: `rounded=1;absoluteArcSize=1;arcSize=24;fillColor=#B0BEC5;strokeColor=#78909C;strokeWidth=1.4;fontColor=#263238;fontSize=12.5;` |
| Center middle frame + header | `504×404` (**`r=26px`**) / `340×32` | Frame: `rounded=1;absoluteArcSize=1;arcSize=52;fillColor=#E5E8F3;strokeColor=#5C6BC0;strokeWidth=2.2;shadow=0;` / Head: `fillColor=#5C6BC0;fontColor=#FFFFFF;fontSize=14.5;fontStyle=1;` |
| 4 white feature cards + S-curves | `134×52` (`18px` gap) | Card: `rounded=1;absoluteArcSize=1;arcSize=18;fillColor=#FFFFFF;strokeColor=#7986CB;strokeWidth=1.5;fontSize=12.5;` / Curve: `edgeStyle=orthogonalEdgeStyle;curved=1;strokeColor=#5C6BC0;strokeWidth=1.8;endArrow=classic;endSize=5;` |
| Inner dark core + modules + pill | `294×322` (**`r=26px`**) / `228×46` / `200×36` | Core: `rounded=1;absoluteArcSize=1;arcSize=52;fillColor=#2C383E;strokeColor=#00897B;strokeWidth=3;shadow=1;` / Head: `fillColor=#00897B;` / Mod: `fillColor=#37474F;strokeColor=#00897B;strokeWidth=1.8;fontColor=#ECEFF1;` / Pill: `fillColor=#D32F2F;fontColor=#FFFFFF;fontStyle=1;` |
| Bottom scale bar + feedback | `568×38` / `36px` corridor | Bar: `rounded=1;absoluteArcSize=1;arcSize=18;fillColor=#37474F;fontColor=#CFD8DC;fontSize=13;` / Feedback: `edgeStyle=none;dashed=1;dashPattern=4 3;strokeColor=#D32F2F;strokeWidth=1.5;sourcePerimeterSpacing=4;targetPerimeterSpacing=4;` |

---

### 1.6 Routing, Nested `parent` Choice & 3-Layer Z-Order

1. **Strict 3-layer Z-order**: XML order controls paint depth — **Layer 1** `*_bg` backgrounds (outer before inner) `<` **Layer 2** `edge="1"` connectors `<` **Layer 3** foreground banners, sidebars, cards, arrows, pills, keywords.
2. **Nested `parent` strategy**:
   - **Default (`parent="1" + *_bg`)**: Put all nested macro containers (`*_bg`) and foreground cards on `parent="1"` in global canvas coordinates — zero local-offset drift, clean `drawio-zorder`/`drawio-overlap`, stable cross-tier edges.
   - **Child binding (`parent="<card_id>"`)**: Use only for small badges/footers that should drag with a card in `app.diagrams.net`; local coords MUST satisfy `x + width <= parent.width` and `y + height <= parent.height` (else `ERROR:drawio-child-overflow`).
3. **Explicit anchors & perimeter spacing**: Use `edgeStyle=none;` + explicit `exitX/exitY/entryX/entryY` for aligned nodes and add **`sourcePerimeterSpacing=4;targetPerimeterSpacing=4;`** for crisp 4px breathing gaps. Prefer solid block arrows or straight horizontals (`exitX=1;exitY=0.5;entryX=0;entryY=0.5;`) in sequential rows.
4. **No frame/text crossings**: Only when multi-stage feedback is required, use an outer rail (`>= 24px` clear, parallel tracks staggered `>= 20px`).

---

### 1.7 One-Command Audit & 2× High-DPI Rendering

Deliver **native `.drawio` XML** (editable in [app.diagrams.net](https://app.diagrams.net)) + **2× preview PNG** via:

```bash
python <SKILL_DIR>/scripts/drawio_tool.py check <file.drawio> --render <out.png>
```

Runs **7 structural & typography audits** and renders a **2× headless-browser vector PNG**:
1. `drawio-xml-error` (`ERROR`): XML syntax (with line numbers)
2. `drawio-missing-id` / `drawio-duplicate-id` (`ERROR`): unique cell IDs
3. `drawio-broken-parent` / `drawio-broken-edge` (`ERROR`): dangling `parent`/`source`/`target`
4. `drawio-zorder` (`ERROR`): strict Background `<` Edges `<` Foreground
5. `drawio-overlap` / `drawio-child-overflow` (`ERROR`): sibling overlaps & child overflow
6. `drawio-tiny-font` (`WARN`): `< 12px` or `fontSize / canvas_width < 0.0095` (incl. inline HTML)
7. `drawio-bad-vertical` (`ERROR`): blocks `horizontal=0` / `rotation=-90`/`90` on CJK nodes

**Rendering & static-check boundary (never use crude PIL bitmaps)**:
- `--render <out.png>` compiles `.drawio` XML (`absoluteArcSize=1`, dashes, native gradients, straight/orthogonal/`curved=1` edges, block arrows, cylinders, English `horizontal=0`, HTML `<br>`/`<b>`/`<span>`, `sourcePerimeterSpacing`/`targetPerimeterSpacing`) into standalone **HTML + SVG** and renders via headless Edge/Chrome (`--headless=new --force-device-scale-factor=2`; check readiness via `drawio_tool.py env`). Local `drawio -x -f png -s 2 -o out.png input.drawio` also works; otherwise export via [app.diagrams.net](https://app.diagrams.net).
- **Critical boundary**: `drawio_tool.py check` validates XML rectangles and font declarations, **not actual HTML text wrapping or clipping inside narrow cells** — even after `[PASS] ... | hard=0 cand=0 warn=0`, always visually inspect `<out.png>` with `read_file`!

---

### 1.8 5-Lens Visual Review & Delivery Checklist

Inspect `<out.png>` against the Mode F / Mode D standards above:
1. **Impression & rhythm**: Clear focal anchor and morphological variety across tiers/zones (Mode F heterogeneous tiers + orange Hero column; Mode D cage-free floating cards + `24–30px` 3-tier nested core).
2. **Font scale & fullness**: Crisp at thesis width; cards `65–80%` full; canvas `1000–1260px`.
3. **Alignment & zero border touch**: Symmetric rows/tabs (`>= 14px` side-tab gap), `Feedback Loop`/`Input`/`Output` clear of strokes/borders, clean `4px` arrow gaps, zero overlaps.
4. **Orientation & HTML wrapping**: Upright CJK rails (EN tabs may use `horizontal=0`); zero HTML line-wrap clipping in narrow pills/cards.
5. **Palette & editability**: Single restrained scheme, `shadow="0"` globally (restrained shadow allowed only on Mode D dark core), 100% native editable `mxCell` shapes.

**Checklist**:
- [ ] `python <SKILL_DIR>/scripts/drawio_tool.py check <file.drawio> --render <out.png>` → **`[PASS] ... | hard=0 cand=0 warn=0`**
- [ ] Width `1000–1160px` (portrait Mode F/B/E) or `1160–1260px` (landscape Mode D/A/C; up to `1280px` only if min `fontSize >= 13px`); all text `>= 12px` and `>= 0.0095 * W`
- [ ] Mode-specific anti-monotony rhythm & focal point (no heavy Mode D sidebar cages; `24–30px` nested radii)
- [ ] Tight cards (`65–80%` full), `>= 14px` side-tab gap, zero border touch, `sourcePerimeterSpacing=4`
- [ ] Upright CJK sidebars via `html=1;` + `<br>` (zero CJK `horizontal=0` / `rotation=-90`)
- [ ] Single scheme, global `shadow="0"`, strict 3-layer Z-order (`*_bg` outer→inner `<` edges `<` foreground)
- [ ] Visually verified `<out.png>` via `read_file` (zero HTML text wrap overflow or clipping)

---

## Part 2: Optional HTML + CSS + SVG Preview & Decoration Appendix

> **Use ONLY** for an extra browser `.html` preview or draw.io-unfriendly decorations (**3D perspective trapezoids, hollow stroked glyphs, custom gradient ribbons**). **Skip for standard native `.drawio` XML deliverables.**

### 2.1 Tech Selection

- **CSS Flexbox / Grid**: Rectangular layouts (Modes A, C, E); use `display: grid; grid-template-columns: repeat(3, 1fr);` for multi-column grids (never wrapping flexbox).
- **Pure SVG**: 3D trapezoids / concentric nesting (Modes B, D) and curved accents. **Never fake trapezoids with CSS `clip-path` + `preserveAspectRatio="none"`**. Use `<svg viewBox="0 0 W H">`, `writing-mode="tb"` for vertical CJK, and `<text text-anchor="middle">`.
- **Hybrid CSS + SVG** (Mode F HTML preview only): Match CSS sidebar `height` to SVG height with `justify-content: space-between` so cards align with SVG dot centers (`overflow: visible` for extending lines).

### 2.2 SVG Decoration Snippets

**3D perspective trapezoid (Mode B)** — 4 `<polygon>` faces per tier, `8–12%` inward taper, `>= 40px` ring band:
```svg
<polygon points="130,155 730,155 660,650 200,650" fill="rgba(227,242,253,0.45)" stroke="#90CAF9" stroke-width="1.2"/>
<polygon points="130,155 730,155 750,140 150,140" fill="rgba(187,222,251,0.35)" stroke="#90CAF9" stroke-width="0.8"/>
<polygon points="130,155 150,140 220,635 200,650" fill="rgba(144,202,249,0.25)" stroke="#90CAF9" stroke-width="0.5"/>
<polygon points="730,155 750,140 680,635 660,650" fill="rgba(144,202,249,0.25)" stroke="#90CAF9" stroke-width="0.5"/>
```

**Hollow stroked display glyphs (CJK accent)** — `stroke-width` `0.6–0.8`, `font-size` `26–30`, vertical step `1.2–1.3×`, dark stroke (`#1565C0`/`#C2185B`):
```html
<svg width="44" height="145" viewBox="0 0 44 145">
  <text x="22" y="32" text-anchor="middle" font-size="28" font-weight="900"
    fill="none" stroke="#1565C0" stroke-width="0.7"
    font-family="PingFang SC,Source Han Sans SC,Microsoft YaHei,sans-serif">研</text>
  <text x="22" y="68" text-anchor="middle" font-size="28" font-weight="900"
    fill="none" stroke="#1565C0" stroke-width="0.7"
    font-family="PingFang SC,Source Han Sans SC,Microsoft YaHei,sans-serif">究</text>
</svg>
```

**SVG 3D cylinder / chevron flow**: Cylinder = dark bottom ellipse → borderless body → side strokes → light top ellipse → label (native `.drawio`: `shape=cylinder3`). Chevron flow = first block `0,2 88,2 99,27 88,52 0,52`, subsequent `2,2 88,2 99,27 88,52 2,52 13,27` (native `.drawio`: `shape=mxgraph.arrows2.arrow`).

**HTML preview checks**: Zero horizontal overflow, exact SVG-dot/CSS-card alignment, floating pills (`top:-4px`) clearing upper content, and exact palette parity with `.drawio` XML.
