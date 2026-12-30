# English native-ear blind review — script r5

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l01 | en | 记录 | 自然；“offered two answers”与“stayed exactly the same”都是清楚的口语。 | 保留原句。 |
| l02 | en | 记录 | 自然；短句有节奏，“the answer listed first”把位置说得清楚。 | 保留原句。 |
| l03 | en | 记录 | 自然；“swap their positions”指代 answers 明确，听觉上也能立刻理解。 | 保留原句。 |
| l04 | en | 记录 | 自然；对比和收束都顺口，“needs checking”符合英语口播。 | 保留原句。 |
| l05 | en | 建议 | 略不自然；句尾“using a question and a rubric”像附加说明，且“rubric”对普通观众偏术语，长串动作也增加了听力负担。 | LLM-as-a-Judge means giving a language model a question and a set of scoring rules, then asking it to score answers, pick a winner, or write feedback. |
| l06 | en | 记录 | 自然；“It”明确指代“a verdict like that”，两个分句长度适合口播。 | 保留原句。 |
| l07 | en | 建议 | 略不自然；“old … judgments saved by MT-Bench”带有直译感，“old”也不如“existing”准确自然。 | We won’t run the models again. We’ll check existing GPT-4 judgments from MT-Bench, where the same answers were tested in both orders. |
| l08 | en | 建议 | 明显不自然；把 prompt、turn、两组数量及 1,500 个 records 压在一个句子里，像书面实验记录。“prompt template”“first turn”“model matchups”连续出现，对普通观众偏术语，一口气说完也较累。 | We used one prompt format and only the first exchange in each conversation. With 50 questions and 30 model pairings, that gives us 1,500 records. Each record tests the same answers in both orders. |
| l09 | en | 记录 | 自然；三句短而有递进，“both times”和“positions”没有听觉歧义。 | 保留原句。 |
| l10 | en | 记录 | 自然；“slots, not model names”直接解决标签误解，“work out”是顺口口语。 | 保留原句。 |
| l11 | en | 记录 | 基本自然；“report all three exclusions”稍像行政措辞，与前半句的口语“quietly drop”语域不完全一致。 | The second run has three errors. We’ll leave those three pairs out of the comparison, and we’ll list every exclusion in our report. |
| l12 | en | 记录 | 自然；数字分三句给出，叙述顺序清楚，容易跟听。 | 保留原句。 |
| l13 | en | 建议 | 略不自然；句尾“or 84.4 percent”像电报式补数，不像完整口播，和此前抓到过的 clipped agenda 属于同类节奏问题。 | The other 1,263 pairs, or 84.4 percent, stay consistent. |
| l14 | en | 记录 | 自然；两个对仗短句容易朗读，“A tie becoming a win”在上下文中没有歧义。 | 保留原句。 |
| l15 | en | 建议 | 略不自然；“conflict is not an error rate”把一种现象和一个比率直接比较，英语里应明确说成“conflict rate”；后一句自然且清楚。 | But the conflict rate is not an error rate, and consistency does not mean accuracy. This dataset doesn’t tell us which answers people preferred or which ones were actually right. |
| l16 | en | 记录 | 自然；“Ties don’t pick one”口语化但意思明确，“one”承接“a winner”。 | 保留原句。 |
| l17 | en | 建议 | 明显不自然；一个长句连续塞入四个大数字和两个百分比，破折号又切断口播节奏，旁白难以换气，观众也难以边听边核对。 | There are 2,844 judgments with a winner. The first answer wins 1,554 times, or 54.6 percent. The second answer wins 1,290 times, or 45.4 percent. These counts are for individual judgments, not answer pairs. |
| l18 | en | 建议 | 略不自然；“tell us why, whether …, or whether …”并列得笨重，“why”单独悬空；“could just be chance”也不如“could just be due to chance”地道。 | So the judge seems to favor whichever answer comes first. But these results don’t explain why. They also don’t tell us whether the gap is just due to chance, or whether other models behave the same way. |
| l19 | en | 记录 | 自然；“choosing wrong twice”简洁、有记忆点，第二句的“them”明确指代 results。 | 保留原句。 |
| l20 | en | 记录 | 自然；指令平行，句长适中，“with the model names attached”在听觉上容易理解。 | 保留原句。 |
| l21 | en | 建议 | 略不自然；“give the totals and what you divided by”像把书面公式说明直译成口语，结尾松散。 | Count how often the verdict flips and how often the first answer wins. Always give the raw counts and explain what each percentage is based on. |
| l22 | en | 建议 | 略不自然；“send that case to a person”能懂，但英语工作流语境里更自然的是“a human reviewer”；其余“Don’t wave it through automatically”很地道，应保留。 | If the verdicts conflict, something goes wrong, or the output isn’t readable, send that case to a human reviewer—or let the system say it can’t decide. Don’t wave it through automatically. |
| l23 | en | 建议 | 明显不自然；“cases the judge hasn’t seen during development”修饰关系含混，听来像“judge 在 development 期间没看见案例”，不易判断是哪些案例；“bad approvals and rejections”也偏压缩。 | Have people review cases the judge didn’t see while you were developing it, so you can catch cases it wrongly approved or rejected. For tasks with a right answer, add reference answers, tests, or automated checkers. |
|  l24 | en | 记录 | 基本自然；“rubric”仍是普通观众可能不熟的术语，与 l05 一样宜统一为“scoring rules”。 | Repeat the audit whenever you change the model, prompt, or scoring rules, or when the data starts looking different. |
| l25 | en | 记录 | 自然；“answers trade places”形象、简洁，是很适合收束的英语口语。 | 保留原句。 |
| l26 | en | 记录 | 自然；行动指令直接，“today”收尾有力度，没有听觉歧义。 | 保留原句。 |

## 最拗口的 5 句（按程度排名）

1. **l17**：数字与百分比最密集，口播换气和听众加工负担最大。
2. **l08**：实验设定、术语和数量压在一个句子里，书面感最强。
3. **l23**：“hasn’t seen during development”的修饰关系含混，需要重组才能自然听懂。
4. **l13**：句尾“or 84.4 percent”明显像补数，不像完整口语。
5. **l18**：“why, whether …, or whether …”并列笨重，听觉解析费力。

## 最重要的 3 条

1. **l17**：拆成四句，每次只交付一组数字；这是全片最需要优先修的口播句。
2. **l08**：把“实验怎么设置”和“得到多少记录”分开，并将“prompt template / first turn”换成普通观众熟悉的说法。
3. **l23**：明确是“开发 judge 时没有见过的案例”，避免句内修饰关系造成理解停顿。

## 做得好的、别改掉的

1. **l02–l04**：A/B 换位的故事推进简洁，短句节奏好，“Nothing changed except the order”是很有效的对照。
2. **l19**：“choosing wrong twice”自然、有记忆点，准确传达一致性不等于正确性。
3. **l25–l26**：“answers trade places”和“today”让结尾既口语化又有明确行动感。

检查覆盖：已逐句按“只听不读”检查自然度、指代、术语、呼吸节奏、绕口及听觉歧义；未发现达到“必改”级别的英语错误，除表列问题外，其余句子均可自然朗读且没有明显听觉歧义。
