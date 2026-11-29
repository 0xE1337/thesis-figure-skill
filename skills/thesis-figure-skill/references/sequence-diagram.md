# Sequence Interaction Diagram — Specialized Rules

> **When to load**: User mentions "sequence diagram", "interaction flow", "multi-party protocol", "message passing", "lifelines", or an A→B→C→D multi-party message exchange.

## Core Layout Principles

**Readable font floor**: Sequence diagrams are tall (`15–26cm`), so undersized text blurs after scaling to `15.5cm`:
- Participant headers & phase badges: `\small\bfseries`
- Message labels, self-call labels & note cards: `\footnotesize`
- **Forbidden**: Never use `\scriptsize` or `\tiny` for primary message labels.

**Restrained message-label ink**:
- Render all normal message labels uniformly in `inkMain` (`#000000`) or `inkSub` (`#333333`) — never color text differently per participant.
- Reserve darkened red (`acaRedLine!80!black`) solely for critical/error messages (timeout rollback, verification failure). Arrow strokes may distinguish senders or semantics while keeping text ink uniform.

**Explicit 3-layer z-order (never draw lifelines on top)**:
```latex
\pgfdeclarelayer{background}
\pgfdeclarelayer{lifelines}
\pgfsetlayers{background,lifelines,main}
```
- `background`: light phase bands (`aca*Bg`).
- `lifelines`: vertical dashed lifelines — above phase tints, strictly **behind** activation bars, notes, and labels.
- `main`: participant headers, segmented activation bars, `par`/`alt`/`loop` frames, arrows, note cards, and phase badges.

**Edge-to-edge message arrows (top rule)**:
- Arrows MUST start and end on the outer edges of solid activation bars, never at the dashed lifeline center.
- Uniform activation width = **`0.45cm`** (half-width `0.225cm`). With downward depth `d > 0` (`y = -d`):
  ```latex
  % Rightward message (sender left, receiver right; d > 0 downward depth)
  \draw[msg=acaBlueLine] ([xshift=0.225cm]sender |- 0,-d) -- ([xshift=-0.225cm]receiver |- 0,-d);
  % Leftward return (sender right, receiver left)
  \draw[msg=acaBlueLine, dashed] ([xshift=-0.225cm]sender |- 0,-d) -- ([xshift=0.225cm]receiver |- 0,-d);
  ```
- **Forbidden**: `(sender |- 0,-d) -- (receiver |- 0,-d)` without `xshift` (pierces activation bar), or slanted endpoints with mismatched `y`.

**Parameterized column spacing (`\colGap`) & character budget**:
```latex
\def\colGap{4.6cm}  % recommended 4.5-5.5cm
\node[participant, fill=acaBlueFill, draw=acaBlueLine]     (P1) at (0,0) {Participant A};
\node[participant, fill=acaPurpleFill, draw=acaPurpleLine] (P2) at ($(P1)+(\colGap,0)$) {Participant B};
\node[participant, fill=acaTealFill, draw=acaTealLine]     (P3) at ($(P2)+(\colGap,0)$) {Participant C};
\node[participant, fill=acaGreenFill, draw=acaGreenLine]   (P4) at ($(P3)+(\colGap,0)$) {Participant D};
```
- 4–5 participants plus left phase badges and an outer rollback rail typically span **`18–22cm`** (sharp under `--print-width 15.5`).
- **Single-line char budget**: At `\colGap=4.6–5.0cm`, keep single-line inter-lifeline labels **`<= 26 EN / <= 12 CJK chars`**. Wrap longer labels across 2 lines (`align=center` + `1.0–1.2cm` row step).

**Vertical spacing & aspect ratio**:
- Single-line messages: **`0.85–1.0cm`**; messages with math sub/superscripts or 2-line CJK: **`1.0–1.2cm`** (never compress to `0.5cm` — triggers `text-overlap`).
- Inter-phase gap: **`0.8–1.2cm`**; overall aspect ratio **`height / width <= 1.4`** (e.g., `21 x 26cm` fits one thesis page).
- Keep message labels transparent by default; add white fill only if genuinely tight (prefer wider row spacing first).

**Self-call arcs & inter-lifeline notes**:
- Self-call arc width **`0.9–1.2cm`**, outer label `text width` **`2.4–2.8cm`**, verifying **`0.225cm + arc_w + gap + label_w <= \colGap - 0.8cm`** (e.g., `0.225 + 1.0 + 0.15 + 2.6 = 3.98cm < 4.6cm`) to clear the next lifeline.
- **Rightmost participant**: Self-call arcs MUST extend **leftward** (label on left) to stay inside the right canvas border.
- Place protocol/crypto **`note` cards** in open corridors between lifelines with `text width <= \colGap - 1.0cm` (clear of lifelines and `par`/`alt` frames).

## Essential Visual Elements (`tikz-template.tex` Aligned)

