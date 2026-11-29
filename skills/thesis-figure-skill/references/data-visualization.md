# 数据可视化模板（TikZ 原生绘制）

当图表中需要嵌入信号波形、频谱柱状图、热力图矩阵等数据可视化元素时，使用以下 TikZ 原生模板。不需要 pgfplots——纯 TikZ 的 `\draw plot` 和 `\fill` 足够绘制学术级可视化。

> **令牌统一铁律**：本页所有样式（`axis_arr`、`base_box`、`small_box`、`zone_box`、`arrow short`）与配色令牌（`viz*`、`heat*`、`mask*`、`aca*`、`ink*`）均直接来自 [`tikz-template.tex`](tikz-template.tex)，复制即可跨平台编译，严禁使用旧版未定义色名（如 `waveBlue`/`barBlue`/`heatDeep`/`boxBg`）。

## 🔴 承载数据时的正确性铁律（最优先）

bar-chart / heatmap / scatter / confusion-matrix / metrics-card 等嵌入数据微图时，hardcode 坐标极易和数字对不上——这是几何 checker 抓不到、只能靠语义自检的 bug：

1. **真实数据 vs 概念示意分清**：
   - 用户提供了真实实验数据 / 论文 benchmark 时，**严禁篡改、臆造或凑数**；若用户明确要求展示真实实验结果但缺少数值，写占位 `[TODO: 数值]` 并询问用户。
   - 若用户要求从零绘制**概念型方法总览图**并附定量对比示意面板且未提供实验表，允许使用数学自洽的示例数值确保成图完整，并在最终交付文案中注明“示意数值，可直接替换为论文实测数据”。
2. **视觉编码必须 ∝ 数值（基线铁律）**：
   - 柱高/柱长 ∝ 数值、热力图格深浅 ∝ 数值、散点坐标 = 数据点、混淆矩阵格 = 实际计数。
   - **条形图 / 柱状图必须严格采用零基线（从 0 起画）**——柱长直接编码绝对量级，截断基线（例如从 50% 起画）会人为夸大视觉差异，属顶会审稿硬伤。
   - **动态非零坐标轴仅适用于折线图 / 散点图**（如窄带指标 80%–95% 的收敛趋势曲线），且必须在轴刻度清晰标明起始值。
   - **渲染后逐一核对**：最高的柱是否对应最大的数？柱长比例与数值比例是否一致（如 96.4% vs 74.6% 的长度比应接近 1.29:1）？
3. **坐标 / 参数满足约束**：几何 / 数学示意（椭圆曲线、向量、相图）里给的坐标必须满足声明的方程。

**归属**：这是 Step 4 **语义与数据自洽镜头**的核心检查项（几何 checker 无法抓出“数字对不上但没重叠”的错误）。

## 字号区间（下限与上限，双向）

数据可视化混合图信息密度高，容易把字缩得太小；但**只给下限会变成单向棘轮**——“放大字号”在规则体系里成了纯收益、零成本的动作，最终把版面挤爆。下限与上限必须成对给。

| 元素 | 下限（不得更小） | 上限（不得更大） |
|------|---------|---------|
| 框标题/模块名 | `\small\bfseries` | 比整图主标题小 **≥2 档** |
| 坐标轴标签 | `\footnotesize` | 不得大于同图框内正文 |
| 数据标注（百分比、数值） | `\footnotesize` | 不得大于所标注对象的标题 |
| 公式 | `\footnotesize` | 不得大于框标题 |
| 图例文字 | `\footnotesize` | 不得大于框内正文 |

- **绝对禁止 `\tiny`**——在 300dpi PNG 缩印至 15.5cm 后几乎不可读。
- 仅当画布紧凑且缩印等效字号仍 `≥ 6.5pt` 时，辅助刻度值/次要 `annot` 可酌情退至 `\scriptsize`；本页所有代码范例统一以 `\footnotesize` 为基准。

