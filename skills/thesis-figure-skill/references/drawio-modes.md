# draw.io 科研展示图与技术路线图规范

> **何时加载**：仅当用户明确要求“可拖拽编辑 / draw.io / 渐变汇报路线图 / 科研展示图”，或参考图包含多阶段汇报路线图、3D 透视/同心嵌套/倒金字塔等视觉结构时加载。下文 `<SKILL_DIR>` 指 `SKILL.md` 所在目录。
>
> **文档结构说明**：
> - **Part 1（主流程，默认交付）**：原生 `.drawio` XML 出版级排版规范（严格画布-字号比、反单调视觉节奏、配色、6 种布局模式、连线与三层 Z-order、`figtool.py drawio-check --render` 校验与高 DPI 渲染）。
> - **Part 2（可选附录）**：仅当需要额外交付浏览器 `.html` 预览或绘制 draw.io 原生较难表达的 3D 透视梯形/空心描边大字时，再参考 HTML + CSS + SVG 片段。**切勿把 CSS 属性混写进原生 draw.io XML。**

---

## Part 1：原生 draw.io XML 出版级规范（主流程）

> **标杆参考路径**：本规范引用的视觉标杆位于仓库根目录 `examples/` 下——竖版分层路线图（Mode F）对标 `examples/03_layered_roadmap.png` 与全源码标杆 `examples/18_low_altitude_roadmap.{drawio,png}`；横版侧栏+中心嵌套架构（Mode D）对标全源码标杆 `examples/04_sidebar_center.{drawio,png}`。

### 1.1 画布-字号比与排版铁律（对齐 `examples/03_layered_roadmap.png` / `examples/04_sidebar_center.png` 标杆）

draw.io 图最常见的“廉价感”根源是**画布盲目撑大（1500px+）配 11px 蚂蚁字、卡片大而空、层级千篇一律、以及给左右侧栏硬套厚重外框笼子**。所有原生 `.drawio` 图必须严格遵守以下硬指标：

1. **画布宽度上限（锁死有效阅读比例）**：
   - **竖版分层路线图**（Mode F，对标 `examples/03_layered_roadmap.png`）：`pageWidth` 严格控制在 **`1000–1160px`**（推荐 `1060px`），总高度约 `1200–1500px`（纵横比约 `1:1.15`–`1:1.45`）。
   - **横版三栏/侧栏中心架构图**（Mode D，对标 `examples/04_sidebar_center.drawio`）：`pageWidth` 严格控制在 **`1160–1260px`**（推荐 `1260px`，确保 `12px / 1260 ≥ 0.0095`），总高度约 `740–840px`；外围推荐加一张带 `10–12px` 留白的柔浅灰蓝大圆角底布（`#ECEFF1`，`arcSize=44`）。
   - **严禁把画布撑大到 `1500px+` 配 `11–12px` 小字**——缩进 A4 论文页面后文字会立刻糊成芝麻。
2. **强制字号阶梯与下限（HARD BAN `< 12px`）**：
   | 层级角色 | 强制字号 | 字重 / 行距 |
   |---|---|---|
   | 顶部主标题横幅 | **`20–24px`** | Bold（`fontStyle=1`），白字居中 |
   | 架构过渡横幅 / 分区总标题条 | **`15–16px`** | Bold（`fontStyle=1`） |
   | 卡片标题 / 竖排侧栏导航 | **`14–16px`** | Bold（`fontStyle=1`） |
   | 卡片正文描述 / 子模块条目 | **`13–14px`** | Regular，`line-height: 1.4–1.5` |
   | 底部技术关键词 / 胶囊标签 | **`12–13px`** | Regular 或 SemiBold |
   - **硬性禁令**：全图严禁任何 **`< 12px`** 的正文或标签字号，且必须满足 **`fontSize / pageWidth ≥ 0.0095`**（由 `figtool.py drawio-check` 的 `drawio-tiny-font` 自动审查）。
3. **卡片饱满度（零“巨型空盒”）**：
   - 每张卡片的高度必须贴合其文字内容，**内容占卡片面积 65–80%**，内边距控制在 **`12–16px`**。
   - 例：标题（15px）+ 2 行正文（13.5px）的标准卡片高 **`88–104px`**；含标题分割线 + 2 行正文 + 底色指标胶囊的侧栏卡片高 **`128–138px`**；Hero 栏内的 2 行子模块卡片高 **`52–62px`**。绝不允许 2 行字装在 `140px` 高的空壳大框里。
   - **Mode F HTML 单行汉字预算（防末尾孤字折行）**：`244px@13.5px` 子卡 **≤ 16 字**、`260px` 栏底关键词 `@12.5px` **≤ 19 等效汉字**、`418px` 底卡 `@13px` **≤ 28 字**（英文/数字按 0.55 字计）。
   - **右侧立式导航条语义互补**：右侧浅灰立式导航条应采用互补视角命名（如 `战略驱动 / 瓶颈分析 / 顶层设计 / 关键突破 / 落地验证`），避免机械重复左侧标签。