| Element | Style / Usage | Notes |
|---------|---------------|-------|
| Participant | `participant` | Rounded box, distinct `aca*Fill`/`aca*Line`, role + math symbol |
| Lifeline | `lifeline` | `lifelines` layer, vertical dashed `color=#1!80` (`>= !80` for contrast on light tints) |
| Activation bar | `activation` | `main` layer, uniform **`0.45cm`** width (`±0.225cm`), `fill=#1!30, draw=#1!80` |
| Message arrow | `msg` | Solid sync request / dashed async return; color distinguishes sender or semantics |
| Self-call | `selfcall` | Orthogonal U-arc extending `0.9–1.2cm` for local compute / verification |
| Phase badge | `phase` | Left rounded badge; neutral/semantic fills for normal phases; **`acaRedFill` ONLY for exceptions** |
| Note card | `note` | `acaGoldFill` + `acaGoldLine` (or `acaGreyLine!60`) in inter-lifeline whitespace |
| Phase tint | `\fill[aca*Bg]` | `background` layer using built-in `acaBlueBg`/`acaPurpleBg`/`acaGreenBg`/`acaGoldBg`/`acaGreyBg` (no `draw*Bg` aliases) |

## Retry / Rollback Rail & Exception Branch

- Place the vertical rail outside all phase badges (`>= 0.6cm` clearance).
- **Top return corridor**: Horizontal return segments MUST pass above Phase 1's label and msg #1 with **`>= 0.8cm` clearance**, never cutting across phase titles or msg #1.
- Keep CJK retry/rollback labels **strictly horizontal** in the outer corridor (wrap to 2 lines if needed; **never apply `rotate=90` to CJK nodes**).
- Style with `dashed, rounded corners=5pt` and `acaRedLine!80!black`; widen default `border=18pt` to `22–25pt` only if outer labels sit near the edge.
- Put Exception / Timeout Rollback as a trailing phase or lower `alt` branch using `acaRedFill`/`acaRedLine` badges and red dashed arrows (per [`design-and-review.md`](design-and-review.md) §2.2).

## Style Template (`tikz-template.tex` Base)

```latex
% 1. Mandatory 3-layer stack: lifelines above phase tint, below activations & messages
\pgfdeclarelayer{background}
\pgfdeclarelayer{lifelines}
\pgfsetlayers{background,lifelines,main}

% 2. Sequence-diagram styles (canonical aca* / ink* tokens only)
\tikzset{
  participant/.style={
    rectangle, rounded corners=4pt, align=center,
    minimum height=1.05cm, minimum width=2.7cm,
    line width=0.9pt, font=\sffamily\small\bfseries, text=inkMain
  },
  msg/.style={arrow, color=#1},
  msg_tag/.style={font=\sffamily\footnotesize, text=inkMain, inner sep=2pt, rounded corners=1pt},
  phase/.style 2 args={
    font=\sffamily\small\bfseries, text=inkMain,
    fill=#1, draw=#2, line width=0.85pt,
    inner xsep=6pt, inner ysep=4pt, rounded corners=3pt, align=center
  },
  lifeline/.style={dashed, line width=0.9pt, color=#1!80},  % >= !80 on light bg
  % Usage: \filldraw[activation=acaBlueLine] ([xshift=-0.225cm]...) rectangle ([xshift=0.225cm]...);
  activation/.style={fill=#1!30, draw=#1!80, line width=0.85pt, rounded corners=1pt},
  selfcall/.style={arrow short, rounded corners=4pt, color=#1},
  % Template color is acaGoldFill (or drawGoldFill) -- drawYellowFill does NOT exist!
  note/.style={
    rectangle, rounded corners=3pt, draw=acaGoldLine, fill=acaGoldFill,
    font=\sffamily\footnotesize, text=inkMain, inner sep=5pt,
    text width=3.4cm, align=flush left
  },
}
```

## UML Combined Fragments (`par` / `loop` / `alt` / `opt`)

```latex
combo/.style={rectangle, draw=acaGreyLine!90, fill=none, dashed,
    inner sep=0pt, rounded corners=2pt, line width=1.15pt},
combo_label/.style={rectangle, fill=acaGreyFill, draw=acaGreyLine!90,
    font=\sffamily\small\bfseries, text=inkMain, inner xsep=5pt, inner ysep=3pt, rounded corners=2pt},
combo_divider/.style={dashed, draw=acaGreyLine!80, line width=1.0pt},
% Avoid faux-italic \itshape on CJK; keep crisp bold dark grey
combo_guard/.style={font=\sffamily\footnotesize\bfseries, text=inkSub},
```

