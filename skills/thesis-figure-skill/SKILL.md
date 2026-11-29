---
name: thesis-figure-skill
description: |
  生成顶会/学术论文级配图：默认输出跨平台可编译、按构造布局的 LaTeX/TikZ 代码（也可按需输出 draw.io XML）。
  Use when the user asks for: 论文配图、学术架构图/流程图/原理图、TikZ/LaTeX 画图、复刻论文参考图、draw.io 技术路线图，或把已有 .tex 沉淀为新骨架。
---

# Thesis Figure Skill — 顶会级学术配图生成

把论文方法、系统架构、协议流程或参考截图转化为**审稿人 5 秒看懂且记住**的学术矢量图。
核心纪律：**按构造布局（无手算宏观坐标）+ draw.io 经典无阴影审美 + 跨平台无衬线字体 + 单命令零 Token 几何硬闸门**。

- **默认输出 LaTeX/TikZ**（矢量嵌入、公式精确）。**严禁**用 matplotlib 或 HTML/SVG 替代。
- **draw.io 分支**：仅当用户明确要求“可拖拽编辑 / draw.io / 渐变汇报路线图”时加载 `references/drawio-modes.md` 并用 `figtool.py drawio-check --render` 校验渲染。
- **路径基准**：下文 `scripts/...` 与 `references/...` 均相对于本 `SKILL.md` 所在目录 `<SKILL_DIR>`；跨目录执行请补全 `<SKILL_DIR>/scripts/figtool.py`。

---

## 工作流（Step 0 → Step 4）

### Step 0：环境探测（每会话首次执行一次）

```bash
python <SKILL_DIR>/scripts/figtool.py env
```

- `xelatex` 缺失：提示安装 TeX Live（macOS/Linux）或 MiKTeX（Windows），不擅自安装；`pymupdf` 缺失执行 `pip install pymupdf`。

---

### Step 1：入口路由与 4 行图契约

| 模式 | 触发条件 | 路径 |
|---|---|---|
| **模板复用** | 套模板 / 匹配骨架 A–H | 选骨架 → 完整复制 → 全量替换内容与语义校正 |
| **原创设计** | 从零原创 / 独特版面 / 复刻参考图 / 骨架改动 ≥3 处 | 以 `tikz-template.tex` 为起点按构造编写，按需内嵌微图与公式 |
| **沉淀入库** | 把已有 `.tex` 存进模板库 | 跳过下文，直接加载 `references/save-skeleton.md` |

- **交互规则**：Prompt 已明示模式或复杂度则直接开画；意图模糊时先查 `references/tikz-snippets/README.md` 预判贴合度（改 ≤2 处荐复用，否则荐原创），用**一次简短提问**合并确认**路线（复用 vs 原创）**与**档位（极简 5–12 / 中等 12–25 / 复杂含 Hero 与微图）**。
- **4 行图契约（写进 `.tex` 顶部注释）**：先钉死核心结论、原型与目标印刷宽（中文默认 `15.5cm`）、Hero 与支撑层级、删除测试，见 `references/design-and-review.md` §1。

---

### Step 2：生成按构造 TikZ 代码

首次画图前加载核心规范（同会话只读一次，迭代**勿重读**）：`references/tikz-engineering.md`、`references/design-and-review.md`。

**核心铁律**：
1. **标准 draw.io 经典视觉（零阴影）**：以 `references/tikz-template.tex` 为 preamble（跨平台无衬线字体栈 + 纯黑正文 `inkMain` + 原版 draw.io 色板 `aca*` + 清澈数据色 `viz*` + `bending` 库）。**默认白底、零 `drop shadow`、框内黑字、彩色标题加深防发灰、≤ 4–5 主色 + 1 Hero 强调色**；语言跟随用户输入。
2. **按构造布局**：节奏常量集中定义；宏观模块用 `positioning`/`matrix`/`chains`；分区放 `background` 层用 `fit` 包裹；长标签用 `text width`（后接 `align=center`）；居中标题用 `calc` 中点；仅嵌入微图在 `scope[shift={(parent.center)}]` 内用局部坐标。
3. **标准箭头与纯正交路由**：一律用模板样式（`arrow`/`arrow thick`/`arrow thin`/`arrow short`/`vec_arrow`/`biarrow`/`residual`/`leader`/`fan_trunk`+`fan_stub`），禁手写 `Stealth[scale=...]`。间距 `< 1.2cm` 必用 `arrow short`；直连不加 `rounded corners`；非对齐纯正交 90° 弯折并避 `|-` 穿框。
4. **模板复用防“拓扑绑架”**：若旧骨架连线与论文语义冲突，**必须**按构造改写拓扑，严禁残留旧标签。
5. **高密度反冗余**：Hero 展开子结构与公式；各微图/面板必须**各答唯一问题**，严禁底部重复平铺上方流程。
6. **XeLaTeX 静默地雷**：禁对中文加 `rotate=`，禁 `\texttt` 包中文，禁 `ucharclasses` 与可变字体；纯英文论文可按需省去 `ctex`。