**空间不够时怎么办——取决于画布是否已定：**

| 情形 | 正确做法 | 禁止 |
|---|---|---|
| **画布尺寸未定**（设计早期） | 加大框尺寸，画布随之变大 | 缩小字号到下限以下 |
| **画布尺寸已定**（多数情况） | ① 缩短文案 ② 改两行 ③ 重排该区布局 | **放大字号或框尺寸**——画布不动而元素变大＝挤压全图 |

> ⚠️ 实测教训：把「加大框尺寸，不要缩小字」当成无条件指令，在画布已定的图上导致正文 +23%、区标题 +38% 而画布纹丝不动，每个框单看都更清楚、合起来全部顶满边框。

## 坐标轴标签与微图防坑（最高频问题）

嵌入图表的坐标轴与微图有**五类高频问题**，必须在生成代码时主动预防：

| 问题类型 | 表现 | 修复方法 |
|---------|------|---------|
| x 轴标题 vs x 轴刻度值重叠 | "Iterations (×10³)" 和 "400" 挤在一起 | 标题加 `below=5pt` 或 `yshift=-6pt` |
| y 轴标题 vs y 轴刻度值重叠 | "Loss" 和 "0.5" 重叠，或中文旋转变形 | **优先水平置于 y 轴顶端上方**（`anchor=south`，中英文均安全；**严禁对含中文节点加 `rotate=90`**） |
| 迷你图表 x 轴标签 vs 框外文字 | 框内 "Epoch" 和框外 "Local SGD" 重叠 | scope 整体上移 0.3cm，或框高度加大 |
| **柱端数值被全高网格线穿线** | 条形/柱状图直标数值处有浅色竖/横网格线穿过，触发 `ERROR:text-strikethrough` | **带柱端直标数值的柱图/条形图避免绘制穿过标注区的全高网格线**；仅保留轴刻度或让辅助线避开文字区 |
| **方形 marker 单位混算塌缩原点** | `\fill (\px-2.2pt,\py-2.2pt) rectangle (\px+2.2pt,\py+2.2pt)` 中无单位 `\px` 与 `pt` 混算被降级为 `pt`，导致所有方块缩成一团落回 `(0,0)` | 统一改用节点绘制方形 marker：`\node[rectangle, fill=vizRose, draw=white, line width=0.5pt, minimum size=4.4pt, inner sep=0pt] at (\px,\py) {};` |

**生成代码时的强制动作**：每画一个坐标轴，立刻给轴标题留出偏移——默认：x 轴标题 `node[below=5pt, font=\footnotesize]`，y 轴标题水平放于轴顶端 `node[above=2pt, font=\footnotesize]`。

## 嵌入可视化尺寸（关键规则）

嵌入在框内的迷你可视化（热力图、柱状图、波形等）必须**居中并占满框面积的 60% 以上**。不要把一个 1cm×1cm 的热力图塞在 5cm×4cm 的框角落——要么放大热力图填满框，要么缩小框。空白区域不能超过可视化区域。

## 容器边界强制检查（最容易犯的错）

框内嵌入的所有内容（可视化 + 坐标轴 + 标签文字）**必须完全在框边界内**，且四周留 ≥ 0.3cm padding。

**代码层面验证公式**（生成代码后必须检查）：
```
框 y 范围: [center_y - height/2, center_y + height/2]
标题占用: 顶部 ~0.5cm（标题 + padding）
可用区域: [center_y - height/2 + 0.3, center_y + height/2 - 0.8]
内容底部: scope_shift_y - rows * row_height - label_height
→ 检查: 内容底部 > 可用区域下界
```

最常见的溢出有两种：
1. 热力图/矩阵下方的标签（如"Attention Map"）跑到框线外面——忘了加标签的 ~0.3cm
2. **柱状图/条形图底部的 x 轴文字标签**（如"本系统""BLEU-4""满意度"）——这些标签在 scope 内通常位于 y≈-0.25，是最容易被忽略的溢出源

