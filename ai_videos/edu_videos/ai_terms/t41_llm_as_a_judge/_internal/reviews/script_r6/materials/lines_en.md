# Script (English)

### s1 Same answers, different winner（冷开场）
| 句号 | English |
|---|---|
| l01 | One real test asked about business etiquette in Japan and offered two answers. Those answers stayed exactly the same from start to finish. |
| l02 | First, GPT-4 sees answer A, then answer B. It picks A, the answer listed first. |
| l03 | Then we simply swap their positions. Now GPT-4 picks B—again, the answer listed first. |
| l04 | Nothing changed except the order, yet a different answer won. So the judge needs checking, too. |

### s2 Meet the judge
| 句号 | English |
|---|---|
| l05 | LLM-as-a-Judge means asking an AI to score answers, pick a winner, or give feedback, using the question and a set of rules. |
| l06 | But a verdict like that still needs checking. It doesn’t automatically match what people prefer, and it isn’t necessarily true. |
| l07 | We won’t run the models again. We’ll check existing GPT-4 judgments from MT-Bench, where the same answers were tested in both orders. |

### s3 Keep identities straight（章节 experiment）
| 句号 | English |
|---|---|
| l08 | We keep the test instructions the same and use only the first round. There are 50 questions, with 30 pairs of answers for each. |
| l09 | Each pair is judged in both orders, giving 1,500 records. We checked every record. The answers are identical both times. Only the positions change. |
| l10 | A and B are just slots, not model names. So before comparing results, work out which model actually won. |
| l11 | The second run has three errors. We’ll leave those three pairs out and list every exclusion. That leaves 1,497 complete pairs. |

### s4 When order changes the verdict（章节 lens）
| 句号 | English |
|---|---|
| l12 | In 234 of them, swapping the order changes which model wins. That’s a conflict rate of 15.6 percent. |
| l13 | The other 1,263 pairs, or 84.4 percent, stay consistent. |
| l14 | A tie becoming a win counts as a conflict. Two ties count as consistent. |
| l15 | But the conflict rate is not an error rate, and consistency does not mean accuracy. These judgment records include neither human preferences nor objective labels, so we cannot call the 84.4 percent accuracy. |

### s5 Position is not correctness（章节 real）
| 句号 | English |
|---|---|
| l16 | Now let’s use those same pairs to count individual judgments, not answer pairs. There are 2,844 judgments with a winner. Ties don’t pick one, so we’ll leave them out. |
| l17 | The first answer won 1,554 times, or 54.6 percent. The second answer won 1,290 times, or 45.4 percent. |
| l18 | That 54.6 percent is just how often the judge picked the first answer. It is not a measure of answer quality or accuracy. We don’t know why, whether chance explains the gap, or whether other models do the same thing. |
| l19 | Choosing the same answer twice can still mean choosing wrong twice. Before approving results automatically, check them against independent human reviews or objective tests. |

### s6 Check the judge（章节 fix）
| 句号 | English |
|---|---|
| l20 | Keep the judge model, prompt, and scoring rules fixed. Try both orders, and save both outputs with the model names attached. |
| l21 | Count how often the verdict flips and how often the first answer wins. Always give the raw counts and explain what each percentage is based on. |
| l22 | If the verdicts conflict, something goes wrong, or the output isn’t readable, don’t approve it automatically. Send it to a human reviewer or mark it as undecided. |
| l23 | Customer-service replies may have no single right answer, so have people review real cases held out during development for bad approvals and rejections. For math, check reference answers. For code, run tests. |
| l24 | Repeat the audit whenever you change the model, prompt, or scoring rules, or when the question types or data distribution change. Don’t reuse the old audit results. |

### s7 One question to keep
| 句号 | English |
|---|---|
| l25 | Don’t just ask the judge who won. Ask whether it makes the same choice when the answers trade places. |
| l26 | If you already evaluate answers this way, run each pair in both orders today. First check whether the two verdicts agree, then separately check whether the judge is actually right. |
