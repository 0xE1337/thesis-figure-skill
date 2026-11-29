# 时序交互图专项规则

> **何时加载**：用户提及"时序图""交互流程""多方协议""消息传递""生命线"时加载。

## 时序交互图专项规则

时序交互图（Sequence Diagram）用于展示多方协议交互流程，在区块链、密码学、分布式系统论文中极为常见。

### 适用场景

用户提及"时序图""交互流程""多方协议""消息传递""生命线"，或文案描述的是 A→B→C→D 的多方消息交换过程。

### 布局核心原则

**字号必须足够大**——时序图通常纵向较长（15–26cm），如果正文缩得太小，渲染缩印到 15.5cm 后会难以辨认。规则：
- 参与方标题：`\small\bfseries`
- 消息标注（箭头上方的 tag）：`\footnotesize`
- 自调用弧旁标注：`\footnotesize`
- 注释框内容：`\footnotesize`
- 阶段标签：`\small\bfseries`
- **禁止**在时序图中使用 `\scriptsize` 或 `\tiny` 作为主要消息标注字号

**消息标签文字颜色**：消息标签的颜色应**统一且克制**。推荐做法：
- 所有正常消息标签统一用 `inkMain`（`#000000`）或 `inkSub`（`#333333`），不要每个参与方一种文字颜色——五颜六色的文字让时序图看起来像圣诞树
- 只有**需要强调的关键/异常消息**（如超时回滚、验证失败）才用加深的红色（`acaRedLine!80!black`）
- 箭头线的颜色可以区分参与方或消息类型，但标签文字颜色保持统一清晰

**图层顺序（关键铁律 — 严禁把生命线画在最顶层）**：
- 必须在 preamble 显式声明三层叠加顺序：
  ```latex
  \pgfdeclarelayer{background}
  \pgfdeclarelayer{lifelines}
  \pgfsetlayers{background,lifelines,main}
  ```
- **`background` 层**：阶段浅色背景横条（`aca*Bg`）
- **`lifelines` 层**：参与方竖直虚线生命线——位于阶段背景之上，确保不被浅色底遮挡，同时**绝不画在实心激活条、注释框与消息文字上方**
- **`main` 层**：参与方标题框、分段实心激活条、`par`/`alt`/`loop` 组合片段框、消息箭头、注释卡片与阶段标签

**消息箭头必须从激活条边缘出发/到达**（时序图最重要的规则）：
- 箭头的起点和终点必须在激活条的**实心矩形边缘**上，不能从生命线虚线的中间冒出来。
- **实现方式**：激活条统一宽度 **`0.45cm`**（半宽 = `0.225cm`）。下文约定向下深度 `d > 0`，对应 TikZ 纵坐标 `y = -d`：
  ```latex
  % 向右发送消息（sender 在左，receiver 在右；d > 0 为向下深度）
  \draw[msg=acaBlueLine] ([xshift=0.225cm]sender |- 0,-d) -- ([xshift=-0.225cm]receiver |- 0,-d);
  % 向左返回消息（sender 在右，receiver 在左）
  \draw[msg=acaBlueLine, dashed] ([xshift=-0.225cm]sender |- 0,-d) -- ([xshift=0.225cm]receiver |- 0,-d);
  ```
- **禁止**：`(sender |- 0,-d) -- (receiver |- 0,-d)` 不加 xshift——这会让箭头刺进激活条内部
- 两端必须在**完全相同的 y 坐标**上——消息代表某一时刻的通信，斜线在学术时序图中是错误的

**参与方水平间距（按构造参数化定位）**：
- 头部定义列距常量 `\def\colGap{4.6cm}`（推荐 `4.5–5.5cm`），首个参与方定锚 `at (0,0)`，其余参与方按构造相对展开：
  ```latex
  \def\colGap{4.6cm}
  \node[participant, fill=acaBlueFill, draw=acaBlueLine]   (P1) at (0,0) {参与方 A};
  \node[participant, fill=acaPurpleFill, draw=acaPurpleLine] (P2) at ($(P1)+(\colGap,0)$) {参与方 B};
  \node[participant, fill=acaTealFill, draw=acaTealLine]   (P3) at ($(P2)+(\colGap,0)$) {参与方 C};
  \node[participant, fill=acaGreenFill, draw=acaGreenLine] (P4) at ($(P3)+(\colGap,0)$) {参与方 D};
  ```
- 含左侧阶段标签与外侧回滚轨后，4–5 个参与方的整图宽度通常为 **`18–22cm`**，配合 `--print-width 15.5` 缩放后字号依然清晰。
- **单行消息字数预算**：`\colGap=4.6–5.0cm` 时，跨生命线单行标签 **≤ 26 英文字符 / ≤ 12 汉字**，超长用 `align=center` 折成 2 行（并配 `1.0–1.2cm` 行距），避免压撞激活条或相邻生命线。