**生成代码时的强制计算流程**（每个含可视化的框都必须执行）：
```
步骤1: 列出内容高度
  标题行:     0.5cm
  上方padding: 0.3cm
  可视化本体:  (根据内容计算)
  x轴标签:    0.4cm  ← 最容易遗漏！
  下方padding: 0.5cm  ← 要留够！
  ──────────────
  总计:       框最小高度

步骤2: 设框高度 = 总计（向上取整到 0.5cm）
步骤3: 写注释验证
  % 框: [y_bottom, y_top], 标签底: y_label, padding: y_label - y_bottom = Xcm ✓
```

**标签和 padding 必须算在内容高度内，不是"可选的额外空间"。**

## 嵌入可视化水平居中（常见偏移问题）

嵌入可视化在框内**必须水平居中**。最常见的错误：scope shift 的 x 坐标没有对准框中心，导致可视化整体偏左或偏右。

**居中计算公式**：
```
框中心 x: box_center_x
可视化总宽度: viz_width（含 y 轴标签和右侧数值标签）
scope shift x = box_center_x - viz_width / 2
```

**最容易偏移的情况**：
- 横条图（如 SHAP 贡献度）：左侧有类别名称标签，右侧有数值——总宽度 = 标签宽 + 条形宽 + 数值宽，scope x 要基于这个总宽度居中
- 柱状图：左侧有 y 轴标签，scope x 不能从框左边开始，要算上 y 轴占的宽度后居中
- 分段条形图：总宽度包含两端的阈值标注

**验证方法**：scope shift x + viz_width/2 ≈ box_center_x（误差 ≤ 0.2cm）。如果差距 > 0.3cm 就明显偏了。

## 波形图（Waveform / Time-Domain Signal）

多条叠加正弦波，模拟时序信号：

```latex
% 坐标轴（统一使用 tikz-template.tex 的 canonical axis_arr，禁止手写 Stealth[scale=...]）
\draw[axis_arr] (0.6,0.5) -- (0.6,4.0)
  node[above=2pt, font=\footnotesize] {Amplitude};
\draw[axis_arr] (0.6,0.5) -- (5.2,0.5)
  node[below=5pt, font=\footnotesize, pos=0.5] {Time};

% 多色叠加波形（直接使用 tikz-template.tex 内置 viz* 令牌）
\draw[vizBlue, thick, smooth, samples=80, domain=0.8:5.0]
  plot (\x, {2.2 + 0.85*sin((\x-0.8)*200) + 0.3*sin((\x-0.8)*500)});
\draw[vizPurple, thick, smooth, samples=80, domain=0.8:5.0]
  plot (\x, {2.2 + 0.65*sin((\x-0.8)*280+40) + 0.35*sin((\x-0.8)*150)});
```

**要点**：
- `samples=80` 确保曲线平滑；复杂波形可提高到 `samples=120`
- `smooth` 关键字让 TikZ 使用贝塞尔插值
- 基线 y 值（如 `2.2`）决定波形的中心位置
- 叠加多个 `sin` 项产生复杂波形；高噪声 → 多项+高频，低噪声 → 少项+低频
- **"处理前"用多项高频（嘈杂），"处理后"用少项低频（平滑）**——对比效果直观

## 频谱柱状图（Bar Chart / Frequency Spectrum）

