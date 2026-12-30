## 评分表

- V1 2 证据：The narration otherwise sounds like one person talking, but `l23b` still uses the written, technical phrase “keep some real customer conversations out of tuning” instead of plainly saying not to use them to adjust the judge.
- V2 3 证据：The cold open (`l01`–`l04`) follows one concrete reversal without an agenda, chapter changes follow the analysis, and `l25`–`l26` give a direct, connected close.
- V3 2 证据：`l15c` and `l18c` are now explicit and easy to follow, but “tuning” in `l23b` is not explained before use for a listener without a machine-learning background.
- V4 3 证据：`l10` splits position and model identity into three useful short statements, while `l16a` retains “complete pairs” to preserve the denominator without adding an empty aside.
- V5 3 证据：The expanded `l19` and `l23` use short, sayable sentences with varied rhythm, and the longer multi-part qualification in `l18c` remains balanced rather than breathless.
- V6 3 证据：A drop-in rewrite is supplied for the sole off sentence, and the five most awkward lines are ranked below without inventing additional issues.
- R 2 证据：I10 resolved: `l15c` now says “84.4 percent is not an accuracy score.” I11 resolved: `l18c` explicitly says “what causes this pattern” and ends with the parallel “show it too.” I12 partly unresolved: `l23b` replaces “hold out” with a more concrete action, but “out of tuning” remains undefined technical vocabulary. No item-specific non-adoption rationale was supplied, and the revisions created no new issue.

## 问题表

| 位置 | 维度 | 级别 | 原文 | 问题 | 改写 |
|---|---|---|---|---|---|
| l23b | V1, V3 | 建议 | While developing the judge, keep some real customer conversations out of tuning. | “Out of tuning” still sounds like machine-learning jargon. The target listener needs the plain action: reserve these conversations and do not use them to adjust the judge. | While developing the judge, set aside some real customer conversations and don’t use them to adjust it. |

**V6 ranking, most awkward first:** 1. `l23b` (a bit off); 2. `l09a` (natural, but numerically dense); 3. `l18c` (natural, but multi-part); 4. `l05b` (natural, but definition-dense); 5. `l22a` (natural, but condition-dense).

## 逐句复述

Suffixes a, b, c, d, and e identify successive sentences within a numbered narration line.