**Drawing rules (`d > 0`, `y = -d`)**:
1. **Bounds**: Left/right hug participating columns (`0.8–1.0cm` outside `P_left.center` / `P_right.center`); `y_top = -(d_first - 0.45)`, `y_bot = -(d_last + 0.35)`.
2. **Operator badge**: Inside top-left (`anchor=north west` at frame `.north west`).
3. **Divider & `par` scope**: Horizontal dashed divider at the whitespace midpoint between branches; place **only genuinely parallel steps** inside `par` (keep sequential fan-in outside) and hug only participating columns.
4. **Guard label (`combo_guard`)**: Anchor consistently **right of `P1`'s lifeline** (upper branch `anchor=north west` at `($(P1 |- alt.north)+(0.35,-0.15)$)`; lower branch `0.15cm` below divider) with **`>= 0.65cm` vertical clearance** above the branch's first message so it never hits `combo_label`, activations, or arrows.
5. **`loop` CJK math spacing**: Keep math outside CJK text — write `loop [$k$ 轮]` rather than `loop $[k$~轮$]$`.
6. **Nesting**: Inset nested `combo` boxes by `0.3cm`.

## Activation Bar Calculation

Draw **segmented bars** — never one solid bar top-to-bottom. **Split bars across phases and `alt` dividers** (avoids semantic errors and `node-outside-zone` warnings).

- Width: **`0.45cm`** (`±0.225cm`), centered on the participant.
- Vertical bounds (`d > 0`, `y = -d`): `y_top = -(d_start - 0.15)`, `y_bot = -(d_end + 0.15)`.

```latex
% 1. Lifelines layer (example depth d_end=18.0)
\begin{pgfonlayer}{lifelines}
  \draw[lifeline=acaBlueLine] (P1.south) -- (P1.south |- 0,-18.0);
\end{pgfonlayer}

% 2. Main layer segmented activation bars (automatically over lifelines)
% Phase 1: request (d=2.0) to reply (d=3.5) -> y in [-1.85, -3.65]
\filldraw[activation=acaBlueLine] ([xshift=-0.225cm]P1 |- 0,-1.85)
    rectangle ([xshift=0.225cm]P1 |- 0,-3.65);
% Phase 3: invoked again (d=7.0 to d=8.5) -> y in [-6.85, -8.65]
\filldraw[activation=acaBlueLine] ([xshift=-0.225cm]P1 |- 0,-6.85)
    rectangle ([xshift=0.225cm]P1 |- 0,-8.65);
```

**Forbidden**: Full-height continuous rectangles, or incremental `++(0,-offset) rectangle ++(0.3,-height)` offsets (prone to drift).

## Self-Check Checklist

- [ ] Explicit `\pgfsetlayers{background,lifelines,main}` — phase tints on `background`, lifelines on `lifelines`, activations/messages/notes on `main` (lifelines never above bars)
- [ ] Canonical `tikz-template.tex` tokens only (`acaGoldFill` notes; zero `drawYellowFill`)
- [ ] Headers `>= \small\bfseries`; messages/self-calls/notes `>= \footnotesize` (zero `\tiny`)
- [ ] `\colGap` (`4.5–5.5cm`) spacing, width `18–22cm`; single-line labels `<= 26 EN / <= 12 CJK chars`
- [ ] Message spacing `0.85–1.2cm`, inter-phase `0.8–1.2cm`, aspect ratio `height / width <= 1.4`
- [ ] Self-call arcs `0.9–1.2cm`, `0.225cm + arc_w + gap + label_w <= \colGap - 0.8cm`; **rightmost participant arcs extend leftward**
- [ ] Normal phases use neutral/semantic badges; `acaRedFill`/`acaRedLine` reserved for exceptions/rollback
- [ ] Retry rail clears phase badges (`>= 0.6cm`), top return corridor clears Phase 1 / msg #1 (`>= 0.8cm`), **all CJK labels horizontal** (never `rotate=90`)
- [ ] `aca*Bg` phase bands contiguous with zero gaps/overlaps
- [ ] Segmented `0.45cm` (`±0.225cm`) activation bars split across phases/`alt` dividers and aligned via `y = -d`
- [ ] **Every message arrow terminates edge-to-edge on activation bars** (`xshift=±0.225cm`) and is strictly horizontal
- [ ] `combo` frames (`>= 1.15pt`) hug participants, `combo_guard` anchors right of `P1` (`>= 0.65cm` clearance), `par` has no sequential steps
- [ ] Note cards sit in inter-lifeline whitespace without touching lifelines or `combo` borders
- [ ] Verified `python <SKILL_DIR>/scripts/figtool.py build <file.tex> --print-width 15.5` (`hard=0`, no missing glyphs/Songti fallback) and inspected PNG:
  - [ ] `!80` lifelines crisp on phase tints and behind activation bars
  - [ ] `0.45cm` activation bars, `combo` dashes, and operator badges sharp at 300dpi
  - [ ] All labels horizontal with zero stretched CJK spacing (`align=flush left` after `text width=`)