```latex
% 坐标轴（使用 canonical axis_arr；标注引线用 arrow short / leader）
\draw[axis_arr] (0.6,0.5) -- (0.6,4.0)
  node[above=2pt, font=\footnotesize] {Magnitude};
\draw[axis_arr] (0.6,0.5) -- (5.2,0.5)
  node[below=5pt, font=\footnotesize, pos=0.5] {Frequency};

% 柱状图（严格从 0 基线 y=0.5 起画；柱高 ∝ 真实/自洽数值）
\fill[vizBlue]          (0.90,0.5) rectangle (1.35,1.7);   % 低频
\fill[vizPurple]        (1.50,0.5) rectangle (1.95,2.5);   % 中频
\fill[vizPurple!75!black] (2.10,0.5) rectangle (2.55,3.6); % 主频（最高）
\fill[vizBlue!60]       (2.70,0.5) rectangle (3.15,2.0);   % 中频

% 标注最高峰（文字颜色加深防发灰，字号统一 \footnotesize）
\draw[arrow short, color=vizPurple] (3.3,3.9) -- (2.4,3.65);
\node[font=\footnotesize, text=vizPurple!75!black] at (3.6,4.02) {Peak};
```

**要点**：
- **必须零基线起画**，禁止截断柱图基线制造虚假优势
- 柱子宽度统一（如 0.45cm），间隔统一（如 0.15cm）
- 柱端直接标数值时，**避免绘制穿过数值文字的全高辅助网格线**（防 `text-strikethrough`）
- 主频或本方法柱子用深主色（`vizPurple` / `vizBlue`），对比基线用浅中性色（`acaGreyFill` + `acaGreyLine` 或 `vizBlue!45`）
- 半透明滤波器叠加层用 `\fill[vizPurple, opacity=0.18] ... .. controls ... -- cycle;`

## 折线图与方形 Marker（Line / Scatter Plot）

```latex
% 折线图允许按窄带数据（如 80%–95%）设置非零动态 y 轴，需标清起始刻度
\draw[vizBlue, line width=1.1pt]
  plot coordinates {(0.8,1.2) (1.8,1.9) (2.8,2.6) (3.8,3.1)};
% 方形 marker 必须用 \node[minimum size=...]，严禁 (\px-2.2pt) 单位混算
\foreach \px/\py in {0.8/1.2, 1.8/1.9, 2.8/2.6, 3.8/3.1} {
  \node[rectangle, fill=vizBlue, draw=white, line width=0.5pt,
        minimum size=4.4pt, inner sep=0pt] at (\px,\py) {};
}
```

## 热力图矩阵（Heatmap / Attention Weights）

```latex
% N×N 热力图（对角线强调模式，使用全字母宏名 + tikz-template.tex 内置 mask*/viz* 色阶）
\pgfmathsetmacro{\hmX}{0.0}
\pgfmathsetmacro{\hmY}{0.0}
\foreach \row in {0,...,7} {
  \foreach \col in {0,...,7} {
    \pgfmathsetmacro{\dist}{abs(\row-\col)}
    \pgfmathsetmacro{\noise}{int(mod(\row*5+\col*3+\row*\col,4))}
    \pgfmathtruncatemacro{\score}{min(4, int(\dist + \noise/2))}
    \ifnum\score=0 \def\cellcol{maskHi}\fi            % 对角线：最深紫 (#6D28D9)
    \ifnum\score=1 \def\cellcol{vizPurple}\fi         % 次深紫 (#8B5CF6)
    \ifnum\score=2 \def\cellcol{vizPurple!55!white}\fi
    \ifnum\score=3 \def\cellcol{vizPurple!25!white}\fi
    \ifnum\score=4 \def\cellcol{maskLo}\fi            % 远离对角线：最浅紫 (#EDE9FE)
    \fill[\cellcol] ({\hmX+\col*0.38},{\hmY+\row*0.35})
      rectangle ({\hmX+\col*0.38+0.36},{\hmY+\row*0.35+0.33});
    \draw[white, very thin] ({\hmX+\col*0.38},{\hmY+\row*0.35})
      rectangle ({\hmX+\col*0.38+0.36},{\hmY+\row*0.35+0.33});
  }
}
```

