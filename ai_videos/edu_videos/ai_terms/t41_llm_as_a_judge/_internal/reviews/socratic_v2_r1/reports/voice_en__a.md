## 评分表

- V1 1 证据：`l23a` is clearly off: its stacked modifiers sound like written documentation, while `l15b`, `l16a`, `l18c`, and `l24a` also sound more written than spoken.
- V2 3 证据：The cold open (`l01`–`l04`) follows one concrete reversal rather than reading an agenda; chapter changes follow the analysis, and `l25`–`l26` end with a direct, connected action.
- V3 1 证据：`l11a` leaves “the second run” ambiguous after “the first round” in `l08a`; `l23a` makes the listener untangle “held out during development for bad approvals and rejections” on one hearing.
- V4 2 证据：`l16a` needlessly repeats the pair-counting contrast in “those same pairs … not answer pairs”; the repeated numbers elsewhere support comparisons rather than filler.
- V5 2 证据：The narrator is otherwise warm and steady, but `l23a` overloads one breath with a condition, a review instruction, a technical modifier, and two failure types.
- V6 3 证据：Drop-in rewrites are supplied below for all six off sentences, and the five most awkward are ranked after the issue table.

## 问题表

| 位置 | 维度 | 级别 | 原文 | 问题 | 改写 |
|---|---|---|---|---|---|
| l23a | V1, V3, V5 | 必改 | Customer-service replies may have no single right answer, so have people review real cases held out during development for bad approvals and rejections. | This is a dense written sentence. “Held out during development for bad approvals and rejections” momentarily sounds as though the cases were held out for those failures, and “held out” is unexplained jargon for the target listener. | Customer-service replies may have no single right answer, so set aside some real cases during development. Then have people check whether the judge approved or rejected those cases correctly. |
| l11a | V3 | 必改 | The second run has three errors. | After “use only the first round” in `l08a`, “the second run” can sound like a second round rather than the reversed-order run. The referent should be explicit. | The run with the answers in reverse order has three errors. |
| l15b | V1, V3 | 建议 | These judgment records include neither human preferences nor objective labels, so we cannot call the 84.4 percent accuracy. | “Include neither … nor objective labels” is formal and technical, and “call the 84.4 percent accuracy” is awkward rather than conversational. | These records don’t include human preferences or objective answers, so we can’t treat that 84.4 percent as an accuracy score. |
| l24a | V1, V3 | 建议 | Repeat the audit whenever you change the model, prompt, or scoring rules, or when the question types or data distribution change. | The long double condition is written-style, and “data distribution” is unexplained jargon for a listener without a machine-learning background. | Repeat the audit if you change the model, prompt, or scoring rules, or if you start seeing different kinds of questions or data. |
| l18c | V1 | 建议 | We don’t know why, whether chance explains the gap, or whether other models do the same thing. | “We don’t know why” lacks a clear event to attach to, making the three-part coordination sound clipped and slightly unpolished. | We don’t know why this happens, whether chance explains the gap, or whether other models do the same thing. |
| l16a | V1, V4 | 建议 | Now let’s use those same pairs to count individual judgments, not answer pairs. | “Pairs … not answer pairs” is a clunky, repetitive contrast; the intended shift is simply from pair-level to judgment-level counting. | Now let’s count each judgment separately instead of counting answer pairs. |

**V6 ranking, most awkward first:** 1. `l23a`; 2. `l11a`; 3. `l15b`; 4. `l24a`; 5. `l18c`.

## 逐句复述

Suffixes a, b, c, and d identify successive sentences within a numbered narration line.

