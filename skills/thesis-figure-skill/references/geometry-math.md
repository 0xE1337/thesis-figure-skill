# 几何/数学示意图专项规则

> **何时加载**：用户提及“原理图”“示意图”“坐标系”“流形 / 几何推导”“数学可视化”，或文案描述几何关系与公式的结合时加载。

几何/数学示意图用于展示算法原理、微分几何/优化流形、密码学构造与数学关系的可视化，常见于理论性较强的论文章节。

### 布局核心原则

**多区域组合图 vs 极简单画布图（按复杂度档位分流）**：
- **极简（Minimal）单画布纯数学几何图**（如单一流形 $\mathcal{M}\subset\mathbb{R}^3$、单组坐标系推导 + 底部紧凑 `formula_box` 更新公式条）：**豁免 `zone_box` / `zone_pill` 与 Hero 卡片**，保持纯粹高雅的白底几何画布，绝不强行套分区框与胶囊。
- **多区域组合图（纯按构造相对定位，禁止手算宏观分区坐标）**：
  - 仅在各子微图/坐标系内部使用 `\begin{scope}[shift={(panel.center)}]` 局部坐标；宏观区域（左图、右图、底部公式区）一律按构造相对定位：
    ```latex
    % 左区域：先绘制左图节点并用 fit 包裹成 left_zone
    % 右区域：基于 left_zone 相对偏移（不写死 x∈[0,7] / x∈[8,18]）
    \begin{scope}[shift={($(left_zone.east)+(1.0,0)$)}]
      % 右侧树结构 / 几何图局部坐标
    \end{scope}
    % 底部公式区：基于左右两区底边 calc 中点居中展开
    \node[formula_box, anchor=north] (main_eq)
      at ($($(left_zone.south)!0.5!(right_zone.south)$)+(0,-0.8)$) {$...$};
    ```
  - 相邻区域之间留 `0.8–1.2cm` 间隙，用模板内置浅底色区分（`acaBlueBg` / `acaPurpleBg` / `acaGreenBg`）。
  - **仅多分区组合图**的区域标题使用带底色描边的圆角胶囊（`zone_pill`）置于区域顶部，不用无框裸文字。

**3D 局部基向量 `scope` 与标注分离铁律（最高频踩坑点）**：
- 绘制 3D 曲面/切平面/空间向量时，常使用 `\begin{scope}[x={(1.0cm,0.04cm)}, y={(-0.42cm,0.50cm)}, z={(0cm,1.02cm)}]` 投影局部基向量。**在此 3D `scope` 内部写无单位偏移 `+(0.1,-0.1)` 会按倾斜基向量换算，极易导致标注大面积漂移、撞线或压边！**
- **铁律**：在 3D `scope` 内**只画几何体并定义命名 `\coordinate` 锚点**（如 `(xk)`、`(gEuc)`、`(TaTR)`），关闭 3D `scope` 后，在外部纯 2D 纸面坐标系中统一用带单位 `cm` 偏移放置全部数学标注：
  ```latex
  \begin{scope}[x={(1.00cm,0.04cm)}, y={(-0.42cm,0.50cm)}, z={(0cm,1.02cm)}]
    \coordinate (xk)   at (-1.45, 0.45, -0.30);
    \coordinate (gEuc) at (-1.85, 0.72,  1.25);
    \draw[vec_arrow, color=acaRedLine!85!black] (xk) -- (gEuc);
  \end{scope}
  % 全部数学文字标注放 3D scope 外侧（纯 2D 纸面 cm 偏移，零倾斜漂移）
  \node[font=\sffamily\footnotesize, text=acaRedLine!85!black, anchor=south west]
    at ($(xk)!0.58!(gEuc)+(0.12cm, 0.12cm)$) {$\nabla f(x_k)$};
  ```

**数学矢量箭头精度（`vec_arrow` 与零 `shorten` 铁律）**：
- 常规流程图样式 `arrow` / `arrow thick` 自带 `shorten >=2pt, shorten <=1pt`（用于留出框边呼吸感），但直接拿来画数学矢量会导致**箭尖与正交投影垂足/3D 直角符号脱节 2pt**。
- 绘制几何矢量、切向量、梯度或投影向量时，统一使用 `tikz-template.tex` 内置的 **`vec_arrow`**（已设 `shorten <=0pt, shorten >=0pt`），或在自定义线宽向量上显式加 `shorten <=0pt, shorten >=0pt`，确保起点精准落于点心、箭尖与垂足/直角符无缝贴合。

**`figtool.py` 几何模式质检（`--geometry`）**：
- 含真实 3D 斜向矢量、曲面透视网格的纯几何图，请使用 **`python <SKILL_DIR>/scripts/figtool.py build <file.tex> --geometry --print-width 11.0`**（英文单栏/极简图宽常用 `8.5–11cm`），该选项放宽面向流程图的 `tilted-connector` 与 `line-crossing` 警告，同时保留全部重叠/溢出硬检。