| 句号 | 原句 | 跟朋友会怎么说 | 判 |
|---|---|---|---|
| l01a | One question from an official public dataset asks about business etiquette in Japan. | Here’s a question from an official public dataset about Japanese business etiquette. | natural |
| l01b | The two answers stay exactly the same from start to finish. | Neither answer changes at any point. | natural |
| l02a | First, GPT-4 sees answer one, then answer two. | GPT-4 gets answer one first, then answer two. | natural |
| l02b | It picks answer one, the one listed first. | It chooses answer one—the one listed first. | natural |
| l03a | Then we swap their positions. | Then we swap them. | natural |
| l03b | Now GPT-4 picks answer two—again, the answer listed first. | Now it chooses answer two, which is again listed first. | natural |
| l04a | Nothing changed except the order, yet a different answer won. | Only their order changed, but a different answer won. | natural |
| l04b | So the judge needs checking, too. | So we need to check the judge too. | natural |
| l05a | LLM stands for large language model. | LLM means large language model. | natural |
| l05b | LLM-as-a-Judge means asking that kind of AI to score answers, pick a winner, or give feedback, using the question and a set of rules. | “LLM as a judge” means you ask that kind of AI to use the question and some rules to score answers, choose a winner, or give feedback. | natural |
| l06a | But a verdict like that still needs checking. | But we still need to check that verdict. | natural |
| l06b | It doesn’t automatically match what people prefer, and it isn’t necessarily true. | It might not match what people prefer, and it might not be true. | natural |
| l07a | We won’t run the models again. | We’re not going to rerun the models. | natural |
| l07b | We’ll check existing judgments from MT-Bench, where the same answers were tested in both orders. | We’ll look at saved MT-Bench judgments, where each answer pair was tested in both orders. | natural |
| l08a | We keep the test instructions the same and use only the first round. | We’ll keep the instructions fixed and use only the first round. | natural |
| l08b | There are 50 questions, with 30 pairs of answers for each. | There are 50 questions, and each has 30 answer pairs. | natural |
| l09a | Each pair is judged in both orders, giving 1,500 pairs and 3,000 judgments in total. | Testing every pair in both orders gives us 1,500 pairs and 3,000 judgments. | natural |
| l09b | We checked every record. | We checked all of them. | natural |
| l09c | The answers are identical both times. | Each answer is identical in both runs. | natural |
| l09d | Only the positions change. | Only their positions change. | natural |
| l10a | A and B only mark where an answer appears. | A and B just tell you where an answer appears. | natural |
| l10b | They don’t tell you which model wrote it. | They don’t tell you which model wrote it. | natural |
| l10c | Before comparing verdicts, work out which model actually won each time. | Before comparing verdicts, figure out which model actually won each time. | natural |
| l11a | In the reversed order, three records have no readable winner. | When we reverse the order, three records have no readable winner. | natural |
| l11b | We leave those pairs out, but keep the raw records and report all three exclusions. | We exclude those pairs, but keep the raw records and report all three exclusions. | natural |
| l11c | That leaves 1,497 complete pairs. | That leaves us with 1,497 complete pairs. | natural |
| l12a | In 234 of them, swapping the order changes which model wins. | Swapping the order changes the winner in 234 pairs. | natural |
| l12b | That’s a conflict rate of 15.6 percent. | That’s a conflict rate of 15.6 percent. | natural |
| l13a | The other 1,263 pairs, or 84.4 percent, stay consistent. | The other 1,263 pairs, or 84.4 percent, give the same verdict both times. | natural |
| l14a | A tie becoming a win counts as a conflict. | If a tie turns into a win, that counts as a conflict. | natural |
| l14b | Two ties count as consistent. | If both runs are ties, the result is consistent. | natural |
| l15a | But the conflict rate is not an error rate, and consistency does not mean accuracy. | But a conflict isn’t necessarily an error, and consistency isn’t accuracy. | natural |
| l15b | These records don’t tell us which answers people preferred, or which answers were actually right. | These records don’t tell us which answers people preferred or which ones were actually right. | natural |
| l15c | So 84.4 percent is not an accuracy score. | So that 84.4 percent isn’t an accuracy score. | natural |
| l16a | Using those same complete pairs, let’s count individual judgments, not answer pairs. | Using those same complete pairs, let’s count each judgment separately instead of counting answer pairs. | natural |
| l16b | There are 2,844 judgments with a winner. | There are 2,844 judgments that picked a winner. | natural |
| l16c | A tie has no winner, so we leave those results out. | A tie doesn’t pick a winner, so we’ll leave ties out. | natural |
| l17a | The first answer won 1,554 times, or 54.6 percent. | The answer in first place won 1,554 times, or 54.6 percent. | natural |
| l17b | The second answer won 1,290 times, or 45.4 percent. | The answer in second place won 1,290 times, or 45.4 percent. | natural |
| l18a | That 54.6 percent is just how often the judge picked the first answer. | That 54.6 percent just tells us how often the judge picked the first answer. | natural |
| l18b | It is not a measure of answer quality or accuracy. | It doesn’t tell us anything about answer quality or accuracy. | natural |
| l18c | We don’t know what causes this pattern, whether chance explains the gap, or whether other models show it too. | We don’t know what’s causing this, whether it’s just chance, or whether other models show the same pattern. | natural |
| l19a | Choosing the same answer twice can still mean choosing wrong twice. | Even if the judge picks the same answer twice, it can be wrong both times. | natural |
| l19b | So don’t let the judge decide what passes on its own. | So don’t let the judge decide on its own what passes. | natural |
| l19c | Have people review cases, or use objective tests to check whether it is actually right. | Have people review cases, or use objective tests to check whether the judge is actually right. | natural |
| l20a | Keep the judge model, prompt, and scoring rules fixed. | Keep the judge model, prompt, and scoring rules the same. | natural |
| l20b | Try both orders, and save both outputs with the model names attached. | Try both orders and save both outputs, labeled with the model names. | natural |
| l21a | Count how often the verdict flips and how often the first answer wins. | Count the flipped verdicts and the times the first answer wins. | natural |
| l21b | Always give the raw counts and explain what each percentage is based on. | Always include the raw counts and explain what each percentage is calculated from. | natural |
| l22a | If the verdicts conflict, something goes wrong, or the output has no readable winner, mark that pair as undecided or send it to a human reviewer. | If the verdicts disagree, something fails, or there’s no readable winner, mark the pair undecided or send it to a person. | natural |
| l22b | Don’t approve it automatically. | Don’t approve it automatically. | natural |
| l23a | Customer-service replies may have no single right answer. | Customer-service replies may not have one right answer. | natural |
| l23b | While developing the judge, keep some real customer conversations out of tuning. | While developing the judge, set aside some real customer conversations and don’t use them to adjust it. | a bit off |
| l23c | Then have people check whether it wrongly approved or rejected the replies. | Then have people check whether the judge approved or rejected those replies when it shouldn’t have. | natural |
| l23d | For math, check reference answers. | For math, compare the answer with the reference answer. | natural |
| l23e | For code, run tests. | For code, run the tests. | natural |
| l24a | Repeat the audit whenever you change the model, prompt, or scoring rules, or when the questions or data start looking different. | Repeat the audit if you change the model, prompt, or scoring rules, or if the questions or data start looking different. | natural |
| l24b | Don’t reuse the old audit results. | Don’t use the old audit results again. | natural |
| l25a | Don’t just ask the judge who won. | Don’t just ask which answer won. | natural |
| l25b | Ask whether it makes the same choice when the answers trade places. | Ask whether the judge makes the same choice when you swap the answers. | natural |
| l26a | If you already evaluate answers this way, run each pair in both orders today. | If you already evaluate answers like this, test every pair in both orders today. | natural |
| l26b | First check whether the two verdicts agree, then separately check whether the judge is actually right. | First see whether the two verdicts agree, then check separately whether the judge is right. | natural |

## 整体观察

Keep the concrete cold open in `l01`–`l04`; the plain dataset description and unchanged answers make the reversal immediately intelligible.
Keep the explicit accuracy statement in `l15c`, the completed thought in `l18c`, and the plain identity explanation in `l10`; these revisions sound natural.
Keep the direct swap-and-verify outro in `l25`–`l26` and the concise chapter cards.
Only `l23b` retains a local wording issue: “out of tuning” still needs a plain-language replacement.
No strict cold-open, transition, chapter-title, or outro issue remains.
