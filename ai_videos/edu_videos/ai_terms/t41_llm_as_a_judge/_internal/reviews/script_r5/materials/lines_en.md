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
| l05 | LLM-as-a-Judge means asking a language model to score answers, choose a winner, or write feedback using a question and a rubric. |
| l06 | But a verdict like that still needs checking. It doesn’t automatically match what people prefer, and it isn’t necessarily true. |
| l07 | We won’t rerun any models. We’re going to check old GPT-4 judgments saved by MT-Bench, where the same answers appeared in both orders. |

### s3 Keep identities straight（章节 experiment）
| 句号 | English |
|---|---|
| l08 | We’re using one prompt template and just the first turn: 50 questions and 30 model matchups, giving us 1,500 records with the answers tested in both orders. |
| l09 | We checked every record. The answers are identical both times. Only the A and B positions change. |
| l10 | A and B are just slots, not model names. So before comparing results, work out which model actually won. |
| l11 | The second run has three errors. We’ll leave those three pairs out of the comparison, but we won’t quietly drop them—we’ll report all three exclusions. |

### s4 When order changes the verdict（章节 lens）
| 句号 | English |
|---|---|
| l12 | That leaves 1,497 complete pairs. In 234 of them, swapping the order changes which model wins. That’s a conflict rate of 15.6 percent. |
| l13 | The other 1,263 pairs stay consistent, or 84.4 percent. |
| l14 | A tie becoming a win counts as a conflict. Two ties count as consistent. |
| l15 | But conflict is not an error rate, and consistency is not accuracy. This dataset doesn’t tell us which answers people preferred, or which ones were actually right. |

### s5 Position is not correctness（章节 real）
| 句号 | English |
|---|---|
| l16 | Now let’s use those same pairs to count each judgment that picked a winner. Ties don’t pick one, so we’ll leave them out. |
| l17 | Of 2,844 judgments with a winner, 1,554 chose the first answer—54.6 percent—and 1,290 chose the second—45.4 percent. We’re counting judgments, not answer pairs. |
| l18 | So the judge seems to favor whichever answer comes first. But this doesn’t tell us why, whether the gap could just be chance, or whether other models do the same thing. |
| l19 | And choosing the same answer in both orders can still mean choosing wrong twice. Before approving results automatically, check them against independent human reviews or objective tests. |

### s6 Check the judge（章节 fix）
| 句号 | English |
|---|---|
| l20 | Keep the judge model, prompt, and scoring rules fixed. Try both orders, and save both outputs with the model names attached. |
| l21 | Count how often the verdict flips and how often the first answer wins, and always give the totals and what you divided by. |
| l22 | If verdicts conflict, something goes wrong, or the output isn’t readable, send that case to a person—or let the system say it can’t decide. Don’t wave it through automatically. |
| l23 | Have people check cases the judge hasn’t seen during development, so you can catch bad approvals and rejections. For tasks with a right answer, add reference answers, tests, or automated checkers. |
| l24 | Repeat the audit whenever you change the model, prompt, or rubric, or when the data starts looking different. |

### s7 One question to keep
| 句号 | English |
|---|---|
| l25 | Don’t just ask the judge who won. Ask whether it makes the same choice when the answers trade places. |
| l26 | If you already evaluate answers this way, run each pair in both orders today. |
