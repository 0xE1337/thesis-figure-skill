# draw.io 科研展示图与技术路线图规范

> **何时加载**：仅当用户明确要求“可拖拽编辑 / draw.io / 渐变汇报路线图 / 科研展示图”，或参考图包含多阶段汇报路线图、3D 透视/同心嵌套/倒金字塔等视觉结构时加载。下文 `<SKILL_DIR>` 指 `SKILL.md` 所在目录。
>
> **文档结构说明**：
> - **Part 1（主流程，默认交付）**：原生 `.drawio` XML 出版级排版规范（严格画布-字号比、反单调视觉节奏、配色、6 种布局模式、连线与三层 Z-order、`figtool.py drawio-check --render` 校验与高 DPI 渲染）。
> - **Part 2（可选附录）**：仅当需要额外交付浏览器 `.html` 预览或绘制 draw.io 原生较难表达的 3D 透视梯形/空心描边大字时，再参考 HTML + CSS + SVG 片段。**切勿把 CSS 属性混写进原生 draw.io XML。**

---

## Part 1：原生 draw.io XML 出版级规范（主流程）

### 1.1 画布-字号比与排版铁律（对齐 `03_layered_roadmap` / `04_sidebar_center` 标杆）

draw.io 图最常见的“廉价感”根源是**画布盲目撑大（1500px+）配 11px 蚂蚁字、卡片大而空、层级千篇一律**。所有原生 `.drawio` 图必须严格遵守以下硬指标：

1. **画布宽度上限（锁死有效阅读比例）**：
   - **竖版分层路线图**（对标 `03_layered_roadmap.png`）：`pageWidth` 严格控制在 **`1000–1160px`**（推荐 `1060px`），总高度约 `1200–1500px`（纵横比约 `1:1.15`–`1:1.45`）。
   - **横版三栏/侧栏中心架构图**（对标 `04_sidebar_center.png`）：`pageWidth` 严格控制在 **`1160–1280px`**（推荐 `1200px`），总高度约 `720–860px`。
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
   - 例：标题（15px）+ 2 行正文（13.5px）的标准卡片高 **`88–104px`**；Hero 栏内的 2 行子模块卡片高 **`52–62px`**。绝不允许 2 行字装在 `140px` 高的空壳大框里。
4. **反单调视觉节奏（Anti-Monotony）**：
   - **严禁把 4–5 个阶段画成一模一样的“四行同款格子复制粘贴”**！应参考 `03_layered_roadmap.png` 为不同语义层级赋予鲜明的视觉节奏：
     1. **背景/驱动层**：浅主色圆角底框 + 3 张清爽**白底细边框卡片**；
     2. **痛点/挑战层**：**暖琥珀对比底框**（`#FFFBEB` 底 + `#F59E0B` 框）+ 暖橙标题卡片（`#C2410C`），瞬间打破视觉疲劳、凸显问题导向；
     3. **总体架构/流程层**：**虚线底框** + 3 个**实色浅填流程卡片**，卡片间用**粗实心块箭头**（`shape=mxgraph.arrows2.arrow`）自左向右串联；
     4. **承上启下横幅**：通栏**深色实心过渡横幅**（白字居中），把宏观框架自然过渡到核心方法区；
     5. **核心技术方案（Hero 主视觉区）**：居中大号浅灰白外框 + 中央主色大标题条 + **3 列虚线子栏**（每列顶置实色列标题条 + 3 张紧凑白底子模块卡片 + 栏底 1 行 `12.5–13px` 精炼技术关键词）；其中**最核心创新列采用亮橙强调色**（`#EA580C` 标题条 + `#FFF7ED` 淡橙虚线栏），形成无可替代的视觉焦点；
     6. **示范应用与展望层**：浅主色底框 + **2 张宽幅平衡卡片**（如典型示范场景 + 核心量化指标），干脆收尾。
