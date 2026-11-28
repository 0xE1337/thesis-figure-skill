# TikZ 配色参考（标准 draw.io 经典配色 + 清澈数据微图色）

> **何时加载**：`references/tikz-template.tex` 已内置完整色板，常规画图无需加载本文件；仅需查阅配色与对比度规范时读取。

## 核心视觉纪律（避免过亮刺眼，也避免发灰发雾）

1. **架构框图用原版 draw.io 经典色值**（不擅自调亮成高饱和网页色，也不擅自调暗调灰）。
2. **高对比清晰文字（杜绝“磨砂雾感”）**：
   - 框内正文统一使用**纯正黑色 `inkMain`（`#000000`）**，辅文/连线用 `#333333`（`inkSub`）；
   - **严禁**把浅边框色（如 `#9673A6`、`#82B366`、`#6C8EBF`）直接当文字色写在浅色底框上——彩色标题或胶囊文字必须加深（如 `acaPurpleLine!65!black`、`acaBlueLine!65!black`、`acaGreenLine!65!black`），或直接使用纯黑文字。
3. **结构与数据分明**：架构框图用经典 draw.io 柔和色，内嵌柱状图/折线图/热力图用清澈通透的数据可视化色（`#3B82F6` / `#8B5CF6` / `#6D28D9`），大面积统计面板使用干净白底（`fill=white`）。
4. **语义一致 & 黑白可分**：同一实体全图同色，每图主色 ≤ 4–5 种 + 1 Hero 强调色；红/绿优先留给负向/正向语义。

## 标准 draw.io 经典色板（内置于 `tikz-template.tex`）

| 语义角色 | 令牌前缀 | 边框 `Line` | 卡片底 `Fill` | 分区淡底 `Bg` |
|---|---|---|---|---|
| 通用模块 / 输入 | `acaBlue` / `drawBlue` | `#6C8EBF` | `#DAE8FC` | `#F5F9FF` |
| 核心输出 / 创新点 / 正向 | `acaGreen` / `drawGreen` | `#82B366` | `#D5E8D4` | `#F4FAF4` |
| 数据流 / 路由 / 高亮 | `acaOrange` / `drawOrange` | `#D79B00` | `#FFE6CC` | `#FFFBF4` |
| 核心 Hero / 高层抽象 / 决策 | `acaPurple` / `drawPurple` | `#9673A6` | `#E1D5E7` | `#F9F6FB` |
| 关键操作 / 警告 / 负向反馈 | `acaRed` / `drawRed` | `#B85450` | `#F8CECC` | `#FEF6F6` |
| 标注 / 阶段 / 辅助卡 | `acaGold` / `drawGold` | `#D6B656` | `#FFF2CC` | `#FFFDF5` |
| 安全 / 验证 / 辅助特征 | `acaTeal` | `#4D9E93` | `#D4F0EC` | `#F4FBFA` |
| 基础设施 / 存储 / 基线 | `acaGrey` / `drawGrey` | `#666666` | `#F5F5F5` | `#FAFAFA` |

## 文本墨色与内嵌数据可视化专用色

| 令牌 | 色值 | 用途 |
|---|---|---|
| `inkMain` / `inkSub` / `inkMuted` | `#000000` / `#333333` / `#555555` | 纯正黑字正文 / 深灰箭头与副标题 / 清晰刻度标注 |
| `vizBlue` / `vizPurple` / `vizGreen` | `#3B82F6` / `#8B5CF6` / `#22C55E` | 柱状图、折线图、雷达图系列（清澈通透） |
| `vizTeal` / `vizAmber` / `vizRose` | `#14B8A6` / `#F59E0B` / `#EF4444` | 辅助数据系列与降幅高亮 |
| `heatLo` → `heatMid` → `heatHi` | `#DBEAFE` → `#93C5FD` → `#3B82F6` | 蓝色热力图渐变 |
| `maskLo` → `maskHi` | `#EDE9FE` → `#6D28D9` | 紫色注意力/掩码热力图渐变 |