**垂直间距（留足 `\footnotesize` 与数学上下标空间）**：
- 同一阶段内单行简洁消息间距 **`0.85–1.0cm`**；含数学公式上下标或两行中文的消息间距 **`1.0–1.2cm`**（不要硬压到 `0.5cm`，极易触发 `text-overlap`）
- 阶段之间间距 **`0.8–1.2cm`**
- 整图纵横比控制在 **`高 / 宽 ≤ 1.4`**（如 `21cm × 26cm` 可完整落入学位论文单页，过长则合并相邻微步骤或精简留白）
- 消息标签默认透明背景；如空间确实紧凑仅在必要时加白底，优先通过调大行距解决拥挤。

**填充中间空白 & 自调用弧尺寸匹配列距**：
- 自调用弧伸出宽度统一控制在 **`0.9–1.2cm`**，弧外侧标签 `text width` 控制在 **`2.4–2.8cm`**，确保 **`半激活条(0.225cm) + 弧宽 + 间距 + 标签宽 ≤ \colGap - 0.8cm`**（例如 `0.225 + 1.0 + 0.15 + 2.6 = 3.98cm < 4.6cm`），绝不撞上右侧生命线！
- **最右侧参与方**的自调用弧**必须向左伸出**，标签置于弧左侧，避免超出画布右边界。
- 阶段内仅少数列交互时，可将密码学公式/协议摘要**注释卡片（`note`）放在相邻两条生命线之间的空白区域**，`text width` 控制在 `\colGap - 1.0cm` 以内（避免压过两侧生命线或 `par`/`alt` 虚线框边界）。

### 必备视觉元素（全部对齐 `tikz-template.tex` 色板）

| 元素 | style / 写法 | 说明 |
|------|-------|------|
| 参与方标题框 | `participant` | 圆角矩形，各方用不同 `aca*Fill`/`aca*Line`，含角色名与数学符号 |
| 生命线 | `lifeline` | 画在 `lifelines` 层，竖直虚线 `color=#1!80`（≥ `!80`，浅底上清晰可见） |
| 激活条 | `activation` | 画在 `main` 层，统一宽 **`0.45cm`**（半宽 `0.225cm`），`fill=#1!30, draw=#1!80` |
| 消息箭头 | `msg` | 实线同步请求，虚线异步通知/返回；颜色可按发送方或语义区分 |
| 自调用弧 | `selfcall` | 从激活条边缘伸出 `0.9–1.2cm` 的正交 U 型弧，表示本地计算/验签 |
| 阶段标签 | `phase` | 左侧圆角标签，正常阶段用中性/语义色（`acaBlueFill`/`acaGoldFill`/`acaTealFill` 等），**仅异常/回滚阶段用 `acaRedFill`** |
| 注释框 | `note` | `acaGoldFill` 底 + `acaGoldLine`（或 `acaGreyLine!60`）描边，置于生命线间空白区 |
| 阶段背景色 | `\fill[aca*Bg]` | 画在 `background` 层，直接使用模板内置 `acaBlueBg`/`acaPurpleBg`/`acaGreenBg`/`acaGoldBg`/`acaGreyBg`（注意无 `draw*Bg` 别名） |

### 回路/重试线规则

时序图中的回路线（如"验证失败→超时回滚/重试"）：
- **rail 竖直线必须在所有阶段标签的外侧**，距阶段标签外边缘 `≥ 0.6cm`
- **顶部回流走廊**：跨阶段回顶的水平返回段须绕行于 Phase 1 标签与首条消息（msg #1）上方，留出 **`≥ 0.8cm` 净空走廊**，绝不横穿阶段标题或首条消息
- "重试 / 超时回滚"等中文标签一律**水平放置**（放在外侧空白走廊，可两行折行；**严禁对含中文节点加 `rotate=90`**）
- 回路线用 `dashed, rounded corners=5pt`，异常回滚色用 `acaRedLine!80!black`（清晰不发灰）
- 画布默认沿用模板 `border=18pt`；仅当外侧回路标签贴边时微增至 `22–25pt`

### 异常分支

在正常流程之后添加"异常 / 超时回滚"阶段（或用 `alt` 框下分支），使用 `acaRedFill`/`acaRedLine` 阶段标签与红色虚线箭头表示失败/回滚路径，与正常阶段的中性/语义色形成清晰语义对比（符合 `design-and-review.md` §2.2）。

### style 定义模板（直接基于 `tikz-template.tex`）

