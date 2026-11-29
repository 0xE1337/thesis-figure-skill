# 三栏映射 / 转换架构图专项规则

> **何时加载**：用户提及“三栏”“映射”“转换”“适配”“源→中枢→目标”“数据要素流通”“跨系统网关”或文案描述左—中—右三域数据流转与闭环反馈时加载。

三栏映射图用于展示信息从**左侧供给/源域**经**中栏核心处理/适配/可信中枢**流向**右侧消费/目标/审计域**的完整端到端架构，广泛适用于机密计算与隐私流通、API 网关与协议转换、跨域数据集成、边缘-云-端协同等论文章节。

> **工程基线**：本页所有样式（`base_box`、`hero_box`、`formula_box`、`blue_node`、`green_node`、`teal_node`、`red_node`、`zone_box`、`zone_pill`、`arrow`、`arrow short`、`residual`、`fan_trunk`、`fan_stub`、`tag`）与配色令牌（`aca*`、`ink*`）均直接继承自 [`tikz-template.tex`](tikz-template.tex)，严格遵守 [`tikz-engineering.md`](tikz-engineering.md) 按构造布局铁律。

---

## 1. 按构造三栏骨架（严禁硬编码 `x=0/7/14` 或 `aBot (0,-9.0)`）

旧版手写三栏绝对坐标（如写死 `x=0/7/14`、`y=-1.8..-7.2`、`(aBot) at (0,-9.0)`）一旦遇上中栏展开子模块或数学公式就会立刻截断溢出。正确做法是**以中栏视觉重心（Hero）为唯一原点按构造展开，再由 `calc` 精确推导左右两栏与等高分区**：

1. **先建中栏核心（唯一原点 `(0,0)`）**：
   - 将中栏最顶部标题或首模块锚定在 `(0,0)`，其余子模块（含 `formula_box`、约束条等）一律用 `below=\centerGapY of ...` 垂直堆叠，并在 `midground` 层用 `fit` 包成中栏核心容器（如 `core_box`）。
   - 节奏常量集中写在顶部（如 `\sideW`、`\centerW`、`\colCorridor`、`\botRailDrop`），改一处全局自动重排。
2. **由中栏高度反推左右对称栏（精确等高、零手算 `y`）**：
   - 令左栏顶卡（`L1`）顶边与 `core_box.north` 齐平、底卡（`L4`）底边与 `core_box.south` 齐平；中间卡通过 `calc` 分点插值（`($(L1.center)!0.3333!(L4.center)$)` 与 `0.6667`），天然实现等间距且总高与中栏严格齐平。
   - 右栏各卡直接用正交投影坐标 `at (L1 -| R_x_ref)` 锁定与左栏逐行严格水平对齐：
   ```latex
   % 1. 中栏核心已通过 fit 生成 (core_box)
   \coordinate (L_top_ref) at ($(core_box.north west)+(-\colCorridor, 0)$);
   \coordinate (L_bot_ref) at ($(core_box.south west)+(-\colCorridor, 0)$);
   \node[blue_node, anchor=north east, text width=\sideW, align=center] (L1) at (L_top_ref) {...};
   \node[teal_node, anchor=south east, text width=\sideW, align=center] (L4) at (L_bot_ref) {...};
   \node[blue_node, anchor=center, text width=\sideW, align=center] (L2) at ($(L1.center)!0.3333!(L4.center)$) {...};
   \node[blue_node, anchor=center, text width=\sideW, align=center] (L3) at ($(L1.center)!0.6667!(L4.center)$) {...};

   % 2. 右栏与左栏逐行精确水平对齐
   \coordinate (R_x_ref) at ($(core_box.east)+(\colCorridor, 0)$);
   \node[green_node, anchor=west, text width=\sideW, align=center] (R1) at (L1 -| R_x_ref) {...};
   % R2..R4 同理使用 (L2 -| R_x_ref) .. (L4 -| R_x_ref)
   ```