---

### Step 3：单命令硬闸门编译与几何质检

```bash
python <SKILL_DIR>/scripts/figtool.py build <file.tex> --print-width 15.5
```
> `--print-width`：中文论文默认 `15.5cm`；英文单栏/极简图 `8.5–11cm`；NeurIPS/ACL 双栏 `14–17cm`。3D 数学几何图附加 `--geometry` 放宽斜线/网格交叉告警。

零 Token 全套流水：`静态 lint → xelatex 编译 → Missing character & 宋体核验 → PyMuPDF 几何防重叠（互叠/溢出/穿线/撞框/歪斜/超区/撑框）→ 高分 PNG 渲染`。

- **状态标签与退出码**：POSIX `0`=`PASS/WARN`，`1`=`CHECK_CANDIDATES`（`hard=0`，Step 4 目检，可用 `--verbose`），`2`=`FAIL`（`hard>0`，修至 0）。**Windows PowerShell 会把所有非零退出码折叠为 `1`**，跨平台必须以首行状态标签及 `hard=0`（或 `--json`）为准。
- **draw.io 分支**：`python <SKILL_DIR>/scripts/figtool.py drawio-check <file.drawio> --render <out.png>`（校验 XML/ID/断链/Z-order/重叠/字号/中文正立竖排并输出 2× 高清图）。

---

### Step 4：异常导向视觉审查与交付

`hard=0` 后查看 PNG，按 `references/design-and-review.md` §3 的 **5 镜头**（层级、路由、呼吸感、语义数学自洽、美感守恒）与 `candidate_errors` 审查：

- **异常导向 + 单点修补**：只列真缺陷与最小修补，每轮只修一类并重跑 `build`（连续 2 轮未解则换思路）。
- **复刻参考图**：运行 `python <SKILL_DIR>/scripts/figtool.py diff <ref.png> <out.png>`（支持 `--json`，输出平滑结构 SSIM、原像素 SSIM 与宽高比偏差；POSIX `0`=达标，`1`=含低分块），针对结构 SSIM `< 0.85` 或宽高比偏差 `> 10%` 区域微调。
- **可选复审与交付**：复杂原创图在支持子 Agent 时可派 1 个空白上下文视觉复审；缺陷清零后直接交付 PNG 与 `.tex` 路径。

---

## 按需加载索引（仅命中对应分支时读取）

| 分支 / 场景 | 文件 |
|---|---|
| TikZ 工程底线、按构造布局、路由宏与避坑 | `references/tikz-engineering.md` |
| 图契约、顶会审美规范与 5 镜头视觉审查 | `references/design-and-review.md` |
| 标准 preamble、字体级联与 canonical 样式 | `references/tikz-template.tex` |
| 黄金骨架库 A–H 选型表与预览 | `references/tikz-snippets/README.md` |
| 扩展色值与语义映射对照 | `references/tikz-colors.md` |
| 分层架构图专项 | `references/layered-architecture.md` |
| 时序交互图专项 | `references/sequence-diagram.md` |
| 数据流水线图专项 | `references/data-pipeline.md` |
| 三栏映射图专项 | `references/three-column-mapping.md` |
| 几何 / 数学示意图专项 | `references/geometry-math.md` |
| 复杂数据可视化嵌入专项 | `references/data-visualization.md` |
| draw.io 路线图 / 科研展示图分支 | `references/drawio-modes.md` |
| 沉淀入库（将 `.tex` 存为新骨架） | `references/save-skeleton.md` |

> **维护者测试**（仅改 Skill 时跑）：`python <SKILL_DIR>/references/eval/runner.py`；重打包：`python <SKILL_DIR>/scripts/figtool.py pack`。
