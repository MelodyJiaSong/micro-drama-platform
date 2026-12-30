# 讲稿（中英对照）

### s1 答案没变，赢家变了（冷开场）
| 句号 | 中文 | English |
|---|---|---|
| l01 | 官方记录里，有一道日本商务礼仪题。两份回答，从头至尾一个字没改。 | One question from an official public dataset asks about business etiquette in Japan. The two answers stay exactly the same from start to finish. |
| l02 | 第一场，回答一排在前面，GPT-4 判回答一赢。 | First, GPT-4 sees answer one, then answer two. It picks answer one, the one listed first. |
| l03 | 第二场，只把回答二换到前面，GPT-4 就改判回答二赢。两次，赢的都是排在前面的那个。 | Then we swap their positions. Now GPT-4 picks answer two—again, the answer listed first. |
| l04 | 答案没变，裁判怎么改判了？今天，咱们就给模型裁判做一次检查。 | Nothing changed except the order, yet a different answer won. So the judge needs checking, too. |

### s2 裁判也需要被验证
| 句号 | 中文 | English |
|---|---|---|
| l05 | 让大模型按题目和评分规则打分、判胜负、写评语，这种做法就叫 LLM-as-a-Judge。 | LLM stands for large language model. LLM-as-a-Judge means asking that kind of AI to score answers, pick a winner, or give feedback, using the question and a set of rules. |
| l06 | 但模型给出的评价还得验证，不一定符合人的偏好，更不一定就是客观真相。 | But a verdict like that still needs checking. It doesn’t automatically match what people prefer, and it isn’t necessarily true. |
| l07 | 这期我们不重新跑模型，直接检查 MT-Bench 官方留下的记录，看看同一组答案换个顺序，会怎么判。 | We won’t run the models again. We’ll check existing judgments from MT-Bench, where the same answers were tested in both orders. |

### s3 先确认谁赢了（章节 experiment）
| 句号 | 中文 | English |
|---|---|---|
| l08 | 我们只用同一套提示词，也只看第一轮。五十道题，每道题有三十对回答。 | We keep the test instructions the same and use only the first round. There are 50 questions, with 30 pairs of answers for each. |
| l09 | 每对回答都按正反两种顺序各评一次。合起来是一千五百组、三千次评判。同一对回答在两次评判中内容完全相同，只是位置对调，我们全都核对过。 | Each pair is judged in both orders. Across the whole set, that gives us 1,500 pairs and 3,000 judgments. We checked every record. The answers are identical both times. Only the positions change. |
| l10 | 记录里的 A、B 只表示位置，回答是谁写的才固定不变。比较两场结果前，先确认赢的到底是哪个模型。 | A and B only mark where an answer appears. They don’t tell you which model wrote it. Before comparing verdicts, work out which model actually won each time. |
| l11 | 第二种顺序里，有三条记录，程序读不出胜负。这三组不算完整记录，完整配对因此只剩一千四百九十七组。原始记录仍然保留，读不出的数量也单独报告。 | In the reversed order, three records have no readable winner. We leave those pairs out, but keep the raw records and report all three exclusions. That leaves 1,497 complete pairs. |

### s4 换序后的冲突（章节 lens）
| 句号 | 中文 | English |
|---|---|---|
| l12 | 确认每次赢的是哪个模型后，发现有二百三十四组前后结论不一样，冲突率是百分之十五点六。 | In 234 of them, the two verdicts differ once we compare models by name rather than position. That’s a conflict rate of 15.6 percent. |
| l13 | 其余一千二百六十三组结果一致，占百分之八十四点四。 | The other 1,263 pairs give the same verdict. That’s 84.4 percent. |
| l14 | 平局和胜负互换，都算冲突。两场都平局，才算一致。 | If one verdict is a tie and the other is a win, that’s a conflict. Two ties count as consistent. |
| l15 | 但冲突率不是错误率，一致率也不是正确率。这里没有人工结论或客观答案，所以不能把一致的结果说成判对了。 | But the conflict rate is not an error rate, and consistency does not mean accuracy. These records don’t tell us which answers people preferred, or which answers were actually right. So 84.4 percent is not an accuracy score. |

