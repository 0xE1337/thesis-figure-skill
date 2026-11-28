# thesis-figure-skill

**中文 | [English](README.en.md)**

> 通用 AI Agent Skill：粘贴论文文案或上传参考截图，自动生成顶会/学位论文级配图（LaTeX/TikZ 为主，按需支持 draw.io XML）

兼容 **Claude Code / Antigravity / Codex / Cursor / GPT** 等主流带终端与看图能力的 AI Agent，原生支持 **Windows / macOS / Linux**，无需手写坐标即可稳定产出结构严谨、风格统一的学术矢量图。

> 输入论文文案/截图 → 4 行图契约 → 按构造生成 TikZ → 单命令零 Token 硬检与渲染 → 异常导向视觉微调 → 交付

## v2 核心升级亮点

- **审美天花板拉高（NeurIPS / Nature 现代学术风）**：全面去除廉价阴影与粗重标题横幅，统一低饱和柔色分区 + 高对比细描边 + 炭灰墨色正文（`#1E293B`），支持每图 ≤ 4–5 主色 + 1 Hero 视觉焦点。
- **跨平台静态无衬线字体栈（Win / Mac / Linux / Overleaf 风格一致）**：生成代码内置 XeLaTeX 原生 `\IfFontExistsTF` 字体级联（中文优先 `PingFang SC` → `Source Han Sans SC` → `Noto Sans CJK SC` → `Microsoft YaHei` → `FandolHei`；英文优先 `Helvetica Neue` → `Arial` → `Liberation Sans`），自动拦截宋体退化与缺字。
- **按构造布局 + 标准正交路由（高一次成图率）**：彻底废除绝对坐标手算，全面采用 `positioning` / `fit` / `matrix` / `calc` + 标准箭头宏（长/短/树状分叉 `fan_trunk` + `fan_stub`）+ `bending` 库，从根源消除斜线箭头、悬空箭头和改一处崩全局。
- **Token 消耗大降 85%+**：合并收口原双 Skill 为单一自包含包，主 [SKILL.md](skills/thesis-figure-skill/SKILL.md) 精简至 7.7 KB（较旧版 60.9 KB 缩减 87%），必读静态规则从 ~239 KB 压缩至 27.5 KB，取消强制多子 Agent 重复审图和每轮长篇填表。
- **单命令跨平台工具链（零重型依赖）**：新增统一入口 [figtool.py](skills/thesis-figure-skill/scripts/figtool.py)，仅需 `xelatex` + `pymupdf` 即可一键完成静态检查、编译、缺字/宋体检测、PyMuPDF 几何防重叠检测与高分 PNG 渲染，不再依赖 `bash`、`fc-list`、`pdftoppm`、`pdfplumber`、`opencv` 或 `scikit-image`。
- **7 套全翻新黄金骨架（A–G）+ 21 个微图零件**：补齐缺失的 **A 双栏对称架构**，并将 **E（多模态融合）** 与 **G（端-边-云联邦架构）** 打造为纯中文论文排版标杆，全部纳入 15 项自动化回归测试。

## 效果展示

### 数据可视化混合图

| Transformer 架构 + 注意力热力图 | zkSNARK 密码学流水线 + 椭圆曲线 | 扩散模型 U-Net + 损失曲线 |
|:---:|:---:|:---:|
| ![transformer](examples/06_transformer.png) | ![zksnark](examples/07_zksnark.png) | ![diffusion](examples/08_diffusion.png) |

| 联邦学习 + 雷达图 + 收敛曲线 | 图注意力网络 GAT + 散点图 |
|:---:|:---:|
| ![fl_crypto](examples/09_fl_crypto.png) | ![gat](examples/10_gat.png) |

### 经典图表类型

| 编译器优化流程图 | 时序交互图 | 对比方案图 |
|:---:|:---:|:---:|
| ![compiler_pipeline](examples/05_compiler_pipeline.png) | ![sequence_interaction](examples/01_sequence_interaction.png) | ![comparison](examples/02_comparison.png) |

| 分层路线图（draw.io） | 侧栏+中心嵌套图（draw.io） |
|:---:|:---:|
| ![layered_roadmap](examples/03_layered_roadmap.png) | ![sidebar_center](examples/04_sidebar_center.png) |

