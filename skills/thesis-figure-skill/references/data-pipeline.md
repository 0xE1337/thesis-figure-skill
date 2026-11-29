# 数据流水线图专项规则

> **何时加载**：用户提及“流水线”“pipeline”“数据流”“数据清洗 / 筛选”“多阶段处理流程”，或文案描述数据经多步变换、过滤、衰减或分支汇聚的过程时加载。

数据流水线图（Pipeline Diagram）用于展示数据从原始输入到最终产出的渐进式变换与质量演进，常见于大语言模型预训练语料清洗、系统工程处理链路、多模态预处理、编译器与密码学算术化等章节。

> **工程基线**：本页所有节点、连线与分区样式（`base_box`、`hero_box`、`small_box`、`blue_node`、`green_node`、`orange_node`、`purple_node`、`grey_node`、`zone_box`、`zone_pill`、`arrow`、`arrow thick`、`arrow short`、`residual`、`fan_trunk`、`fan_stub`）及色板令牌（`aca*`、`ink*`、`viz*`）均直接继承自 [`tikz-template.tex`](tikz-template.tex)，严禁自造未定义样式名或沿用旧别名（如 `proc`/`arrow_data`/`drawOrangeLine`）。

---

## 1. 布局拓扑与折行法则（消除“同向又直连”几何矛盾）

单行超过 6 个主要处理阶段会导致画布过宽过扁、缩印后字号失读。根据阶段总数与是否附带定量面板，从以下 **3 种合法拓扑** 中择一：

1. **单行紧凑主干（≤ 6 个阶段，最推荐）**：
   - 输入源 + 4–5 个核心阶段一字横向展开，节点间使用 `right=\gap of ...` 按构造定位；相邻间距 `< 1.2cm` 时统一用 **`arrow short`**（`color=inkMain` 或 `inkSub`），避免出现“只有箭头没有杆”。
   - 若论文还包含定量信息（如数据体量衰减、过滤比例、最终领域配比），将定量面板置于主干正下方（与主干左右严格齐平，详见 §4），形成 **1.7:1–2.0:1 的顶会黄金宽幅版面**。
2. **多行真正蛇形折返（7–12 个紧密串联阶段，True S-Curve）**：
   - 第 1 行左→右（4–5 节点），在逻辑阶段边界处从行末节点 `.south` **直接竖直向下**连入第 2 行最右侧节点 `.north`，第 2 行右→左推进；若需第 3 行则从第 2 行最左端向下折返再左→右。
   - 优点：跨行连线绝对最短、零超长回绕、零穿框。
3. **双行同向左→右（仅当严格要求两行均自左向右阅读）**：
   - 第 1 行右端（输出）与第 2 行左端（输入）在几何上位于对角，**绝不可能竖直直连**——必须在两行之间预留 **`≥ 1.2cm` 的独立纯净水平回程走廊**，用 `rounded corners=5pt` 的四段正交折线绕回下行左端，且走廊内不放置遮挡元素：
   ```latex
   % 两行均 L->R 时：在两行分区之间走独立纯净水平回程走廊
   \coordinate (ret_y) at ($(row1_zone.south)!0.5!(row2_zone.north)$);
   \coordinate (r2_in) at ($(row2_first.west)+(-0.65, 0)$);
   \draw[arrow, rounded corners=5pt]
     (row1_last.south) |- (r2_in |- ret_y) -- (r2_in) -- (row2_first.west);
   ```
   - 若跨行存在共享参数/公共输入引用，沿**分区框外侧 ≥ 0.8cm 独立通道**走正交虚线（`residual` 或 `densely dashed`）接入目标 `.west`，严禁横穿中间分区。

---

## 2. 节点视觉统一与克制层次（告别老旧 Visio 异形拼盘）

现代顶会（NeurIPS / ICML / ACL / SOSP）数据流水线以**克制、整齐、扫描效率高**为最高审美，**禁止强行给每个步骤套不同几何形状**：

- **处理阶段主节点**：统一使用圆角矩形 `blue_node` / `orange_node` / `green_node`（均基于 `base_box`，默认 `rounded corners=4pt`、`line width=0.85pt`），同行所有常规阶段**等高齐平**（共享 `\stageH`），标题 + 1–2 行核心方法 + 1 行关键指标/吞吐量。
- **唯一视觉焦点（Focal / Hero 阶段）**：全链仅选 **1 个最关键瓶颈或核心创新阶段** 使用 **`hero_box`**（`line width=1.3–1.4pt`、略高 `\heroH`、唯一强调色如 `acaPurpleFill`/`acaPurpleLine`），让审稿人 5 秒锁定核心贡献。
- **有语义依据时才用特殊形状**：
  - 原始数据湖 / 持久化语料库：`cylinder`（`shape border rotate=90, aspect=0.18, fill=acaGreyFill, draw=acaGreyLine`）；
  - 真实二元分支门控：极少场景下可用 `diamond` 或轻量化门控圆角卡；
  - 其余全部统一圆角矩形，靠**浅色语义分区 + 阶段色系 + 清晰指标**区分逻辑阶段。
- **纯英文节点防断词连字符**：在 preamble 加上 `\hyphenpenalty=10000 \exhyphenpenalty=10000`，配合适度 `text width`（写在 `align=center` 之前），杜绝丑陋的单词截断连字符。

---

## 3. 连线语义、分区与按需图例