4. **反单调视觉节奏（Anti-Monotony，按所选布局模式赋予形态变化）**：
   - **严禁把所有层级或分区画成一模一样的“同款格子复制粘贴”**！应按所选布局模式设计鲜明的视觉节奏与焦点：
   - **竖版分层路线图（Mode F，对标 `examples/03_layered_roadmap.png` / `examples/18_low_altitude_roadmap.png`）**：
     1. **背景/驱动层**：浅主色圆角底框 + 3 张清爽**白底细边框卡片**；
     2. **痛点/挑战层**：**暖琥珀对比底框**（`#FFFBEB` 底 + `#F59E0B` 框）+ 暖橙标题卡片（`#C2410C`），瞬间打破视觉疲劳、凸显问题导向；
     3. **总体架构/流程层**：**虚线底框** + 3 个**实色浅填流程卡片**，卡片间用**粗实心块箭头**（`shape=mxgraph.arrows2.arrow`）自左向右串联；
     4. **承上启下横幅**：通栏**深色实心过渡横幅**（白字居中），把宏观框架自然过渡到核心方法区；
     5. **核心技术方案（Hero 主视觉区）**：居中大号浅灰白外框 + 中央主色大标题条 + **3 列虚线子栏**（每列顶置实色列标题条 + 3 张紧凑白底子模块卡片 + 栏底 1 行 `12.5–13px` 精炼技术关键词）；其中**最核心创新列采用亮橙强调色**（`#EA580C` 标题条 + `#FFF7ED` 淡橙虚线栏），形成无可替代的视觉焦点；
     6. **示范应用与展望层**：浅主色底框 + **2 张宽幅平衡卡片**（如典型示范场景 + 核心量化指标），干脆收尾。
   - **横版侧栏+中心嵌套架构（Mode D，对标 `examples/04_sidebar_center.{drawio,png}`）**：
     1. **严禁给左右侧栏套厚重外框笼子！改为“浮动柔色卡片 + 紧凑深色侧标签”**：在轻盈的浅灰蓝圆角大画布（`#ECEFF1`）上，左侧直接浮置 4 张柔淡靛紫卡片（`#E8EAF6` 底 + `#7986CB` 2px 框，`r=16–18px` 即 `absoluteArcSize=1;arcSize=34;`），右侧直接浮置 4 张柔淡薄荷青卡片（`#E0F2F1` 底 + `#00897B` 2px 框，`arcSize=34`），左对齐粗体深炭标题 + 静谧石板灰正文（`#546E7A`），卡底配 1 条细长浅色装饰线；远左/远右外侧居中浮置紧凑短幅深炭竖排标签（`#263238` 白字，仅跨中间 2 张卡片，**与卡片保持 `≥ 14px` 横向净空，绝不压边**）；
     2. **中央大圆角三层明暗景深嵌套核心**：外层冷石板灰大圆角框（`#D3DBDF` 底 + `#607D8B` 2.2px 框，**大圆角 `r=28–30px`，`absoluteArcSize=1;arcSize=56–60;`**；内置深炭标题条 + 顶 3 / 底 4 清爽灰胶囊，不堆砌杂乱竖向箭头）⊃ 中层淡靛紫大圆角框（`#E5E8F3` 底 + `#5C6BC0` 2.2px 框，**`r=24–26px`，`arcSize=48–52`**；顶靛蓝标题条 + 左列 4 张纯白圆角特征卡，经**平滑 S 形曲线箭头** `edgeStyle=orthogonalEdgeStyle;curved=1;` 汇入内核）⊃ 内层深炭青核心引擎（`#2C383E` 底 + `#00897B` 3px 框，**`r=24–26px`，`arcSize=48–52`**，可仅在此核心层克制加 `shadow=1` 塑造悬浮景深；内置青绿标题条 + 3 级暗青模块串联 + 底部警示红 `#D32F2F` 输出胶囊）；
     3. **同宽深色底部标尺栏与净空回流提示**：中央正下方配与中心外框严格等宽的深石板灰刻度/图例条（`#37474F`）；若需局部反馈环（如 `Feedback Loop`），在中层框底与底排胶囊间留足 `32–36px` 净空并配短红虚线箭，红字绝不触碰任何边框。
5. **洁净主干流向与克制侧栏**：
   - Mode F 推荐**自顶向下（`↓`）自然阅读顺序**，层间用居中的**单支短箭头（净空 `24–32px`）**简洁串联，配左右细窄立式导航条（宽 `36–42px`）；
   - Mode D 推荐**自左向右（`→`）三段宏观流向**：左右浮卡列与中央嵌套核心之间用柔和浅灰实心块箭头（`#B0BEC5`，`30×20px`，`dy=0.55;dx=13;`）衔接，并在块箭头正上方居中放置斜体流向标签（如 `Input` / `Output`）；中央外框顶/底胶囊保持清爽独立、不拉杂乱箭头，中层特征卡用平滑曲线（`edgeStyle=orthogonalEdgeStyle;curved=1;`）优雅汇入深色内核。
   - **避免用多轨反馈走廊吞噬 20–30% 画布宽度**（除非用户明确要求绘制多级回流闭环）。

---

### 1.2 配色方案（默认方案 A：学术蓝灰 + 暖琥珀对比 + 亮橙核心高亮，无阴影）

**不要每张图都用紫色主题**——根据论文领域在 Step 1（4 行图契约）中选定 1 套配色方案（默认 **方案 A**），全图只用一套方案，不跨方案混搭：

**方案 A：学术蓝灰（默认）**（适合：计算机网络、系统架构、低空/空天工程、通用工科）
- 主色：`#1565C0` / `#0D47A1`（学术深蓝）→ 顶部主标题横幅、过渡横幅、左侧导航条、常规列标题
- 浅主色：`#EFF6FF` / `#DBEAFE`（冰蓝）→ 背景层/架构层/展望层容器底色、流程卡片填充
- 对比色（痛点/问题层）：`#FFFBEB` 底 + `#F59E0B` 边框 + `#C2410C` 标题（暖琥珀）
- 核心强调色（Hero 创新列，克制仅用 1 列）：`#EA580C`（亮橙标题）+ `#FFF7ED`（淡橙虚线栏）+ `#FB923C`（橙虚线框）
- 中性色：`#F8FAFC` / `#F1F5F9` / `#CBD5E1`（冷灰）→ Hero 外框、右侧浅灰导航条
- 文字：`#0F172A` / `#1E293B`（深炭黑）→ 卡片标题；`#334155` / `#475569` → 正文描述

