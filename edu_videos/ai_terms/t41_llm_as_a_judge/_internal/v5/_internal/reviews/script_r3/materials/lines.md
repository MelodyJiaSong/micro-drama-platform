# 讲稿（中英对照）

### s1 两种修复都通过了测试
| 句号 | 中文 | English |
|---|---|---|
| l01 | LLM as a Judge，中文叫大语言模型裁判。我们把评价标准交给模型，让它据此评价回答。今天我们做成对比较，每次给它两份回答，请它判断哪一份更好。 | LLM as a Judge means asking a large language model to evaluate responses against a set of criteria. Today we'll use pairwise comparison. We give the model two responses at a time and ask which one is better. |
| l02 | 工程师做代码评审，遇到有争议的改动，可以追问作者，还能补一个测试。换成模型，每次发版都能批量重评。可它只能看到我们给的材料。怎么知道它评得准？ | In a code review, you can ask the author a question or write another test. A model can repeat the review at scale on every release. Here it only sees what we send it. How do we know we can trust the results? |
| l03 | 先请各位当一回评审。一条 SQL 算错了订单总额。现在有两种修复方案，都通过了现有测试。你会批准哪一种？ | Let's start with you as the reviewer. A SQL query gets the order total wrong. Two fixes pass the existing test. Which would you approve? |

### s2 只改一个值（章节 experiment）
| 句号 | 中文 | English |
|---|---|---|
| l04 | 我们在 SQLite 里把订单表和明细表按订单编号连接。每笔订单至少有一条明细。要求很简单，每笔订单的金额只算一次。 | In SQLite, we join orders to line items by order ID. Every order has at least one item. We want each order's amount to count exactly once. |
| l05 | 第一笔一百元，有两条明细。第二笔六十元，有一条明细。连接以后，金额这一列依次是一百、一百、六十。直接加，二百六十，多了一百。 | A hundred-dollar order has two items. A sixty-dollar order has one. After the join, the first two rows each show a hundred dollars. The third shows sixty. Adding them gives us two hundred and sixty. We're a hundred dollars over. |
| l06 | 第一种改法，给求和函数加上 DISTINCT，重复的金额只加一次。第二种，先按订单编号去重，再把金额相加。两种都得到一百六十。只改一个金额，怎么让它们算出不同的结果？ | One fix uses SUM with DISTINCT to count each amount once. The other keeps one row per order ID before summing. Both give us a hundred and sixty. Can you make them disagree by changing just one amount? |
| l07 | 把六十改成一百。现在有两笔一百元的订单，应该收二百元。按金额去重，只剩一百。这里有个关键的区别。订单编号能唯一确定金额，金额却不能唯一确定订单。 | Change sixty to a hundred. The two orders total two hundred dollars. Summing distinct amounts gives us just a hundred. An order ID uniquely determines the amount. The amount doesn't uniquely identify the order. |

### s3 要评价哪种能力（章节 lens）
| 句号 | 中文 | English |
|---|---|---|
| l08 | 算出来对不对，程序已经能验了。两位代码助手都推荐第二种改法。我们请裁判比较一下，谁把理由讲得更清楚？ | Our test checks the arithmetic. Both assistants recommend the second fix. Which review makes a stronger case for it? |
| l09 | 甲说，“连接后订单会重复，先按订单编号去重再求和。”乙说，“同一订单每条明细占一行。两笔订单都是一百，按金额去重就只剩一百，漏了一笔。先按订单编号去重再求和。” | Here's A. “The join can duplicate orders. Keep one row per order ID before summing.” Here's B. “Each item creates a row for the same order. If two orders are each worth a hundred dollars, summing distinct amounts gives you just a hundred. You lose an order. Keep one row per order ID before summing.” |
| l10 | 如果只看修复建议，两条打平。换一套评分标准，也就是 Rubric。技术上正确是前提，接着看两点。解释了连接为什么产生重复行吗？给出了按金额去重会出错的反例吗？按这两点，乙胜。 | On the recommendation alone, it's a tie. Now change the rubric. Require technical accuracy, then ask two questions. Does the review explain where the extra rows come from? Does it give a counterexample to summing distinct amounts? B wins on both counts. |

