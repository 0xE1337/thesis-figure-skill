# 分层系统架构图专项规则

> **何时加载**：用户提及"系统架构""分层架构""端边云""四层架构""N层堆叠"，或文案描述自下而上的多层系统结构时加载。

## 分层系统架构图专项规则

分层系统架构图用于展示端-边-云-链、硬件-中间件-应用等多层系统结构，是论文中最常见的图表类型之一。

### 适用场景

用户提及"系统架构""分层架构""端边云""四层架构""N层堆叠"，或文案描述的是自下而上的多层系统结构。

### 布局核心原则

**每层内部结构**：不要只放 3 个平铺节点——每层应有主模块（`base_box`）+ 子组件（`small_box`，均内置于 `tikz-template.tex`），主模块在上，子组件在下方按构造展开。例如"联邦学习协调器"（主）下挂"参数服务器""GPU Worker Pool"（子），体现层内结构层次。

**层间距与画布宽幅规划**：
- 相邻 zone 之间留 `1.2–1.8cm` 净空走廊，用于放置协议标签（MQTT / gRPC / RESTful）和跨层连线的正交弯折中转（确保标签位于净空走廊内，不被上下 zone 边框线横切）。
- 含左侧层胶囊 + 三栏内容 + 右侧展开/外轨的复杂中文架构图，推荐总画布宽控制在 **`20–24cm`**，配合 `--print-width 15.5` 缩印后正文仍保持清晰锐利。

**zone 左右严格对齐（纯按构造相对定位，禁止手算绝对坐标）**：先按相对定位排好各层内容，再以最左、最右内容节点为基准派生一对零尺寸水平基准点 `(anchor_L)` / `(anchor_R)`，并入每层 `background` 的 `fit`：
```latex
% 以全图最左、最右内容节点派生水平齐平基准（不写死 (-2.5,0) / (16.5,0)）
\coordinate (anchor_L) at ($(leftmost_node.west)+(-0.35,0)$);
\coordinate (anchor_R) at ($(rightmost_node.east)+(0.35,0)$);
% 每层在 background 层 fit 时并入基准：
\node[zone_box, fill=acaBlueBg, draw=acaBlueLine, dashed,
      fit=(anchor_L |- l1_bot.south)(anchor_R |- l1_top.north)(l1_nodes...)] (z1_zone) {};
```

**层标题胶囊（按构造统一 x 基准）**：基于 `(anchor_L)` 定义单一左侧基准 `\coordinate (pill_x) at ($(anchor_L)+(-1.4,0)$);`，再将各层胶囊统一放在 `(pill_x |- z1_zone.center)`、`(pill_x |- z2_zone.center)`（如 `anchor=east` 对齐右侧边或 `anchor=center` 居中），所有层标题天然对齐且随内容宽度自动联动。

### 跨层连线规则（反复踩坑总结）

1. **上行数据流线不穿越中间层节点**：从底层出发的竖直线，必须检查路径上方每一层是否有节点；出发点通过两列相邻节点的中点 `($(col1.east)!0.5!(col2.west)$)` 穿过列间净空。
2. **多条并行上行线保持充足间距（`≥ 1.5–2.5cm`）**：从同一横跨节点出发的多条并行线应按 `calc` 分散锚点，避免平行挤靠。
3. **协议标签放在层间净空走廊内**：既不要压在竖线上，也不要贴近上下 zone 的水平边框线（防止水平边框横切文字）。
4. **双向通路（如模型下发/梯度回传、元数据反馈）走独立外侧 rail**：位于所有 zone 外侧，距 zone 边界 **`≥ 1.0cm`**（与 `tikz-engineering.md` 统一）。
5. **反向连线（如 Oracle 预言机、事件回调）走 zone 外侧**：从源节点侧面出框，沿 zone 外边界走 rail，不穿越任何 zone；多条反向线可分置左右两侧 rail 或由内向外分层错开，避免交叉。
6. **短距离弯折走空白侧**：源和目标斜向相邻时，先水平走到空白区域再 `|-` 弯折进入目标，不要直接紧贴邻框边缘弯折。
7. **统一正交圆角 `rounded corners=5pt`**：跨层正交折线统一使用 `rounded corners=5pt`；**单段直线 `--` 严禁加 `rounded corners`**（会产生端点鬼影弧）。

### 数据库 / 存储层节点（`cylinder` 专项防坑）

用 `cylinder` 形状（`shape border rotate=90, aspect=0.25`）区分存储类组件（HBM / DRAM / NVMe / HDFS / Redis），比矩形节点更有辨识度。