5. **洁净垂直主干与克制侧栏**：
   - 推荐**自顶向下（`↓`）自然阅读顺序**，层间用居中的**单支短箭头（净空 `24–32px`）**简洁串联，避免跨层乱线与多线缠绕。
   - **避免用多轨反馈走廊吞噬 20–30% 画布宽度**（除非用户明确要求绘制多级回流闭环）；常规学术技术路线图优先采用左右对称的**细窄立式导航条**（宽 `36–42px`，左侧深主色白字、右侧浅暖灰深字），既呼应论文各章节结构又不挤压核心内容区。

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

**方案 B：翠绿自然**（对标 `03_layered_roadmap.png`，适合：物联网、智慧农业、环境科学、生态能源）
- 主色：`#2E7D32` / `#1B5E20`（深森林绿）→ 顶部主标题、过渡横幅、左侧导航条
- 浅主色：`#EDF7ED` / `#C8E6C9` → 容器底色与流程填充
- 对比色（痛点层）：`#FFFBEB` 底 + `#F59E0B` 边框 + `#C2410C` 标题
- 核心强调色（Hero 创新列）：`#E65100` 标题 + `#FFF3E0` 虚线栏
- 右侧导航条：`#EFEBE9` 底 + `#795548` 文字

**方案 C：科技深蓝灰**（对标 `04_sidebar_center.png`，适合：网络安全、密码学、区块链、系统内核）
- 主色：`#263238` / `#1E293B`（深石板灰）→ 顶部主标题、核心暗色引擎
- 辅色：`#EEF2FF`（淡靛蓝，左栏）+ `#ECFEFF`（淡青绿，右栏）
- 强调色：`#0F766E`（青绿引擎头）+ `#DC2626`（警示红输出胶囊）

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
| **模式 D：左右侧栏 + 中心嵌套** | 对标 `04_sidebar_center.png`：双侧竖条+4卡 → 中心多层嵌套引擎 | `1160–1280px` | 攻防检测、平台级多引擎融合架构 |
| **模式 E：总论-展开-归纳** | 顶部总标题 → 左竖排分区 + 右三栏卡片 → 底部双卡归纳 | `1040–1160px` | 开题报告/基金申请书总体思路 |
| **模式 F：分层技术路线图（★主力模式）** | 对标 `03_layered_roadmap.png`：顶栏主标题 + 双侧立式导航条 + 5 层异构视觉节奏（背景白卡 → 暖琥珀痛点 → 填色块箭头流程 → 深色过渡横幅 → 三列虚线 Hero 含 1 橙色核心列 → 双宽展望卡） | **`1000–1160px`** | **学位论文技术路线图、课题总体方案（首选）** |

---

### 1.4 原生 draw.io XML 布局硬性规则

1. **论文总标题置顶**：整图最上方为深色主标题横幅（`height=54–62px`，`fontSize=20–22px` 粗体白字），与下方各层严格同宽居中对齐。
2. **正立竖排文字铁律（跨端零翻车，自动化硬检 `drawio-bad-vertical`）**：
   - **严禁对含中文节点使用 `horizontal=0;` 或 `rotation=-90;` / `rotation=90;`**——在 draw.io 中这会让中文**横躺倒立、自下而上**，`figtool.py drawio-check` 会直接报 `ERROR:drawio-bad-vertical` 拦截！
   - **唯一跨端稳妥的正立从上到下写法**：使用 `html=1;whiteSpace=wrap;align=center;verticalAlign=middle;` 并在 `value` 中逐字 `<br>`（XML 中转义为 `&lt;br&gt;`）：
     ```xml
     <mxCell id="nav_l1" value="研&lt;br&gt;究&lt;br&gt;背&lt;br&gt;景"
       style="rounded=1;arcSize=24;whiteSpace=wrap;html=1;align=center;verticalAlign=middle;fillColor=#1565C0;strokeColor=#0D47A1;strokeWidth=1;fontColor=#FFFFFF;fontSize=15;fontStyle=1;shadow=0;"
       vertex="1" parent="1">
       <mxGeometry x="28" y="106" width="38" height="114" as="geometry"/>
     </mxCell>
     ```