3. **三栏 `zone_box` 按构造等高（零写死高度）**：
   - 在 `background` 层先放一个零边距辅助 `fit` 框 `(all_inner)` 框住三栏全部主元素，再从 `(all_inner.north)` 向上预留标题胶囊净空（如 `+0.72cm`）、从 `(all_inner.south)` 向下留底边距，最后把 `(zone_top -| L1)` / `(zone_bot -| L1)` 并入三栏各自的 `fit`：
   ```latex
   \begin{pgfonlayer}{background}
     \node[inner sep=0pt, fit=(L1)(L4)(core_box)(R1)(R4)] (all_inner) {};
     \coordinate (zone_top) at ($(all_inner.north)+(0, 0.72cm)$);
     \coordinate (zone_bot) at ($(all_inner.south)+(0, -0.10cm)$);

     \node[zone_box, fill=acaBlueBg, draw=acaBlueLine, densely dashed,
           fit=(L1)(L2)(L3)(L4)(zone_top -| L1)(zone_bot -| L1)] (zoneL) {};
     \node[zone_box, fill=acaPurpleBg!55!white, draw=acaPurpleLine, densely dashed,
           fit=(core_box)(zone_top -| core_box)(zone_bot -| core_box)] (zoneC) {};
     \node[zone_box, fill=acaGreenBg, draw=acaGreenLine, densely dashed,
           fit=(R1)(R2)(R3)(R4)(zone_top -| R1)(zone_bot -| R1)] (zoneR) {};
   \end{pgfonlayer}
   ```
4. **卡片内聚说明（禁止框外悬空下方文字）**：
   - 严禁在节点正下方 `0.65–0.7cm` 放悬空独立标注节点（易被竖向连线刺穿且违背 `tikz-engineering.md` §2）。
   - 所有子说明、协议摘要或输出符号一律**写进卡片内部第二/三行**（`{\small\bfseries 标题}\\[2.5pt]{\footnotesize\color{inkSub} 说明}`），彩色小字须加深（如 `acaBlueLine!60!black`）。
5. **可选栏间辅助模块**：
   - 仅当论文语义确实包含独立中间件（如缓冲队列、策略网关、状态缓存）时才放置在栏间走廊，优先左右对称或收纳入对应域内，避免单侧堆砌挤压跨栏走廊。

---

## 2. 跨栏零交叉正交总线与走廊标签（`fan_trunk` + `fan_stub`）

三栏图最常见的视觉结构是 **多对一汇聚（左栏 N→1 中栏）** 与 **一对多扇出（中栏 1→N 右栏）**。禁止从多个源节点直接拉斜线或彼此交叉的 L 线，统一使用 `tikz-template.tex` 的 **`fan_trunk` + `fan_stub`** 构成零交叉正交总线：

1. **栏间走廊宽度**：相邻外框之间留 **`\colCorridor ≈ 2.4–2.8cm`** 洁净白廊，足够容纳竖向汇流/扇出总线与多行跨栏标签。
2. **总线偏置 + 纯白区居中标签（彻底消除撞框/撞线冲突）**：
   - **左→中汇聚总线**：将竖向总轨 `busL_x` 置于左走廊 **20% 处**（`($(zoneL.east)!0.20!(zoneC.west)$)`），汇合点加实心节点圆点 `circle (1.8pt)` 后拉一条水平 `fan_stub` 直入中栏目标（优先与中栏目标水平齐平实现零台阶直穿）；将跨栏标签放在 `busL_x` 与 `zoneC.west` 之间剩余 **80% 纯白区中点上方**，既不碰 `zoneL.east`/`zoneC.west` 虚线框，也不撞竖轨。
   - **中→右扇出总线（镜像对称）**：将竖向分轨 `busR_x` 置于右走廊 **80% 处**（`($(zoneC.east)!0.80!(zoneR.west)$)`），标签放在 `zoneC.east` 与 `busR_x` 之间纯白区中点上方。
   ```latex
   % 左 -> 中 3->1 零交叉正交汇聚总线
   \coordinate (busL_x) at ($(zoneL.east)!0.20!(zoneC.west)$);
   \foreach \src in {L1, L2, L3} {
     \draw[fan_trunk, color=acaBlueLine!60!black] (\src.east) -- (busL_x |- \src.east);
   }
   \draw[fan_trunk, color=acaBlueLine!60!black] (busL_x |- L1.east) -- (busL_x |- L3.east);
   \fill[acaBlueLine!60!black] (busL_x |- L2.east) circle (1.8pt);
   \draw[fan_stub, color=acaBlueLine!60!black] (busL_x |- L2.east) -- (C2.west |- L2.east);

   % 标签置于纯白走廊中点上方，避开双侧虚线框与竖轨
   \coordinate (lblL_pos) at ($(busL_x |- L2.east)!0.50!(zoneC.west |- L2.east)$);
   \node[tag, text=acaBlueLine!60!black, align=center, anchor=south]
     at ($(lblL_pos)+(0, 0.12cm)$) {加密资产包\\$C_1 \!\sim\! C_3$};
   ```
3. **非对齐次级通路（如旁路存证 / 异常分流）**：
   - 出口锚点与主扇出在 `y` 方向错开（如 `C3_out` 与 `C3_aud` 上下分离），拐点 `x` 选在走廊另一侧（如 `22%` 处避开 `80%` 主扇出总线），使用 **`rounded corners=5pt`** 正交三段路由 `(src) -- (drop_x |- src) -- (drop_x |- tgt.west) -- (tgt.west)`，确保全程零交叉、不穿框（单段直线 `--` **严禁**加 `rounded corners`）。
