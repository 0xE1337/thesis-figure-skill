# TikZ 工程规范：按构造布局、标准箭头与防错铁律

> **唯一工程真相源**：所有 TikZ 代码均以 [tikz-template.tex](tikz-template.tex) 为 preamble 起点，严格遵守本页规则。

---

## 1. 按构造布局（By-Construction）5 定律

**核心**：写一张约束图，让 TikZ 算位置，绝不手算宏观坐标 `(x,y)`。一处改动，全图自动重排。

1. **节奏常量集中定义**：列宽、行距、间距只在头部定义一次（`\newlength{\colw}`、`\def\gap{...}`、`node distance=...`），下游全部引用。
2. **宏观模块相对定位**：仅第一个锚点固定 `at (0,0)`，其余用 `right=of`、`below=of`、`\matrix` 或 `chains` 展开。
   - **多阶段按构造锚点（相邻 `zone` 间必须留足 `≥ 0.7cm` 走廊，严禁退回手算重叠坐标）**：
     ```latex
     \node[box] (s1_a) at (0,0) {...};                         % 仅首节点定锚，区内用 below=of
     \begin{pgfonlayer}{background}\node[zone, fit=(s1_a)(s1_b)] (zone1) {};\end{pgfonlayer}
     \node[box, right=1.1cm of zone1.east, anchor=west] (s2_a) {...};   % 横向邻区 ≥0.7cm 走廊
     \node[box, below=0.9cm of zone3.south, anchor=north] (s4_a) {...}; % 下排邻区相对 zone3.south
     ```
   - **局部嵌入微图例外**（热力图格子、柱状图、曲线）：允许在 `\begin{scope}[shift={(parent.center)}]` 内用局部坐标，使微图随父节点自动移动。
3. **连线只挂节点锚点**：用 `(A.east) -- (B.west)`、`(A.south) |- (B.west)` 或 `($(A.south)+(0,-0.6)$)`，绝不重抄边界数字坐标。
4. **容器用 `fit`，标签用 `text width`**：
   - 分区框放 `\begin{pgfonlayer}{background}` 用 `fit=(n1)(n2)...` 自动包裹内容；多层等宽分区时，先放一对零尺寸水平基准点 `(L_ref)`/`(R_ref)` 并入每层 `fit`。
   - **`fit=` 仅接受命名节点或 `\coordinate`（如 `fit=(n1)(p_br)`），严禁传入裸坐标 `(x,y)`**（否则触发 XeLaTeX 崩溃；需撑边时先定义 `\coordinate (p_br) at (...);` 再写入 `fit`）。
   - 长标签用 `text width=...cm, align=center` 让超长文字自动换行，避免 `minimum width` 被撑爆顶穿邻框。**注意**：`text width=X` 的实际渲染框宽会额外叠加 **`2×inner xsep`**（`base_box` 默认 `inner xsep=8pt` ≈ 额外 `+0.56cm`），可能撑宽外层 `fit` 容器；且 `text width=` 会**重置/覆盖 `base_box` 预设的 `align=center`**，凡写 `text width=...` 必须在**其后**显式补写 `align=center`（或 `align=flush left/right`）！
5. **标题与居中用 `calc` 中点**：
   ```latex
   \coordinate (mid) at ($(left_node.north west)!0.5!(right_node.north east)$);
   \node[font=\sffamily\large\bfseries, anchor=south] at ($(mid)+(0,0.65)$) {图标题};
   ```

---

## 2. 标准箭头与纯正交路由

一律使用 `tikz-template.tex` 预定义样式，**禁止手写 `-{Stealth[scale=X]}`**，且**必须加载 `bending` 库**。

| 场景 | 必用样式 | 关键规则 |
|---|---|---|
| 常规连线（间距 ≥ 1.2cm） | `arrow` / `arrow thick` / `arrow thin` | 只按主次调线宽（`1.4 / 0.95 / 0.65pt`，与 `tikz-template.tex` 一致），tip 自动缩放 |
| 短箭头（框间距 < 1.2cm） | **`arrow short`** | 紧凑 3.2pt tip，杜绝“只有箭头没有杆” |
| 数学 / 3D 几何矢量 | **`vec_arrow`** | `shorten <=0pt, shorten >=0pt`，箭尖与垂足/直角符零缝隙贴合 |
| 双向/对称关系 | `biarrow` | 严禁用单向箭画双向，严禁用双头箭画 1-to-N 广播 |
| 反馈 / 残差跳连 | `residual` | 走所有 zone 外侧 ≥ 1.0cm 独立 rail，不与 zone 虚线框重合 |
| 注释引线 | `leader` | 非紧邻（> 0.3cm）的说明文字或步骤编号必须有 leader 引向目标 |
| 1→N 扇出 / N→1 汇聚 | `fan_trunk` + `fan_stub` | 主干与横杆用 `fan_trunk`（无箭头、无 shorten），分支末端用 `fan_stub`（`shorten <=0pt` 紧贴横杆无断裂）；多线与横杆同色 |

### 路由几何铁律

- **能直就直**：同 x 或同 y 对齐的节点直接 `(A.east) -- (B.west)`，不加多余折角，且**单段直线 `--` 严禁加 `rounded corners`**（会产生端点鬼影弧）。
- **纯正交 90° 弯折**：非对齐连接一律正交折线（`|-` / `-|` 或共享 x/y 的中继点），弯折处用 `rounded corners=5pt`；禁止意外浅斜线连接。
- **`|-` / `-|` 避障安全条款**：仅当 A 不在 B 的水平投影内时才可用 `(A.south) |- (B.west)`；若 A.x 落在 B 宽度内，横线会刺穿 B 内部——改用显式外侧 waypoint：
  ```latex
  \coordinate (wp) at ($(B.west)+(-0.6,0)$);
  \draw[arrow, rounded corners=5pt] (A.south) |- (wp) -- (B.west);
  ```
