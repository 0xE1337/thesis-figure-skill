# Eval 回归测试套件（v2）

通过统一工具 [figtool.py](../../scripts/figtool.py) 验证：
1. **全部 7 套黄金骨架（A–G）**：必须 0 `hard_errors` 且 0 `candidate_errors`；
2. **微图零件抽检**（`fixtures/library.txt`）：必须 0 `hard_errors`；
3. **负向安全闸门**：
   - `fixtures/negative/validator/microslope.tex`：微斜线必须触发 `lint` ERROR；
   - `fixtures/negative/validator/cjk-traps.tex`：中文旋转 / `\texttt` 中文 / 手写 `Stealth[scale=]` / 单段直线 `rounded corners` 必须触发 `lint` ERROR；
   - `fixtures/negative/overlap/overlapping-nodes.tex` & `node-outside-zone.tex`：重叠与子框超区必须触发 `build` ERROR。

## 运行方式

```bash
python skills/thesis-figure-skill/references/eval/runner.py
# 顺带刷新所有骨架预览图：
python skills/thesis-figure-skill/references/eval/runner.py --update-previews
```