- **连线规范（全部使用模板已定义样式，禁止自造 `arrow_data`/`arrow_green`）**：
  - **主数据流**：默认中性高对比黑色/深灰 **`arrow`**（`0.95pt inkSub`）、强调主输出用 **`arrow thick`**（`1.4pt inkMain` 或 `color=acaGreenLine!75!black`）、短间距（`< 1.2cm`）必用 **`arrow short`**（`0.8pt`）——严禁把橙色粗箭强行作为所有流水线的默认主线。
  - **分支与汇聚**：1→N 并行或 N→1 聚合使用 **`fan_trunk` + `fan_stub`** 零交叉正交总线；弯折处统一 **`rounded corners=5pt`**（单段直线 `--` 严禁加 `rounded corners`）。
  - **反馈 / 过滤淘汰 / 旁路约束**：使用 **`residual`**（`densely dashed, rounded corners=5pt`）或 `arrow, densely dashed, color=acaRedLine!85!black`，保持语义色克制。
- **柔和语义分区（`zone_box` + `zone_pill`）**：
  - 按 `design-and-review.md` §1 档位纪律，将紧密关联的阶段合并为 **2–3 个柔和分区**（`acaBlueBg`/`acaPurpleBg`/`acaGreenBg`），放 `background` 层用 `fit` 自动等高包裹（默认实线 `zone_box`，如需更轻边界可加 `densely dashed`）。**切勿给每个独立节点单独套一个虚线框**。
- **按需图例（通过“删除测试”）**：
  - 单一清晰数据流的中等档位流水线**无需硬塞底部图例框**（避免冗余废墨）；
  - 仅当全图含 ≥ 3 种不同线型/语义分支时，才在底部居中放紧凑图例（`fill=acaGreyBg, draw=acaGreyLine!65`，**字号 `≥ \footnotesize`**，严禁 `\scriptsize`）。

---

## 4. 现代 ML / LLM 数据流水线高阶范式（体量衰减漏斗 + 领域配比）

面向 LLM 语料清洗、多模态筛选与数据工程类论文，推荐采用 **“顶部渐进过滤主干 + 底部左右对齐双定量面板”** 的 Medium 档位高密度版面（无需额外冗余总结条，盖住任一区都会丢独有信息）：

1. **底排面板与顶排像素级左右齐平（`calc let` 按构造推导宽度）**：
   ```latex
   % 让底部双面板总宽与顶排 raw.west .. s5.east 严格左右齐平
   \path let \p1 = (raw.west), \p2 = (s5.east),
             \n1 = {\x2 - \x1},
             \n2 = {0.595*\n1 - 0.5*\mixGap},
             \n3 = {0.405*\n1 - 0.5*\mixGap}
         in
         node[base_box, fill=white, draw=acaBlueLine, minimum width=\n2,
              minimum height=\panelH, anchor=north west]
           (panelRet) at ($(raw.west |- z1.south)+(0,-\rowGap)$) {}
         node[base_box, fill=white, draw=acaGreenLine, minimum width=\n3,
              minimum height=\panelH, right=\mixGap of panelRet]
           (panelMix) {};
   ```
2. **嵌入式体量衰减漏斗柱图（Volume Retention & Shrinkage Funnel）**：
   - 柱状图严格遵循 [`data-visualization.md`](data-visualization.md) **零基线铁律**（柱高严格正比于各阶段 TB / Token 数），各柱颜色与顶部对应阶段一一映射（`acaGreyLine` → `vizBlue` → `vizPurple` → `vizAmber` → `vizGreen`）。
   - 相邻柱子之间用**半透明填充梯形衰减带**（`\fill[acaBlueFill, opacity=0.65] ... -- cycle;`）连接，**避免在梯形斜顶叠加虚线边**（既视觉更丝滑，又避免触发 `CAND:line-through-node`）；不画穿过柱端数字的全高网格线（防 `ERROR:text-strikethrough`）。
   - 利用衰减曲线右上方自然留白放 1 张紧凑汇总卡（如净保留率、总过滤量、最大单步降幅）。
3. **最终语料领域配比面板（Domain-Mix Composition）**：
   - 顶部用 **100% 堆叠水平条** 展示总体比例（白色细分割线 + 高对比百分比字），下方列 4 行明细（色块 + 领域名 + 零基线迷你进度条 + 百分比与绝对体量），确保**百分比之和 = 100%** 且 **分项绝对体量之和 = 终态语料总量**。

---

## 5. 自检清单（数据流水线图专用）

- [ ] 单行主要处理节点 ≤ 6 个；若需多行，明确采用“真蛇形折返”或“独立纯净水平走廊双行同向”，无跨区长斜线或自相矛盾路由
- [ ] 全部样式与色名均来自 `tikz-template.tex`（零 `proc`/`arrow_data`/`drawOrangeLine` 等未定义旧样式），折弯统一 `rounded corners=5pt`
- [ ] 阶段卡片形状克制统一（圆角矩形为主，仅真实数据湖用圆柱），全链仅 1 个 Hero 重点阶段，柔和分区控制在 2–3 个且等高对齐
- [ ] 短间距（`< 1.2cm`）连线使用 `arrow short`，单段直线不加 `rounded corners`
- [ ] 若嵌入体量衰减漏斗 / 领域配比面板：柱图严格零基线、无穿字网格线、所有体量差值与百分比数学 100% 自洽，且底排与顶排经 `calc let` 严格左右齐平
- [ ] 仅在 ≥ 3 种线型时按需添加底部图例且字号 `≥ \footnotesize`；未画重复顶排阶段的冗余总结条
