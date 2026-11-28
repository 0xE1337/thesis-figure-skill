# TikZ 骨架库（A–G）与微图零件库（21 个）

> **何时加载**：模板复用选型，或原创复杂图需要拼装内嵌微图（热力图 / 柱状图 / 曲线 / 雷达图 / 公式卡）时读取。
> 所有骨架均已统一采用 **按构造布局（By-Construction）+ 跨平台静态无衬线字体栈 + 顶会无阴影现代色板 + 标准正交箭头宏**，可直接复制后全量替换内容。

---

## 🏆 完整 Figure 骨架（A–G，全部通过 `figtool.py` 回归测试）

| 文件 | 原型 | 语言标杆 | 适用场景 | 预览 |
|---|---|---|---|---|
| `example-skeleton-A-dualcolumn.tex` | **A: 双栏对称架构** | 英文顶会 | Encoder-Decoder、Transformer、师生蒸馏、双流对比 | ![example-A](previews/example-skeleton-A-dualcolumn.png) |
| `example-skeleton-B-horizontal.tex` | **B: 5 阶段横向流水线** | 英文顶会 | 多阶段训练/推理管线、表征学习全流程 | ![example-B](previews/example-skeleton-B-horizontal.png) |
| `example-skeleton-C-centralhero.tex` | **C: 中央 Hero + 4 面板** | 英文顶会 | Model Card、架构 + 超参 + 基准 + 延迟总览 | ![example-C](previews/example-skeleton-C-centralhero.png) |
| `example-skeleton-D-vertical-sidepanel.tex` | **D: 3 段纵向 + 右侧分析栏** | 英文顶会 | 联邦学习、密码协议、带雷达图与消融曲线的系统图 | ![example-D](previews/example-skeleton-D-vertical-sidepanel.png) |
| `example-skeleton-E-multimodal-fusion.tex` ⭐ | **E: 多模态融合 + 反馈闭环** | **中文标杆 #1** | 多模态融合、可解释 AI、医疗/工业多阶段系统总图 | ![example-E](previews/example-skeleton-E-multimodal-fusion.png) |
| `example-skeleton-F-multiphase-multisub.tex` | **F: 4 阶段多子模块协议** | 英文顶会 | MPC、零知识证明、门限签名等多参与方分阶段协议 | ![example-F](previews/example-skeleton-F-multiphase-multisub.png) |
| `example-skeleton-G-federated-vertical.tex` ⭐ | **G: 3 层纵向 + 并行实例** | **中文标杆 #2** | 端-边-云协同、联邦学习、1 中心 + N 并行节点架构 | ![example-G](previews/example-skeleton-G-federated-vertical.png) |

**复用骨架铁律**：
1. 先看 `previews/` 确认版面形态，再完整复制 `.tex`；
2. 彻底替换标题、标签、公式、数据与柱高，清零旧主题残留；
3. 若骨架连线拓扑与用户论文数据流不匹配，按 `references/tikz-engineering.md` 用节点锚点 + 正交路由改拓扑，绝不被旧骨架绑架语义。

---

## 🧩 21 个可复用微图与结构零件

先看 `previews/` 预览 PNG 选件，再读取对应 `.tex` 中 `%% COPY-START / COPY-END` 片段挂进 `\begin{scope}[shift={(parent.center)}]`，统一使用 `tikz-template.tex` 色板与箭头样式。

### 1. 嵌入数据可视化（6 个）

| 文件 | 用途 | 预览 |
|---|---|---|
| `attention-heatmap.tex` | $N\times N$ 注意力热力图 + 色条 | ![attention-heatmap](previews/attention-heatmap.png) |
| `confusion-matrix.tex` | 分类混淆矩阵 + 数值标注 | ![confusion-matrix](previews/confusion-matrix.png) |
| `mini-spectrogram.tex` | Mel 频谱图（时间 $\times$ 频率） | ![mini-spectrogram](previews/mini-spectrogram.png) |
| `image-strip.tex` | 彩色图像序列色块（扩散/视觉类） | ![image-strip](previews/image-strip.png) |
| `scatter-plot.tex` | 散点图 + $R^2$ + $y=x$ 参考线 | ![scatter-plot](previews/scatter-plot.png) |
| `embedded-graph.tex` | 图结构节点与边（GNN / 拓扑） | ![embedded-graph](previews/embedded-graph.png) |

### 2. 信息面板与图表（5 个）

| 文件 | 用途 | 预览 |
|---|---|---|
| `bar-chart.tex` | Benchmark 对比柱状图 + 网格 + 数值 | ![bar-chart](previews/bar-chart.png) |
| `line-chart.tex` | 训练/验证收敛折线图 | ![line-chart](previews/line-chart.png) |
| `radar-chart.tex` | 多维度雷达对比图 | ![radar-chart](previews/radar-chart.png) |
| `hyperparams-table.tex` | 斑马纹超参数配置表 | ![hyperparams-table](previews/hyperparams-table.png) |
| `metrics-card.tex` | 大字核心 KPI 指标卡片 | ![metrics-card](previews/metrics-card.png) |

### 3. 数学与几何（3 个）

| 文件 | 用途 | 预览 |
|---|---|---|
| `gaussian-curve.tex` | 高斯分布曲线 + $\sigma$ 区域标注 | ![gaussian-curve](previews/gaussian-curve.png) |
| `vector-arrows.tex` | 梯度 / 特征向量可视化 | ![vector-arrows](previews/vector-arrows.png) |
| `formula-box.tex` | 带标题的数学公式卡片 | ![formula-box](previews/formula-box.png) |

### 4. 结构与整图组件（7 个）

| 文件 | 用途 | 预览 |
|---|---|---|
| `stage-container.tex` | 阶段容器与锚点 | ![stage-container](previews/stage-container.png) |
| `pipeline-stages.tex` | 横向流水线链条 | ![pipeline-stages](previews/pipeline-stages.png) |
| `layer-stack.tex` | 堆叠多层（$N\times$ layers）示意 | ![layer-stack](previews/layer-stack.png) |
| `feedback-loop.tex` | 自回归 / 正交反馈闭环 | ![feedback-loop](previews/feedback-loop.png) |
| `multi-zone-palette.tex` | 多分区低饱和色板组合示例 | ![multi-zone-palette](previews/multi-zone-palette.png) |
| `color-legend.tex` | 底部紧凑图例条 | ![color-legend](previews/color-legend.png) |
| `summary-bar.tex` | 底部阶段耗时/参数量汇总条（勿重复主流程文字） | ![summary-bar](previews/summary-bar.png) |