```latex
% 1. Preamble 必加三层声明：确保生命线在阶段底色之上、激活条与消息之下
\pgfdeclarelayer{background}
\pgfdeclarelayer{lifelines}
\pgfsetlayers{background,lifelines,main}

% 2. 时序图专用样式（全部使用 tikz-template.tex 内置 aca* / ink* 令牌）
\tikzset{
  participant/.style={
    rectangle, rounded corners=4pt, align=center,
    minimum height=1.05cm, minimum width=2.7cm,
    line width=0.9pt, font=\sffamily\small\bfseries, text=inkMain
  },
  msg/.style={arrow, color=#1},
  msg_tag/.style={font=\sffamily\footnotesize, text=inkMain, inner sep=2pt, rounded corners=1pt},
  % 正常阶段标签：按阶段语义传色（默认 acaBlueFill / acaBlueLine）；仅异常阶段用 acaRed*
  phase/.style 2 args={
    font=\sffamily\small\bfseries, text=inkMain,
    fill=#1, draw=#2, line width=0.85pt,
    inner xsep=6pt, inner ysep=4pt, rounded corners=3pt, align=center
  },
  lifeline/.style={dashed, line width=0.9pt, color=#1!80},  % ≥!80，浅底上清晰可见
  % activation 用于 \filldraw[activation=acaBlueLine] ([xshift=-0.225cm]...) rectangle ([xshift=0.225cm]...);
  activation/.style={fill=#1!30, draw=#1!80, line width=0.85pt, rounded corners=1pt},
  selfcall/.style={arrow short, rounded corners=4pt, color=#1},
  % ⚠️ 模板色名为 acaGoldFill（或 drawGoldFill），不存在 drawYellowFill！
  note/.style={
    rectangle, rounded corners=3pt, draw=acaGoldLine, fill=acaGoldFill,
    font=\sffamily\footnotesize, text=inkMain, inner sep=5pt,
    text width=3.4cm, align=flush left
  },
}
```

### UML 组合片段（`par` / `loop` / `alt` / `opt`）

时序图中的组合片段（combo fragment）用于表示并行执行、循环、条件分支等控制逻辑。

**style 定义**：
```latex
% 组合片段框 — 线宽≥1.1pt，颜色≥!90，确保在浅色阶段背景上清晰可见
combo/.style={rectangle, draw=acaGreyLine!90, fill=none, dashed,
    inner sep=0pt, rounded corners=2pt, line width=1.15pt},
% 组合片段类型标签（如 "par"、"loop"、"alt"）— 字号用 \small 加粗
combo_label/.style={rectangle, fill=acaGreyFill, draw=acaGreyLine!90,
    font=\sffamily\small\bfseries, text=inkMain, inner xsep=5pt, inner ysep=3pt, rounded corners=2pt},
% 条件分隔线（alt / par 框内的水平虚线）
combo_divider/.style={dashed, draw=acaGreyLine!80, line width=1.0pt},
% 条件守卫标签（中文避免 \itshape 伪斜，保持清晰深灰加粗）
combo_guard/.style={font=\sffamily\footnotesize\bfseries, text=inkSub},
```

**绘制规则（约定向下深度 `d > 0`，纵坐标 `y = -d`）**：
1. **combo 框坐标**：左边界紧贴相关最左参与方外侧（如 `P_left.center` 左偏 `0.8–1.0cm`），右边界紧贴相关最右参与方外侧；上边界纵坐标 `y_top = -(d_first - 0.45)`，下边界纵坐标 `y_bot = -(d_last + 0.35)`（预留左上角类型标签高度）
2. **类型标签位置**：combo 框左上角内侧（`anchor=north west` at 框`.north west`）
3. **alt / par 分隔线**：水平虚线从框左边界到右边界，位于上下分支之间的净空中点；注意 **`par` 框内只放真正可并行执行的分支**，串行汇聚步骤应放在 `par` 框之外
4. **条件守卫标签（`combo_guard`）**：统一置于 `P1` 生命线右侧（上分支 `anchor=north west` at `($(P1 |- alt.north)+(0.35,-0.15)$)`，下分支同理位于分隔线下方 `0.15cm`），并与分支首条消息保持 **`≥ 0.65cm` 垂直净空**，杜绝压线或撞 `combo_label` / 激活条
5. **par 框边界**：左右边界紧贴参与并行的参与方（不要无故延伸到无关参与方）
6. **loop 框**：中英文混排数学模式注意空格——用 `loop [$k$ 轮]` 而非 `loop $[k$~轮$]$`
7. **嵌套**：combo 框可以嵌套，内层框向内缩进 `0.3cm`

### 激活条坐标计算（关键规则）

