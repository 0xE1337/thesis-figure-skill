# TikZ Gold-Standard Skeleton Library (A–H)

> **When to load**: Selecting a template for reuse, or inspecting full-figure by-construction layouts, embedded micro-charts (heatmaps, bar/line/radar plots, tables), and English/Chinese typography benchmarks.
> All 8 skeletons standardize on the **Classic draw.io academic palette + by-construction layout + cross-platform static sans-serif font stack + canonical orthogonal arrows + zero shadows**, and pass automated regression tests.

---

## Full-Figure Skeleton Catalog (A–H)

| File | Archetype | Typography Benchmark | Embedded Micro-Charts & Features | Best For | Preview |
|---|---|---|---|---|---|
| `example-skeleton-A-dualcolumn.tex` | **A: Encoder-Decoder / Cross-Linked Dual-Stream** | English Conf. | Sine wave + attention heatmap + causal mask + probability bars | Encoder-Decoder, Transformers, teacher-student distillation, cross-linked dual-stream (for side-by-side baseline vs. proposed comparison, use `examples/02_comparison.tex` or Original Design) | ![example-A](previews/example-skeleton-A-dualcolumn.png) |
| `example-skeleton-B-horizontal.tex` | **B: 5-Stage Horizontal Pipeline** | English Conf. | Affinity matrix + comparison bars + KPI cards | Multi-stage training/inference pipelines, representation learning | ![example-B](previews/example-skeleton-B-horizontal.png) |
| `example-skeleton-C-centralhero.tex` | **C: Central Hero + 4 Panels** | English Conf. | Two-column hyperparam table + benchmark bars + 8×8 heatmap + latency breakdown | Model Cards, holistic architecture & performance overviews | ![example-C](previews/example-skeleton-C-centralhero.png) |
| `example-skeleton-D-vertical-sidepanel.tex` | **D: 3-Stage Vertical + Right Analytics** | English Conf. | Mini training curve + Gaussian density + convergence lines + 6-axis radar | Federated learning, crypto protocols, system + security/ablation analysis | ![example-D](previews/example-skeleton-D-vertical-sidepanel.png) |
| `example-skeleton-E-multimodal-fusion.tex` ⭐ | **E: Multimodal Fusion + Feedback Loop** | **Chinese Benchmark #1** | Cross-modal heatmap + SHAP horizontal bars + AUC ablation bars + U-loop | Multimodal fusion, explainable AI, medical/industrial system overviews | ![example-E](previews/example-skeleton-E-multimodal-fusion.png) |
| `example-skeleton-F-multiphase-multisub.tex` | **F: 4-Phase Multi-Submodule Protocol** | English Conf. | Phased submodule stacks + share matrix + overhead bars | MPC, zero-knowledge proofs, threshold signatures, multi-party protocols | ![example-F](previews/example-skeleton-F-multiphase-multisub.png) |
| `example-skeleton-G-federated-vertical.tex` ⭐ | **G: 3-Tier Vertical + Parallel Workers** | **Chinese Benchmark #2** | Orthogonal sensor fan-in + zero-crossing bidirectional rails + MAE/RMSE bars | Device-edge-cloud, federated learning, 1-central + N-parallel architectures | ![example-G](previews/example-skeleton-G-federated-vertical.png) |
| `example-skeleton-H-multiagent-debate.tex` ⭐ | **H: Dual-Ring Memory + Tri-Agent Debate + Dual-Rail Loop** | **Chinese Benchmark #3** | Concentric dual-ring semantic graph + triangular blackboard + 4-axis radar + dual cost-efficiency curves | Multi-agent reasoning, reflective memory evolution, closed-loop agent systems | ![example-H](previews/example-skeleton-H-multiagent-debate.png) |

## Three Rules for Skeleton Reuse

1. **Preview before reading source**: Inspect `previews/` to pick the single closest skeleton, then read/copy only that `.tex` file (never load multiple full skeletons into context).
2. **Replace all semantics thoroughly**: Swap every title, node label, equation, legend, and bar height — leave zero leftover terms from the original skeleton topic.
3. **Adapt topology by construction**: Whenever a skeleton's wiring conflicts with the paper's data flow, rewire cleanly with node anchors and orthogonal routing per `references/tikz-engineering.md` — never let an old template hijack paper semantics.
