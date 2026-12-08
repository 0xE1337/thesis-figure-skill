# Publication-Grade Design, Aesthetics & 5-Lens Visual Review

> **Core goal**: Produce NeurIPS / ICML / Nature-grade figures that reviewers **understand and remember in 5 seconds** — eliminating monotonous boxes, chaotic arrows, and cheap drop shadows.

---

## 1. Mandatory 4-Line Figure Contract (Top `.tex` Comment)

Before writing any TikZ code, commit to a 4-line contract at the top of the `.tex` file (minimal figures need only the first 2 lines):

```latex
% Core Claim: <One active-verb sentence: Method X solves/improves Y via mechanism Z — not "System Architecture">
% Archetype & Tier: <A Dual-Col / B Horizontal / C Central Hero / D 3-Stage+Side / E Multimodal / F Multi-Phase / G Federated / H Multi-Agent / Original> | <Minimal / Medium / Complex> | Print width 15.5cm
% Evidence Hierarchy: Hero (5s visual anchor) = <core innovation module>; Supporting = <quiet context modules + at most 1-2 quantitative micro-charts>
% Deletion Test: <Which decorative strip or redundant summary block can be cut without losing the core claim?>
```

### Complexity Tiers (Never Over-Stuff)

| Tier | Best For | Recommended Structure |
|---|---|---|
| **Minimal** | Math derivations, single-chain flows, side-by-side comparisons | 5–12 nodes, clean spine + key equation; **do not force a Hero or side panels** |
| **Medium** | Protocol flows, system architectures, sequence interactions | 12–25 nodes, 2–3 soft zones + 1 visual focal highlight, 0–1 embedded micro-chart |
| **Complex** | Flagship method overviews, multimodal / federated / LLM frameworks | 25–40 nodes, 1 **Hero module** expanding internals & equations + 1–3 quantitative micro-charts/tables **each answering a unique question** |

---

## 2. Publication-Grade Aesthetic Laws

1. **Visual Hierarchy (stack `>= 2` cues)**:
   - Separate primary from secondary via **area (Hero `>= 2×` auxiliary box), stroke weight (Hero `1.3pt` vs regular `0.85pt`, matching `tikz-template.tex`), a single accent hue, and whitespace** — never globally inflate font sizes to fake hierarchy.
   - **No meta-jargon leakage**: Never print designer meta-labels like `(Hero)`, `Supporting`, or `Core (Hero)` in any visible title, subtitle, or zone pill — always use authentic paper module names.
2. **Authentic Classic draw.io Palette & High-Contrast Clarity**:
   - Default to `tikz-template.tex`'s **official Classic draw.io palette** (`#DAE8FC/#6C8EBF`, `#D5E8D4/#82B366`, `#FFE6CC/#D79B00`, `#E1D5E7/#9673A6`, `#F8CECC/#B85450`, `#FFF2CC/#D6B656`) — neither harsh web neon nor muddy gray. Use crisp `#3B82F6` / `#8B5CF6` / `#6D28D9` accents for embedded bars/curves/heatmaps and clean white fills for metric panels. (For math/crypto/theory figures requesting vivid white cards + jewel borders, see **Theme 2** in `references/tikz-colors.md`.)
   - **Crisp high-contrast ink (zero haze)**: Keep card body text pure black `inkMain` (`#000000`) and secondary notes `#333333`; darken colored headings/pills (`!65!black`) or use pure black — **never** put light border colors directly as text on tinted fills.
   - **Entity consistency**: Keep the same entity in the same hue across diagram, legend, and curves; reserve red/green for negative/positive semantics; default white background, **zero `drop shadow`**, no heavy dark solid header bars.
3. **High Information Density != Redundancy**:
   - **Cover-test invariant**: Covering any panel or micro-chart must hide information that cannot be reconstructed elsewhere — never repeat a 5-stage top pipeline as a redundant 5-stage bottom summary bar.
   - Embed **key equations**, **tensor shapes**, or **mini data plots** (heatmap / convergence curve / ablation bars / radar chart occupying 55%–70% of its panel and `>= 4cm×3cm`) inside core modules instead of bare labels like "Attention" or "FFN".
   - Enforce **strict mathematical self-consistency** across panels (probabilities sum to 1, plotted coordinates satisfy equations, bar heights match printed values, no symbol overloaded across unrelated meanings). Use exact user data verbatim; if illustrating a concept without real numbers, use internally consistent example values and disclose *"illustrative values — replace with measured data"* in delivery notes.
