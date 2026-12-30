
### s1 谁来评审 AI？（冷开场）
| 句号 | 中文 | English |
|---|---|---|
| l01 | 明明只有两个人登录，报表上却写着三个人。负责审代码的 AI 留了句评论，逻辑正确，建议把表名写得更清楚。这样的评审，你给几分？ | Two people logged in. The dashboard says three. Your AI code reviewer left this comment. “The logic is correct. Consider a clearer table name.” How would you grade that review? |
| l02 | 假设你在开发这款代码助手。每改一次提示词，你都想知道，上次没讲清楚的错误，这回有多少讲明白了？要靠同事来评，每改一次，就得重读几百条评论。 | Imagine you’re building this code assistant. You tweak the prompt. Think of the bugs the assistant struggled to explain last time. How many can it explain clearly now? Your team might have to read hundreds of comments all over again. |
| l03 | 你也可以让另一个大语言模型，按你给的标准，逐条评价这些评论。这就叫大模型当裁判，英文叫 LLM as a Judge。 | You could ask another large language model to evaluate each comment against criteria you set. That’s what people mean by LLM as a judge. |

### s2 人看了什么？（章节 problem）
| 句号 | 中文 | English |
|---|---|---|
| l04 | 可同事会先打开需求单。裁判要是只看到那条评论，能知道报表该统计什么吗？ | Your teammate would open the ticket first. If the judge sees only the comment, can it tell what the dashboard should count? |
| l05 | 咱们跟着同事查一遍。需求写的是，今天有多少人登录过？同一个人登录好几次，也只算一个人。 | Let’s open that ticket. How many people logged in today? Each person counts once, no matter how often they logged in. |
| l06 | 今天的登录表里，一行代表一次登录。小林早上来了一次，下午又来了一次。小周只来了一次。三行记录，两个人。 | Today’s table has one row per login. Lin logged in once this morning and again this afternoon. Zhou logged in once. Three rows, two people. |

### s3 错在哪儿？（章节 experiment）
| 句号 | 中文 | English |
|---|---|---|
| l07 | 代码里这句 SQL 用的是 count 星号。它数的是行。咱们跑一下，结果是三。把它改成按用户编号去重再数，结果就是二。 | The SQL query uses count star. That counts rows. Run it and we get three. Count distinct user IDs instead and we get two. |
| l08 | 你可能会问，写个单元测试，断言结果等于二，不就完了吗？对，要验证这段查询在这组数据上算得对不对，这就够了。 | So why not just write a unit test and assert that the result equals two? You can. That tells us whether the query gets this example right. |
| l09 | 可咱们在开发代码助手。咱们想测的是，助手写的这条评论，有没有把人数为什么算多了，给开发者讲明白？ | But we’re building the code assistant. We want to know if its review explains to the developer why the dashboard counted too many people. |
| l10 | 假设你只问裁判，这条评论写得怎么样？满分十分，你给几分？裁判可能觉得改表名的建议很具体，给了八分。可助手却说逻辑正确，根本没发现这个错误。 | Suppose we just ask the judge to rate the review out of ten. It might give that review an eight for suggesting a clearer table name. But the assistant said the logic was correct. It missed the bug entirely. |

### s4 怎样教模型判？（章节 lens）
| 句号 | 中文 | English |
|---|---|---|
| l11 | 怎么让裁判看出这个错？把需求和原来的 SQL 给它，让它看一眼这三行登录记录，再看看跑出来的结果。最后，把助手的评论也给它。 | How can we help the judge spot that mistake? Show it the ticket and the original query. Let it see the three login records and the actual test results. Then give it the assistant’s comment. |
| l12 | 材料齐了，还得说清楚怎样才算通过。这套评分标准，英文叫 Rubric。咱们只查这条评论有没有解释清楚这个错误。 | Now spell out what it takes to pass. Those criteria are your rubric. Here we only care whether the review explains this particular bug. |
| l13 | 怎么才算解释清楚？得说到同一个人登录多次，会被重复计算，还得指出这会让人数偏高。少了哪一点，这一项都不通过。 | What would a good explanation cover? It should say that someone who logs in twice gets counted twice, and that this inflates the user count. Leave out either point and the review fails this check. |
| l14 | 拿开头那条评论试试。让裁判先说过没过，再引一句评论里的原话，说说为什么。比如，不通过。助手说，逻辑正确。它没指出小林被算了两次，也没说人数多算了一个。 | Let’s ask for a verdict and a quote to back it up. For the first comment, we’d expect something like this. Fail. The assistant said, “The logic is correct.” It never mentioned that Lin was counted twice or that the total was one too high. |

### s5 换句话试试（章节 real）
| 句号 | 中文 | English |
|---|---|---|
| l15 | 可只判对这一条还不够。我写了行代码，评论里只要提到去重，就算通过。开头那条没提去重，它也判对了。怎么拆穿这个小把戏？ | Even a simple keyword check gets this one right. I wrote a line of code that passes any review containing the word “deduplicate.” Our first comment never mentions it, so it fails. How could we fool this check? |
| l16 | 同一段 SQL，换条评论。第一条，登录记录不用去重，人数算得没问题。代码看到去重两个字，就放过去了。你看，它把意思读反了。 | Keep the SQL and change the comment. “No need to deduplicate these logins. The user count is correct.” The code sees “deduplicate” and passes the comment. It missed the word “no.” |
| l17 | 第二条，小林登录两次，你就把他算成了两个人，人数多算了一个。这回没说去重，代码给拦了。可这条评论把问题讲明白了，裁判就该让它通过。 | Now try this. “Lin logged in twice, so you counted one person as two. Your total is one too high.” The keyword check rejects it. But that explains the bug, so the judge should pass it. |

### s6 裁判能信吗？（章节 fix）
| 句号 | 中文 | English |
|---|---|---|
| l18 | 要是你已经拿这几条调过裁判，再用原题验收，成绩可能虚高。所以，动手改之前，先留一批没见过的代码和评论。 | If you tune your judge on these examples and then test it on them, the results can look too good. Set aside fresh code and comments before you start tuning. |
| l19 | 让工程师和模型看同样的材料，各自判。工程师之间有分歧，就对照需求和测试结果讨论。等工程师意见一致了，再把模型的判定跟他们的结论逐条对一对。模型放过了几条坏评论？又错拦了几条好评论？ | Have engineers and the judge grade the same material independently. If engineers disagree, have them check the ticket and test results together until they agree. Compare their verdicts with the judge’s. How many poor reviews got through? How many good ones were rejected? |
| l20 | 误判率能接受了，再让新旧两个版本的助手审同一批代码。单元测试查的是，三行记录算出了几个人。用同一个裁判评两版评论，看的就是，谁把多算一个人的原因讲清楚了。 | Once the error rates are acceptable, have both versions of your assistant review the same code. A unit test checks how many people the query counts. Use the same judge on both reviews to see which one explains where that extra person came from. |
