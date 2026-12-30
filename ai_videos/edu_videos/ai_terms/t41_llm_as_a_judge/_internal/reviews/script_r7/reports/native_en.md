# English native-ear blind review · script r7

审查范围：仅依据 `materials/lines_en.md`，逐句检查自然度、书面翻译腔、指代、普通观众可理解性与口播节奏，并复查前轮的术语、计数过渡和实操建议问题。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l01 | en | 记录 | “from start to finish” 没有明确对应哪段过程；这里直接说两次判断中答案不变更自然。 | One question from the official MT-Bench records asks about business etiquette in Japan. The two answers themselves never change. |
| l02 | en | 记录 | “answer one” 与 “one” 连续重复，虽能听懂，但口播略显笨拙。 | First, GPT-4 sees answer one, then answer two. It chooses the first one it sees. |
| l10 | en | 建议 | “slots” 和 “map each winner back” 都偏技术行话；普通观众需要直接听到“位置标签”和“找出获胜答案来自哪个模型”。 | A and B are just position labels, not fixed model identities. Before comparing verdicts, check which model actually produced each winning answer. |
| l14 | en | 记录 | “A tie becoming a win” 是偏书面的名词化结构；改成条件句更符合自然口播。 | If a tie becomes a win, that counts as a conflict. If both judgments are ties, the result is consistent. |
| l15 | en | 建议 | “call 84.4 percent accuracy” 搭配不地道，听感像逐字翻译；应明确说不能把这个比例当作准确率。 | But the conflict rate is not an error rate, and consistency does not mean accuracy. These records don’t tell us which answers people preferred, or which answers were actually right. So we can’t treat that 84.4 percent as an accuracy score. |
| l18 | en | 建议 | “We don’t know why” 没有直接说出“为什么”所指何事；随后接两个 “whether”，并列结构不齐，听觉上需要回找前文。 | That 54.6 percent is just how often the judge picked the first answer. It is not a measure of answer quality or accuracy. We don’t know what caused the gap, whether it could be due to chance, or whether other models would show the same pattern. |
| l23 | en | 必改 | “Hold out real cases during development” 仍是未解释的机器学习行话；字面上也容易被听成“在开发过程中暂时保留”，没有清楚表达这些案例不能参与开发。 | Customer-service replies may have no single right answer. Keep some real cases out of development, and have people check whether the judge wrongly approved or rejected them. For math, check the reference answers. For code, run tests. |
| l24 | en | 建议 | “questions or data start looking different” 太含糊：不同于此前的什么，听众只能自行推断；多个 “or” 也让长句不够利落。 | Repeat the audit whenever you change the model, prompt, or scoring rules. Run it again if the types of questions or the mix of data changes. Don’t reuse the old audit results. |

## 最别扭的 5 句（按程度排序）

1. **l23**：“Hold out” 对非专业观众不友好，且没有清楚说明保留案例与开发的关系。
2. **l18**：“why” 的指代与后续并列结构不齐，仍是明显书面句。
3. **l10**：“slots” 和 “map … back” 连续使用技术隐喻，增加理解负担。
4. **l24**：“start looking different” 缺少明确比较对象，口播意思不够落地。
5. **l15**：“call 84.4 percent accuracy” 不是自然的地道搭配。

## 最重要的 3 条

1. **l23**：用 “Keep some real cases out of development” 直接说明案例不得参与开发，避免核心实操建议被术语挡住。
2. **l18**：明确“不知道差距由什么造成”，让三个未知项自然并列。
3. **l10**：把位置标签与真实模型身份的关系说成日常英语，确保观众能跟上后续统计。

## 做得好的、别改掉的

1. **l05**：先展开 “LLM stands for large language model”，再定义 LLM-as-a-Judge；前轮的术语入口问题已解决。
2. **l16**：直接从单次判断计数切入，并用 “A tie has no winner” 解释排除平局；前轮绕口的重复已消除。
3. **l25–l26**：结尾简洁自然，“when the answers trade places” 很口语，行动顺序也清楚。

## 已检查且无其他问题的证据

已逐句检查 **l01–l26**。除表内句子外，**l03–l09、l11–l13、l16–l17、l19–l22、l25–l26** 的自然度、指代和口播节奏均可接受，建议保留。全片未发现绕口令式音群；数字均能按正常英语读法顺畅播读。v1 “Four things.” 那种过度切碎的 agenda 句没有复现。l22 现已明确先处理 “that pair”，再禁止自动批准，指代比前轮清楚。
