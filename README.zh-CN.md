# thesis-figure-skill

**[English](README.md) | 简体中文**

> 通用 AI Agent Skill：粘贴论文文案或上传参考截图，自动生成顶会/学位论文级配图（LaTeX/TikZ 为主，按需支持 draw.io XML）

兼容 **Claude Code / Antigravity / Codex / Cursor / GPT** 等主流带终端与看图能力的 AI Agent，原生支持 **Windows / macOS / Linux**，无需手写坐标即可稳定产出结构严谨、风格统一的学术矢量图。

> 输入论文文案/截图 → 4 行图契约 → 按构造生成 TikZ → 单命令硬检与渲染 → 异常导向视觉微调 → 交付

## 效果展示

### 完整源码示例（16/16 — 100% 全配套可编译 `.tex` 或可编辑 `.drawio` 源码）

以下全部 16 张示例均附带完整可复现源码（**13 套 LaTeX/TikZ `.tex` + 3 套原生 `.drawio`**：森林绿 `03`、深石板色 Mode D `04`、学术蓝 `18`）。

| EvoMind 多智能体双环记忆博弈（中文原创 · 骨架 H）[`.tex`](examples/11_evomind_multiagent.tex) | GeoDiff-4D 几何扩散框架（英文原创）[`.tex`](examples/12_geodiff_4d.tex) | 车路协同 V2X 感知架构（模板复用）[`.tex`](examples/13_v2x_perception.tex) |
|:---:|:---:|:---:|
| ![evomind_multiagent](examples/11_evomind_multiagent.png) | ![geodiff_4d](examples/12_geodiff_4d.png) | ![v2x_perception](examples/13_v2x_perception.png) |

| EvoFold-Bind SE(3) 蛋白-配体协同扩散（英文 AI4Science 原创）[`.tex`](examples/14_evofold_bind.tex) | HetKV-Serve 异构长上下文 KV-Cache 系统（中文系统架构原创）[`.tex`](examples/15_hetkv_serve.tex) | FreqCD-Net 遥感变化检测双栏网络（中文骨架 A 复用）[`.tex`](examples/16_freqcd_net.tex) |
|:---:|:---:|:---:|
| ![evofold_bind](examples/14_evofold_bind.png) | ![hetkv_serve](examples/15_hetkv_serve.png) | ![freqcd_net](examples/16_freqcd_net.png) |

| ZK-BridgePay 跨链零知识协议时序交互图（中文密码学时序原创）[`.tex`](examples/17_zk_bridgepay.tex) | MedVault-TEE 医疗数据要素三栏映射架构（中文三栏映射原创）[`.tex`](examples/19_medvault_tee.tex) | CurateLM 大规模语料清洗流水线（英文中等档位原创）[`.tex`](examples/20_curatelm_pipeline.tex) |
|:---:|:---:|:---:|
| ![zk_bridgepay](examples/17_zk_bridgepay.png) | ![medvault_tee](examples/19_medvault_tee.png) | ![curatelm_pipeline](examples/20_curatelm_pipeline.png) |

| 黎曼流形梯度下降与向量传输（极简 3D 纯数学几何原创）[`.tex`](examples/21_riemannian_manifold.tex) | AuthMesh 零信任微服务认证时序图（英文协议时序）[`.tex`](examples/22_authmesh_seq.tex) | ZKP 隐私保护群智感知方案对比图（中文对比架构）[`.tex`](examples/02_comparison.tex) |
|:---:|:---:|:---:|
| ![riemannian_manifold](examples/21_riemannian_manifold.png) | ![authmesh_seq](examples/22_authmesh_seq.png) | ![comparison](examples/02_comparison.png) |

| zkSNARK 密码学流水线 + 椭圆曲线（Vivid Academic / 理论卡片主题）[`.tex`](examples/07_zksnark.tex) | 多引擎融合网络威胁检测架构（横版深石板色 draw.io Mode D）[`.drawio`](examples/04_sidebar_center.drawio) |
|:---:|:---:|
| ![zksnark](examples/07_zksnark.png) | ![sidebar_center](examples/04_sidebar_center.png) |