**方案 B：翠绿自然**（对标 `examples/03_layered_roadmap.png`，适合：物联网、智慧农业、环境科学、生态能源）
- 主色：`#2E7D32` / `#1B5E20`（深森林绿）→ 顶部主标题、过渡横幅、左侧导航条
- 浅主色：`#EDF7ED` / `#C8E6C9` → 容器底色与流程填充
- 对比色（痛点层）：`#FFFBEB` 底 + `#F59E0B` 边框 + `#C2410C` 标题
- 核心强调色（Hero 创新列）：`#E65100` 标题 + `#FFF3E0` 虚线栏
- 右侧导航条：`#EFEBE9` 底 + `#795548` 文字

**方案 C：静谧石板灰 + 靛紫 + 薄荷青**（对标 `examples/04_sidebar_center.{drawio,png}`，适合：网络安全、系统融合框架、具身智能、密码学、平台级多引擎架构）
- 画布与主色：柔浅灰蓝画布 `#ECEFF1`；深炭石板灰 `#263238` / `#313F47`（顶栏、紧凑竖排侧标签、中心外层标题）、`#2C383E`（中心暗色核心底）、`#37474F`（暗青子模块与底部标尺条）
- 柔色浮卡与嵌套层：左浮卡 `#E8EAF6` / `#7986CB`；右浮卡 `#E0F2F1` / `#00897B`；中心外层 `#D3DBDF` / `#607D8B` + `#B0BEC5` 灰胶囊；中心中层 `#E5E8F3` / `#5C6BC0` + 纯白特征卡
- 强调色：`#00897B`（深青绿核心描边与标题条）+ `#D32F2F`（警示红输出胶囊与短虚线回流提示）

**方案 D：雅致靛紫**（适合：AI/大模型、深度学习、生物信息）
- 主色：`#4338CA` / `#5B21B6`（深靛紫）→ 顶部主标题、左侧导航条
- 浅主色：`#EEF2FF` / `#F5F3FF` → 背景容器
- 核心强调色：`#DB2777`（玫瑰红）或 `#EA580C`（暖橙）

**配色审美铁律**：
- 每图只用 1 套主色系 + 1 个暖色强调点，**默认 `shadow="0"`**（清爽现代学术扁平风，拒绝廉价灰黑重阴影）。
- **同心嵌套/洋葱图**必须采用 ColorBrewer 单色系渐变（外浅内深，核心白字、外层深字）：
  - Blues：`#eff3ff` → `#bdd7e7` → `#6baed6` → `#3182bd` → `#08519c`
  - Greens：`#edf8e9` → `#bae4b3` → `#74c476` → `#31a354` → `#006d2c`
  - Purples：`#f2f0f7` → `#cbc9e2` → `#9e9ac8` → `#756bb1` → `#54278f`

---

### 1.3 6 种布局模式（A–F）

| 模式 | 典型结构 | 推荐画布宽度 | 适用场景 |
|------|---------|-------------|---------|
| **模式 A：三层横向分区** | 三栏横向并列，编号圆或块箭头分隔 | `1100–1200px` | 三大核心研究板块横向对比 |
| **模式 B：3D 透视倒金字塔 / 同心嵌套** | 多层矩形/梯形逐层内收（环带边距 `≥ 40px`） | `1000–1160px` | 层次抽象模型、多级安全/洋葱模型 |
| **模式 C：流水线链条** | 紧凑模块 + 实心块箭头水平串联 | `1100–1240px` | 线性方法组件拼接 |
| **模式 D：左右浮卡 + 中心大圆角三层嵌套（★横版主力）** | 对标 `examples/04_sidebar_center.{drawio,png}`：柔浅灰画布 + 紧凑外侧深色标签 + 双侧 4 张无笼浮卡 → 中心 `24–30px` 大圆角三层明暗嵌套核心（默认方案 C） | **`1160–1260px`** | **攻防检测/多引擎融合/平台级系统框架** |
| **模式 E：总论-展开-归纳** | 顶部总标题 → 左竖排分区 + 右三栏卡片 → 底部双卡归纳 | `1040–1160px` | 开题报告/基金申请书总体思路 |
| **模式 F：分层技术路线图（★竖版主力）** | 对标 `examples/03_layered_roadmap.png` / `examples/18_low_altitude_roadmap.png`：顶栏主标题 + 双侧立式导航条 + 5 层异构视觉节奏（默认方案 A） | **`1000–1160px`** | **学位论文技术路线图、课题总体方案（首选）** |

---

### 1.4 原生 draw.io XML 布局硬性规则

1. **论文总标题置顶**：整图最上方为深色主标题横幅（`height=54–68px`，`fontSize=20–22px` 粗体白字，可含 `13–14px` 浅灰副标题），与下方主干或三栏总宽严格对齐。
2. **正立竖排文字铁律（跨端零翻车，自动化硬检 `drawio-bad-vertical`）**：
   - **严禁对含中文节点使用 `horizontal=0;` 或 `rotation=-90;` / `rotation=90;`**——在 draw.io 中这会让中文**横躺倒立、自下而上**，`figtool.py drawio-check` 会直接报 `ERROR:drawio-bad-vertical` 拦截！（**纯英文侧边竖排标签**可合法使用原生 `horizontal=0;`，`figtool.py --render` 与 draw.io 均原生支持逆时针 `-90°` 居中竖排，参见 `examples/04_sidebar_center.drawio`。）
   - **含中文竖排唯一跨端稳妥的正立写法**：使用 `html=1;whiteSpace=wrap;align=center;verticalAlign=middle;` 并在 `value` 中逐字 `<br>`（XML 中转义为 `&lt;br&gt;`）；长侧栏可包一层 `&lt;div style=&quot;line-height:1.6;&quot;&gt;...&lt;/div&gt;` 均匀舒展字距：
     ```xml
     <mxCell id="nav_l1" value="研&lt;br&gt;究&lt;br&gt;背&lt;br&gt;景"
       style="rounded=1;arcSize=24;whiteSpace=wrap;html=1;align=center;verticalAlign=middle;fillColor=#1565C0;strokeColor=#0D47A1;strokeWidth=1;fontColor=#FFFFFF;fontSize=15;fontStyle=1;shadow=0;"
       vertex="1" parent="1">
       <mxGeometry x="28" y="106" width="38" height="114" as="geometry"/>
     </mxCell>
     ```
