# TikZ 顶会配色与语义映射参考

> **何时加载**：`references/tikz-template.tex` 已内置完整色板，常规画图无需加载本文件；仅需查阅语义选色原则或扩展微图配色时读取。

## 选色 4 原则

1. **克制与主次**：每图主色 **≤ 4–5 种 + 1 个 Hero 强调色**（优先紫 `acaPurpleLine` 或蓝 `acaBlueLine`），正文一律炭灰墨色 `inkMain`（`#1E293B`），辅文 `inkSub` / `inkMuted`。
2. **同一实体全图同色**：模块、主图连线、图例与内嵌曲线中代表同一方法的颜色严格一致。
3. **黑白打印可分**：相邻分区/系列在明度上拉开差异（或辅以实线/虚线区分），不只依赖色相。
4. **有向语义保留红/绿**：`acaGreen` 留给正向提升/创新/Ours，`acaRed` 留给告警/损失/负向约束，避免滥用为普通中性分类色。

## 顶会现代色板（已内置于 `tikz-template.tex`）

| 语义角色 | 令牌前缀 | 描边 `Line` | 卡片底 `Fill` | 分区底 `Bg` |
|---|---|---|---|---|
| 通用模块 / 输入 | `acaBlue` | `#2563EB` | `#EFF6FF` | `#F4F8FF` |
| 核心 Hero / 决策 | `acaPurple` | `#7C3AED` | `#F5F3FF` | `#F8F5FF` |
| 安全 / 验证 / 辅助特征 | `acaTeal` | `#0D9488` | `#F0FDFA` | `#F2FCFA` |
| 输出 / 创新点 / 正向 | `acaGreen` | `#059669` | `#ECFDF5` | `#F3FBF7` |
| 数据流 / 路由 / 高亮 | `acaOrange` | `#D97706` | `#FFF7ED` | `#FFFBF5` |
| 损失 / 关键警告 / 负向 | `acaRed` | `#DC2626` | `#FEF2F2` | `#FFF5F5` |
| 标注 / 阶段 / 辅助卡 | `acaGold` | `#B45309` | `#FEFCE8` | `#FEFDF2` |
| 基础设施 / 存储 / 基线 | `acaGrey` | `#64748B` | `#F8FAFC` | `#F8FAFC` |

## 文本墨色与内嵌微图专用色

| 令牌 | 色值 | 用途 |
|---|---|---|
| `inkMain` | `#1E293B` | 主标题、框内正文（替代刺眼纯黑） |
| `inkSub` | `#475569` | 副标题、默认连线箭头 |
| `inkMuted` | `#64748B` | 坐标轴刻度、注释引线 |
| `vizBlue` / `vizPurple` / `vizTeal` / `vizAmber` / `vizRose` | `#2563EB` / `#7C3AED` / `#0D9488` / `#D97706` / `#E11D48` | 折线图、柱状图、雷达图、散点图系列对比 |
| `heatLo` → `heatMid` → `heatHi` | `#EFF6FF` → `#93C5FD` → `#1D4ED8` | 注意力热力图与混淆矩阵渐变 |
