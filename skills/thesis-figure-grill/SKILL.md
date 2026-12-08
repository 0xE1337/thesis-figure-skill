---
name: thesis-figure-grill
description: |
  Relentlessly interview the user before drawing an academic figure, walking a structured Figure Design Tree (5-second claim, deletion test, TikZ vs draw.io format, Hero vs supporting zones, print width, and palette) until an unambiguous Figure Contract is locked in.
  Use when the user asks to grill, plan, brainstorm, or align on how to design a thesis/paper figure before drawing, or pastes a vague/dense paper section needing layout clarity — 画图前需求拷打、构思论文配图、对齐图契约、帮我梳理这张图怎么画、配图设计访谈。
  Produces a locked-in Figure Contract only — do NOT use for writing TikZ directly (use thesis-figure-skill), writing draw.io XML directly (use thesis-drawio), or reviewing already-drawn figures (use thesis-figure-review).
---

# Thesis Figure Grill (Pre-Draw Design Interview)

Align on **what the figure must prove** and **what to cut** *before* writing a single line of TikZ or draw.io XML. A 2-minute interview prevents 10 wasted layout iterations.

- **Role in the 4-Skill Workflow**: `[Optional Pre-Draw] thesis-figure-grill` -> `thesis-figure-skill` (TikZ) or `thesis-drawio` (editable draw.io) -> `thesis-figure-review` (on-demand / standalone QA).
- **Plan, never draw**: Do NOT write `.tex` or `.drawio` files during grilling. Stop only when every branch of the Figure Design Tree is settled and the user confirms the locked **Figure Contract**.
- **Language parity & plain-language Q&A**: Conduct the interview in the user's input language (Simplified Chinese or English), and default diagram labels to that same language unless the user specifies otherwise. Speak in plain user terms during Q&A — explain layout/style options visually (e.g., "vertical layered roadmap for A4 grant proposals", "academic blue-grey palette", "main focal core") instead of dropping raw internal codes (`Mode F`, `Scheme A`, `Hero`) unexplained; include exact internal identifiers cleanly in the final Locked Figure Contract for the downstream skill.

## Ground Rules (Design-Tree Discipline)

1. **Derive facts yourself — never ask what is already in the draft**: If the user pasted paper prose, LaTeX, code, or a reference image, read it thoroughly first and extract concrete candidate modules, formulas, and visual flows before asking Q1.
2. **Work the frontier in crisp rounds**: Ask ONLY decisions whose prerequisites are settled. Never dump a 10-question checklist; ask **1–2 tightly coupled frontier questions per round** (prefer 1 decision at a time when choices branch heavily).
3. **Lead with a concrete recommendation**: For every question, give your sharp recommended answer (`-> Recommended: ...`) framed so a simple "yes" accepts it.
4. **Be ruthless on the Deletion Test (cut fluff, keep unique evidence)**: Academic figures fail from cramming implementation trivia (Docker/PyTorch/A100 training specs, middleware logs, duplicate bottom summary bars). Actively cut those — while **preserving** 1–2 unique quantitative micro-charts or key formulas on Complex paper figures when each answers a question the main blocks cannot!

## The Figure Design Tree

Walk only the branches not already settled by the user's prompt:

1. **Branch 1 — 5-Second Claim & Deletion Test** *(root prerequisite)*
   - What is the **single central claim** a tired reviewer must grasp in 5 seconds?
   - Which prose details are *implementation trivia* that should be explicitly **deleted** from the figure so the main story breathes?
2. **Branch 2 — Engine & Editability (`thesis-figure-skill` vs `thesis-drawio`)**
   - **LaTeX/TikZ (`thesis-figure-skill`)**: Default for top-venue/thesis vector architectures, pipelines, protocol sequences, math/3D geometry, and exact formula rendering.
   - **Editable draw.io (`thesis-drawio`, zero LaTeX)**: Best for grant/proposal layered technical roadmaps (Mode F), landscape presentation frameworks (Mode D), or when collaborators need drag-and-drop editing in Word/PPT/diagrams.net.