### s5 排前面更容易赢吗（章节 real）
| 句号 | 中文 | English |
|---|---|---|
| l16 | 再看位置。还是这批完整记录，只统计分出了输赢的结果，一共两千八百四十四次。平局没有赢家，不算进去。这里算的是评判次数，不是答案组数。 | Using those same complete pairs, let’s count individual judgments, not answer pairs. There are 2,844 judgments with a winner. A tie has no winner, so we leave those results out. |
| l17 | 排在前面的回答赢了一千五百五十四次，占百分之五十四点六。排在后面的回答赢了一千二百九十次，占百分之四十五点四。 | The first answer won 1,554 times, or 54.6 percent. The second answer won 1,290 times, or 45.4 percent. |
| l18 | 百分之五十四点六，只说明模型多少次选了排在前面的回答。它不代表回答更好，更不是判对的比例。为什么会这样，现在还不知道。这个结果也可能只是碰巧，不能直接套用到其他模型。 | That 54.6 percent is just how often the judge picked the first answer. It is not a measure of answer quality or accuracy. We don’t know what causes this pattern, whether chance explains the gap, or whether other models show it too. |
| l19 | 两次都选同一个回答，也可能两次都选错。所以，别急着让模型直接决定通不通过。先留一些题让人检查，或者用客观测试，看看它判得对不对。 | Choosing the same answer twice can still mean choosing wrong twice. So don’t let the judge decide what passes on its own. Have people review cases, or use objective tests to check whether it is actually right. |

### s6 上线前，检查裁判（章节 fix）
| 句号 | 中文 | English |
|---|---|---|
| l20 | 具体怎么做？裁判模型、提示词和评分规则都别变，每组答案按两种顺序各评一次。两次评判的原始结果都要保存，还要记清每个回答来自哪个模型。 | Keep the judge model, prompt, and scoring rules fixed. Try both orders, and save both outputs with the model names attached. |
| l21 | 再算算换顺序后有多少结果冲突、排在前面的赢了多少，分子分母都列出来。 | Count how often the verdict flips and how often the first answer wins. Always give the raw counts and explain what each percentage is based on. |
| l22 | 如果两次结果冲突、程序出错，或者程序读不出模型选了谁，就把这组标成无法判断，或者交给人工。别让模型自动判为通过。 | If the verdicts conflict, something goes wrong, or the output has no readable winner, mark that pair as undecided or send it to a human reviewer. Don’t approve it automatically. |
| l23 | 有些客服问题没有唯一标准答案。那就留一批接近真实对话、又没参与调试的题，请人检查。看看模型有没有放走不合格的回答，拦下合格的回答。数学题能核对答案，代码能跑测试，就再用这些办法核对。 | Customer-service replies may have no single right answer. When you build the judge, keep some realistic customer-service cases unused. Have people check whether it wrongly approved or rejected those replies. For math, check reference answers. For code, run tests. |
| l24 | 以后换了模型、提示词或评分规则，要重新检查。题目类型变了，或者数据跟以前不一样了，也要重新检查，旧结果不能直接套用。 | Repeat the audit whenever you change the model, prompt, or scoring rules, or when your questions or data differ from what you used before. Don’t reuse the old audit results. |

### s7 换顺序，再问一次
| 句号 | 中文 | English |
|---|---|---|
| l25 | 回到开头。别只问裁判谁赢，还要问：换个顺序，它还这么判吗？ | Don’t just ask the judge who won. Ask whether it makes the same choice when the answers trade places. |
| l26 | 今天就可以用现有的评测做一次检查：把答案换个顺序，再评一遍。先看两次结果稳不稳定，再另外检查判得对不对。 | If you already evaluate answers this way, run each pair in both orders today. First check whether the two verdicts agree, then separately check whether the judge is actually right. |