| 智慧农业物联网分层技术路线图（竖版森林绿 draw.io Mode F）[`.drawio`](examples/03_layered_roadmap.drawio) | 城市低空无人机集群数字孪生技术路线图（竖版学术蓝 draw.io Mode F）[`.drawio`](examples/18_low_altitude_roadmap.drawio) |
|:---:|:---:|
| ![layered_roadmap](examples/03_layered_roadmap.png) | ![low_altitude_roadmap](examples/18_low_altitude_roadmap.png) |

> 版本更新记录见 [Releases](https://github.com/0xE1337/thesis-figure-skill/releases)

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
| **模板复用** | "用模板画一张 X 图" / 从骨架 A–H 中选取 | 复用 8 套经回归测试验证的按构造骨架（含 A 双栏对称及 E/G/H 中文标杆），替换内容并按需调整拓扑。最稳最快 |
| **原创设计** | "原创设计" / "独特版面" / "复刻这张截图" | 以 `tikz-template.tex` 为起点从零按构造布局，按需内嵌热力图/曲线/公式 |
| **沉淀入库** | "把这张 `.tex` 存进模板库" | 自动编译校验并入库为新骨架，持续扩充模板资产 |

> 若输入意图未明确，Agent 会先预判骨架贴合度，仅用一次简短提问合并确认“模板复用 vs 原创设计”与“极简 / 中等 / 复杂”档位；已明示需求则直接开画。图内标注语言自动跟随你的输入语种（中文或英文）。

在对话中直接输入论文段落或上传截图即可：

```text
帮我根据以下论文内容画一张中文系统架构图（原创设计，复杂档）：

本文提出一种基于知识图谱增强与双路冲突门控的医疗大模型问答框架...（粘贴论文段落）
```

## 内置标准 draw.io 经典配色

已内置于 `references/tikz-template.tex`（纯黑正文 `#000000`，默认无阴影，内嵌图表配 `#3B82F6`/`#8B5CF6`/`#6D28D9` 清澈数据色）：

| 语义 | 边框 `Line` | 卡片底 `Fill` | 分区底 `Bg` | 典型用途 |
|------|------------|--------------|------------|---------|
| 蓝 (`acaBlue`) | `#6C8EBF` | `#DAE8FC` | `#F5F9FF` | 通用模块、输入 |
| 绿 (`acaGreen`) | `#82B366` | `#D5E8D4` | `#F4FAF4` | 核心输出、创新点、正向提升 |
| 橙 (`acaOrange`) | `#D79B00` | `#FFE6CC` | `#FFFBF4` | 数据流、关键路由 |
| 紫 (`acaPurple`) | `#9673A6` | `#E1D5E7` | `#F9F6FB` | 核心模块、决策层 |
| 红 (`acaRed`) | `#B85450` | `#F8CECC` | `#FEF6F6` | 告警、损失、负向反馈 |
| 黄 (`acaGold`) | `#D6B656` | `#FFF2CC` | `#FFFDF5` | 标注、阶段、辅助卡 |
| 青 (`acaTeal`) | `#4D9E93` | `#D4F0EC` | `#F4FBFA` | 安全、验证、辅助特征 |
| 灰 (`acaGrey`) | `#666666` | `#F5F5F5` | `#FAFAFA` | 存储、基础设施、基线 |

> **可选扩展主题**：密码学、理论计算机或数学证明类论文可按需切换至 **Vivid Academic / Theory Card（高对比理论卡片）** 主题（纯白卡片 + 宝石色描边），详见 [`references/tikz-colors.md`](skills/thesis-figure-skill/references/tikz-colors.md) 与 [`examples/07_zksnark.tex`](examples/07_zksnark.tex)。

## 环境要求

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

# 跨平台校验 draw.io XML（语法、ID、断链、Z-order、重叠、字号与竖排）并导出 2× 高清预览
python skills/thesis-figure-skill/scripts/figtool.py drawio-check diagram.drawio --render preview.png

# 运行维护者回归测试套件（覆盖 A–H 骨架 + 负向闸门）
python skills/thesis-figure-skill/references/eval/runner.py
```

draw.io 格式的文件可直接在 [app.diagrams.net](https://app.diagrams.net) 打开编辑。

## 许可证

MIT License
