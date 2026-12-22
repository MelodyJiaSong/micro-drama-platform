# 讲稿（中英对照）

### s1 谁在评什么？（冷开场）
| 句号 | 中文 | English |
|---|---|---|
| l01 | LLM as a Judge，就是让大语言模型当裁判，按你给的标准评价一条回答。你也可以给它两条回答，让它选出更好的那条。 | LLM as a judge means using a large language model to grade an answer against criteria you set. You can also give it two answers and ask which is better. |
| l02 | 比如你在做代码助手。第一次调用模型，让它审代码。它写了条评论，“按用户编号去重就行。”第二次调用模型，问的是，这条评论把问题讲清楚了吗？ | Say you’re building a coding assistant. On the first call, it reviews some code and writes, “Count each user ID once.” On the second call, you ask the model, “Did that comment explain the bug?” |

### s2 人和模型怎么判？
| 句号 | 中文 | English |
|---|---|---|
| l03 | 换成两位工程师来评，一位可能说，改法对，能过。另一位说，连错在哪儿都没讲，怎么能过？两个人其实在回答不同的问题。 | One engineer might say, “That fix works. I’d pass it.” Another might ask, “How can it pass if it never says what went wrong?” They’re answering different questions. |
| l04 | 同事能翻需求单，能找你问，可每次重读几百条评论，很费时间。模型能批量重评。不过，咱们这次没给它接工具。需求没传，它看不到。标准没写清，它可能把同一个错犯几百次。 | A teammate can check the ticket or ask you, but rereading hundreds of comments takes time. A model can grade them in batches. Our judge has no tools, so it can’t fetch a missing ticket. With vague criteria, it might repeat one mistake hundreds of times. |

### s3 准备样本和依据（章节 experiment）
| 句号 | 中文 | English |
|---|---|---|
| l05 | 咱们分四步做个裁判。第一步，准备样本和依据。刚才那条评论，对应的需求是统计今天登录的人数。少了这条需求，你怎么知道该数人，还是该数登录次数？ | Let’s build our first judge in four steps. First, gather examples and evidence. The ticket for that review asks how many people logged in today. Without it, counting logins would make sense too. |
| l06 | 今天只有三条记录，小林登录两次，小周一次。跑一下原来的查询，它数的是行，结果是三。按用户编号去重再数，结果是二。 | Three records. Lin logged in twice, Zhou once. Run the original query and it counts three rows. Count distinct user IDs and you get two. |
| l07 | 返回值是不是二，写个断言就能测。可助手说的那句“按用户编号去重就行”，有没有解释为什么多算了一个人？这才是咱们要评的。 | An assertion checks whether the query returns two. Our assistant wrote, “Count each user ID once.” Did that explain why we counted an extra person? That’s what we’re grading. |
| l08 | 实际做的时候，多找些真实的代码和评论，请工程师各自评一遍。有分歧，就对着需求和测试结果讨论。先留一批题做验收，调提示词时别碰。 | Collect real code and review comments. Have engineers grade them independently. Where they disagree, check the ticket and test results together. Set some cases aside before you start tuning the prompt. |

### s4 写清评分标准（章节 lens）
| 句号 | 中文 | English |
|---|---|---|
| l09 | 第二步，把评分标准写清楚。我们拿同一句评论试了两种问法。问改法对不对，模型判通过。问有没有解释人数为什么偏高，模型判不通过。 | Second, define a pass. We tried two questions on that same comment. Is the fix correct? The model passed it. Does it explain the overcount? The model failed it. |
| l10 | 所以，别只问“这条评论有帮助吗”。把“讲清楚”拆成两点。同一个人登录多次，被重复计算了。这会让人数偏高。评论把两点都说出来才算过。这就是评分标准，英文叫 Rubric。 | “Was this helpful?” leaves too much open. Our rubric requires two things. The comment has to say that repeat logins count the same person more than once, and that this inflates the user count. |
| l11 | 再看这条，“小林登录两次，被算成了两个人，人数多算了一个。”没提怎么改，可原因和影响都讲清楚了。模型这次就判通过。 | Try this one. “Lin logged in twice and got counted as two people. That puts the total one too high.” The judge passed it. It explains both cause and effect without suggesting a fix. |

### s5 调用模型，检查结果（章节 real）
| 句号 | 中文 | English |
|---|---|---|
| l12 | 第三步，调用裁判，检查返回结果。把需求、原查询、数据和测试结果放在一起，作为背景。评分标准单独写。助手的评论放在另一个字段里，只当作要评的内容。 | Third, call the judge and check its response. Give it the ticket, original query, data and test results as context. Keep the rubric separate. Put the comment in its own field and treat it as data. |
| l13 | 让模型用 JSON 返回三样东西。拿第一条来说，判定是不通过，引用的原话是“按用户编号去重就行”，理由是只给了改法，没解释为什么多算。 | Ask for three things in JSON. For that first comment, the verdict was fail. The quote was “Count each user ID once.” The reason? It gave a fix without explaining the overcount. |
| l14 | 假如它引用的是“测试返回三，预期二”呢？数字没错，可这话是测试里写的。程序要检查返回格式，还得回到评论里找这段原话。找得到，也不保证判得对。 | Suppose the judge quotes “Actual three, expected two.” Those numbers came from the test. Have your code check the format and look for the quote in the comment. Even with an exact match, the verdict could be wrong. |
| l15 | 比如，漏传了需求，没法判断，让裁判先不下结论，这叫弃判。弃判和输出无效要分开记，都交给人复核。材料齐全，评论没讲清楚，那就判不通过。 | If the ticket is missing and the judge can’t decide, have it abstain. Track abstentions and invalid responses separately for human review. A missing explanation in the comment itself is a fail. |

### s6 验收裁判（章节 fix）
| 句号 | 中文 | English |
|---|---|---|
| l16 | 第四步，验收裁判。拿出刚才留的题，先别给模型看人工结论。等它判完，逐条对照。坏评论里，有多少被放过了？好评论里，又有多少被错拦了？ | Fourth, test the judge. Run the cases you saved without showing it the human labels. Compare the verdicts one by one. How many bad comments passed? How many good ones failed? |
| l17 | 为什么要分开算？假设一百条评论里，工程师判了九十条好，十条坏。我写个程序，一律判通过。跟人有九成一致，可那十条坏评论，一条也没拦住。 | Why separate them? Imagine engineers passed ninety comments and failed ten. I can write a program that passes everything. It agrees with them ninety percent of the time and misses every bad comment. |
| l18 | 翻开错例。要是只给改法的也被放过了，就在调试时加上刚才那一正一反两个例子，写明理由。改完，再换一批没用过的题来验。 | Look at the mistakes. Did a fix with no explanation slip through? Add our two contrasting examples to the prompt and explain each verdict. Then test again on fresh cases. |
| l19 | 两种错误都少到团队能接受了，再固定裁判的模型版本和提示词。让新旧助手审同一批代码，用这个裁判分别给两版评论判分。哪几条从不过变成了过？哪几条退步了？挑出来看看。 | Once both error rates are acceptable, lock the judge’s model version and prompt. Have both assistant versions review the same code. Grade each version separately. Spot-check the cases where the verdict changed. Which got better? Which got worse? |
| l20 | 还记得“按用户编号去重就行”吗？改法对，原因没讲。工程师先把这两件事分清，再验证模型也分得清，就能让它批量检查，哪些评论真把原因讲明白了。 | Remember “Count each user ID once”? Good fix. No explanation. Once your team agrees on that distinction and you’ve checked that the judge gets it too, you can use it to check hundreds of explanations. |
