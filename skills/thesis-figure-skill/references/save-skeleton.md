# 沉淀入库通道（将已有 `.tex` 存为新骨架）

> **何时加载**：仅当用户明确要求“把这张 `.tex` 存进模板库 / 入库为新骨架”时加载。下文 `<SKILL_DIR>` 指 `SKILL.md` 所在目录。

## 流程

1. **编译与硬检**：对用户提供的 `.tex` 执行 `python <SKILL_DIR>/scripts/figtool.py build <file.tex>`，要求 **`hard=0`**，并亲眼检查生成的 PNG 无明显排版/审美硬伤；有问题先请用户修复。
   - **状态判定口径（跨平台必读）**：Windows PowerShell 会将所有非零退出码折叠为 `1`，因此一律以输出首行状态标签（`[PASS]` / `[WARN]` / `[CHECK_CANDIDATES]` / `[FAIL]`）及 `hard=0`（或 `--json`）为准，切勿仅凭退出码判断通过与否。
   - **`CHECK_CANDIDATES` 允许入库条件**：含嵌入式微图（雷达图、多系列折线+阴影带、等高线等）的图通常会输出 `[CHECK_CANDIDATES]`（`hard=0`，退出码 `1`），`WARN` 与良性 `CAND` 均不视为失败——只要 `hard=0` 且亲眼复核 PNG 确认所有候选均属良性微图误报、无真实重叠/穿线/审美硬伤，即可放行入库。
2. **结构指纹比对**：与 `<SKILL_DIR>/references/tikz-snippets/example-skeleton-*.tex` 现有骨架（A–G）比对分区拓扑与视觉结构：
   - **>90% 雷同**：提示用户直接复用已有骨架 X；若坚持入库，命名为 `example-skeleton-{X}-variant-{topic}.tex`（不占新字母）。
   - **50%–90% 相似**：询问用户合并为变体还是作为新骨架。
   - **<50%（新拓扑）**：取下一个空闲字母（H–Z），询问简短 kebab-case 主题名，命名为 `example-skeleton-{letter}-{topic}.tex`。
3. **按构造与字体标准化**：确认新骨架头部使用 `references/tikz-template.tex` 的跨平台无衬线字体栈、原味经典 draw.io 色板、canonical 箭头样式、`bending` 库与默认 `border=18pt`（或按需 `18–20pt`），可见标题中不残留 `(Hero)` 等元术语；**用以下标准骨架注释头替换原图顶部的 4 行图契约**：
   ```latex
   % =====================================================================
   % Skeleton <Letter> — <中文/英文版面名称>
   % =====================================================================
   % LAYOUT MODEL (By-Construction):
   %   <按区/按行简述宏观拓扑与关键反馈闭环>
   %
   % WHEN TO USE: <适用论文类型、结构特征与典型任务>
   % CONSTRAINTS:
   % - 全量替换节点名称、公式、指标数值与数据集标注，防旧骨架拓扑绑架。
   % - 跨区连线严格正交，单段直线不加 rounded corners；外侧回环距 zone >= 1.0cm。
   % - 所有中文标签保持水平，不加 drop shadow，不泄露 (Hero) 等元术语。
   % - <补充该版面特有的防坑提示>
   % =====================================================================
   ```
4. **入库、预览、索引同步与回归验证**：
   - 写入 `<SKILL_DIR>/references/tikz-snippets/example-skeleton-*.tex`。
   - 用 `python <SKILL_DIR>/scripts/figtool.py build <path> --dpi 120 --clean -o <SKILL_DIR>/references/tikz-snippets/previews/<stem>.png` 生成轻量预览图并自动清理同目录临时 `.pdf`/`.aux`/`.log`（含微图骨架触发 `CHECK_CANDIDATES` 返回退出码 `1` 时 `--clean` 依然会完整清理，只要 `hard=0` 即正常）。
   - 在 `<SKILL_DIR>/references/tikz-snippets/README.md` 骨架表格末尾追加一行，并同步更新该文档及 `<SKILL_DIR>/SKILL.md`（Step 1 表格与按需加载索引）中的骨架字母范围与总数（如 `A–G` / `7 套` → `A–H` / `8 套`）。
   - 提醒用户按需补充 `CONSTRAINTS` 中该版面特有的防坑提示，并运行维护者回归测试确认零回归：
     ```bash
     python <SKILL_DIR>/references/eval/runner.py
     ```
