# 沉淀入库通道（将已有 `.tex` 存为新骨架）

> **何时加载**：仅当用户明确要求“把这张 `.tex` 存进模板库 / 入库为新骨架”时加载。

## 流程

1. **编译与硬检**：对用户提供的 `.tex` 执行 `python scripts/figtool.py build <file.tex>`，要求 0 `hard_errors`，亲眼检查生成的 PNG 无明显排版/审美硬伤；有问题先请用户修复。
2. **结构指纹比对**：与 `references/tikz-snippets/example-skeleton-*.tex` 现有骨架（A–G）比对分区拓扑与视觉结构：
   - **>90% 雷同**：提示用户直接复用已有骨架 X；若坚持入库，命名为 `example-skeleton-{X}-variant-{topic}.tex`（不占新字母）。
   - **50%–90% 相似**：询问用户合并为变体还是作为新骨架。
   - **<50%（新拓扑）**：取下一个空闲字母（H–Z），询问简短 kebab-case 主题名，命名为 `example-skeleton-{letter}-{topic}.tex`。
3. **按构造与字体标准化**：确认新骨架头部使用 `references/tikz-template.tex` 的跨平台无衬线字体栈、现代色板、canonical 箭头样式和 `bending` 库，并在顶部补齐简洁注释头（`LAYOUT MODEL`、`WHEN TO USE`、`CONSTRAINTS`）。
4. **入库与预览**：
   - 写入 `references/tikz-snippets/example-skeleton-*.tex`
   - 用 `python scripts/figtool.py build <path> --dpi 160 -o references/tikz-snippets/previews/<stem>.png` 生成预览图
   - 在 `references/tikz-snippets/README.md` 骨架表格末尾追加一行
   - 提醒用户按需补充 `CONSTRAINTS` 中该版面特有的防坑提示。
