# TikZ 配色参考（经典 draw.io 温润学术色板）

> **何时加载**：`references/tikz-template.tex` 已内置全套经典 draw.io 温润低饱和学术色板，常规画图无需加载本文件；仅需查阅语义选色原则或微图色值时读取。

## 选色 4 原则

1. **温润克制，杜绝荧光刺眼**：统一采用经典 draw.io 低饱和柔和色系，严禁使用高饱和霓虹网页色（如 `#2563EB`、`#7C3AED`、`#FF0000`）。每图主色 **≤ 4–5 种 + 1 个 Hero 强调色**，正文用温和炭灰 `inkMain`（`#2B303A`）。
2. **同一实体全图同色**：模块、连线、图例与内嵌曲线中代表同一方法的颜色严格一致。
3. **黑白打印可分**：相邻分区/系列在明度上拉开差异（或辅以实线/虚线区分），不只依赖色相。
4. **有向语义保留红/绿**：`acaGreen` 留给正向提升/创新/Ours，`acaRed` 留给告警/损失/负向反馈。

## 经典 draw.io 温润学术色板（已内置于 `tikz-template.tex`）

| 语义角色 | 令牌前缀 | 边框 `Line` | 卡片底 `Fill` | 分区底 `Bg` |
|---|---|---|---|---|
| 通用模块 / 输入 | `acaBlue` / `drawBlue` | `#6C8EBF` | `#DAE8FC` | `#F2F6FC` |
| 核心输出 / 创新点 / 正向 | `acaGreen` / `drawGreen` | `#82B366` | `#D5E8D4` | `#F2F8F1` |
| 数据流 / 路由 / 高亮 | `acaOrange` / `drawOrange` | `#D79B00` | `#FFE6CC` | `#FFF8EE` |
| 核心 Hero / 高层抽象 / 决策 | `acaPurple` / `drawPurple` | `#9673A6` | `#E1D5E7` | `#F6F2F8` |
| 关键操作 / 警告 / 负向反馈 | `acaRed` / `drawRed` | `#B85450` | `#F8CECC` | `#FDF3F2` |
| 标注 / 阶段 / 辅助卡 | `acaGold` / `drawGold` | `#D6B656` | `#FFF2CC` | `#FFFBF0` |
| 安全 / 验证 / 辅助特征 | `acaTeal` | `#5A938E` | `#D6ECE9` | `#F2F9F8` |
| 基础设施 / 存储 / 基线 | `acaGrey` / `drawGrey` | `#666666` | `#F5F5F5` | `#F8F8F8` |

## 文本墨色与内嵌微图专用色（同明度低饱和协调）

| 令牌 | 色值 | 用途 |
|---|---|---|
| `inkMain` | `#2B303A` | 主标题、框内正文 |
| `inkSub` | `#525866` | 副标题、默认连线箭头 |
| `inkMuted` | `#7B8291` | 坐标轴刻度、注释引线 |
| `vizBlue` / `vizPurple` / `vizGreen` / `vizTeal` / `vizAmber` / `vizRose` | `#5B82B8` / `#856198` / `#6E9E54` / `#4F8A85` / `#C98F14` / `#B85450` | 柱状图、折线图、雷达图系列对比 |
| `heatLo` → `heatMid` → `heatHi` | `#EEF4FC` → `#A4C0E4` → `#4E74A8` | 注意力热力图与混淆矩阵渐变 |
