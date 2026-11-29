---
name: thesis-figure-skill
description: |
  生成顶会/学术论文级配图：默认输出跨平台可编译、按构造布局的 LaTeX/TikZ 代码（也可按需输出 draw.io XML）。
  Use when the user asks for: 论文配图、学术架构图/流程图/原理图、TikZ/LaTeX 画图、复刻论文参考图、draw.io 技术路线图，或把已有 .tex 沉淀为新骨架。
---

# Thesis Figure Skill — 顶会级学术配图生成

把论文方法、系统架构、协议流程或参考截图转化为**审稿人 5 秒看懂且记住**的学术矢量图。
核心纪律：**按构造布局（无手算宏观坐标）+ 标准 draw.io 经典无阴影审美 + 跨平台无衬线字体 + 单命令零 Token 几何硬闸门**。

- **默认输出 LaTeX/TikZ**（矢量嵌入论文、公式精确、风格统一）。**严禁**用 Python/matplotlib 或 HTML/SVG 替代。
- **仅当**用户明确要求“可拖拽编辑 / draw.io / 渐变 3D 汇报路线图”时，转入 draw.io 分支并按需加载 `references/drawio-modes.md`（使用 `python <SKILL_DIR>/scripts/figtool.py drawio-check <file.drawio>` 执行跨平台 XML 与几何硬检）。
- **路径基准**：下文中所有 `scripts/...` 与 `references/...` 均相对于**本 `SKILL.md` 所在目录（记作 `<SKILL_DIR>`）**；跨目录执行时请补全 `<SKILL_DIR>/scripts/figtool.py`。

---

## 工作流（Step 0 → Step 4）

### Step 0：环境探测（每会话首次执行一次）

```bash
python <SKILL_DIR>/scripts/figtool.py env
```

- `xelatex` 缺失：提示用户安装 TeX Live（macOS/Linux）或 MiKTeX（Windows），不擅自安装。
- `pymupdf` 缺失：提示或执行 `pip install pymupdf`。

---

### Step 1：入口路由与 4 行图契约

本技能支持 **3 种清晰模式**：

| 模式 | 触发条件 | 路径 |
|---|---|---|
| **模板复用** | 用户要求套模板 / 匹配现有骨架 A–H | 选最贴合骨架 → 完整复制 → 全量替换内容与语义校正 |
| **原创设计** | 用户要求从零原创 / 独特版面 / 复刻参考图 / 骨架改动 ≥3 处 | 以 `tikz-template.tex` 为起点按构造编写，按需内嵌微图与公式 |
| **沉淀入库** | 用户要求把已有 `.tex` 存进模板库 | 跳过下文，直接加载 `references/save-skeleton.md` |

**交互决策规则**：
1. 若用户 Prompt 已明确指定模式（复用/原创/复刻/入库）或复杂度，直接开画，不额外打断。
2. 若意图模糊：先快速对照 `references/tikz-snippets/README.md` 骨架表预判贴合度（需改 ≤2 处拓扑推荐**模板复用**，≥3 处或无匹配推荐**原创设计**），用**一次简短提问**合并确认：
   - **路线**：模板复用（稳、快、一次过编译率高） vs 原创设计（版面量身定制、上限高）
   - **复杂度档位**：极简（5–12 节点）/ 中等（12–25 节点）/ 复杂（含 Hero 展开 + 嵌入微图/公式）

**4 行图契约（强制写入 `.tex` 文件顶部注释）**：动笔前先钉死核心结论、原型与目标印刷宽度（中文学位论文默认 `15.5cm`）、Hero 与支撑层级、以及删除测试，详见 `references/design-and-review.md` §1。

---

### Step 2：生成按构造 TikZ 代码

首次画图前加载两份核心规范（同会话只读一次，后续修改迭代**勿重复读取**）：
- 工程底线与路由宏：`references/tikz-engineering.md`
- 审美准则与视觉审查：`references/design-and-review.md`

