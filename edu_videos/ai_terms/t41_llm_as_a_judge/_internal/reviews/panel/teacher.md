---
worker_id: teach304
stage: panel
role: validator
level: teacher
work_unit_id: t41_llm_as_a_judge
status: complete
blockers: []
confidence: high
---

# 教学复核

复核通过，必改项已清零。依据为本轮 `panel/lines.md`，SHA-256 为 `676EF27A6E3DA78E209680CD22B4E4471B3288CD6DDB7310700E405F0A88CD08`。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l07 | 双语 | 建议 | 可以先示范一条规则再命名，便于初学者迁移到退款题。 | 中「记录说还在查，通报却说原因已经确认，就判不通过。这就是今天的评分标准，英文叫 rubric。」英 “If the cause is still under investigation and the draft says it’s settled, fail the draft. That rule is our rubric.” |
| l18 | 双语 | 建议 | 前一句从错例起步，这里可明说新样本两类都要有。 | 中「再找一批没拿来改标准的通报，好坏都要有。人和模型各自判。人工否决的，模型漏了几条？人工通过的，模型又误拦了几条？」英 “Test on fresh drafts, good and bad. Have people and the model grade them independently. How many bad drafts slipped through? How many good ones got blocked?” |

## 最重要的 3 条

1. l09 已明确回到开头。l01、l02 原文可直接核对，区别于 l08 改写示范，g2 有完整证据链。
2. l14 先甲乙后乙甲，点明两次选第一对应不同稿件。l16 排除一次翻转就能断定总偏爱第一的误解，给出本项目的人工处置。q4 有依据。
3. l11–l13 先猜总体一致数，再看漏判分母，十除以十使 q3 可迁移。结合换序段，g3 已覆盖。

## 做得好的、别改掉的

1. 留值班通报。l01–l03 先有现场，l04 才给名称。l05–l08 从八分推不出核了哪些事实，转到同一证据下先后与因果的对照。l10 让观众分清标准、判定和处置，讲清「裁判」的权限边界，支撑 g1、q1、q2。
2. 留假裁判和换序研究。前者模拟恒定输出，揭示九成一致也会漏光错例。后者比较相同内容换位置后的选择。l16 明说判得稳定还需另外查对错，两个测试各有边界。
3. 留 l17–l20。用新样本独立核验、用代码查数字、用模型判措辞，最后请观众重判修改稿。逐句未发现新增误导，术语分段且称呼稳定。复核限讲稿，未做真人测试或画面时序检查。