**要点**：
- 格子大小 0.36×0.33cm，间距由白色细线（`very thin`）产生
- 紫色注意力热力图 5 级色阶：`maskHi` → `vizPurple` → `vizPurple!55!white` → `vizPurple!25!white` → `maskLo`
- 蓝色数值热力图 5 级色阶：`heatHi!80!black` → `heatHi` → `heatMid` → `heatLo` → `acaBlueBg`
- 矩阵大小建议 6×6 到 10×10，太大会挤在一起
- 非对角线模式（如块状注意力）：修改 `\dist` 计算公式

## 前后对比小图（Before/After Mini-plots）

```latex
% 局部坐标 scope（外框 8.4×3.4cm，复制即可直接编译）
\begin{scope}
  \pgfmathsetmacro{\waveY}{1.28}

  % 外框（使用 tikz-template.tex 的 aca* 色板）
  \fill[acaBlueBg, rounded corners=6pt, draw=acaBlueLine, line width=0.85pt]
    (0,0) rectangle (8.4,3.4);
  \node[font=\small\bfseries, text=inkMain] at (4.2,3.02) {SAB Effect Comparison};

  % Before（嘈杂波形）
  \fill[white, rounded corners=3pt, draw=acaGreyLine!50] (0.35,0.32) rectangle (4.00,2.62);
  \node[font=\footnotesize\bfseries, text=inkMain] at (2.175,2.34) {Before SAB};
  \draw[vizBlue, thick, smooth, samples=70, domain=0.55:3.80]
    plot (\x, {\waveY + 0.40*sin((\x-0.55)*380) + 0.20*sin((\x-0.55)*850) + 0.12*sin((\x-0.55)*1400)});

  % After（平滑波形）
  \fill[white, rounded corners=3pt, draw=acaGreyLine!50] (4.40,0.32) rectangle (8.05,2.62);
  \node[font=\footnotesize\bfseries, text=inkMain] at (6.225,2.34) {After SAB};
  \draw[vizPurple, thick, smooth, samples=70, domain=4.60:7.85]
    plot (\x, {\waveY + 0.40*sin((\x-4.60)*380)});  % 只保留基频，去掉高频噪声
\end{scope}
```

**要点**：
- Before 波形：3+ 个 sin 项叠加，包含高频噪声
- After 波形：仅保留 1 个 sin 基频项，视觉上明显更平滑
- 两个小图并排，宽度相同，波形振幅相同，仅复杂度不同

## 半透明滤波器叠加（Filter Overlay）

```latex
% 叠在上方频谱柱状图坐标轴（x∈[0.90, 3.15], 基线 y=0.5）上的半透明响应包络
\fill[vizPurple, opacity=0.18]
  (0.90,0.5) -- (0.90,3.4)
  .. controls (1.60,3.3) and (2.20,1.6) ..
  (3.15,0.9) -- (3.15,0.5) -- cycle;
```

用贝塞尔控制点画出钟形/衰减形状的半透明覆盖层，叠在柱状图上方表示"滤波器频率响应"。

## 推荐配色（与 `tikz-template.tex` 单一真相源严格对齐）

数据可视化元素直接使用 `tikz-template.tex` 内置的清澈冷色系 `viz*` / `heat*` / `mask*` 令牌，和架构框图 `aca*` 柔和底色自然分层：

| 模板内置令牌 | 色值 | 用途 |
|--------|------|------|
| `vizBlue` | `#3B82F6` | 主波形线 / 主柱状图 / 系列 1 |
| `vizPurple` | `#8B5CF6` | 副波形线 / 重点柱 / 系列 2 |
| `vizGreen` | `#22C55E` | 正向增益 / 柱状图绿 / 系列 3 |
| `vizTeal` | `#14B8A6` | 第三波形 / 辅助系列 / 系列 4 |
| `vizAmber` | `#F59E0B` | 柱状图琥珀橙 / 基准对比 / 系列 5 |
| `vizRose` | `#EF4444` | 强调 / 降幅 / 异常标记 / 系列 6 |
| `heatLo` / `heatMid` / `heatHi` | `#DBEAFE` / `#93C5FD` / `#3B82F6` | 蓝色热力图浅→中→深三阶 |
| `maskLo` / `maskHi` | `#EDE9FE` / `#6D28D9` | 紫色注意力/掩码热力图最浅→最深 |
| `acaBlueBg` / `acaBlueFill` / `acaBlueLine` | `#F5F9FF` / `#DAE8FC` / `#6C8EBF` | 可视化外框淡底 / 标题栏底 / 边框 |
| `acaGreyFill` / `acaGreyLine` | `#F5F5F5` / `#666666` | 基线柱填充 / 网格与次边框 |