> 完整版本更新历史见 [Releases](https://github.com/0xE1337/thesis-figure-skill/releases)

## 安装

### 方法一：命令行安装（推荐）

```bash
npx skills add 0xE1337/thesis-figure-skill
```

### 方法二：上传 `.skill` 分发包

下载仓库根目录的 [`thesis-figure-skill.skill`](thesis-figure-skill.skill) 自包含包，在支持 `.skill` 导入的客户端直接上传即可。

### 方法三：手动安装

将 `skills/thesis-figure-skill/` 整个目录复制到对应 AI Agent 的 skills 目录下。

## 使用方式

### 3 种清晰模式

| 模式 | 触发方式 | 说明 |
|------|---------|------|
| **模板复用** | "用模板画一张 X 图" / 从骨架 A–G 中选取 | 复用 7 套经回归测试验证的按构造骨架（含 A 双栏对称、E/G 中文标杆），替换内容并按需调整拓扑。最稳最快 |
| **原创设计** | "原创设计" / "独特版面" / "复刻这张截图" | 以 `tikz-template.tex` 为起点从零按构造布局，复杂图拼装 21 个微图零件 |
| **沉淀入库** | "把这张 `.tex` 存进模板库" | 自动编译校验并入库为新骨架，持续扩充模板资产 |

> 若输入意图未明确，Agent 会先预判骨架贴合度，仅用一次简短提问合并确认“模板复用 vs 原创设计”与“极简 / 中等 / 复杂”档位；已明示需求则直接开画。

在对话中直接输入论文段落或上传截图即可：

```text
帮我根据以下论文内容画一张中文系统架构图（原创设计，复杂档）：

本文提出一种基于知识图谱增强与双路冲突门控的医疗大模型问答框架...（粘贴论文段落）
```

## 内置现代顶会配色

已内置于 `references/tikz-template.tex`（炭灰正文 `#1E293B`，默认无阴影）：

| 语义 | 描边 `Line` | 卡片底 `Fill` | 分区底 `Bg` | 典型用途 |
|------|------------|--------------|------------|---------|
| 蓝 (`acaBlue`) | `#2563EB` | `#EFF6FF` | `#F4F8FF` | 通用模块、输入 |
| 紫 (`acaPurple`) | `#7C3AED` | `#F5F3FF` | `#F8F5FF` | 核心 Hero、决策层 |
| 青 (`acaTeal`) | `#0D9488` | `#F0FDFA` | `#F2FCFA` | 安全、验证、辅助特征 |
| 绿 (`acaGreen`) | `#059669` | `#ECFDF5` | `#F3FBF7` | 输出、创新点、正向提升 |
| 橙 (`acaOrange`) | `#D97706` | `#FFF7ED` | `#FFFBF5` | 数据流、关键路由 |
| 红 (`acaRed`) | `#DC2626` | `#FEF2F2` | `#FFF5F5` | 告警、损失、负向反馈 |
| 灰 (`acaGrey`) | `#64748B` | `#F8FAFC` | `#F8FAFC` | 存储、基础设施、基线 |

## 环境要求（极简跨平台）

只需两项核心依赖即可在 **Windows / macOS / Linux** 原生运行：

1. **TeX 发行版**（含 `xelatex` 与 `ctex`）：macOS 装 `mactex-no-gui`，Windows 装 MiKTeX / TeX Live，Linux 装 `texlive-xetex texlive-lang-chinese`
2. **Python 3.9+ 与 PyMuPDF**：
   ```bash
   pip install pymupdf pillow
   ```

验证环境与单命令编译质检：

```bash
# 探测本机 xelatex、PyMuPDF 与无衬线字体栈
python skills/thesis-figure-skill/scripts/figtool.py env

# 一键静态检查 + XeLaTeX 编译 + 缺字/宋体检测 + 几何防重叠 + PNG 渲染
python skills/thesis-figure-skill/scripts/figtool.py build figure.tex

# 运行维护者回归测试套件（覆盖 A–G 骨架 + 零件 + 负向闸门）
python skills/thesis-figure-skill/references/eval/runner.py
```

draw.io 格式的文件可直接在 [app.diagrams.net](https://app.diagrams.net) 打开编辑。

## 许可证

MIT License