4. **Clean Zone Architecture & Breathing Room (Anti-Box-in-Box Law)**:
   - **Flat solid zones over nested dashed cages**: Default to a **single `background` layer** of clean **solid** rounded zones (`acaBlueBg`/`acaBlueLine`, `acaPurpleBg`/`acaPurpleLine`, etc., matching our `11_evomind` & `15_hetkv_serve` benchmarks). **Never** stack 3 layers of nested boxes or wrap every side panel and sub-tier in dashed cages (reserve dashed strokes sparingly for 1 optional feedback/logical grouping).
   - **Zone pills sit cleanly INSIDE the top of each zone**: Place `zone_pill` above the top row inside `fit=` (creating a crisp internal header) rather than straddling outer borders like sticky tabs.
   - **Vary visual morphology**: Combine standard rounded modules with white inner formula/micro-chart cards, decision diamonds, cylinders, circular loops, or a clean white bottom quantitative curve panel (on Complex figures) — never render every single component as an identical rectangular box.
   - Align sibling rows to equal height and sibling columns to equal width; maintain 20%–30% internal zone whitespace; avoid awkward dead voids `> 3cm×2cm` (thin wires do not count as fill).

### Zero-Step Measurement for Reference Figure Replication

When replicating a reference image, inspect it first to measure **canvas aspect ratio, outer margins, zone proportions, core box aspect ratio** (academic cards are typically `2:1–3:1` wide, not square), and embedded chart area ratio. After rendering, run:

```bash
python <SKILL_DIR>/scripts/figtool.py diff <ref.png> <out.png>          # Text report (structural SSIM + aspect ratio drift)
python <SKILL_DIR>/scripts/figtool.py diff <ref.png> <out.png> --json   # JSON (includes raw_pixel_ssim & ratio_diff_pct)
```

- `diff` computes **Gaussian-smoothed structural SSIM** (avoiding 1–2px phase penalties from crisp sans-serif upgrades, shadow removal, or orthogonal cleanup, while still reporting `raw_pixel_ssim`), **3×3 regional scores**, and **aspect-ratio drift** (warns above `10%`).
- **Exit code**: overall structural SSIM `>= 0.85` returns `0`; below `0.85` returns `1`. Refine regions marked `<-- CHECK` or aspect-ratio drift — never re-introduce cheap shadows or slanted lines solely to inflate raw pixel scores.

---

## 3. Exception-Driven Visual Review (After `figtool.py build` Clears `hard=0`)

**Prerequisite**: Clear every `hard_errors` item in `figtool.py build` (compile errors, missing chars, serif fallback, micro-slopes, text overlap/overflow/strikethrough, zone overlap/overflow), then visually inspect the rendered PNG.

Sweep the PNG through **5 Lenses** and **list only real defects (omit clean checks)**:

1. **First Impression & Aesthetics (5-Second Test)**: Do the Hero and primary data flow pop immediately? Any dead voids, lopsided weight, muddy color patches, or cheap decoration?
2. **Routing & Arrow Precision**: Trace every main edge visually — strictly orthogonal, intuitive direction, no stubby tip-only short arrows, bends well clear of borders, no diagonal cuts or needless detours? Audit every `candidate_errors` entry (`line-through-node` / `node-overlap`) to separate true defects from benign micro-chart overlaps.
3. **Typography & Container Breathing Room**: Are all CJK labels horizontal and crisp? Any label hugging borders, grazing lines, or clipping? Does the smallest text remain legible at target print width?
4. **Semantic & Mathematical Self-Consistency**: Verify every module and edge against the paper (when reusing skeletons, catch stale labels and topology hijacking), and double-check all equations and numbers across panels.
5. **Aesthetic Conservation (Rounds 2+)**: Did the latest patch preserve existing alignment, parallelism, and symmetry?

### Convergence & Surgical Fix Discipline

- **Fix one defect class per round** (e.g., overlaps first, then alignment), preferring rhythm-constant or `text width` tweaks over wholesale rewrites.
- If the same defect persists across **2 consecutive rounds**, switch layout or routing strategy instead of forcing micro-tweaks.
- Once all real defects are zero, deliver the final PNG and `.tex` paths directly to the user.
- **Optional independent review**: For complex original figures (or when camera-ready scrutiny is requested) in environments supporting subagents, dispatch **1** fresh-context visual reviewer to audit the PNG for semantic and geometric flaws; otherwise complete the 5-lens audit honestly yourself and deliver.
