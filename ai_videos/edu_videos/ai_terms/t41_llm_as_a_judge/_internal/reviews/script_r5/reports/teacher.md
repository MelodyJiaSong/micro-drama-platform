# 好老师独立审稿：ai_terms / t41_llm_as_a_judge / script r5

## 问题表

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l05 | en | 建议 | 用未解释的 **rubric** 定义 LLM-as-a-Judge，对普通观众是“用术语解释术语”；同段还有 MT-Bench 等名称，理解负担偏高。 | 英文替换为：**LLM-as-a-Judge means asking a language model to score answers, choose a winner, or write feedback, using the question and a set of scoring rules.** |
| l08 | 双语 | 建议 | “1,500 records / 一千五百组记录”首次出现时容易被当成 1,500 次评判，实际是每个顺序各一次、共 3,000 次评判。英文的 **prompt template、first turn、model matchups** 连续出现，也不够口语。计数单位直到 l12、l17 才完全澄清。 | 中文替换为：**评分要求保持不变，只看每道题里各模型的第一次回答。五十道题，每道三十组回答配对，共一千五百组；每组按两种顺序各评一次，所以总共是三千次评判。** 英文替换为：**We’ll keep the same judging instructions and use only each model’s first answer. Each of the 50 questions has 30 answer pairs, so there are 1,500 pairs. Each pair is judged in both orders, giving 3,000 judgments in all.** |
| l18 | 双语 | 必改 | 这里只解释了位置效应不能推出原因、显著性或其他模型，却没有明确说 **54.6% 的首位选择率不是答案正确率**。l15 区分的是冲突率、一致率与正确率，不能替代 g2 要求的这一层区分；观众仍可能把“选前面的比例”理解成回答质量或判对比例。 | 中文替换为：**从这个结果看，模型的选择可能跟位置有关。但百分之五十四点六只说明它多少次选了排在前面的回答，不代表这些回答有多好，更不是判对的比例。为什么会这样、是否只是碰巧、其他模型是否也这样，都还不能确定。** 英文替换为：**This suggests that position may affect the judge’s choices. But 54.6 percent only tells us how often it picked the first answer, not how good that answer was or how often the judge was right. We still don’t know why this happens, whether chance explains the gap, or whether other models behave the same way.** |
| l23 | 双语 | 建议 | 全片真正展开的只有 MT-Bench 一个例子。这里虽列出人工检查、数学和代码，却没有把两个完整例子并排比较，观众不容易迁移到“换序检查相同，正确性检查因任务而异”。 | 中文替换为：**换序检查对哪种任务都一样，检查判得对不对却要分情况。比如客服回答没有唯一标准答案，就留一批没参与调试的题，请人检查有没有错放、错拦；数学题能核对答案，代码能跑测试，就再用这些办法核对。两种任务都不能只信模型裁判。** 英文替换为：**Swapping the order is useful for every task, but checking correctness depends on the task. Customer-service replies may have no single right answer, so have people review cases kept out of development for bad approvals and rejections. For math, check reference answers; for code, run tests. In every case, the model judge needs an independent check.** |
| l26 | en | 必改 | 英文结尾只让观众再跑两种顺序，漏掉中文的“先看稳不稳定，再另外检查判得对不对”。这会让英文版最后留下的行动建议像是“双顺序通过就足够”，削弱全片最重要的“稳定性与正确性要分开验证”。 | 英文替换为：**If you already evaluate answers this way, run each pair in both orders today. First check whether the two verdicts agree; then independently check whether the judge is actually right.** |
| 全片 | 双语 | 记录 | “先画面后名字”只能核对文本顺序：l01–l04 先给换序改判的实例，l05 才命名 LLM-as-a-Judge，顺序合适；但所给材料没有分镜或成片，实际画面是否同步 **存疑**。 | 无需改稿；核片时确认 l01–l04 先呈现两份不变答案及换序结果，再出现术语卡，且标签贴近对应的答案位置与固定模型身份。 |

## 最重要的 3 条

1. **l18：必须直说首位选择率不是正确率。** 这是 learning.json 的 g2 和 q2 直接要求，目前只写了“一致率不是正确率”，支撑没有闭合。
2. **l26：英文结尾必须补回独立正确性检查。** 否则英文版最后一句容易把双顺序审计简化成全部验证。
3. **l23：把任务清单改成两个例子的显式比较。** 保留同一个双顺序心智模型，同时展示客服开放回答与数学／代码任务为什么需要不同的正确性检查。

## 做得好的、别改掉的

1. **贯穿实例应保留。** l01–l04 的换序改判对应“答案内容不变、展示位置改变”；l10 把甲乙位置映射回固定模型身份；l12–l18 分别支撑冲突率与首位选择率。l15、l18 又明确给出边界：没有人工结论、不知道原因、不能排除碰巧、不能外推其他模型。全片没有另外使用类比，因此不存在类比失效边界漏讲的问题。
2. **认知提升和误解驳斥有效。** l09 用“只有位置改变”解释为什么换序能隔离展示顺序；l15 用“没有人工结论或客观答案”解释冲突率为何不是错误率；l19 用“两次都选错”解释稳定为何仍不等于正确。这已经给了观众“先查稳定，再独立查正确”的方法，不只是定义。
3. **启发与多数学习目标支撑清楚。** l25 的“换个顺序，它还这么判吗？”值得保留；g1 有 l08–l14、l20–l22 的身份映射、分母、平局和报错处理，g3 有 l20–l24 的双顺序、原始结果留痕、人工升级和变更后重审。l05 的“裁判”名字可能带来权威感，l06 随即点破，处理得当。未使用“学习即压缩”等额外视角，也没有相关过度引申。