**核心铁律（任何模式均必须遵守）**：
1. **标准 draw.io 经典视觉（清晰通透，零阴影）**：以 `references/tikz-template.tex` 为 preamble（内置跨平台静态无衬线字体级联 + 纯黑高对比正文 `inkMain` `#000000` + 原版 draw.io 经典色板 `#DAE8FC/#6C8EBF` 等 + 清澈数据微图色 `#3B82F6/#8B5CF6` + `bending` 库）。**默认白底、零 `drop shadow`、框内用黑字、彩色标题加深防发灰、每图 ≤ 4–5 主色 + 1 Hero 强调色**；图中语言默认跟随用户输入语言。
2. **按构造布局（By-Construction）**：节奏常量集中定义；宏观模块用 `positioning` / `matrix` / `chains` 展开；分区放 `background` 层用 `fit` 包裹；长标签用 `text width` 换行；居中标题用 `calc` 中点；只有嵌入微图（热力图/曲线/柱图）在 `scope[shift={(parent.center)}]` 内使用局部坐标。
3. **标准箭头与纯正交路由**：全部使用模板预定义样式（`arrow` / `arrow thick` / `arrow thin` / `arrow short` / `biarrow` / `residual` / `leader` / `fan_trunk`+`fan_stub`），禁止手写 `Stealth[scale=...]`。间距 `< 1.2cm` 必用 `arrow short`；对齐直连不加 `rounded corners`；非对齐走纯正交 90° 弯折并避免 `|-` 穿框。
4. **模板复用防“拓扑绑架”**：若选定骨架的连线拓扑与用户论文数据流冲突（缺内部箭头、分发错位、缺闭环），**必须**用按构造锚点修改拓扑，绝不允许迁就旧骨架留下错误语义或残留旧标签。
5. **高密度反冗余**：Hero 模块内部展开子结构与公式；嵌入微图/面板必须**各回答唯一问题**（盖住任一面板都会丢失独有信息），严禁底部重复平铺上方已有的流水线。
6. **XeLaTeX 静默地雷**：严禁给含中文节点加 `rotate=`，严禁 `\texttt` 包裹中文，严禁 `ucharclasses` 与可变字体（Variable Font）。

---

### Step 3：单命令硬闸门编译与几何质检

```bash
python <SKILL_DIR>/scripts/figtool.py build <file.tex> --print-width 15.5
```

一条命令零 Token 完成全套检查：
`静态 lint（微斜线/箭头规范/CJK 地雷）→ xelatex 编译 → Missing character & 宋体退化核验 → PyMuPDF 几何防重叠（文字互叠/溢出/穿删/撞框线/歪斜连线/子框超区/撑框比例）→ 高分 PNG 渲染`。

- **状态标签与退出码语义**：POSIX 下退出码 `0` = `PASS / WARN`（0 硬错误、0 候选）、`1` = `CHECK_CANDIDATES`（`hard=0`，仅需在 Step 4 目检候选区，可加 `--verbose` 展开）、`2` = `FAIL`（`hard > 0`，必须按行号与坐标集中修完重跑直至 `hard=0`）。**注意：Windows PowerShell 会将所有非零退出码折叠为 `1`**，因此跨平台（尤其 Windows）**必须以首行状态标签 `[PASS]` / `[WARN]` / `[CHECK_CANDIDATES]` / `[FAIL]` 及 `hard=0`（或 `--json`）为准**，切勿仅靠退出码区分 `CHECK_CANDIDATES` 与 `FAIL`。
- **draw.io 分支硬检**：对 `.drawio` 文件执行 `python <SKILL_DIR>/scripts/figtool.py drawio-check <file.drawio>`，零外部依赖完成 XML 合法性、唯一 ID、断链、三层 Z-order、兄弟框重叠与子元素溢出校验。

---

### Step 4：异常导向视觉审查与交付

`hard_errors = 0` 后，直接查看生成的 PNG，对照 `references/design-and-review.md` §3 的 **5 镜头**（第一印象与层级、箭头与正交路由、文字呼吸感、语义与数学自洽、美感守恒）以及 `candidate_errors` 做视觉审查：

- **异常导向输出**：**只列出实际发现的缺陷与单类最小修补方案**，无问题的维度不写流水账证明。
- **单点最小修补**：每轮只修一类问题，优先微调间距常量或 `text width`，重跑 `figtool.py build` 验证无回归（同一缺陷连续 2 轮未修好则换布局/路由思路）。
- **复刻参考图**：额外运行 `python <SKILL_DIR>/scripts/figtool.py diff <ref.png> <out.png>`，针对 SSIM < 0.85 的区域定向微调。
- **可选独立复审**：仅当**复杂从零原创图**或用户要求终稿严审、且当前宿主支持独立子 Agent 时，可追加派发 **1 个**空白上下文视觉挑刺子 Agent 看 PNG 复核。
- **交付用户终审**：所有真缺陷清零后，直接将最终渲染 PNG 和 `.tex` 路径呈现给用户把关。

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

> **维护者回归测试**（仅修改本 Skill 时运行，画图时不跑）：`python <SKILL_DIR>/references/eval/runner.py`；重打包分发包：`python <SKILL_DIR>/scripts/figtool.py pack`。
