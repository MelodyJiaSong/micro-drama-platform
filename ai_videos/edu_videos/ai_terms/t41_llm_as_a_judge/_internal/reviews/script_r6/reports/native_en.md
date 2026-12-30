# English native-ear blind review · script r6

审查范围：仅依据 `materials/lines_en.md`，逐句检查自然度、书面翻译腔、指代、普通观众可理解性与口播节奏。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l01 | en | 记录 | “One real test asked … and offered two answers” 略像书面概括；“from start to finish” 没有明确所指的时间段。 | In one real test, GPT-4 judged two answers about business etiquette in Japan. The answers themselves stayed the same throughout. |
| l02 | en | 记录 | “sees answer A, then answer B” 能懂，但省略结构稍硬；“listed first” 也不如直接说先看到的答案贴合口播。 | First, we show GPT-4 answer A, then answer B. It picks A—the answer it sees first. |
| l05 | en | 必改 | 面向非专业观众却首次直接使用未展开的 “LLM”；定义句也把多个动作和依据压在一句话里，听完可能只记得术语。 | LLM-as-a-Judge means using a large language model—an AI like GPT-4—to score answers, choose a winner, or give feedback based on the question and a set of rules. |
| l14 | en | 记录 | “A tie becoming a win” 是偏书面的名词化结构；两句用条件句说出会更顺口。 | If a tie becomes a win, that counts as a conflict. If both judgments are ties, the result is consistent. |
| l15 | en | 建议 | “include neither human preferences nor objective labels” 有明显论文腔，“objective labels” 对普通观众不够直观；“call the 84.4 percent accuracy” 也不够地道。 | But the conflict rate is not an error rate, and consistency does not mean accuracy. These records don’t include human preferences or objective right answers, so we can’t treat that 84.4 percent as an accuracy score. |
| l16 | en | 建议 | “pairs … judgments … answer pairs … judgments” 连续重复，听起来绕；“Ties don’t pick one” 不自然，且 “one” 的指代不如直接说 “a winner” 清楚。 | Now let’s switch from counting answer pairs to counting individual judgments. Of those judgments, 2,844 have a winner; we’ll leave out the ties. |
| l18 | en | 建议 | “We don’t know why” 单独出现时没有明确说出“为什么”所指何事，听觉上要先回找前面的数字；后面的并列成分也不完全对齐。 | That 54.6 percent is just how often the judge picked the first answer. It is not a measure of answer quality or accuracy. We don’t know what caused the gap, whether it could be due to chance, or whether other models would show the same pattern. |
| l22 | en | 建议 | “the verdicts conflict, something goes wrong, or the output isn’t readable” 把具体与极宽泛的情况并列；两个 “it” 都要听众自行确认是在说 output/result。 | If the two verdicts conflict, the run fails, or either output is unreadable, don’t approve the result automatically. Send it to a human reviewer, or mark it as undecided. |
| l23 | en | 必改 | 首句过长，且 “held out during development” 是机器学习术语；“for bad approvals and rejections” 的修饰关系听时不清楚。随后两个短句又突然加速，整段呼吸和节奏不均。 | For customer-service replies, there may be no single right answer. Ask people to review real cases that were set aside during development, and check for both incorrect approvals and incorrect rejections. For math, compare the answers with reference solutions. For code, run tests. |
| l24 | en | 建议 | 多个 “or” 串成长句，“data distribution” 对普通观众偏术语；拆成两句并换成可听懂的表达更稳。 | Repeat the audit whenever you change the model, prompt, or scoring rules. Do the same if the types of questions or the mix of data changes. Don’t reuse the old audit results. |

## 最别扭的 5 句（按程度排序）

1. **l23**：长句、术语和修饰歧义叠加，最需要重写。
2. **l16**：连续重复计数对象，“Ties don’t pick one” 也不像自然口播。
3. **l18**：“We don’t know why” 指代不够落地，后半句并列不齐。
4. **l24**：多层 “or” 与 “data distribution” 增加即时理解负担。
5. **l22**：宽泛的 “something goes wrong” 和连续的 “it” 让口播指向不够清楚。

## 最重要的 3 条

1. **l23**：拆句并直接解释保留案例及两类错误，避免普通观众在关键实操建议处掉队。
2. **l05**：首次出现时展开 “LLM”，否则核心术语本身缺少面向新观众的入口。
3. **l16**：简化从“答案对”到“单次判断”的过渡，明确排除的是平局。

## 做得好的、别改掉的

1. **l03–l04**：交换位置后结论翻转的冷开场直接、自然，“So the judge needs checking, too” 收束有效。
2. **l17**：两个原始计数与百分比结构平行，口播清楚，也方便听众核对。
3. **l25–l26**：结尾短而有力，“when the answers trade places” 很口语，最后两步的行动顺序也清楚。

## 已检查且无其他问题的证据

已逐句检查 **l01–l26**。除表内句子外，**l03、l04、l06–l13、l17、l19–l21、l25、l26** 的英语自然度、指代和口播节奏均可接受，建议保留。全片未发现绕口令式音群；数字虽多，但均按正常英语数字读法可顺畅播读。v1 “Four things.” 那种过度切碎的 agenda 句在本稿中没有复现。