3. **严格居中与同行等 `y` / 等高对齐**：
   - 所有主干层级共享完全相同的 `x` 与 `width`（例如 `x="84" width="892"`），与顶部标题横幅对齐；左右立式导航条对称置于两侧（例如左侧 `x="28" width="38"`，右侧 `x="994" width="38"`），且与对应层容器严格等 `y`、等高（或垂直居中对齐）。
   - 同一行的所有卡片 `y` 与 `height` 严格一致，水平连接箭头绝对水平。
4. **呼吸感间距分级**：
   - **纯竖直单箭头层间净空**：**`24–32px`**（短而利落的居中 `↓` 箭头，紧致不松散，对标 `03_layered_roadmap.png`）；
   - **含水平文字标签或扇出折线的层间净空**：**`56–72px`**，保证折线 waypoint 与文字标签不碰上下边框；
   - **容器内边距与卡片间隙**：分组框内边距 `14–18px`、同行卡片间隙 `16–20px`、Hero 栏内子卡片纵向间隙 `10–12px`。
5. **关键词与标签归位**：
   - 绝不在画布空白处零散漂浮无归属小字碎片。
   - 关键技术栈可采用两种整洁形式之一：（a）锚定在 Hero 栏底部的单行居中技术关键词（`fontSize=12.5–13px`，如 `RTK · 5G-A ISAC · 多普勒雷达`，对标 `03_layered_roadmap.png`）；（b）作为卡片子 cell（`parent="<card_id>"`、`fontSize ≥ 12px`）内嵌于卡片底部。
6. **原生形状与渐变写法**：
   - 流程块箭头优先用原生 `shape=mxgraph.arrows2.arrow;dy=0.45;dx=14;notch=0;`；3D 数据库用原生 `shape=cylinder3;size=14;`。
   - 原生渐变写法（切勿写 CSS `linear-gradient`）：`fillColor=#0D47A1;gradientColor=#1976D2;gradientDirection=south;`。

---

### 1.5 原生 XML 骨架与出版级 style 速查（默认方案 A，`shadow="0"`）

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
        <!-- Layer 1: 背景分组容器（所有 *_bg 最先定义，嵌套外框先于内框） -->
        <!-- Layer 2: 所有连线 edge（位于背景之上、前景卡片之下） -->
        <!-- Layer 3: 前景标题横幅、左右竖排导航条、内容卡片、块箭头、关键词 -->
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
```

| 元素 | 推荐原生 XML `style`（默认方案 A，字号 `≥ 12.5px`，无阴影） |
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
| 实心块流程箭头 | `shape=mxgraph.arrows2.arrow;dy=0.45;dx=14;notch=0;whiteSpace=wrap;html=1;fillColor=#3B82F6;strokeColor=none;shadow=0;` |
| 主干居中竖直短箭头 | `edgeStyle=none;rounded=0;html=1;exitX=0.5;exitY=1;entryX=0.5;entryY=0;sourcePerimeterSpacing=2;targetPerimeterSpacing=2;strokeColor=#1565C0;strokeWidth=2.4;endArrow=classic;endFill=1;endSize=8;` |

---

### 1.6 连线路由与三层 Z-order 铁律

1. **三层 Z-order（最常见翻车点）**：XML 中 `<mxCell>` 的出现顺序决定前后层级（后定义的盖在先定义的上面），必须严格遵守 **背景 < 连线 < 前景**：
   - **第一层（最先）**：所有背景/分组容器（`*_bg`，外层容器先于内层容器）；
   - **第二层（中间）**：所有 `edge="1"` 连线；
   - **第三层（最后）**：所有前景标题横幅、左右侧栏、内容卡片、块箭头、子胶囊及关键词。
