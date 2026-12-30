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
| l05 | 让大模型按题目和评分规则，给分数、判胜负、写评语，就叫 LLM-as-a-Judge。 | LLM-as-a-Judge means asking an AI to score answers, pick a winner, or give feedback, using the question and a set of rules. |
| l06 | 但模型给出的评价还得验证，不一定符合人的偏好，更不一定就是客观真相。 | But a verdict like that still needs checking. It doesn’t automatically match what people prefer, and it isn’t necessarily true. |
| l07 | 这期我们不重新跑模型，直接检查 MT-Bench 官方留下的 GPT-4 记录，看看同一组答案换个顺序，它会怎么判。 | We won’t run the models again. We’ll check existing GPT-4 judgments from MT-Bench, where the same answers were tested in both orders. |

### s3 先确认谁赢了（章节 experiment）
| 句号 | 中文 | English |
|---|---|---|
| l08 | 我们只用同一套提示词，也只看第一轮。五十道题，每道题有三十对回答。 | We keep the test instructions the same and use only the first round. There are 50 questions, with 30 pairs of answers for each. |
| l09 | 每对都按两种顺序各评一次，一共一千五百组记录。每组的答案一模一样，只是位置对调，我们全都核对过。 | Each pair is judged in both orders, giving 1,500 records. We checked every record. The answers are identical both times. Only the positions change. |
| l10 | 记录里的甲、乙只表示位置，模型一、模型二才固定不变。比较两场结果前，先确认赢的到底是哪个模型。 | A and B are just slots, not model names. So before comparing results, work out which model actually won. |
| l11 | 第二种顺序里有三条记录报错，对应的三组不纳入后续计算。排除后，还剩一千四百九十七组完整记录。报错数量会单独报告，原始记录不能直接删掉。 | The second run has three errors. We’ll leave those three pairs out and list every exclusion. That leaves 1,497 complete pairs. |

### s4 换序后的冲突（章节 lens）
| 句号 | 中文 | English |
|---|---|---|
| l12 | 确认每次赢的是哪个模型后，发现有二百三十四组前后胜负不一样，冲突率是百分之十五点六。 | In 234 of them, swapping the order changes which model wins. That’s a conflict rate of 15.6 percent. |
| l13 | 其余一千二百六十三组结果一致，占百分之八十四点四。 | The other 1,263 pairs, or 84.4 percent, stay consistent. |
| l14 | 平局变成某方获胜，也算冲突。两场都平局，才算一致。 | A tie becoming a win counts as a conflict. Two ties count as consistent. |
| l15 | 但冲突率不是错误率，一致率也不是正确率。这里没有人工结论或客观答案，所以不能把一致的结果说成判对了。 | But the conflict rate is not an error rate, and consistency does not mean accuracy. These judgment records include neither human preferences nor objective labels, so we cannot call the 84.4 percent accuracy. |

### s5 排前面更容易赢吗（章节 real）
| 句号 | 中文 | English |
|---|---|---|
| l16 | 再看位置。还是这批完整记录，只统计分出了输赢的结果，一共两千八百四十四次。平局没有赢家，不算进去。这里算的是评判次数，不是答案组数。 | Now let’s use those same pairs to count individual judgments, not answer pairs. There are 2,844 judgments with a winner. Ties don’t pick one, so we’ll leave them out. |
| l17 | 排在前面的回答赢了一千五百五十四次，占百分之五十四点六。排在后面的回答赢了一千二百九十次，占百分之四十五点四。 | The first answer won 1,554 times, or 54.6 percent. The second answer won 1,290 times, or 45.4 percent. |
| l18 | 百分之五十四点六，只说明模型多少次选了排在前面的回答，不代表这些回答更好，更不是判对的比例。为什么会这样、是不是碰巧、其他模型是否也这样，都还不能确定。 | That 54.6 percent is just how often the judge picked the first answer. It is not a measure of answer quality or accuracy. We don’t know why, whether chance explains the gap, or whether other models do the same thing. |
| l19 | 两次都选同一个回答，也可能两次都选错。所以，想让评判结果自动通过，得先留一些题让人检查，或者用客观测试，确认它到底判得对不对。 | Choosing the same answer twice can still mean choosing wrong twice. Before approving results automatically, check them against independent human reviews or objective tests. |

### s6 上线前，检查裁判（章节 fix）
| 句号 | 中文 | English |
|---|---|---|
| l20 | 具体怎么做？裁判模型、提示词和评分规则都别变，每组答案按两种顺序各评一次。两次评判的原始结果都要保存，还要记清每个回答来自哪个模型。 | Keep the judge model, prompt, and scoring rules fixed. Try both orders, and save both outputs with the model names attached. |
| l21 | 再算算换顺序后有多少结果冲突、排在前面的赢了多少，分子分母都列出来。 | Count how often the verdict flips and how often the first answer wins. Always give the raw counts and explain what each percentage is based on. |
| l22 | 如果两次结果冲突、程序报错，或者程序读不懂模型的输出，这次就别自动通过：交给人工，或者明确标成无法判断。 | If the verdicts conflict, something goes wrong, or the output isn’t readable, don’t approve it automatically. Send it to a human reviewer or mark it as undecided. |
| l23 | 比如客服回答没有唯一标准答案，就留一些开发时没拿去调裁判、又接近真实对话的题，让人检查错放和错拦。数学题能核对答案，代码能跑测试，就再用这些办法核对。 | Customer-service replies may have no single right answer, so have people review real cases held out during development for bad approvals and rejections. For math, check reference answers. For code, run tests. |
| l24 | 以后只要换了模型、提示词或评分规则，或者题目类型、数据分布变了，就重新检查一遍，旧结果不能直接套用。 | Repeat the audit whenever you change the model, prompt, or scoring rules, or when the question types or data distribution change. Don’t reuse the old audit results. |

### s7 换顺序，再问一次
| 句号 | 中文 | English |
|---|---|---|
| l25 | 回到开头。别只问裁判谁赢，还要问：换个顺序，它还这么判吗？ | Don’t just ask the judge who won. Ask whether it makes the same choice when the answers trade places. |
| l26 | 今天就可以用现有的评测做一次检查：把答案换个顺序，再评一遍。先看两次结果稳不稳定，再另外检查判得对不对。 | If you already evaluate answers this way, run each pair in both orders today. First check whether the two verdicts agree, then separately check whether the judge is actually right. |
