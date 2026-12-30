# 讲稿（中英对照）

### s1 答案没变，赢家变了（冷开场）
| 句号 | 中文 | English |
|---|---|---|
| l01 | 官方记录里，有一道日本商务礼仪题。两份回答，从头至尾一个字没改。 | One real test asked about business etiquette in Japan and offered two answers. Those answers stayed exactly the same from start to finish. |
| l02 | 第一场，回答甲排在前面，GPT-4 判甲赢。 | First, GPT-4 sees answer A, then answer B. It picks A, the answer listed first. |
| l03 | 第二场，只把乙换到前面，GPT-4 就改判乙赢。两次，赢的都是排在前面的那个。 | Then we simply swap their positions. Now GPT-4 picks B—again, the answer listed first. |
| l04 | 答案没变，裁判怎么变了？今天，咱们就给模型裁判做一次检查。 | Nothing changed except the order, yet a different answer won. So the judge needs checking, too. |

### s2 裁判也需要被验证
| 句号 | 中文 | English |
|---|---|---|
| l05 | 让大模型按题目和评分规则，给分数、判胜负、写评语，就叫 LLM-as-a-Judge。 | LLM-as-a-Judge means asking a language model to score answers, choose a winner, or write feedback using a question and a rubric. |
| l06 | 但模型给出的评价还得验证，不一定符合人的偏好，更不一定就是客观真相。 | But a verdict like that still needs checking. It doesn’t automatically match what people prefer, and it isn’t necessarily true. |
| l07 | 这期我们不重新跑模型，直接检查 MT-Bench 官方留下的 GPT-4 记录，看看同一组答案换个顺序，它会怎么判。 | We won’t rerun any models. We’re going to check old GPT-4 judgments saved by MT-Bench, where the same answers appeared in both orders. |

### s3 先确认谁赢了（章节 experiment）
| 句号 | 中文 | English |
|---|---|---|
| l08 | 我们只用同一套提示词，只看第一轮。五十道题，每道有三十组回答配对。每组按两种顺序各评一次，一共一千五百组记录。 | We’re using one prompt template and just the first turn: 50 questions and 30 model matchups, giving us 1,500 records with the answers tested in both orders. |
| l09 | 每一组里的两场评测，答案都一模一样，只是位置对调。一千五百组，全都符合这个条件。 | We checked every record. The answers are identical both times. Only the A and B positions change. |
| l10 | 记录里的甲、乙只表示位置，模型一、模型二才固定不变。比较两场结果前，先确认赢的到底是哪个模型。 | A and B are just slots, not model names. So before comparing results, work out which model actually won. |
| l11 | 第二种顺序里有三条报错，对应的三组不算进完整配对。报错数量会单独列出来，不能直接删掉。 | The second run has three errors. We’ll leave those three pairs out of the comparison, but we won’t quietly drop them—we’ll report all three exclusions. |

### s4 换序后的冲突（章节 lens）
| 句号 | 中文 | English |
|---|---|---|
| l12 | 排除报错后，还剩一千四百九十七组完整记录。确认每次赢的是哪个模型后，发现有二百三十四组前后胜负不一样，冲突率是百分之十五点六。 | That leaves 1,497 complete pairs. In 234 of them, swapping the order changes which model wins. That’s a conflict rate of 15.6 percent. |
| l13 | 其余一千二百六十三组结果一致，占百分之八十四点四。 | The other 1,263 pairs stay consistent, or 84.4 percent. |
| l14 | 平局变成某方获胜，也算冲突。两场都平局，才算一致。 | A tie becoming a win counts as a conflict. Two ties count as consistent. |
| l15 | 但冲突率不是错误率，一致率也不是正确率。这里没有人工结论或客观答案，不能把百分之八十四点四说成判对了这么多。 | But conflict is not an error rate, and consistency is not accuracy. This dataset doesn’t tell us which answers people preferred, or which ones were actually right. |

### s5 排前面更容易赢吗（章节 real）
| 句号 | 中文 | English |
|---|---|---|
| l16 | 再看位置。还是这批完整记录，只算分出输赢的判决。平局没有赢家，不算进去。 | Now let’s use those same pairs to count each judgment that picked a winner. Ties don’t pick one, so we’ll leave them out. |
| l17 | 不算平局，一共有两千八百四十四次判决。排在前面的回答赢了一千五百五十四次，占百分之五十四点六。排在后面的赢了一千二百九十次，占百分之四十五点四。这里是按判决次数来算，不是按有多少组答案来算。 | Of 2,844 judgments with a winner, 1,554 chose the first answer—54.6 percent—and 1,290 chose the second—45.4 percent. We’re counting judgments, not answer pairs. |
| l18 | 从这个结果看，模型的选择可能跟位置有关，但不知道为什么会这样，也不能排除只是碰巧，更不能直接套用到其他模型。 | So the judge seems to favor whichever answer comes first. But this doesn’t tell us why, whether the gap could just be chance, or whether other models do the same thing. |
| l19 | 就算两场都选了同一个回答，也可能两次都选错。自动通过之前，得留一些题让人检查，或者用客观测试，确认它到底判得对不对。 | And choosing the same answer in both orders can still mean choosing wrong twice. Before approving results automatically, check them against independent human reviews or objective tests. |

### s6 上线前，检查裁判（章节 fix）
| 句号 | 中文 | English |
|---|---|---|
| l20 | 具体怎么做？裁判模型、提示词和评分规则都别变，每组答案按两种顺序各评一次。两场原始结果都要保存，还要记清每个回答来自哪个模型。 | Keep the judge model, prompt, and scoring rules fixed. Try both orders, and save both outputs with the model names attached. |
| l21 | 再算算换顺序后有多少结果冲突、排在前面的赢了多少，分子分母都列出来。 | Count how often the verdict flips and how often the first answer wins, and always give the totals and what you divided by. |
| l22 | 如果两次结果冲突、程序报错，或者读不懂模型的输出，这次就先别判，或者交给人工。别让这类结果直接自动通过。 | If verdicts conflict, something goes wrong, or the output isn’t readable, send that case to a person—or let the system say it can’t decide. Don’t wave it through automatically. |
| l23 | 再留一些和实际任务相近的题，让人检查有没有把错的放过去、把对的拦下来。数学、代码这类能核对答案或跑测试的任务，就再用这些办法核对。 | Have people check cases the judge hasn’t seen during development, so you can catch bad approvals and rejections. For tasks with a right answer, add reference answers, tests, or automated checkers. |
| l24 | 以后只要换了模型、提示词或评分规则，或者题目类型变了，就重新检查一遍，旧结果不能直接套用。 | Repeat the audit whenever you change the model, prompt, or rubric, or when the data starts looking different. |

### s7 换顺序，再问一次
| 句号 | 中文 | English |
|---|---|---|
| l25 | 回到开头。别只问裁判谁赢，还要问：换个顺序，它还这么判吗？ | Don’t just ask the judge who won. Ask whether it makes the same choice when the answers trade places. |
| l26 | 今天就可以拿现有的评测试一次：把答案换个顺序，再评一遍。先看两次结果稳不稳定，再另外检查判得对不对。 | If you already evaluate answers this way, run each pair in both orders today. |