3. **Branch 3 — Layout Archetype, Complexity Tier & Print Width**
   - *If TikZ*: Fits an existing skeleton for fast **Template Reuse** — **A** dual-col symmetric, **B** 5-stage horizontal pipeline, **C** central hero + 4 panels, **D** vertical + right analytics sidepanel, **E** multimodal fusion + feedback loop, **F** 4-phase protocol, **G** federated 3-tier vertical + parallel workers, **H** dual-ring memory + multi-agent debate — or requires **Original Design** / **Reference Replication**? Complexity tier: **Minimal** (5–12 nodes), **Medium** (12–25), or **Complex** (Hero + embedded formulas/micro-charts)? Target print width (`15.5cm` Chinese thesis, `8.5–11cm` single-column, `14–17cm` double-column/NeurIPS)?
   - *If draw.io*: **Mode F** portrait layered roadmap (`1060px` wide; target print width `15.5cm` for A4 thesis/grant), **Mode D** landscape floating-sidebar nested framework (`1260px` wide; target print width `22–25cm` for widescreen slides or `15.5cm` full-width), or **Modes A/B/C/E** (**A** 3-col split, **B** 3D pyramid/concentric, **C** horizontal pipeline chain, **E** overview–expand–synthesize)? Confirm target medium/print width (`15.5cm` A4 Word/grant vs `22cm` PPT slide) so downstream review validates font legibility at the right scale.
   - *Fast-track*: When the user's prompt already settles all 5 branches cleanly, skip extra Q&A rounds and go straight to presenting the **Locked Figure Contract** for one confirmation.
4. **Branch 4 — Hero Focal Anchor & Supporting Zones** *(for Medium/Complex figures)*
   - Which **one** core module owns 40–60% of visual gravity (expanded with sub-blocks/math)?
   - Are there embedded micro-visuals (curve, heatmap, equation box)? Confirm each answers a **unique** question (no duplicate bottom summary strip).
5. **Branch 5 — Aesthetic Theme & Label Language**
   - *If TikZ*: **Theme 1 Classic draw.io** (default, calm architectural readability) vs **Theme 2 Vivid Academic / Theory Card** (pure-white cards + jewel borders, ideal for cryptography/math/theory).
   - *If draw.io*: **Scheme A** Academic Blue-Grey (default), **Scheme B** Forest Green, **Scheme C** Quiet Slate + Indigo + Mint (Mode D), or **Scheme D** Indigo-Purple.
   - *Simplified Chinese label rule*: Standard technical acronyms, units, and equations (`VLM`, `CBF`, `1 kHz`, `LaTeX math`) are **allowed**; forbid English prose phrases or gratuitous bilingual parenthetical duplication in Simplified Chinese diagrams.

## Output Format: Locked Figure Contract

Once the design-tree frontier is empty, present this exact compact contract and ask the user to confirm before handing off:

```markdown
### Locked Figure Contract
- **Target Skill**: `thesis-figure-skill` (LaTeX/TikZ) | `thesis-drawio` (Editable draw.io)
- **5-Second Core Claim**: <1 crisp sentence>
- **Archetype, Tier & Print Width**: <e.g., Original Design · Medium · 15.5cm ZH thesis / Portrait Mode F 1060px>
- **Hero vs. Supporting Zones**: <1 Hero anchor + 2–3 concise supporting zones>
- **Module / Flow / Formula Specs** *(optional)*: <key modules, arrow/loop topology, and exact formulas/micro-charts to preserve>
- **Explicit Deletion List**: <prose details intentionally omitted to prevent clutter>
- **Theme & Diagram Language**: <e.g., Classic draw.io / Vivid Academic / Scheme A + Simplified Chinese or English>
- **Post-Draw Review** *(optional)*: `Yes` (run `thesis-figure-review` before delivery) | `No` (skip for fast simple/reuse passes)
```

> **Handoff**: Once the user confirms the contract, invoke **`thesis-figure-skill`** or **`thesis-drawio`** directly using this contract as Step 1 (skipping redundant clarification questions).