2. **显式出入点与“能直就直”**：
   - 垂直居中对齐的相邻层直接用 `edgeStyle=none;exitX=0.5;exitY=1;entryX=0.5;entryY=0;`，杜绝多余折弯；
   - 同行流程串联优先用粗实心块箭头（`shape=mxgraph.arrows2.arrow`）或绝对水平直线（`exitX=1;exitY=0.5;entryX=0;entryY=0.5;`）。
3. **绝不穿框、绝不穿字**：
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

**高质量渲染机制（严禁使用粗糙 PIL 位图冒充预览）**：
- `--render <out.png>` 将 `.drawio` XML（所有圆角矩形、虚线框、原生渐变、箭头/块箭头/圆柱体、HTML `<br>`/`<b>`/`<span>` 富文本）精确编译为独立 **HTML + SVG**，调用本机无头 Edge/Chrome（`--headless=new --force-device-scale-factor=2`）以系统原生无衬线字体（PingFang SC / Source Han Sans SC / Microsoft YaHei / Helvetica Neue）与 2× 抗锯齿矢量输出高清 PNG；
- 若本机安装了 `drawio` 桌面 CLI 也可直接矢量导出（`drawio -x -f png -s 2 -o out.png input.drawio` 或转 PDF）；若浏览器与 `drawio` CLI 均未安装，工具会友好提示用户拖入 [app.diagrams.net](https://app.diagrams.net) 预览导出。

> 交付前务必达到 **`[PASS] ... | hard=0 cand=0 warn=0`**，并用 `read_file` 亲眼审查生成的 `<out.png>`！

---

### 1.8 异常导向 5 镜头视觉审查与交付前自检清单

打开 `--render` 导出的高清 PNG，对照 `03_layered_roadmap.png` / `04_sidebar_center.png` 的出版级质感执行 **5 镜头目检**（只列缺陷并精准修补）：

1. **第一印象与节奏感**：是否一眼读出“顶栏总题 → 层次递进 → Hero 核心亮点 → 结论收尾”的韵律？各层视觉形态是否有变化（非 4 行机械复刻）？核心创新列是否清晰跳脱？
2. **字号比例与饱满度**：缩小到论文页面宽度时所有文字是否清晰醒目？卡片内容是否贴合（65–80% 填满，无大块空洞白底）？画布宽度是否克制在 `1000–1280px`？
3. **对齐、连线与零穿框**：顶栏/各层容器/左右导航条是否严格对称对齐？居中竖直箭头与水平块箭头是否笔直无歪斜？所有元素零重叠、零被背景遮挡？
4. **中文正立竖排与零溢出**：左右导航条中文是否正立居中从上到下？卡片内所有中英文混排是否换行舒适、零裁切溢出？
5. **配色克制与原生可编辑**：是否严格遵守单一配色方案 + `shadow="0"`？所有模块均为原生 `mxCell`（打开 `app.diagrams.net` 可逐个拖拽微调）？

**draw.io 交付前自检清单**：
- [ ] `python <SKILL_DIR>/scripts/figtool.py drawio-check <file.drawio> --render <out.png>` 返回 **`[PASS] ... | hard=0 cand=0 warn=0`**
- [ ] 画布宽度 `1000–1160px`（竖版）或 `1160–1280px`（横版），全图最小字号 `≥ 12px` 且 `fontSize / canvas_width ≥ 0.0095`
- [ ] 具备反单调视觉节奏（如白卡 → 暖琥珀痛点 → 填色块箭头流程 → 深色过渡横幅 → 三列虚线 Hero 含 1 橙色核心列 → 双宽总结卡）
- [ ] 卡片高度紧贴文字（65–80% 内容饱满度，无空洞大盒）
- [ ] 左右立式导航条采用 `html=1;` + 逐字 `<br>` 正立排版（零 `horizontal=0` / `rotation=-90`）
- [ ] 默认 `shadow="0"`，单一配色方案，三层 Z-order 严格为 背景 < 连线 < 前景
- [ ] 已用 `read_file` 亲眼复核 `--render` 生成的 2× 高 DPI PNG 预览图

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
