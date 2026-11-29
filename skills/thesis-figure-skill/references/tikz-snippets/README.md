# TikZ 黄金骨架库（A–H）

> **何时加载**：模板复用选型，或需要参考整图级按构造布局、内嵌微图（热力图 / 柱图 / 折线图 / 雷达图 / 表格）与中英文排版范本时读取。
> 所有 8 套骨架均统一采用 **经典 draw.io 温润低饱和学术色板 + 按构造布局 + 跨平台静态无衬线字体栈 + 标准正交箭头宏 + 零阴影**，且全部通过自动化回归测试。

---

## 完整 Figure 骨架选型表（A–H）

| 文件 | 原型 | 语言标杆 | 内含微图与特征 | 适用场景 | 预览 |
|---|---|---|---|---|---|
| `example-skeleton-A-dualcolumn.tex` | **A: 双栏对称架构** | 英文顶会 | 正弦波 + 注意力热力图 + 因果掩码 + 概率柱图 | Encoder-Decoder、Transformer、师生蒸馏、双流对比 | ![example-A](previews/example-skeleton-A-dualcolumn.png) |
| `example-skeleton-B-horizontal.tex` | **B: 5 阶段横向流水线** | 英文顶会 | 亲和矩阵 + 对比柱图 + KPI 卡片 | 多阶段训练/推理管线、表征学习全流程 | ![example-B](previews/example-skeleton-B-horizontal.png) |
| `example-skeleton-C-centralhero.tex` | **C: 中央 Hero + 4 面板** | 英文顶会 | 双列超参表 + Benchmark 柱图 + 8×8 热力图 + 延迟分解 | Model Card、架构与性能综合总览 | ![example-C](previews/example-skeleton-C-centralhero.png) |
| `example-skeleton-D-vertical-sidepanel.tex` | **D: 3 段纵向 + 右侧分析栏** | 英文顶会 | 迷你训练曲线 + 高斯分布 + 收敛折线 + 6 轴雷达图 | 联邦学习、密码协议、带安全/消融分析的系统图 | ![example-D](previews/example-skeleton-D-vertical-sidepanel.png) |
| `example-skeleton-E-multimodal-fusion.tex` ⭐ | **E: 多模态融合 + 反馈闭环** | **中文标杆 #1** | 跨模态热力图 + SHAP 横柱图 + AUC 消融柱图 + U 型闭环 | 多模态融合、可解释 AI、医疗/工业多阶段总图 | ![example-E](previews/example-skeleton-E-multimodal-fusion.png) |
| `example-skeleton-F-multiphase-multisub.tex` | **F: 4 阶段多子模块协议** | 英文顶会 | 分阶段子模块堆栈 + 份额矩阵 + 开销柱图 | MPC、零知识证明、门限签名等多参与方协议 | ![example-F](previews/example-skeleton-F-multiphase-multisub.png) |
| `example-skeleton-G-federated-vertical.tex` ⭐ | **G: 3 层纵向 + 并行实例** | **中文标杆 #2** | 传感器正交树状汇聚 + 双向零交叉轨 + MAE/RMSE 柱图 | 端-边-云协同、联邦学习、1 中心 + N 并行架构 | ![example-G](previews/example-skeleton-G-federated-vertical.png) |
| `example-skeleton-H-multiagent-debate.tex` ⭐ | **H: 双环记忆 + 三角博弈 + 双轨闭环** | **中文标杆 #3** | 同心双环语义图谱 + 三角黑板博弈 + 4 轴雷达 + 双曲线效费比 | 多智能体推理、自主反思/记忆演化、Agent 闭环系统总图 | ![example-H](previews/example-skeleton-H-multiagent-debate.png) |

## 复用骨架 3 条纪律

1. **先看预览再读源码**：先看 `previews/` 选定最贴合的 1 套骨架，再完整复制对应 `.tex`（不要一次加载多份源码浪费 Token）。
2. **彻底替换语义**：全量替换标题、标签、公式、图例与柱高，清零旧主题残留。
3. **拓扑不合则按构造改连线**：若骨架连线与论文数据流冲突，直接按 `references/tikz-engineering.md` 用节点锚点与正交路由调整，绝不被旧骨架绑架语义。
