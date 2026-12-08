# Academic Figure 5-Lens Review Rubric & Report Template

> Load once per review session. Combine quantitative evidence from `review_tool.py audit` with visual pixel inspection via `read_file` — never invent defects you did not directly observe, and never rubber-stamp a figure just because `hard=0`.

---

## 1. The 5-Lens Diagnostic Checklist

### Lens 1: 5-Second Claim & Visual Hierarchy
- **Focal Hero**: Does one central module or workflow immediately claim visual gravity within 5 seconds?
- **Reading Flow**: Is the macro scan path unmistakable (L->R or T->B) without hunting for numbered badges?
- **Deletion Test**: Are any decorative boxes, redundant bottom strips, or meta-jargon labels ("Architecture Overview", "Phase 1: Input Processing") diluting the technical story?

### Lens 2: Routing, Alignment & Topology
- **Clean Corridors**: Do non-aligned connectors route cleanly at 90° orthogonal angles (or intentional smooth S-curves in draw.io Mode D) without slicing through boxes or grazing borders?
- **Zero Text-on-Line**: Are all arrow/wire labels offset cleanly from strokes with visible daylight?
- **Alignment & Rhythm**: Do sibling cards share consistent heights/baselines, symmetric margins, and deliberate tier variation (avoiding monotonous cookie-cutter grids)?

### Lens 3: Typography, Scale & Wrapping
- **Print Legibility**: At `--print-width` (`8.5cm` single-col / `15.5cm` ZH thesis / `17cm` double-col), is `min_print_equiv_pt >= 6.0pt` (PDF) or raster `effective_dpi` acceptable (`< 120 DPI` ERROR/P0 blurry, `120–199 DPI` WARN/P1 borderline, `>= 200 DPI` PASS, `>= 300 DPI` or vector PDF recommended)? Remember raster-only PNG audits do **not** measure embedded pt size or overlap automatically — inspect text legibility visually!
- **Wrapping Hygiene**: Any broken hyphenations (`Gen-erator`), 1-character CJK orphan wraps, clipped HTML text inside narrow draw.io pills, or sideways rotated CJK (`horizontal=0` / `rotate=90`)?
- **Font Hygiene**: Static sans-serif CJK + Latin (or intentional Latin serif for pure-English theory cards); zero CJK Songti/SimSun fallback and zero missing/tofu glyphs.

### Lens 4: Semantic, Math & Data Consistency
- **Notation Consistency**: Does every symbol ($\tau$, $\lambda$, $x_i$, $z$) mean exactly one thing across blocks, arrows, and embedded equations?
- **Geometric & Plot Accuracy**: On math/curve panels, do marked points actually lie *on* the curve, do axes have units, and are legends clear of plotted data?
- **Source Fidelity (Replication)**: When reviewing against a reference image, check `review_tool.py diff` — inspect any 3×3 region `< 0.85` or aspect ratio drift `> 10%`.

### Lens 5: Aesthetic Conservation & Contrast
- **Palette Discipline**: `<= 4–5` semantic hues + 1 Hero highlight; identical entities keep identical colors across panels and legends.
- **Ink Contrast**: Pure black `#000000` (or deep charcoal `#1E293B`) body copy; colored titles darkened (`!65!black` or dedicated deep ink), never washed-out pastel text on tinted fills.
- **Shadow & Border Restraint**: Zero muddy `drop shadow` clutter; clean white canvas background (or soft `#ECEFF1` canvas for draw.io Mode D); balanced outer margins (`< 18%` empty border).

---

## 2. Severity Calibration

| Severity | Definition | Examples |
|---|---|---|
| **P0 (Blocker)** | Legibility, correctness, or publication-gate failure — MUST fix before submission | Overlapping text/cards, clipped labels, `< 6pt` print text, `< 120 DPI` blurry PNG, Songti/missing glyphs, sideways CJK, arrow piercing a box/label, internal math/symbol contradiction *(never classify verbatim user domain terms or naming preferences as P0)* |
| **P1 (Major)** | Noticeable visual friction that degrades reviewer impression | Unclear Hero hierarchy, borderline `120–199 DPI` raster, crowded connector corridors (`< 4px`), hyphenated words / orphan CJK wraps, inconsistent colors for same entity, washed-out contrast, `> 18%` dead whitespace, uneven sibling box heights, questionable terminology advisories |
| **P2 (Optional)** | Subtle polish for perfectionists | Slight symmetry nudge (`2–3pt`), tighter phrasing, minor arrow-label centering |

---

## 3. Standard Output Report Template

*(Match report language strictly to the user's input language. In Simplified Chinese reports, translate all section headings and verdict labels cleanly rather than dumping raw English enums.)*

```markdown
## Figure Review Report: `<filename>`

> **One-Line Summary**: <1 plain-language sentence stating overall readiness and the single biggest strength or blocker>

- **Verdict**: `READY` (可直接投稿) | `MINOR_REVISION` (建议小修) | `MAJOR_REVISION` (需大修后投稿)
- **Target Print Width**: `<width> cm` | **Quantitative Gate**: `<exact review_tool.py header badge + key metrics>`

### Quantitative Measurements
- Dimensions / Effective Resolution / Min Print Font / Embedded Fonts / Diff SSIM (if replication)

### Findings

#### P0 — Blockers (Must Fix)
- **[Lens # · Category]**: <exact location & visible symptom> -> **Fix**: <concrete surgical edit>
*(or `None`)*

#### P1 — Major Polish
- **[Lens # · Category]**: <exact location & visible symptom> -> **Fix**: <concrete surgical edit>
*(or `None`)*

#### P2 — Optional Polish
- <brief optional suggestion> *(or `None`)*

### Next Step
- *(Standalone mode with `.tex`/`.drawio` source)* No files were modified. Reply to apply the P0/P1 fixes via `thesis-figure-skill` (`.tex`) or `thesis-drawio` (`.drawio`).
- *(Standalone mode on external PNG/JPG/PDF without source)* No files were modified. You can apply the surgical fixes in your original editor (PPT/Visio/Illustrator), or reply if you want me to redraw it cleanly as a vector LaTeX/TikZ figure (`thesis-figure-skill`) or editable `.drawio` diagram (`thesis-drawio`).
```