**竖立 `cylinder`（`shape border rotate=90`）布局铁律（实测血泪教训）**：
- **同层基线对齐**：`cylinder` 必须与同层其他模块位于相同水平基准线上，不要刻意上下错位造成层归属混淆。
- **锚点几何陷阱（`.west`/`.east` vs `.north west`）**：
  - 竖立圆柱（`shape border rotate=90`）的 **`.west` / `.east` 恰好位于笔直的左右侧壁中点**，非常适合直接连接相邻存储层之间的水平双向箭头（如 L1 ⇄ L2 ⇄ L3 分级卸载）。
  - **`.north west` / `.north east` 落在顶部椭圆弧角上，会向内缩进约 `15–20pt`**！**严禁**对左侧圆柱用 `anchor=north west` 而对右侧圆柱用 `anchor=east`（会导致左间距比右间距凭空宽出 ~17pt）。同行多圆柱一律用 `anchor=west` / `anchor=east` 或 `center` 相对定位（例如 `right=\cylGap of l1_hbm.east, anchor=west`）。
- **多圆柱统一宽高**：同行并排的多个 `cylinder` 必须设置**完全相同的 `minimum width` 与 `text width`**（例如 `minimum width=4.2cm, text width=3.8cm`），否则文案宽窄不一会导致各圆柱顶盖椭圆弧度与总高度参差不齐。

### 同 x 坐标跨层直连规则

当源节点和目标节点在相同 x 坐标上、且属于相邻层时：
- **允许**直接垂直连接（`.north` → `.south`，不加 `rounded corners`），无需绕外侧 rail。
- **不穿越中间 zone 框体**：相邻两 zone 之间保持 `1.2–1.8cm` 净空走廊时，垂直直连自然穿行间隙，干净安全。
- **跨越 2 层以上**（中间隔了至少 1 个 zone）的同 x 连线：禁止直连穿透中间层，必须走外侧 rail。

### 安全域 / 信任域绘制规范

当架构图需要表示安全域或信任域（虚线大框包裹多个 zone）时：
- 安全域框使用比普通 zone 更粗的虚线（`line width=1.4pt`）和略大圆角（`rounded corners=8pt`）。
- 安全域标题放在框的**上方外侧**（`anchor=south west` at `($(sec_zone.north west)+(0.4,0.15)$)`），避免与左侧层标题胶囊冲突。
- **视觉区分且遵守无粗重深色条铁律**：层标题使用模板 canonical 浅底描边 `zone_pill`（如 `acaBlueFill` + `acaBlueLine` + 纯黑字 `inkMain`），安全域标题使用不同语义色（如 `acaRedFill` + `acaRedLine` 虚线描边标签），一眼区分且清爽不沉重。
- 安全域框与内部 zone 之间留 `≥ 0.5cm` 间隙；多安全域之间的边界标注（如"安全通道"）用横贯间隙的水平虚线 + 居中清晰标签。

### 外侧 rail 标签与画布边距

- 默认沿用 `tikz-template.tex` 的 **`border=18pt`**；若外侧 rail 标签文字较长且靠近画布边缘，可将 `border` 适度增至 `22–28pt` 防止裁切，同时优先将 rail 标签置于 rail 与 zone 之间的空白走廊侧（或紧凑两行排版）减少画布无效留白。

### 自检清单（分层架构图专用）

- [ ] 所有 zone 左右边界严格对齐（由最宽内容派生 `(anchor_L)` / `(anchor_R)`，无手算绝对坐标）
- [ ] 层标题胶囊通过统一 `(pill_x |- zone.center)` 相对对齐
- [ ] 层标题与安全域标题视觉一眼可区分，且符合无阴影、无粗重实心深色条原则
- [ ] 上行数据流线走列间净空，不穿越任何中间层节点框
- [ ] 跨层正交折线统一 `rounded corners=5pt`；单段直连不加 `rounded corners`
- [ ] 反向连线与跨多层回环走 zone 外侧 rail（距 zone `≥ 1.0cm`），不穿越任何 zone
- [ ] 层间协议标签位于净空走廊中，既不压竖线也不被上下 zone 水平边框线横切
- [ ] 竖立 `cylinder` 节点与同层模块等高对齐、同行多圆柱统一 `minimum width` 与 `text width`，且用 `anchor=west`/`east` 定位（避开 `.north west` 椭圆内缩坑）
- [ ] 所有模块、连线与 4 行图契约及论文数据流完全一致
- [ ] 已运行 `figtool.py build` 验证 `hard=0` 并打开 PNG 复核：
  - [ ] 跨层连线在浅底上清晰可辨，无意外斜线段
  - [ ] 弯折点远离节点边缘（`≥ 0.5cm`），外侧 rail 标签清晰不被裁切
  - [ ] 各层内容均衡，纵横比与总宽适配论文印刷（推荐 20–24cm 宽）