**激活条必须分段绘制**——不要画成一整条从头到尾的长条。按标准 UML 规范：
- 每个参与方的激活条由**多个短段**组成，每段只覆盖该参与方**正在处理一个交互**的时间窗口
- **跨阶段或跨 `alt` 分支时必须分段拆条**：不要用一根长激活条直接穿透两个阶段背景框或 `alt` 分隔线（既符合语义，也能避免 `node-outside-zone` 几何告警）
- 两段激活之间为空闲状态，仅显示 `lifelines` 层的生命线虚线

**计算公式（向下深度 `d > 0`，纵坐标 `y = -d`）**：
- 激活条宽度固定 **`0.45cm`**（半宽 `0.225cm`），中心 x 对齐参与方中心
- 上端纵坐标：`y_top = -(d_start - 0.15)`（即在首条消息上方高出 `0.15cm`）
- 下端纵坐标：`y_bot = -(d_end + 0.15)`（即在末条回复下方延伸 `0.15cm`）

**绘制方式**：
```latex
% 先在 lifelines 层画完整生命线（示例深度从参与方底到 d_end=18.0）
\begin{pgfonlayer}{lifelines}
  \draw[lifeline=acaBlueLine] (P1.south) -- (P1.south |- 0,-18.0);
\end{pgfonlayer}

% 再在 main 层画分段实心激活条（自动压盖在生命线之上）
% 阶段1：收到请求(d=2.0)并回复(d=3.5) -> y 从 -1.85 到 -3.65
\filldraw[activation=acaBlueLine] ([xshift=-0.225cm]P1 |- 0,-1.85)
    rectangle ([xshift=0.225cm]P1 |- 0,-3.65);
% 阶段3：再次被调用(d=7.0 到 d=8.5) -> y 从 -6.85 到 -8.65
\filldraw[activation=acaBlueLine] ([xshift=-0.225cm]P1 |- 0,-6.85)
    rectangle ([xshift=0.225cm]P1 |- 0,-8.65);
```

**禁止**：
- 用一整条从头到尾的长矩形——看不出参与方何时忙何时闲
- 用 `++(0, -offset) rectangle ++(0.3, -height)` 的相对偏移方式——极易与消息行错位

### 自检清单（时序图专用）

- [ ] 三层顺序正确：`\pgfsetlayers{background,lifelines,main}`——阶段底色在 `background`，生命线在 `lifelines`，激活条/消息/注释在 `main`（**生命线绝不盖在实心激活条上方**）
- [ ] 所有色名均来自 `tikz-template.tex`（注释框用 `acaGoldFill`，无未定义的 `drawYellowFill`）
- [ ] 参与方标题 ≥ `\small\bfseries`，消息/自调用/注释标注 ≥ `\footnotesize`（禁 `\tiny`）
- [ ] 参与方用 `\colGap`（`4.5–5.5cm`）按构造等距排列，总宽约 `18–22cm`
- [ ] 阶段内消息垂直间距 `0.85–1.2cm`，阶段间 `0.8–1.2cm`，整图纵横比 ≤ `1:1.4`
- [ ] 自调用弧宽度 `0.9–1.2cm` 且 `弧宽 + 标签宽 ≤ \colGap - 0.8cm`（不撞邻列生命线）；**最右侧参与方的自调用弧向左伸出**
- [ ] 正常阶段标签用中性/语义色，仅异常/回滚阶段用 `acaRedFill`/`acaRedLine`
- [ ] 回路线 rail 在阶段标签外侧，**所有中文标签水平放置**（严禁 `rotate=90`）
- [ ] 阶段背景色使用 `aca*Bg` 覆盖完整，无间隙无重叠
- [ ] 激活条按交互段与阶段/分支分段绘制，宽 `0.45cm`（`±0.225cm`），坐标按深度 `y = -d` 与首尾消息精确对齐
- [ ] **每条消息箭头均从激活条边缘出发/到达**（`xshift=±0.225cm`），且两端完全水平
- [ ] `combo` 框左右边界紧贴相关参与方，线宽 ≥ `1.15pt`，`par` 框内无串行步骤
- [ ] 注释卡片置于生命线间空白区，未压过相邻生命线或 `par`/`alt` 虚线框边界
- [ ] 已运行 `python <SKILL_DIR>/scripts/figtool.py build <file.tex> --print-width 15.5` 验证 `hard=0`、无缺字、无宋体退化，并亲眼查验 PNG：
  - [ ] 所有参与方生命线在阶段底色上清晰连续可见（`!80`），且位于实心激活条背后
  - [ ] 激活条在 300dpi 下清晰可辨（宽 `0.45cm`）
  - [ ] `combo` 虚线与类型标签（`par`/`loop`/`alt`）清晰醒目
  - [ ] 所有标签水平清晰易读，无拉宽中文（`align=flush left` 写在 `text width=` 之后）