3. **严格居中与同行等 `y` / 等高对齐**：
   - Mode F 中所有主干层级共享完全相同的 `x` 与 `width`（例如 `x="84" width="892"`），与顶部标题横幅对齐；左右立式导航条对称置于两侧并与对应层等高对齐。
   - Mode D 中左右 4 张浮卡严格镜像对称（等宽、等高、同行等 `y`）、无笨重外框笼子；远左/远右紧凑竖排标签垂直居中跨过中间两卡并与卡片保持 **`≥ 14px` 净空**；左右浅灰块箭头及正上方 `Input` / `Output` 标签位于同一水平中心轴，底部深色标尺条与中心大圆角外框严格等宽对齐。
4. **呼吸感间距分级**：
   - **纯竖直单箭头层间净空**：**`24–32px`**（短而利落的居中 `↓` 箭头，紧致不松散，对标 `examples/03_layered_roadmap.png`）；
   - **含水平文字标签或扇出折线的层间净空**：**`32–36px`**（短单箭局部回流，如 `Feedback Loop`）或 **`56–72px`**（跨区折线），保证标签与折线绝不碰上下边框；
   - **容器内边距与卡片间隙**：分组框内边距 `14–18px`、同行卡片间隙 `16–20px`、侧栏浮卡纵向间隙 `18–22px`、侧栏竖标与卡片横向净空 **`≥ 14px`**。
5. **关键词与标签归位**：
   - 绝不在画布空白处零散漂浮无归属小字碎片。
   - 关键技术栈或支撑能力可采用三种整洁形式之一：（a）锚定在 Hero 栏底部的单行居中技术关键词（`fontSize=12.5–13px`，对标 `examples/03_layered_roadmap.png`）；（b）中心外层顶部/底部成排圆角胶囊（对标 `examples/04_sidebar_center.drawio`）；（c）作为卡片内部 HTML 底色胶囊或卡片子 cell（`parent="<card_id>"`、`fontSize ≥ 12px`）内嵌于卡片底部。
6. **原生形状、`arrows2.arrow` `dy` 语义与渐变写法**：
   - **流程块箭头**：使用原生 `shape=mxgraph.arrows2.arrow;dy=0.45;dx=14;notch=0;`（紧凑横版可用 `dx=11;`，推荐尺寸 `28×24` 或 `32×24`）。
     - **与 draw.io 原生 `Arrow2Shape` 严格对齐的 `dy` 语义**：在 mxGraph 原生实现与 `figtool.py --render` 中，`dy` 表示上下双翼总内缩比例，**箭杆实际高度 `shaft_h = h * (1 - dy)`**（上/下翼各缩 `h * dy / 2`）：`dy=0.45` 对应 **55% 粗细的饱满箭杆**，`dy=0.35` 对应 65% 粗杆，`dy=0.50` 对应 50% 均分箭杆。
   - **3D 数据库**：使用原生 `shape=cylinder3;size=14;`。
   - **原生渐变写法**（切勿写 CSS `linear-gradient`）：`fillColor=#0D47A1;gradientColor=#1976D2;gradientDirection=south;`。

---

### 1.5 原生 XML 骨架与出版级 style 速查（`shadow="0"`）

```xml
<?xml version="1.0" encoding="utf-8"?>
<mxfile host="app.diagrams.net">
  <diagram name="技术路线图" id="roadmap">
    <mxGraphModel dx="1060" dy="1380" grid="1" gridSize="10"
        guides="1" tooltips="1" connect="1" arrows="1"
        fold="1" page="1" pageScale="1"
        pageWidth="1060" pageHeight="1380" math="0" shadow="0">
      <root>
        <mxCell id="0"/>
        <mxCell id="1" parent="0"/>
        <!-- Layer 1: 背景分组容器（所有 *_bg 最先定义，parent="1"，嵌套外框先于内框） -->
        <!-- Layer 2: 所有连线 edge（位于背景之上、前景卡片之下） -->
        <!-- Layer 3: 前景标题横幅、左右竖排导航条、内容卡片、块箭头、关键词 -->
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
```

#### 表 A：Mode F 竖版分层路线图（默认方案 A，推荐 `1060×1380px`，对标 `examples/18_low_altitude_roadmap.drawio`）

