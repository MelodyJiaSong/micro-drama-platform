---
worker_id: teach304
stage: panel_final
role: validator
level: teacher
work_unit_id: t41_llm_as_a_judge
status: complete
blockers: []
confidence: high
---

# 教学终审

通过，无必改。审查对象为 `panel/lines.md`，SHA-256 为 `5AAEAA0CB5014EDC1735199ED6DB2679602833673E007FECA56187EB9F7FB5E5`。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l18 | 双语 | 建议 | l17 从旧错例起步，若再明确留出的测试样本好坏都要有，观众更容易照做。 | 中「另找一批没拿来改标准的通报，好坏都要有。人和模型各自判。人判错的，模型放过了几条？人判好的，模型误拦了几条？」英 “Test on fresh drafts, good and bad. Have people and the model grade them independently. How many bad drafts slipped through? How many good ones got blocked?” |

## 最重要的 3 条

1. l10 用「一定得退回去吗」追问处置权，英文末句同样说明是否退回由程序决定。评分标准、单次 FAIL、下一步动作三者分明，g1 和 q2 均有支撑。
2. l14–l16 的甲乙顺序与选择对应正确。l15 的前后两次都指换序评同一对，l16 讲清判得一致仍需另核正确性，一次翻转不足以下定论。人工复核给 q4 可操作的答案。
3. l17 用旧错例和同事分歧修订规则，l18 另取新例独立判断，清楚区分了制定标准和检验标准。

## 做得好的、别改掉的

1. 留事故通报。l01–l06 先有工程场景，再命名「裁判」，以八分追问到底评了什么。l07–l09 明确规则，比较时间先后和因果断言，再回原稿逐字复核，支撑 g2 和 q1 的证据迁移。l10 点破裁判权限边界。
2. 留假裁判与换序对照。l11–l13 的假裁判只模拟恒定输出，九成一致却漏掉全部十条坏稿，反驳只看总体比例的误解。换序看另一个维度，即同一对内容能否保持判断。g3 和 q3 的漏判分母明确。
3. 留 l19–l20 的分工和重判。术语没有密集堆叠，最后请观众依开头的同一条规则检验修订稿。全二十句未见新增误导。此结论限讲稿，未做人群实测或画面同步检查。