### s4 两次都选第一条
| 句号 | 中文 | English |
|---|---|---|
| l11 | 隐去作者，把需求、SQL、测试结果、评分标准和两条评论发给裁判。让它选第一条或第二条，质量相当可以判平，材料不足可以弃判。还要引原文作证。程序检查返回值是否合法，引文能不能在对应评论里找到。 | Send the requirement, SQL, test results, rubric and anonymous reviews. Ask for a position, a tie for equal quality or an abstention for missing evidence. Require supporting quotes. Check the output against the allowed values and look up each quote in the corresponding review. |
| l12 | 现在做个对照实验。第一次甲在前，乙在后。另开一个会话，只交换两条评论的位置。假设裁判两次都选第一条。它的判断一致吗？ | Put A first. In a fresh conversation reverse the order and keep everything else fixed. Suppose the judge picks the first review both times. Is that consistent? |
| l13 | 第一次选甲，第二次选乙，赢家变了。这让我们怀疑有位置偏差。可模型本身也可能有波动。要估计顺序的影响，还得保持顺序不变，重复评几次，看看平时有多容易改判。 | It chose A, then B. That suggests position bias. But judgments can vary between runs. Repeat the original order too, so you can compare how often the decision changes with and without a swap. |

### s5 一致率能说明什么（章节 real）
| 句号 | 中文 | English |
|---|---|---|
| l14 | 在介绍 MT-Bench 的论文里，研究者让 GPT 三点五给每道首轮题生成两个相近的回答，再交给 GPT 四做换序实验。 | In the MT-Bench paper, Zheng and colleagues had GPT three point five generate two similar answers to each first-turn question. GPT four judged them in both orders. |
| l15 | 看表二，使用默认提示词时，百分之六十五的题前后判定一致。百分之三十两次都选第一条，百分之五两次都选第二条。 | Look at table two. With the default prompt, judgments were consistent in sixty-five percent of cases. In thirty percent the judge picked the first answer twice. In five percent it picked the second twice. |
| l16 | 那百分之六十五能当成准确率吗？回到刚才的例子。假如裁判先选第一条，换序后选第二条，两次选的都是甲。它非常一致，可按我们的评分标准，两次都判错了。 | Is that sixty-five percent accuracy? Imagine our judge picks the first review, then the second after the swap. It picked A twice. That's perfectly consistent and wrong both times under our rubric. |

### s6 哪些判决可以自动采纳（章节 fix）
| 句号 | 中文 | English |
|---|---|---|
| l17 | 现在给裁判做验收。假设我们留出一百对评论，调提示词时没用过。工程师按同一套标准各自盲评，有分歧的交给另一位工程师仲裁。模型看不到人工结论。 | Imagine a hundred pairs held out during prompt development. Engineers review them independently and blind, using the same rubric. Another engineer settles disagreements. We keep those decisions hidden from the model. |
| l18 | 八十对两次都选出同一个赢家，十对两次都判平，还有十对前后冲突。算换序一致率，平局也算一致，九十除以一百，百分之九十。 | Eighty pairs have the same winner in both orders. Ten are ties both times. Ten have conflicting decisions. Stable ties count toward consistency, so that's ninety out of a hundred, or ninety percent. |
| l19 | 假设我们只自动采纳赢家稳定的判决。平局和冲突都交给人，得看二十对。自动裁决覆盖了八十对。这里面有七十二对跟人工一致，七十二除以八十，又是百分之九十。 | Suppose we automate only decisions with a stable winner. People review the other twenty pairs. That gives us eighty percent coverage. Of those eighty automated decisions, seventy-two agree with the engineers. That's ninety percent again. |
| l20 | 请注意这两次的分母。第一次看全部一百对，问模型跟自己是否一致。第二次只看准备自动采纳的八十对，问模型跟人是否一致。还有八对会被自动采纳，却跟人工结论相反。 | Watch the denominators. Across all hundred pairs, did the judge agree with itself? Among the eighty we'd automate, did it agree with people? Eight decisions would go through automatically against the engineers' judgment. |
| l21 | 如果其中一对选了甲，我会请裁判指出，甲的哪句话解释了两笔等额订单为什么会少算一笔？回去看原文，找不到。这就给了我们下一轮验收要专门测的一类错误。改法说对了，裁判就以为理由也讲清楚了。 | If one of those decisions favored A, I'd ask for the exact sentence in A that explains why two equal amounts cost us an order. There isn't one. Now we have a failure to test for next time. Does the judge give credit for an explanation just because the fix is correct? |