| 元素 | 推荐原生 XML `style`（字号 `≥ 12.5px`，无阴影） |
|------|---------------|
| 顶部主标题横幅 | `rounded=1;absoluteArcSize=1;arcSize=16;whiteSpace=wrap;html=1;fillColor=#1565C0;gradientColor=#0D47A1;gradientDirection=south;strokeColor=#0D47A1;strokeWidth=1;fontColor=#FFFFFF;fontSize=21;fontStyle=1;shadow=0;` |
| 过渡桥梁横幅 | `rounded=1;absoluteArcSize=1;arcSize=14;whiteSpace=wrap;html=1;fillColor=#0D47A1;strokeColor=#0D47A1;strokeWidth=1;fontColor=#FFFFFF;fontSize=16;fontStyle=1;shadow=0;` |
| 浅主色层级容器（背景） | `rounded=1;absoluteArcSize=1;arcSize=18;whiteSpace=wrap;html=1;fillColor=#EFF6FF;strokeColor=#93C5FD;strokeWidth=1.5;shadow=0;` |
| 暖琥珀痛点容器（背景） | `rounded=1;absoluteArcSize=1;arcSize=18;whiteSpace=wrap;html=1;fillColor=#FFFBEB;strokeColor=#F59E0B;strokeWidth=1.5;shadow=0;` |
| 虚线架构/Hero 子栏容器 | `rounded=1;absoluteArcSize=1;arcSize=18;whiteSpace=wrap;html=1;fillColor=#EFF6FF;strokeColor=#60A5FA;strokeWidth=1.5;dashed=1;dashPattern=6 4;shadow=0;` |
| 核心创新橙色子栏容器 | `rounded=1;absoluteArcSize=1;arcSize=18;whiteSpace=wrap;html=1;fillColor=#FFF7ED;strokeColor=#FB923C;strokeWidth=1.5;dashed=1;dashPattern=6 4;shadow=0;` |
| 常规白底内容卡片 | `rounded=1;absoluteArcSize=1;arcSize=14;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#60A5FA;strokeWidth=1.4;fontColor=#1E293B;fontSize=14;spacing=6;shadow=0;` |
| 暖琥珀痛点卡片 | `rounded=1;absoluteArcSize=1;arcSize=14;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#FBBF24;strokeWidth=1.4;fontColor=#1E293B;fontSize=14;spacing=6;shadow=0;` |
| 填色流程卡片（架构层） | `rounded=1;absoluteArcSize=1;arcSize=14;whiteSpace=wrap;html=1;fillColor=#DBEAFE;strokeColor=#3B82F6;strokeWidth=1.5;fontColor=#1E3A8A;fontSize=14;spacing=6;shadow=0;` |
| Hero 栏实色列标题条 | 常规蓝：`fillColor=#1565C0;strokeColor=#0D47A1;fontColor=#FFFFFF;fontSize=15;fontStyle=1;` / 核心橙：`fillColor=#EA580C;strokeColor=#C2410C;fontColor=#FFFFFF;fontSize=15;fontStyle=1;` |
| Hero 子模块卡片 | `rounded=1;absoluteArcSize=1;arcSize=10;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#93C5FD;strokeWidth=1.2;fontColor=#1E293B;fontSize=13.5;spacing=6;shadow=0;` |
| 栏底技术关键词 | `text;html=1;whiteSpace=wrap;align=center;verticalAlign=middle;fillColor=none;strokeColor=none;fontColor=#2563EB;fontSize=12.5;fontStyle=1;`（橙列用 `#EA580C`） |
| 左侧深色立式导航条 | `rounded=1;absoluteArcSize=1;arcSize=14;whiteSpace=wrap;html=1;align=center;verticalAlign=middle;fillColor=#1565C0;strokeColor=#0D47A1;strokeWidth=1;fontColor=#FFFFFF;fontSize=15;fontStyle=1;shadow=0;`（逐字 `<br>`） |
| 右侧浅灰立式导航条 | `rounded=1;absoluteArcSize=1;arcSize=14;whiteSpace=wrap;html=1;align=center;verticalAlign=middle;fillColor=#F1F5F9;strokeColor=#CBD5E1;strokeWidth=1;fontColor=#64748B;fontSize=14;fontStyle=1;shadow=0;`（逐字 `<br>`） |
| 实心块流程箭头 | `shape=mxgraph.arrows2.arrow;dy=0.45;dx=14;notch=0;whiteSpace=wrap;html=1;fillColor=#3B82F6;strokeColor=none;shadow=0;`（`dy=0.45` → 55% 箭杆粗细） |
| 主干居中竖直短箭头 | `edgeStyle=none;rounded=0;html=1;exitX=0.5;exitY=1;entryX=0.5;entryY=0;sourcePerimeterSpacing=4;targetPerimeterSpacing=4;strokeColor=#1565C0;strokeWidth=2.4;endArrow=classic;endFill=1;endSize=8;` |

#### 表 B：Mode D 横版浮卡侧栏 + 中心大圆角三层嵌套（方案 C，推荐 `1260×796px`，对标 `examples/04_sidebar_center.drawio`）

> **圆角速算提醒**：draw.io 原生 `absoluteArcSize=1;arcSize=D;` 中 `D` 为圆角**直径**（实际视觉半径 `r = D / 2`）。因此 `r = 30px` 写 `arcSize=60`，`r = 26px` 写 `arcSize=52`，`r = 17px` 写 `arcSize=34`。

