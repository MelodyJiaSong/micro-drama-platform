# English native-ear blind review · script r8

审查范围：仅依据 `materials/lines_en.md`，逐句检查自然度、书面翻译腔、指代、普通观众可理解性与口播节奏，并复查前轮术语、指代和计数过渡问题。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l01 | en | 记录 | “from start to finish” 没有明确对应哪段过程；直接说答案本身不变更利落。 | One question from an official public dataset asks about business etiquette in Japan. The two answers themselves never change. |
| l02 | en | 记录 | “answer one” 与 “one” 连续重复，意思清楚，但口播略显笨拙。 | First, GPT-4 sees answer one, then answer two. It chooses the first one it sees. |
| l09 | en | 建议 | “Each pair … giving 1,500 pairs” 把单对与全集总数直接连在一起，逻辑和口播都绕；现在时的 “is judged” 后突然接过去时的 “checked” 也略跳。 | Across all 50 questions, that gives us 1,500 answer pairs. Judging each pair in both orders produces 3,000 judgments. We checked every record. The answers are identical both times; only their positions change. |
| l14 | en | 记录 | “A tie becoming a win” 仍偏书面名词化；条件句说出来更自然。 | If a tie becomes a win, that counts as a conflict. If both judgments are ties, the result is consistent. |
| l23 | en | 必改 | “tuning” 是未解释的技术术语，普通观众未必知道它指用数据调整模型；这也让“保留真实对话”的具体做法不够清楚。 | Customer-service replies may have no single right answer. While developing the judge, set aside some real customer conversations. Don’t use them to adjust the judge. Have people check whether it wrongly approved or rejected those replies. For math, check the reference answers. For code, run tests. |
| l24 | en | 建议 | “questions or data start looking different” 太含糊，没有说明是相较于上一轮审计发生变化；多个 “or” 也使句子偏长。 | Repeat the audit whenever you change the model, prompt, or scoring rules. Run it again if the types of questions or the mix of data changes. Don’t reuse the old audit results. |

## 最别扭的 5 句（按程度排序）

1. **l23**：未解释的 “tuning” 挡住关键实操建议。
2. **l24**：“start looking different” 缺少明确比较对象。
3. **l09**：单对答案与全集总数挤在一个因果结构里，计数过渡不够自然。
4. **l02**：“answer one … answer one … one” 重复明显。
5. **l14**：名词化结构仍有书面腔，改为条件句更顺口。

## 最重要的 3 条

1. **l23**：把 “tuning” 改成直接可见的操作——保留对话，不用它们调整 judge。
2. **l24**：明确重新审计的触发条件是问题类型或数据构成发生变化。
3. **l09**：先给答案对总数，再说明两种顺序产生多少条判断，让听众逐步跟上。

## 做得好的、别改掉的

1. **l10**：用 “mark where an answer appears” 和 “which model wrote it” 解释位置与身份，前轮的 “slots / map back” 行话已消除。
2. **l15、l18**：分别改成 “not an accuracy score” 和 “what causes this pattern”，搭配与指代都已自然清楚。
3. **l25–l26**：结尾简洁有行动感，“when the answers trade places” 保持自然口语。

## 已检查且无其他问题的证据

已逐句检查 **l01–l26**。除表内句子外，**l03–l08、l10–l13、l15–l22、l25–l26** 的自然度、指代和口播节奏均可接受，建议保留。全片未发现绕口令式音群；数字均能按正常英语读法顺畅播读。v1 “Four things.” 那种过度切碎的 agenda 句没有复现。l05 的术语展开、l16 的计数过渡及 l22 的处理对象指代均保持清楚。
