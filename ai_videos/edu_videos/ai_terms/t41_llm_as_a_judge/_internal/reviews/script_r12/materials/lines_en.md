# Script (English)

### s1 Same answers, different winner（冷开场）
| 句号 | English |
|---|---|
| l01 | One question from an official public dataset asks about business etiquette in Japan. The two answers stay exactly the same from start to finish. |
| l02 | First, GPT-4 sees answer one, then answer two. It picks answer one, the one listed first. |
| l03 | Then we swap their positions. Now GPT-4 picks answer two—again, the answer listed first. |
| l04 | Nothing changed except the order, yet a different answer won. So the judge needs checking, too. |

### s2 Meet the judge
| 句号 | English |
|---|---|
| l05 | LLM stands for large language model. LLM-as-a-Judge means asking that kind of AI to score answers, pick a winner, or give feedback, using the question and a set of rules. |
| l06 | But a verdict like that still needs checking. It doesn’t automatically match what people prefer, and it isn’t necessarily true. |
| l07 | We won’t run the models again. We’ll check existing judgments from MT-Bench, where the same answers were tested in both orders. |

### s3 Keep identities straight（章节 experiment）
| 句号 | English |
|---|---|
| l08 | We keep the test instructions the same and use only the first round. There are 50 questions, with 30 pairs of answers for each. |
| l09 | Each pair is judged in both orders. Across the whole set, that gives us 1,500 pairs and 3,000 judgments. We checked every record. The answers are identical both times. Only the positions change. |
| l10 | A and B only mark where an answer appears. They don’t tell you which model wrote it. Before comparing verdicts, work out which model actually won each time. |
| l11 | In the reversed order, three records have no readable winner. We leave those pairs out, but keep the raw records and report all three exclusions. That leaves 1,497 complete pairs. |

### s4 When order changes the verdict（章节 lens）
| 句号 | English |
|---|---|
| l12 | In 234 of them, the two verdicts differ once we compare models by name rather than position. That’s a conflict rate of 15.6 percent. |
| l13 | The other 1,263 pairs give the same verdict. That’s 84.4 percent. |
| l14 | If one verdict is a tie and the other is a win, that’s a conflict. Two ties count as consistent. |
| l15 | But the conflict rate is not an error rate, and consistency does not mean accuracy. These records don’t tell us which answers people preferred, or which answers were actually right. So 84.4 percent is not an accuracy score. |

### s5 Position is not correctness（章节 real）
| 句号 | English |
|---|---|
| l16 | Using those same complete pairs, let’s count individual judgments, not answer pairs. There are 2,844 judgments with a winner. A tie has no winner, so we leave those results out. |
| l17 | The first answer won 1,554 times, or 54.6 percent. The second answer won 1,290 times, or 45.4 percent. |
| l18 | That 54.6 percent is just how often the judge picked the first answer. It is not a measure of answer quality or accuracy. We don’t know what causes this pattern, whether chance explains the gap, or whether other models show it too. |
| l19 | Choosing the same answer twice can still mean choosing wrong twice. So don’t let the judge decide what passes on its own. Have people review cases, or use objective tests to check whether it is actually right. |

### s6 Check the judge（章节 fix）
| 句号 | English |
|---|---|
| l20 | Keep the judge model, prompt, and scoring rules fixed. Try both orders, and save both outputs with the model names attached. |
| l21 | Count how often the verdict flips and how often the first answer wins. Always give the raw counts and explain what each percentage is based on. |
| l22 | If the verdicts conflict, something goes wrong, or the output has no readable winner, mark that pair as undecided or send it to a human reviewer. Don’t approve it automatically. |
| l23 | Customer-service replies may have no single right answer. When you build the judge, keep some realistic customer-service cases unused. Have people check whether it wrongly approved or rejected those replies. For math, check reference answers. For code, run tests. |
| l24 | Repeat the audit whenever you change the model, prompt, or scoring rules, or when your questions or data differ from what you used before. Don’t reuse the old audit results. |

### s7 One question to keep
| 句号 | English |
|---|---|
| l25 | Don’t just ask the judge who won. Ask whether it makes the same choice when the answers trade places. |
| l26 | If you already evaluate answers this way, run each pair in both orders today. First check whether the two verdicts agree, then separately check whether the judge is actually right. |