| 区域 / 元素 | 推荐尺寸比例（以 `1260×796px` 为基准） | 推荐原生 XML `style`（方案 C） |
|------|---------|---------------|
| 外围柔灰圆角画布（`canvas_bg`） | `1240×776px`（四边留白 `10px`） | `rounded=1;absoluteArcSize=1;arcSize=44;fillColor=#ECEFF1;strokeColor=none;shadow=0;`（`r=22px`） |
| 顶部深炭标题栏 + 静谧副标题 | 标题 `960×52px` + 副标题 `800×24px` | 栏：`rounded=1;absoluteArcSize=1;arcSize=22;fillColor=#313F47;gradientColor=#253036;gradientDirection=south;strokeColor=none;fontColor=#FFFFFF;fontSize=20.5;fontStyle=1;` / 副标：`text;fontColor=#455A64;fontSize=13;fontStyle=2;` |
| 紧凑浮动竖排侧标签（左右对称） | `30×202px`（跨卡 2–3，距卡 **`≥14px`**） | `rounded=1;absoluteArcSize=1;arcSize=18;whiteSpace=wrap;html=1;fillColor=#263238;strokeColor=none;fontColor=#FFFFFF;fontSize=13.5;fontStyle=1;`（英文加 `horizontal=0;`；中文必用逐字 `<br>`） |
| 左右浮动柔色卡片（无外笼，各 4 张） | `220×122px`（纵向间距 `20px`，底配 `184×2.5px` 细装饰线） | 左：`rounded=1;absoluteArcSize=1;arcSize=34;align=left;verticalAlign=top;fillColor=#E8EAF6;strokeColor=#7986CB;strokeWidth=2;fontSize=12.5;` / 右：`fillColor=#E0F2F1;strokeColor=#00897B;strokeWidth=2;` |
| 宏观浅灰块箭头 + 流向标签 | 箭 `30×20px` + 正上方 `Input`/`Output` | 箭：`shape=mxgraph.arrows2.arrow;dy=0.55;dx=13;notch=0;fillColor=#B0BEC5;strokeColor=none;` / 标：`text;fontColor=#607D8B;fontSize=12.5;fontStyle=2;` |
| 中心外层大圆角框（Layer 1 外框） | `568×594px`（大圆角 **`r=30px`**） | `rounded=1;absoluteArcSize=1;arcSize=60;fillColor=#D3DBDF;strokeColor=#607D8B;strokeWidth=2.2;shadow=0;` |
| 中心外层深色标题条 + 顶 3 / 底 4 胶囊 | 头 `400×34px` / 胶囊高 `30px`（无多余竖箭） | 头：`fillColor=#263238;fontColor=#FFFFFF;fontSize=15;fontStyle=1;` / 胶囊：`rounded=1;absoluteArcSize=1;arcSize=24;fillColor=#B0BEC5;strokeColor=#78909C;strokeWidth=1.4;fontColor=#263238;fontSize=12.5;` |
| 中心中层大圆角框 + 靛蓝标题条 | 框 `504×404px`（**`r=26px`**）/ 头 `340×32px` | 框：`rounded=1;absoluteArcSize=1;arcSize=52;fillColor=#E5E8F3;strokeColor=#5C6BC0;strokeWidth=2.2;shadow=0;` / 头：`fillColor=#5C6BC0;fontColor=#FFFFFF;fontSize=14.5;fontStyle=1;` |
| 中心中层 4 白底特征卡 + S 形曲线箭 | 卡 `134×52px`（间距 `18px`） | 卡：`rounded=1;absoluteArcSize=1;arcSize=18;fillColor=#FFFFFF;strokeColor=#7986CB;strokeWidth=1.5;fontSize=12.5;` / 曲箭：`edgeStyle=orthogonalEdgeStyle;curved=1;strokeColor=#5C6BC0;strokeWidth=1.8;endArrow=classic;endSize=5;` |
| 中心内层深炭青核心 + 模块 + 警示红胶囊 | 核心 `294×322px`（**`r=26px`**）/ 模块 `228×46px` / 红胶囊 `200×36px` | 核心：`rounded=1;absoluteArcSize=1;arcSize=52;fillColor=#2C383E;strokeColor=#00897B;strokeWidth=3;shadow=1;` / 青绿头：`fillColor=#00897B;` / 模块：`fillColor=#37474F;strokeColor=#00897B;strokeWidth=1.8;fontColor=#ECEFF1;` / 红胶囊：`fillColor=#D32F2F;fontColor=#FFFFFF;fontStyle=1;` |
| 底部同宽深色标尺栏 + 局部回流提示 | 底栏 `568×38px` / 回流通道高 `36px` | 底栏：`rounded=1;absoluteArcSize=1;arcSize=18;fillColor=#37474F;fontColor=#CFD8DC;fontSize=13;` / 回流箭：`edgeStyle=none;dashed=1;dashPattern=4 3;strokeColor=#D32F2F;strokeWidth=1.5;sourcePerimeterSpacing=4;targetPerimeterSpacing=4;` |

---

### 1.6 连线路由、多层嵌套 `parent` 选型与三层 Z-order 铁律

1. **三层 Z-order（最常见翻车点）**：XML 中 `<mxCell>` 的出现顺序决定前后层级（后定义的盖在先定义的上面），必须严格遵守 **背景 < 连线 < 前景**：
   - **第一层（最先）**：所有背景/分组容器（`*_bg`，外层容器先于内层容器）；
   - **第二层（中间）**：所有 `edge="1"` 连线；
   - **第三层（最后）**：所有前景标题横幅、左右侧栏、内容卡片、块箭头、子胶囊及关键词。
2. **多层嵌套容器 `parent` 写法选型（`parent="1" + *_bg` vs `parent="<container_id>"`）**：
   - **默认推荐（多层嵌套宏观容器）**：所有背景容器命名为 `*_bg` 并统一设 **`parent="1"`**、按外框→内框顺序放入 Layer 1，前景卡片同样 `parent="1"` 放入 Layer 3。优势：所有元素共用统一画布绝对坐标，零相对偏移算错风险；`drawio-zorder` 与 `drawio-overlap` 天然识别多层背景不误报；跨层级连线路由最稳定。
   - **按需父子绑定（`parent="<card_id>"`）**：仅在需要将小徽章/底栏标签绑定到单张卡片内部、以便在 `app.diagrams.net` 中随卡片联动拖拽时使用；此时子 cell 的 `x/y` 为相对父卡片左上角的局部坐标，必须确保 `x + width ≤ parent.width` 且 `y + height ≤ parent.height`（否则触发 `ERROR:drawio-child-overflow`）。
3. **显式出入点、留白与“能直就直”**：
   - 垂直或水平对齐的相邻元素直接用 `edgeStyle=none;` 配显式 `exitX/exitY/entryX/entryY`，杜绝多余折弯；建议统一添加 **`sourcePerimeterSpacing=4;targetPerimeterSpacing=4;`**，让箭尾与箭尖同虚线框/深色框保持清爽 4px 呼吸留白（`figtool.py --render` 与 draw.io 均原生生效）。
   - 同行流程串联优先用粗实心块箭头（`shape=mxgraph.arrows2.arrow`）或绝对水平直线（`exitX=1;exitY=0.5;entryX=0;entryY=0.5;`）。
