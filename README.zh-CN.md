<div align="center">

# thesis-figure-skill

**面向 AI Agent 的可组合 4-Skill 学术配图工作流套件**

画前设计拷打 · 按构造 LaTeX/TikZ 矢量图 · 零 LaTeX 可编辑 draw.io · 独立量化审图

[English](README.md) · **简体中文**

[工作流](#工作流全景) · [30 秒上手](#30-秒快速上手) · [效果展示 (16/16)](#效果展示) · [配色体系](#内置学术配色体系) · [环境要求](#环境要求) · [Releases](https://github.com/0xE1337/thesis-figure-skill/releases)

兼容 **Claude Code · Antigravity · Codex · Copilot CLI · Cursor · Claude.ai**，原生支持 **Windows · macOS · Linux**

</div>

---

## 工作流全景

4 个 Skill 既可**按需单独调用**，也可**顺滑串联成完整配图流水线**：

```mermaid
flowchart LR
    draft(["论文草稿 / 配图想法"])
    grill["thesis-figure-grill<br/>画前设计拷打<br/>可选 · 零依赖"]
    route{"输出格式"}
    tikz["thesis-figure-skill<br/>LaTeX / TikZ 矢量图<br/>架构 · 流水线 · 时序 · 数学"]
    drawio["thesis-drawio<br/>可编辑 draw.io XML<br/>技术路线图 · 框架 · 零 LaTeX"]
    review["thesis-figure-review<br/>独立学术审图官<br/>量化体检 + 5 维评审 · 零 LaTeX"]
    existing(["任意已有配图<br/>.png · .pdf · .drawio · .tex"])

    draft -.->|"需求较杂"| grill
    grill -->|"锁定图契约"| route
    draft -->|"思路明确"| route
    route -->|"LaTeX 论文"| tikz
    route -->|"Word / PPT"| drawio
    tikz -->|"复杂图自动复审"| review
    drawio -->|"复杂图自动复审"| review
    existing -->|"独立手动审图"| review

    classDef ioStyle fill:#F5F5F5,stroke:#666666,stroke-width:1.2px,color:#111827
    classDef routeStyle fill:#FFFFFF,stroke:#666666,stroke-width:1.2px,color:#111827
    classDef grillStyle fill:#FFF2CC,stroke:#D6B656,stroke-width:1.5px,color:#111827
    classDef tikzStyle fill:#DAE8FC,stroke:#6C8EBF,stroke-width:1.5px,color:#111827
    classDef drawioStyle fill:#D5E8D4,stroke:#82B366,stroke-width:1.5px,color:#111827
    classDef reviewStyle fill:#E1D5E7,stroke:#9673A6,stroke-width:1.5px,color:#111827

    class draft,existing ioStyle
    class route routeStyle
    class grill grillStyle
    class tikz tikzStyle
    class drawio drawioStyle
    class review reviewStyle
```

### 按场景选 Skill

| 你的实际需求 | 调用哪个 Skill | 最终交付什么 | 需要 LaTeX 吗？ |
|---|---|---|---|
| *“草稿很长/想法还乱，不确定该画什么、删什么”* | **[`thesis-figure-grill`](skills/thesis-figure-grill/SKILL.md)** | 锁定版**图契约**（5 秒核心论点、删减清单、主视觉焦点、引擎、配色） | **不需要**（零依赖） |
| *“画一张顶会/学位论文级 LaTeX/TikZ 矢量图”* | **[`thesis-figure-skill`](skills/thesis-figure-skill/SKILL.md)** | 可编译 `.tex` + 300 DPI `.png`（骨架 A–H 复用、原创设计、TikZ 复刻） | **需要**（XeLaTeX） |
| *“画国自然/开题/PPT 路线图，且后续能在 Word/draw.io 里拖拽微调”* | **[`thesis-drawio`](skills/thesis-drawio/SKILL.md)** | 原生可编辑 `.drawio` XML + 2× `.png`（竖版 Mode F / 横版 Mode D） | **不需要**（Python + 浏览器） |
| *“帮我审一下已有配图有没有重叠、字太小或逻辑硬伤”* | **[`thesis-figure-review`](skills/thesis-figure-review/SKILL.md)** | 只读 **P0/P1/P2** 审稿人报告 + 精确修改建议（默认绝不偷偷改源文件） | **不需要**（Python） |

> `skills/` 下每个目录均 **100% 自包含独立可用**（零跨目录依赖），图内标注语言自动跟随你的输入语种（**简体中文或英文**）。

---

## 30 秒快速上手

> **全程无需自己敲 Python 命令行。** 装好后直接用自然语言跟 AI 对话，Agent 会自动挑选对应 Skill、执行几何体检并输出高清预览图。

### 1. 安装（全套一键装或按需单选）

#### Antigravity / Cursor / 通用 Agent（`skills.sh`）
```bash
npx skills add 0xE1337/thesis-figure-skill
```
*Antigravity 也支持通过根目录 [`plugin.json`](plugin.json) 将全部 4 个 Skill 作为单一插件启用。*

#### Claude Code / Codex / GitHub Copilot CLI（插件一键装，自动更新）
```bash
# Claude Code
claude plugin marketplace add 0xE1337/thesis-figure-skill
claude plugin install thesis-figure-skill@thesis-figure-skill

# Codex
codex plugin marketplace add 0xE1337/thesis-figure-skill
codex plugin add thesis-figure-skill@thesis-figure-skill

# GitHub Copilot CLI
copilot plugin marketplace add 0xE1337/thesis-figure-skill
copilot plugin install thesis-figure-skill@thesis-figure-skill
```

#### Claude.ai / 无 Node.js 环境（`.skill` 上传或手动复制）
- **Claude.ai**：前往 [GitHub Releases](https://github.com/0xE1337/thesis-figure-skill/releases) 下载对应 `.skill` 包（`thesis-figure-skill.skill`、`thesis-drawio.skill`、`thesis-figure-grill.skill`、`thesis-figure-review.skill`），在 **Settings -> Capabilities -> Skills** 直接上传即可。
- **手动复制**：下载本仓库，把 `skills/` 下任意子目录复制到你的 Agent skills 目录（如 `.claude/skills/`、`.agents/skills/`）。

### 2. 直接对话使用

在提示词里显式点名 Skill 名称可确保 100% 精准路由；不点名时 Agent 也会按意图自动触发：

```text
# 全链路串联：画前拷打 -> 零 LaTeX 可编辑路线图 -> 独立复审
先用 thesis-figure-grill 帮我把这段国自然申请书草稿拷打清楚，
确定方案后用 thesis-drawio 画成竖版可编辑路线图，交付前跑一次 thesis-figure-review。

# 直接画 LaTeX/TikZ 矢量架构图
帮我根据以下论文方法段落画一张中文系统架构图（原创设计，复杂档，15.5cm 打印宽度）。

# 直接画零 LaTeX 可编辑 draw.io 技术路线图
帮我画一张国家自然基金申请书用的竖版 A4 可编辑 draw.io 技术路线图（学术蓝灰配色）。

# 独立审查任意已有配图（零 LaTeX）
用 thesis-figure-review 按顶会审稿人标准审一下 fig2.pdf / screenshot.png，
检查 15.5cm 打印字号、重叠、连线走线和视觉层次。
```

---

## 效果展示

以下全部 **16/16** 示例均附带完整可复现源码（**13 套可编译 `.tex` + 3 套原生可编辑 `.drawio`**）。

### 系统架构、算法框架与流水线（`thesis-figure-skill` · LaTeX/TikZ）

| EvoMind 多智能体双环记忆博弈<br>中文原创 · 骨架 H（[`.tex`](examples/11_evomind_multiagent.tex)） | GeoDiff-4D 几何扩散框架<br>英文原创（[`.tex`](examples/12_geodiff_4d.tex)） | 车路协同 V2X 感知架构<br>模板复用（[`.tex`](examples/13_v2x_perception.tex)） |
|:---:|:---:|:---:|
| ![evomind_multiagent](examples/11_evomind_multiagent.png) | ![geodiff_4d](examples/12_geodiff_4d.png) | ![v2x_perception](examples/13_v2x_perception.png) |

| EvoFold-Bind SE(3) 协同扩散<br>英文 AI4Science 原创（[`.tex`](examples/14_evofold_bind.tex)） | HetKV-Serve 异构 KV-Cache 系统<br>中文系统架构原创（[`.tex`](examples/15_hetkv_serve.tex)） | FreqCD-Net 遥感变化检测<br>中文骨架 A 复用（[`.tex`](examples/16_freqcd_net.tex)） |
|:---:|:---:|:---:|
| ![evofold_bind](examples/14_evofold_bind.png) | ![hetkv_serve](examples/15_hetkv_serve.png) | ![freqcd_net](examples/16_freqcd_net.png) |

| MedVault-TEE 医疗数据三栏映射<br>中文三栏映射原创（[`.tex`](examples/19_medvault_tee.tex)） | CurateLM 大规模语料清洗流水线<br>英文中等档位原创（[`.tex`](examples/20_curatelm_pipeline.tex)） | ZKP 隐私群智感知方案对比<br>中文对比架构（[`.tex`](examples/02_comparison.tex)） |
|:---:|:---:|:---:|
| ![medvault_tee](examples/19_medvault_tee.png) | ![curatelm_pipeline](examples/20_curatelm_pipeline.png) | ![comparison](examples/02_comparison.png) |

### 协议时序、3D 数学几何与理论卡片（`thesis-figure-skill` · LaTeX/TikZ）

| ZK-BridgePay 跨链零知识协议时序<br>中文密码学时序原创（[`.tex`](examples/17_zk_bridgepay.tex)） | AuthMesh 零信任微服务认证时序<br>英文协议时序（[`.tex`](examples/22_authmesh_seq.tex)） |
|:---:|:---:|
| ![zk_bridgepay](examples/17_zk_bridgepay.png) | ![authmesh_seq](examples/22_authmesh_seq.png) |

| 黎曼流形梯度下降与向量传输<br>极简 3D 纯数学几何（[`.tex`](examples/21_riemannian_manifold.tex)） | zkSNARK 密码学流水线 + 椭圆曲线<br>Vivid Academic / 理论卡片主题（[`.tex`](examples/07_zksnark.tex)） |
|:---:|:---:|
| ![riemannian_manifold](examples/21_riemannian_manifold.png) | ![zksnark](examples/07_zksnark.png) |

### 可编辑技术路线图与多引擎框架（`thesis-drawio` · 零 LaTeX）

**Mode F** = 适合 Word / 基金申请书 / 开题报告的 A4 竖版分层路线图（`03`、`18`）；**Mode D** = 适合宽屏汇报与平台全景展示的横版多引擎框架（`04`）。生成的 `.drawio` 文件可直接拖入 [app.diagrams.net](https://app.diagrams.net) 或 draw.io 桌面端自由拖拽微调。

| 智慧农业物联网分层技术路线图<br>竖版 Mode F · 森林绿（[`.drawio`](examples/03_layered_roadmap.drawio)） | 城市低空无人机集群技术路线图<br>竖版 Mode F · 学术蓝（[`.drawio`](examples/18_low_altitude_roadmap.drawio)） | 多引擎融合网络威胁检测架构<br>横版 Mode D · 深石板色（[`.drawio`](examples/04_sidebar_center.drawio)） |
|:---:|:---:|:---:|
| ![layered_roadmap](examples/03_layered_roadmap.png) | ![low_altitude_roadmap](examples/18_low_altitude_roadmap.png) | ![sidebar_center](examples/04_sidebar_center.png) |

---

## 内置学术配色体系

### TikZ 经典配色（draw.io 学术风格）

内置于 [`skills/thesis-figure-skill/references/tikz-template.tex`](skills/thesis-figure-skill/references/tikz-template.tex)——纯黑正文 `#000000`、零阴影，内嵌图表配高辨识度清澈数据色（`#3B82F6` `#8B5CF6` `#6D28D9`）：

| 语义角色 | 边框 `Line` | 卡片底 `Fill` | 分区底 `Bg` | 典型用途 |
|---|---|---|---|---|
| 蓝 (`acaBlue`) | `#6C8EBF` | `#DAE8FC` | `#F5F9FF` | 通用模块、输入 |
| 绿 (`acaGreen`) | `#82B366` | `#D5E8D4` | `#F4FAF4` | 核心输出、创新点、正向提升 |
| 橙 (`acaOrange`) | `#D79B00` | `#FFE6CC` | `#FFFBF4` | 数据流、关键路由 |
| 紫 (`acaPurple`) | `#9673A6` | `#E1D5E7` | `#F9F6FB` | 核心主视觉模块、决策层 |
| 红 (`acaRed`) | `#B85450` | `#F8CECC` | `#FEF6F6` | 告警、损失、负向反馈 |
| 黄 (`acaGold`) | `#D6B656` | `#FFF2CC` | `#FFFDF5` | 标注、阶段、辅助卡 |
| 青 (`acaTeal`) | `#4D9E93` | `#D4F0EC` | `#F4FBFA` | 安全、验证、辅助特征 |
| 灰 (`acaGrey`) | `#666666` | `#F5F5F5` | `#FAFAFA` | 存储、基础设施、基线 |

> **可选扩展主题**：密码学、理论计算机或数学证明论文可按需切换至 **Vivid Academic / Theory Card（高对比理论卡片）** 主题（纯白卡片 + 宝石色描边），详见 [`tikz-colors.md`](skills/thesis-figure-skill/references/tikz-colors.md) 与 [`examples/07_zksnark.tex`](examples/07_zksnark.tex)。

### draw.io 配色方案（`thesis-drawio`）

内置于 [`skills/thesis-drawio/references/drawio-modes.md`](skills/thesis-drawio/references/drawio-modes.md)：

| 方案 | 主色调 | 典型适用场景 |
|---|---|---|
| **Scheme A** *（默认）* | 学术蓝灰 | 基金申请书、计算机与工程类技术路线图 |
| **Scheme B** | 森林绿 | 物联网、智慧农业、生态与低碳方向 |
| **Scheme C** | 深石板 + 靛蓝 + 薄荷青 | 横版 Mode D 平台架构、安全与多引擎系统 |
| **Scheme D** | 靛紫 | 人工智能、生物信息、认知智能方向 |

---

## 环境要求

只需按自己实际用到的 Skill 安装对应依赖——**4 个 Skill 中有 3 个完全不需要 LaTeX**：

| Skill | 需要 LaTeX 吗？ | 所需依赖 |
|---|---|---|
| `thesis-figure-grill` | 不需要 | **零依赖** |
| `thesis-drawio` | 不需要 | Python 3.9+ · 本机 Edge / Chrome（或 `drawio` CLI）· 可选 `pillow` 用于参考图 `diff` |
| `thesis-figure-review` | 不需要 | Python 3.9+ · `pip install pymupdf pillow` |
| `thesis-figure-skill` | 需要 | 含 `xelatex` 与 `ctex` 的 TeX 发行版（MiKTeX / TeX Live / MacTeX）· `pip install pymupdf pillow` |

<details>
<summary><strong>CLI 命令行参考（由 AI Agent 自动调用，以及维护者回归测试命令）</strong></summary>

```bash
# 1. TikZ 概念矢量图（由 thesis-figure-skill 自动调用）
python skills/thesis-figure-skill/scripts/figtool.py env
python skills/thesis-figure-skill/scripts/figtool.py build figure.tex --print-width 15.5

# 2. 可编辑 draw.io 技术路线图（零 LaTeX）
python skills/thesis-drawio/scripts/drawio_tool.py env
python skills/thesis-drawio/scripts/drawio_tool.py check roadmap.drawio --render preview.png

# 3. 独立审图体检（零 LaTeX，支持 .pdf / .drawio / .tex / .png/.jpg）
python skills/thesis-figure-review/scripts/review_tool.py env
python skills/thesis-figure-review/scripts/review_tool.py audit figure.pdf --print-width 15.5

# 维护者命令：同步共享内核、零漂移校验、跑齐 3 套回归套件并打包 dist/*.skill
python tools/sync_skills.py --sync --check --pack
python skills/thesis-figure-skill/references/eval/runner.py
python skills/thesis-drawio/references/eval/runner.py
python skills/thesis-figure-review/references/eval/runner.py
```

</details>

---

## 许可证

MIT License