4. **栏内侧收集/分发细轨**：
   - 左栏策略下发或右栏回执收集可在对应 `zone` 外缘内侧留 `0.35cm` 独立细轨（`L_rail_x` / `R_rail_x` 并入该栏 `fit`），使用 `fan_trunk` + `arrow short`（`shorten <=0pt`）整齐串联，不占用栏间主走廊。

---

## 3. 闭环反馈、审计回写与回滚通路

当架构包含右→左或右→中/左的闭环回写、审计存证或异常回滚时：

- **严禁穿越中栏或分区内部**：一律走三栏下方的**外侧独立水平通道**（距底边 `zone.south` 至少 **`\botRailDrop ≥ 1.0cm`**）。
- **长距离 U 型回环分段绘制**：当跨三栏回流总长 `> 10cm` 时，按 `tikz-engineering.md` §2 拆成“无箭头主干折线 + 节点分叉圆点 + 带箭头短终点段（`residual`）”，避免单条超长 `rounded corners` 畸变。
- **双轨错位**：若同时存在正常回调/审计闭环（青/蓝虚线 `residual`）与异常回滚（`acaRedLine!80!black, densely dashed`），两条水平轨道纵向错开 **`≥ 0.9–1.0cm`**，各自入口锚点不重合。

---

## 4. 按需底部图例（零嵌套 `tikzpicture`）

- **按需原则**：仅当全图存在 **≥ 3 种不同语义连线**（如输入流 / 中枢内部流 / 分发输出 / 审计闭环）时，在底部回流轨道下方放置紧凑单行图例；若全图只有单一正向数据流，通过“删除测试”省去图例。
- **按构造写法**：统一使用 `\matrix[matrix of nodes]` + `acaGreyBg` / `acaGreyLine!65` 浅灰外框，字号 **`≥ \footnotesize`**（严禁 `\scriptsize` 缩印失读，严禁节点内嵌套 `tikzpicture`）：
  ```latex
  \matrix[matrix of nodes, nodes={anchor=center, inner sep=2pt, font=\sffamily\footnotesize},
          column sep=0.22cm, anchor=center] (leg_mat) at ($(rail_C)+(0,-0.78cm)$) {
    \node[minimum width=0.8cm] (lg1a) {}; & \node {输入数据流}; &
    \node[minimum width=0.3cm] {}; &
    \node[minimum width=0.8cm] (lg2a) {}; & \node {核心受控输出}; &
    \node[minimum width=0.3cm] {}; &
    \node[minimum width=0.8cm] (lg3a) {}; & \node {闭环反馈 / 审计}; \\
  };
  \draw[arrow, color=acaBlueLine!60!black]  (lg1a.west) -- (lg1a.east);
  \draw[arrow, color=acaGreenLine!55!black] (lg2a.west) -- (lg2a.east);
  \draw[residual]                           (lg3a.west) -- (lg3a.east);
  \begin{pgfonlayer}{background}
    \node[rectangle, rounded corners=4pt, fill=acaGreyBg, draw=acaGreyLine!65,
          line width=0.75pt, inner xsep=10pt, inner ysep=4.5pt, fit=(leg_mat)] {};
  \end{pgfonlayer}
  ```

---

## 5. 自检清单（三栏映射图专用）

- [ ] 全图无硬编码宏观绝对坐标（仅首锚点在 `(0,0)`），左右栏由中栏高度经 `calc` 推导并逐行水平对齐
- [ ] 三栏 `zone_box` 全部通过 `background` 层 `fit=(all_inner)` 自动等高，顶部 `zone_pill` 不压内卡
- [ ] 卡片补充说明全部内嵌于卡片内部（无悬空下方文字被连线刺穿），彩色文字加深防发灰
- [ ] 跨栏多对一汇聚 / 一对多扇出使用 `fan_trunk` + `fan_stub` 零交叉总线，竖轨偏置 20%/80%，标签居纯白走廊中点无碰撞
- [ ] 所有非对齐折弯使用 `rounded corners=5pt` 纯正交路由（单段直线不加 `rounded corners`），全部使用 `tikz-template.tex` 已定义样式与 `aca*` 令牌
- [ ] 闭环回写/回滚通道距分区外缘 `≥ 1.0cm` 且多轨纵向错开，长 U 型回环已分段共享命名坐标
- [ ] 图例仅在 ≥ 3 种线型时按需添加，使用 `\matrix` + `font=\footnotesize`（无嵌套 `tikzpicture`）