4. **绝不穿框、绝不穿字**：
   - 仅在确实需要跨多阶段回流时，才在外侧留 `≥ 24px` 净空轨走正交虚线，且每条折线横向错开 `≥ 20px` 零交叉；非必要不堆砌复杂侧边回路，保持学术图表的高雅克制。

---

### 1.7 一键结构硬检与 2× 高 DPI 浏览器矢量渲染

每次 draw.io 任务需交付：**`.drawio` 原生 XML 文件**（可直接于 [app.diagrams.net](https://app.diagrams.net) 打开拖拽编辑）+ **高 DPI 预览 PNG**。

#### 推荐一键命令（检验 + 高 DPI 渲染一步完成）

```bash
python <SKILL_DIR>/scripts/figtool.py drawio-check <file.drawio> --render <out.png>
```

该命令自动执行 **7 项结构与排版硬检**，并直接生成 **2× DPI 浏览器矢量渲染预览图**：
1. `drawio-xml-error`（ERROR）：XML 合法性检查（附行号）
2. `drawio-missing-id` / `drawio-duplicate-id`（ERROR）：`mxCell` ID 完整性与唯一性
3. `drawio-broken-parent` / `drawio-broken-edge`（ERROR）：断链 `parent` / `source` / `target` 检测
4. `drawio-zorder`（ERROR）：严格三层 Z-order（背景 `<` 连线 `<` 前景）
5. `drawio-overlap` / `drawio-child-overflow`（ERROR）：前景/兄弟框重叠与子元素溢出父框
6. `drawio-tiny-font`（WARN）：**字号底线与画布比例检查**（拦截任何 `< 12px` 文字或 `fontSize / canvas_width < 0.0095` 的微型字，含内联 HTML `font-size`）
7. `drawio-bad-vertical`（ERROR）：**中文竖排方向硬检**（拦截含中文节点上的 `horizontal=0` 与 `rotation=-90` 等非法旋转）

**高质量渲染与目检边界说明（严禁使用粗糙 PIL 位图冒充预览）**：
- `--render <out.png>` 将 `.drawio` XML（所有圆角矩形与 `absoluteArcSize=1` 精确圆角、虚线框、原生渐变、直线/正交/`curved=1` 贝塞尔曲线箭头、块箭头/圆柱体、英文 `horizontal=0` 竖排与 HTML `<br>`/`<b>`/`<span>` 富文本、`sourcePerimeterSpacing`/`targetPerimeterSpacing`）精确编译为独立 **HTML + SVG**，调用本机无头 Edge/Chrome（`--headless=new --force-device-scale-factor=2`；可在 Step 0 通过 `figtool.py env` 提前探测是否就绪）以系统原生无衬线字体与 2× 抗锯齿矢量输出高清 PNG；
- 若本机安装了 `drawio` 桌面 CLI 也可直接矢量导出（`drawio -x -f png -s 2 -o out.png input.drawio` 或转 PDF）；若均未安装，工具会提示用户拖入 [app.diagrams.net](https://app.diagrams.net) 预览导出。
- **重要边界**：`drawio-check` 校验的是 XML 矩形几何与声明字号，**无法静态检测 HTML 富文本在窄单元格内的实际换行贴边或文字裁切**（例如底栏紧凑胶囊或长中文标题折行）——因此即使 `[PASS]`，也**必须通过 `--render` 导出并用 `read_file` 亲眼核查文本换行与边距**！

> 交付前务必达到 **`[PASS] ... | hard=0 cand=0 warn=0`**，并用 `read_file` 亲眼审查生成的 `<out.png>`！

---

### 1.8 异常导向 5 镜头视觉审查与交付前自检清单

打开 `--render` 导出的高清 PNG，对照所选模式的标杆图（Mode F 对标 `examples/03_layered_roadmap.png` / `examples/18_low_altitude_roadmap.png`；Mode D 对标 `examples/04_sidebar_center.{drawio,png}`）执行 **5 镜头目检**（只列缺陷并精准修补）：

1. **第一印象与模式节奏感**：是否一眼锁定视觉焦点与宏观阅读流向（Mode F 自顶向下层进 + 核心橙列；Mode D 柔浅灰画布上双侧无笼浮卡 + 中心 `24–30px` 大圆角三层明暗景深与深炭青核心）？不同层级/区域形态是否有鲜明变化（非机械复制同款格子、非厚重侧栏方笼）？
2. **字号比例与饱满度**：缩小到论文页面宽度时所有文字是否清晰醒目？卡片内容是否贴合（65–80% 填满，无大块空洞白底）？画布宽度是否克制在 `1000–1260px`？
3. **对齐、连线与零碰边**：顶栏/各层或左右浮卡/紧凑侧标签是否严格对称对齐？Mode D 外侧竖排标签与卡片间是否留足 `≥ 14px` 净空、回流文字（如 `Feedback Loop`）与流向标（`Input`/`Output`）是否零贴边、零压线？连线起止留白清晰、曲线平滑、所有元素零重叠？
4. **竖排方向与 HTML 换行零溢出**：中文竖排导航条是否正立居中从上到下（英文侧标签可原生 `horizontal=0`）？所有卡片与底栏窄胶囊内的文字是否换行舒适、零贴边、零裁切溢出？
5. **配色克制与原生可编辑**：是否严格遵守单一静谧配色方案（全局 `shadow="0"`，仅 Mode D 深色内核可克制加轻阴影）？所有模块均为原生 `mxCell`（打开 `app.diagrams.net` 可逐个拖拽微调）？

**draw.io 交付前自检清单**：
- [ ] `python <SKILL_DIR>/scripts/figtool.py drawio-check <file.drawio> --render <out.png>` 返回 **`[PASS] ... | hard=0 cand=0 warn=0`**
- [ ] 画布宽度 `1000–1160px`（竖版 Mode F/B/E）或 `1160–1260px`（横版 Mode D/A/C），全图最小字号 `≥ 12px` 且 `fontSize / canvas_width ≥ 0.0095`
- [ ] 具备匹配所选模式的反单调视觉节奏与清晰主视觉焦点（Mode F 异构层级 + 核心强调列；Mode D 无笼双侧柔色浮卡 + 中央 `24–30px` 大圆角三层明暗嵌套核心）
- [ ] 卡片高度紧贴文字（65–80% 内容饱满度，无空洞大盒），侧边竖标签与浮卡净空 `≥ 14px`，标签/文字零碰边，块箭头与曲线/直线箭头比例舒展、起止留白清晰
- [ ] 中文竖排导航条采用 `html=1;` + 逐字 `<br>` 正立排版（零 `horizontal=0` / `rotation=-90`；纯英文侧标签可使用 `horizontal=0;`）
- [ ] 单一静谧配色方案，全局 `shadow="0"`（仅 Mode D 深色内核可按需轻阴影），三层 Z-order 严格为 背景（`*_bg` 外先内后）< 连线 < 前景
- [ ] 已用 `read_file` 亲眼复核 `--render` 生成的 2× 高 DPI PNG 预览图，确认所有 HTML 单元格无换行贴边、碰框或溢出

---

## Part 2：可选 HTML + CSS + SVG 预览与特殊装饰附录

> **仅当**用户额外需要浏览器交互预览，或需要 draw.io 原生较难表达的 **3D 透视梯形 / 空心描边大字 / 复杂渐变箭头流** 时才参考本附录。**常规 draw.io XML 交付无需阅读本部分。**

### 2.1 HTML 预览技术选型

- **纯 CSS Flexbox/Grid 适合**：规则矩形布局（模式 A、C、E）。
- **纯 SVG 适合**：3D 透视梯形/同心嵌套（模式 B、D）、弧形装饰线。**禁止用 CSS `clip-path` + `preserveAspectRatio="none"` 模拟梯形**（高度不可控）。整图用单个 `<svg viewBox="0 0 W H">`，竖排用 `writing-mode="tb"`，文字用 `<text text-anchor="middle">`。
- **CSS + 局部内嵌 SVG 混合**（仅当模式 F 额外做 HTML 预览且需自绘 SVG 节点时）：CSS 负责宏观行/侧栏布局，内嵌 `<svg>` 负责精确节点与树状连线；相邻 CSS 侧栏容器 `height` 必须等于 SVG 高度，配合 `justify-content: space-between` 使子卡片与 SVG 圆点 y 中心严格对齐（SVG 横线伸出时开 `overflow: visible`）。
- **竖排多列内容**（如多列标签矩阵）必须用 `display: grid; grid-template-columns: repeat(3, 1fr);` 对齐，禁止 flex 自由换行导致错列。

### 2.2 常用 SVG 装饰片段参考

**3D 透视梯形（模式 B）**：每层 4 个 `<polygon>`（前面板 + 顶面 + 左右侧面），每层内收约 8–12%，环带间距 ≥ 40px，子模块在环带内水平垂直居中：
```svg
<polygon points="130,155 730,155 660,650 200,650" fill="rgba(227,242,253,0.45)" stroke="#90CAF9" stroke-width="1.2"/>
<polygon points="130,155 730,155 750,140 150,140" fill="rgba(187,222,251,0.35)" stroke="#90CAF9" stroke-width="0.8"/>
<polygon points="130,155 150,140 220,635 200,650" fill="rgba(144,202,249,0.25)" stroke="#90CAF9" stroke-width="0.5"/>
<polygon points="730,155 750,140 680,635 660,650" fill="rgba(144,202,249,0.25)" stroke="#90CAF9" stroke-width="0.5"/>
```

**空心描边大字（分区装饰标题）**：`stroke-width` 严格控制在 `0.6–0.8`（过粗会糊成一团），字号 `26–30`，字间距约为字号的 `1.2–1.3` 倍，描边色需够深（如 `#1565C0` 或 `#C2185B`）：
```html
<svg width="44" height="145" viewBox="0 0 44 145">
  <text x="22" y="32" text-anchor="middle" font-size="28" font-weight="900"
    fill="none" stroke="#1565C0" stroke-width="0.7"
    font-family="PingFang SC,Source Han Sans SC,Microsoft YaHei,sans-serif">研</text>
  <text x="22" y="68" text-anchor="middle" font-size="28" font-weight="900"
    fill="none" stroke="#1565C0" stroke-width="0.7"
    font-family="PingFang SC,Source Han Sans SC,Microsoft YaHei,sans-serif">究</text>
</svg>
```

**SVG 3D 圆柱体（HTML 预览版）**：底椭圆（深）→ 无边框侧面矩形 → 左右竖线 → 顶椭圆（浅）→ 文字；在原生 `.drawio` 中直接用 `shape=cylinder3` 即可。

**SVG 箭头形五边形流（底部总结流程）**：首块左平右尖（`0,2 88,2 99,27 88,52 0,52`），后续块左凹右尖（`2,2 88,2 99,27 88,52 2,52 13,27`），确保尖角方向一致；在原生 `.drawio` 中用 `shape=mxgraph.arrows2.arrow`。

**HTML 预览补充检查**：浏览器打开无横向溢出；SVG 圆点/连线与相邻 CSS 侧栏垂直中心对齐；悬浮标题胶囊（如 `top:-4px`）不遮挡上方内容；HTML 配色与对应 `.drawio` XML 完全一致。