- **树状分叉模板（1→N 向下/向右）**：
  ```latex
  \coordinate (sp) at ($(src.south)+(0,-0.6)$);
  \draw[fan_trunk] (src.south) -- (sp);
  \draw[fan_trunk] (sp -| tgt1.north) -- (sp -| tgt3.north);
  \foreach \t in {tgt1,tgt2,tgt3} {
    \draw[fan_stub] (sp -| \t.north) -- (\t.north);
  }
  ```
- **分叉连接点**：若使用 junction dot，所有接入/接出 dot 的线段不带 tip，只有抵达目标框的最终段带 tip。
- **长距离 U 型回环（> 10cm）**：拆成“无箭头出发段 + 无箭头长主干 + 带箭头终点段”三段并共享命名 `\coordinate`，避免单条超长 `rounded corners` 畸变。
- **连线标签防撞**：标签放直线段外侧空白（`above=2pt` / `right=3pt`），跨栏连线放起点同栏内（`pos=0.22`）避开分栏边线；**外侧竖轨标签优先放在轨线与分区框之间的空白走廊侧**（`left=3pt` / `right=3pt`，无遮挡且零边框撞线告警），仅当确实无走廊空间必须压线时，才加 `fill=white, fill opacity=0.92, inner sep=1.5pt`。
- **框内补充说明**：写进框内第二行（`\\ {\scriptsize\color{inkSub} 说明}`），不要悬在框正下方被向下连线刺穿。

---

## 3. 排版、字体与印刷尺寸

- **跨平台静态无衬线字体栈**：直接使用 `tikz-template.tex` 内置的 `\IfFontExistsTF` 级联（中文：`PingFang SC` → `Source Han Sans SC` → `Noto Sans CJK SC` → `Microsoft YaHei` → `FandolHei`；英文：`Helvetica Neue` → `Arial` → `Liberation Sans` → `DejaVu Sans`）。
  - **严禁使用可变字体（Variable Font，如 `Inter` / `NotoSansSC-VF`）**：Windows MiKTeX `dvipdfmx` 会静默报 fatal 产出损坏 PDF。
  - **严禁退回宋体（SimSun）**：`figtool.py` 会自动拦截。
- **语言一致**：默认跟随用户输入语言（中文论文全中文 UI 标签 + 标准英文术语/公式；英文论文全英文），不随意加括号中英双写。
- **印刷字号与撑框上限**：
  - 先定目标印刷宽 `W_print`（中文学位论文正文 `15–16cm`，英文单栏 / 极简图 `8.5–11cm`，NeurIPS / ACL 双栏通栏 `14–17cm`，整页横图 `~22cm`）。
  - 印刷等效最小正文建议 ≥ 6.5–7pt（`figtool.py build --verbose` 会输出剔除数学下标后的 `min_print_equiv_pt`，并拦截过小正文）；**画布宽 > 20cm 且目标印刷 15.5cm 时，框内正文宜从 `\footnotesize` 起步、框标题用 `\small\bfseries`**，减少 `\scriptsize`/`\tiny` 防止缩印后偏小。画布定好后嫌字小应**缩画布或删冗余**，禁止全局盲目放大字号。
  - 节点内单行文字渲染宽度 ≤ 框内宽 **80%–85%**，超出则缩短文案、换行或微扩框宽。

---

## 4. XeLaTeX 与 PGF 静默地雷速查

| 地雷 | 症状 | 正解 |
|---|---|---|
| CJK 节点加 `rotate=90` | 渲染成不可读色块 | 所有中文保持水平；竖排改多行堆叠或放侧栏水平排版 |
| `\texttt{...中文...}` | 报错或 Missing character | `\texttt` 仅包纯英文代码/标识符 |
| Unicode 圈号 `①②③`（粗体） | Windows `Arial Bold` 报 Missing character | 改用 `(1)(2)` 或 TikZ `circle` 编号徽章节点 |
| `\usepackage{ucharclasses}` | TikZ 节点中英混排缺字 | 禁用，使用 `ctex` + `fontspec` |
| `\pgfmathsetmacro` 在 `\foreach` 内自增 | 循环外重置失效 | 用 `\foreach [count=\i] \v in {...}` |
| `plot coordinates {\foreach ...}` | PGF 不展开循环 | 先 `\foreach` 建命名 `\coordinate (p\i)` 再连线，或显式坐标 |
| `(\xA + 0.1, \y)` 未包裹花括号 | 解析错位 | 写成 `({\xA + 0.1}, \y)` 或用 `calc` `($...$)` |
| 宏名含数字+字母（`\v1x`） | 被解析为 `1*x` | 改全字母驼峰（`\vOneX`） |
| 含 `⟦ ⟧`（`\llbracket`） | Undefined control sequence | 引入 `\usepackage{stmaryrd}` |
| 含中文长 y 轴标题（≥4 字） | 旋转后与刻度重叠 | 水平放在 y 轴顶端上方（`anchor=south`） |
| `text width=X` 撑宽框且覆盖 `align=center` | 实际框宽 = `X + 2×inner xsep`（约 `+0.4–0.56cm`）撑宽 `fit` 容器；且 `text width=` 会覆盖 `base_box` 预设的 `align=center` 导致中文退化为两端对齐拉宽间距 | 预算框宽时扣除 `2×inner xsep`，并将 `align=center` / `align=flush left/right` 写在 `text width=...` **之后** |