| 句号 | 原句 | 跟朋友会怎么说 | 判 |
|---|---|---|---|
| l01a | One real test asked about business etiquette in Japan and offered two answers. | Here’s a real test question about Japanese business etiquette, with two possible answers. | natural |
| l01b | Those answers stayed exactly the same from start to finish. | Neither answer changes at any point. | natural |
| l02a | First, GPT-4 sees answer A, then answer B. | GPT-4 gets answer A first, then answer B. | natural |
| l02b | It picks A, the answer listed first. | It chooses A—the one listed first. | natural |
| l03a | Then we simply swap their positions. | Then we just swap them. | natural |
| l03b | Now GPT-4 picks B—again, the answer listed first. | Now it chooses B, which is again listed first. | natural |
| l04a | Nothing changed except the order, yet a different answer won. | Only their order changed, but a different answer won. | natural |
| l04b | So the judge needs checking, too. | So we need to check the judge too. | natural |
| l05a | LLM-as-a-Judge means asking an AI to score answers, pick a winner, or give feedback, using the question and a set of rules. | “LLM as a judge” means you ask an AI to use the question and some rules to score answers, choose a winner, or give feedback. | natural |
| l06a | But a verdict like that still needs checking. | But we still need to check that verdict. | natural |
| l06b | It doesn’t automatically match what people prefer, and it isn’t necessarily true. | It might not match what people prefer, and it might not be true. | natural |
| l07a | We won’t run the models again. | We’re not going to rerun the models. | natural |
| l07b | We’ll check existing GPT-4 judgments from MT-Bench, where the same answers were tested in both orders. | We’ll look at saved GPT-4 judgments from MT-Bench, where each answer pair was tested in both orders. | natural |
| l08a | We keep the test instructions the same and use only the first round. | We’ll keep the instructions fixed and use only the first round. | natural |
| l08b | There are 50 questions, with 30 pairs of answers for each. | There are 50 questions, and each has 30 answer pairs. | natural |
| l09a | Each pair is judged in both orders, giving 1,500 records. | Judging every pair both ways gives us 1,500 records. | natural |
| l09b | We checked every record. | We checked all of them. | natural |
| l09c | The answers are identical both times. | Each answer is identical in both runs. | natural |
| l09d | Only the positions change. | Only their positions change. | natural |
| l10a | A and B are just slots, not model names. | A and B are just positions, not model names. | natural |
| l10b | So before comparing results, work out which model actually won. | So before comparing the results, figure out which model actually won. | natural |
| l11a | The second run has three errors. | Three errors occurred when we ran the answers in reverse order. | clearly off |
| l11b | We’ll leave those three pairs out and list every exclusion. | We’ll drop those three pairs and list every one we excluded. | natural |
| l11c | That leaves 1,497 complete pairs. | That leaves us with 1,497 complete pairs. | natural |
| l12a | In 234 of them, swapping the order changes which model wins. | Swapping the order changes the winner in 234 pairs. | natural |
| l12b | That’s a conflict rate of 15.6 percent. | That’s a conflict rate of 15.6 percent. | natural |
| l13a | The other 1,263 pairs, or 84.4 percent, stay consistent. | The other 1,263 pairs, or 84.4 percent, give the same verdict both times. | natural |
| l14a | A tie becoming a win counts as a conflict. | If a tie turns into a win, that counts as a conflict. | natural |
| l14b | Two ties count as consistent. | If both runs are ties, the result is consistent. | natural |
| l15a | But the conflict rate is not an error rate, and consistency does not mean accuracy. | But a conflict isn’t necessarily an error, and consistency isn’t accuracy. | natural |
| l15b | These judgment records include neither human preferences nor objective labels, so we cannot call the 84.4 percent accuracy. | These records don’t include human preferences or objective answers, so we can’t treat that 84.4 percent as an accuracy score. | a bit off |
| l16a | Now let’s use those same pairs to count individual judgments, not answer pairs. | Now let’s count each judgment separately instead of counting answer pairs. | a bit off |
| l16b | There are 2,844 judgments with a winner. | There are 2,844 judgments that picked a winner. | natural |
| l16c | Ties don’t pick one, so we’ll leave them out. | A tie doesn’t pick one, so we’ll leave ties out. | natural |
| l17a | The first answer won 1,554 times, or 54.6 percent. | The answer in first place won 1,554 times, or 54.6 percent. | natural |
| l17b | The second answer won 1,290 times, or 45.4 percent. | The answer in second place won 1,290 times, or 45.4 percent. | natural |
| l18a | That 54.6 percent is just how often the judge picked the first answer. | That 54.6 percent just tells us how often the judge picked the first answer. | natural |
| l18b | It is not a measure of answer quality or accuracy. | It doesn’t tell us anything about answer quality or accuracy. | natural |
| l18c | We don’t know why, whether chance explains the gap, or whether other models do the same thing. | We don’t know why this happens, whether it’s just chance, or whether other models do it too. | a bit off |
| l19a | Choosing the same answer twice can still mean choosing wrong twice. | Even if the judge picks the same answer twice, it can be wrong both times. | natural |
| l19b | Before approving results automatically, check them against independent human reviews or objective tests. | Before you approve results automatically, compare them with independent human reviews or objective tests. | natural |
| l20a | Keep the judge model, prompt, and scoring rules fixed. | Keep the judge model, prompt, and scoring rules the same. | natural |
| l20b | Try both orders, and save both outputs with the model names attached. | Try both orders and save both outputs, labeled with the model names. | natural |
| l21a | Count how often the verdict flips and how often the first answer wins. | Count the flipped verdicts and the times the first answer wins. | natural |
| l21b | Always give the raw counts and explain what each percentage is based on. | Always include the raw counts and explain what each percentage is calculated from. | natural |
| l22a | If the verdicts conflict, something goes wrong, or the output isn’t readable, don’t approve it automatically. | If the verdicts disagree, the run fails, or the output is unreadable, don’t approve it automatically. | natural |
| l22b | Send it to a human reviewer or mark it as undecided. | Have a person review it, or mark it as undecided. | natural |
| l23a | Customer-service replies may have no single right answer, so have people review real cases held out during development for bad approvals and rejections. | Set aside some real customer-service cases during development, then have people check whether the judge approved or rejected them correctly. | clearly off |
| l23b | For math, check reference answers. | For math, compare the answer with the reference answer. | natural |
| l23c | For code, run tests. | For code, run the tests. | natural |
| l24a | Repeat the audit whenever you change the model, prompt, or scoring rules, or when the question types or data distribution change. | Repeat the audit if you change the model, prompt, or rules, or if you start seeing different kinds of questions or data. | a bit off |
| l24b | Don’t reuse the old audit results. | Don’t use the old audit results again. | natural |
| l25a | Don’t just ask the judge who won. | Don’t just ask which answer won. | natural |
| l25b | Ask whether it makes the same choice when the answers trade places. | Ask whether the judge makes the same choice when you swap the answers. | natural |
| l26a | If you already evaluate answers this way, run each pair in both orders today. | If you already evaluate answers like this, test every pair in both orders today. | natural |
| l26b | First check whether the two verdicts agree, then separately check whether the judge is actually right. | First see whether the two verdicts agree, then check separately whether the judge is right. | natural |

## 整体观察

Keep the concrete same-answer reversal in `l01`–`l04`: it earns the conclusion that the judge needs checking without an agenda read-aloud.
Keep the careful distinction between consistency and correctness in `l12`–`l19`; the examples and raw counts make the caveat credible.
Keep the direct swap-and-verify ending in `l25`–`l26`; it sounds like useful advice from one narrator.
The chapter cards “One pair, two orders,” “When verdicts change,” “Does position matter?” and “Check the judge” are concise, natural spoken-video signposts.
The voice is consistent overall; the required fixes are localized ambiguity and written compression, especially `l11a` and `l23a`.