### 多系列曲线 / 柱图推荐顺序

当一张微图有多个数据系列需要区分时，直接按以下模板内置令牌顺序取值（无需额外 `\definecolor`）：

| 序号 | 模板令牌 | 色值 | 适用 |
|------|------|------|------|
| 1 | `vizBlue` | `#3B82F6` | 第一组 / 主方法 |
| 2 | `vizPurple` | `#8B5CF6` | 第二组 / 本文核心机制 |
| 3 | `vizGreen` | `#22C55E` | 第三组 / 正向对照 |
| 4 | `vizAmber` | `#F59E0B` | 第四组 / 基线 A |
| 5 | `vizRose` | `#EF4444` | 第五组 / 告警或退化对比 |
| 6 | `vizTeal` | `#14B8A6` | 第六组 / 辅助特征 |
| 7 | `acaGreyLine` | `#666666` | 传统基线 / 理论下界（虚线） |

## 与常规框图混合使用（混合图生成策略）

混合图 = 架构流程框图 + 嵌入式数据可视化。不是所有框都要嵌入可视化——**只在有具体数值或可量化信息的模块中嵌入**。

### 代码结构（按构造相对定位 + 局部 `scope`）

```latex
\begin{tikzpicture}[node distance=0.8cm and 1.2cm]
  % 1. 先按构造画外层框图骨架（使用 tikz-template.tex 的 base_box / small_box）
  \node[base_box, fill=white, draw=acaBlueLine,
        minimum width=5.2cm, minimum height=4.2cm] (moduleA) at (0,0) {};
  \node[small_box, fill=acaGreenFill, draw=acaGreenLine,
        right=1.4cm of moduleA] (moduleB) {纯文字逻辑模块};

  % 2. 在大框内用相对 shift={(moduleA.center)} 的 scope 画嵌入可视化
  \begin{scope}[shift={(moduleA.center)}]
    % 仅在微图内部使用局部坐标画坐标轴、柱状图、热力图等
  \end{scope}

  % 3. 最后挂节点锚点画框间连线
  \draw[arrow] (moduleA.east) -- (moduleB.west);
\end{tikzpicture}
```

### 两种框的尺寸差异

| 框类型 | 最小宽度 | 最小高度 | 内容 |
|--------|---------|---------|------|
| 普通框（`base_box` / `small_box`） | 3.0cm | 1.0cm | 标题 + 1-2行描述 |
| 可视化框（嵌入图） | 5.0cm | 4.0cm | 标题 + 迷你可视化 + 标签 |

可视化框是普通框的 **1.5–2 倍大**——这种大小差异本身就形成了视觉层次：大框=重要/有数据，小框=过渡/逻辑。

### 混合比例

一张图中 **30–50%** 的模块嵌入可视化最佳：
- 太少（<20%）：回到纯框图，不够生动
- 太多（>60%）：信息过密，每个可视化都挤在一起看不清
- 适中（30–50%）：重点模块有丰富细节，过渡模块简洁干净，节奏感好

### 配色协调

混合图中两套配色并存——框图用 draw.io 经典柔和色（`aca*Fill`/`aca*Line`），大面积统计面板用纯白底（`fill=white`），嵌入可视化用清澈数据色（`viz*` / `heat*` / `mask*`）。两套颜色在视觉上自然区分“结构”和“数据”，不会混淆。