**坐标系绘制**：
- 轴线统一使用 `tikz-template.tex` 的 canonical `axis_arr`（禁止手写 `Stealth[scale=...]`），辅助网格用 `acaGreyLine!15, thin`。
- 网格画在 `background` 层，避免遮盖前景曲线与点标注。
- 曲线用 `smooth, samples=80` 保证平滑，`domain` 必须精确控制，避免曲线穿出所在面板或侵入其他区域。

**树结构绘制**：
- 普通连线用 `inkMuted!60, line width=0.75pt`，高亮路径用 `line width=1.4pt` 彩色箭头（如 `vizRose` / `acaPurpleLine!80!black`）。
- **高亮路径必须走不同锚点**（关键教训）：当高亮路径和普通连线连接同一对节点时，两条线必须走不同锚点（例如普通线走 `h23.south west`，高亮走 `h23.south`），防止粗线盖死细线。
- **左右子树连线保持镜像对称**：左子节点走父节点 `.south west`，右子节点走 `.south east`。
- 兄弟节点标注用**侧向小标签框**（`anchor=west/east`，带浅底色），不用额外箭头与树边混杂。
- 验证路径等说明卡置于树的侧面空白区，不侵入其他面板。
- **虚线框内留白**：框内点与文字距虚线框边界 `≥ 0.3cm`，优先侧向 `anchor=west/east` 放置标注避免压到下边框。

### 跨区域连接线规则（重要教训）

当多个上方区域需要连接到底部共享区域（如公式框）时：
- **禁止**用长距离斜向虚线直连——视觉混乱且触发斜线告警。
- **正确做法**：从上方区域的底部锚点出发，先向下走短直线（`0.3–0.5cm`），再用 `-|` 或 `|-` 加 **`rounded corners=5pt`** 正交弯折到目标框的 `.north west` / `.north east`（单段直线 `--` **严禁**加 `rounded corners`）。
- 辅助引线用克制色彩（如 `acaBlueLine!75` / `inkMuted`），不抢主曲线视觉重心。
- 标注（如"配对运算""公共输入"）放在起始直段旁空白侧，不骑在线段中段或边框上。

### 公式框规则

- 公式统一使用 `tikz-template.tex` 内置的 canonical **`formula_box`** 样式（默认 `inner sep=8pt`），核心大公式用 `\normalsize` 或 `\small`。
- 公式分解标注（"证明元素""可信设置"等）置于公式框下方，按语义配色并用短 `leader` 或 `arrow short` 指向对应项，标注之间等距分布不重叠。

### 图例位置规则

图例框（legend）必须**不遮挡任何内容元素**：
- 图例框不能与公式框、坐标系、曲线、标注文字或其他信息框重叠。
- 多个信息框之间保持间距 `≥ 0.3cm`；图例与最近内容元素间距 `≥ 0.5cm`。
- 推荐位置：面板空白角落或图下方独立居中行；若右下角空间不足，移至左下角或下方单独一行。

### 坐标标签与曲线防重叠

- 曲线上的**点坐标标注**（如 `(1, -1)`）与**点名称标注**（如 `R'`）必须放在曲线**外侧**（远离曲线凸起/轨迹趋势的一侧），绝不骑在曲线或梯度矢量箭头上。
- 空间狭小时使用 `leader` 短引线将标注引到空白侧。
- 标注字号 `≥ \footnotesize`，避免因字小被迫紧贴曲线。

### 自检清单（几何图专用）

- [ ] 宏观面板与公式区全部按构造相对定位（无手写宏观绝对坐标），仅微图内部 `scope` 使用局部坐标
- [ ] 若含 3D 局部基向量 `scope`：3D `scope` 内仅画几何体与定义 `\coordinate`，全部文字/数学标注置于外部纯 2D `cm` 坐标系中
- [ ] 极简（Minimal）单画布纯数学图豁免 `zone_box`/`zone_pill` 与 Hero 卡片；多分区组合图按区配 `zone_pill`
- [ ] 数学矢量箭头使用 `vec_arrow`（或显式 `shorten <=0pt, shorten >=0pt`），箭尖与正交投影垂足/直角符无缝贴合
- [ ] 曲线 `domain` 严格受控，不穿出本区域框；画布边距默认沿用 `border=18pt`（外侧标注贴边时微增至 `22–25pt`）
- [ ] 跨区域连接线为纯正交折线 + `rounded corners=5pt`（单段直线不加 `rounded corners`），无斜向长虚线
- [ ] 坐标轴与公式框分别使用模板内置 `axis_arr` 与 `formula_box`；高亮路径与普通连线有明显视觉层级差异（线宽 + 颜色 + 错开锚点）
- [ ] 点标注、矢量箭头与曲线轨迹彼此分离无遮挡，图例不盖住任何数据或公式；3D 几何图编译时传入 `--geometry` 过滤流程图误警
