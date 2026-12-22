# 讲稿（中英对照）

### s1 谁在评什么？（冷开场）
| 句号 | 中文 | English |
|---|---|---|
| l01 | LLM as a Judge，就是让大语言模型当裁判，按你定的标准评价一条回答。 | LLM as a judge means using a large language model to grade an answer against criteria you set. |
| l02 | 代码助手说，“按用户编号去重就行。”改法对，就算把问题讲清楚了吗？咱们再调一次模型，让它评这条评论。 | A coding assistant says, “Count each user ID once.” The fix works. Does that explain the bug? We call a model again to grade the comment. |

### s2 人和模型怎么判？
| 句号 | 中文 | English |
|---|---|---|
| l03 | 如果只问两位工程师，“这条评论能过吗？”一个可能说，“这么改没错，能过。”另一个说，“连错在哪儿都没讲，怎么能过？”一个看改法，一个看解释。 | Ask two engineers, “Would you accept this comment?” One says, “Sure, the fix works.” The other asks, “How can it pass if it never explains the bug?” They’re grading different things. |
| l04 | 同事能翻需求单，也能找你追问。咱们这个裁判没接工具，你不传需求，它就看不到。每改一版助手，人得重新看几百条评论。模型能批量评，可标准没写清，它也可能把同一个错犯几百次。 | A teammate can open the ticket or ask you. Our judge has no tools, so it only sees the ticket if you send it. Each update means hundreds of comments to read. Models can grade in batches, but one vague rule can cause hundreds of mistakes. |

### s3 准备样本和依据（章节 experiment）
| 句号 | 中文 | English |
|---|---|---|
| l05 | 咱们分四步做出第一版。第一步，准备样本和依据。需求单上写着，“今天有多少人登录过？”少了这句话，你怎么知道要统计登录人数，还是登录次数？ | Let’s build our first judge in four steps. First, gather examples and evidence. The ticket asks, “How many people logged in today?” Without it, counting logins would make sense too. |
| l06 | 这张表只存今天的登录记录，每人有个唯一的用户编号。小林登录两次，小周一次。原查询统计行数，跑出来是三。按用户编号去重再数，结果是二。 | This table holds only today’s logins. Each user has a unique ID. Lin logged in twice and Zhou once. The original query counts three rows. Counting distinct IDs gives us two. |
| l07 | 查询返回的是不是二，写个断言就能测。可助手说的那句“按用户编号去重就行”，有没有解释为什么多算了一个人？这才是咱们要评的。 | An assertion checks whether the query returns two. We’re grading the comment, “Count each user ID once.” Does it explain why we counted an extra person? |
| l08 | 找些真实的代码和评论，按需求单分两批。一批拿来调试，让工程师各自试评，看看分歧在哪儿。另一批留着验收，调提示词时别用。 | Group real code and comments by ticket. Have engineers grade one set independently and compare notes. Save the other tickets for testing. Keep them out of prompt tuning. |

### s4 写清评分标准（章节 lens）
| 句号 | 中文 | English |
|---|---|---|
| l09 | 第二步，写清评分标准。我们让模型在同一批评审里，给“按用户编号去重就行”这句话判了两次。改法对不对？通过。有没有解释人数为什么偏高？不通过。 | Second, define a pass. In one batch, we had a model grade the same Chinese comment two ways. Did it give the right fix? Yes. Did it explain the overcount? No. |
| l10 | 只问“有没有帮助”，给个改法可能就够了。咱们把“讲清楚”拆成两点。同一个人登录多次，被重复计算了。这会让人数偏高。两点都说到才算过。这就是评分标准，英文叫 Rubric。 | Ask “Was it helpful?” and a fix might be enough. Our rubric requires two points. The query counts the same person again each time they log in. That makes the user count too high. |
| l11 | 比如，“小林登录两次，被算成了两个人，人数多算了一个。”没提怎么改，可原因和影响都说清楚了。模型这次就判通过。 | “Lin logged in twice and got counted as two people. That puts the total one too high.” The judge passed this comment. It explains both cause and effect without suggesting a fix. |

### s5 调用模型，检查结果（章节 real）
| 句号 | 中文 | English |
|---|---|---|
| l12 | 第三步，调用裁判，检查返回结果。把需求、原查询、数据和测试结果作为背景。评分标准单独写。再用一个字段放助手的评论，让模型把它当作待评的内容。 | Third, call the judge and check its response. Send the ticket, original query, data and test results as context. Keep the criteria separate. Treat the comment as data in its own field. |
| l13 | 让模型用 JSON 返回判定、引文和理由。第一条判了不通过，引用的原话是“按用户编号去重就行”。理由是只给了改法，没解释为什么多算。 | Ask for a verdict, a quote and a reason in JSON. The judge rejected our first comment. The quote translates to “Count each user ID once.” It gave a fix without explaining the overcount. |
| l14 | 程序先查格式。判定只收三种，通过、不通过，或者弃判。前两种都得引用评论原话。假如它引用“测试返回三，预期二”，这话出自测试，评论里找不到，裁判的输出就无效。 | Check the format. Accept only pass, fail or abstain. A pass or fail needs an exact quote from the comment. “Actual three, expected two” comes from the test, so that response is invalid. |
| l15 | 缺了需求，没法判断，就让模型弃判，说明缺什么，引文可以留空。弃判和无效输出分开记，都交给人复核。材料齐全，评论没讲清楚，那就判不通过。 | If a missing ticket prevents a decision, have the judge abstain and say what’s missing. The quote can be null. Track abstentions and invalid replies separately for human review. With all the evidence available, a missing explanation is a fail. |

### s6 验收裁判（章节 fix）
| 句号 | 中文 | English |
|---|---|---|
| l16 | 第四步，验收裁判。引文对得上，判定也可能错。拿出留好的题，让工程师按那两条标准各自评，有分歧再对照原文讨论。模型看同样的材料，看不到人工结论。两边判完再对照。 | Fourth, test the judge. An exact quote doesn’t guarantee a correct verdict. Have engineers grade the reserved cases independently using both criteria. Resolve disagreements against the original text. Give the model the same evidence without the human labels, then compare. |
| l17 | 人工判不合格的，模型放过了多少？合格的，又错拦了多少？假设一百条里，九十条合格，十条不合格。写个程序，全部放行。跟人工判断一致的有九成，可该拦的十条全放过了。 | How many inadequate explanations slipped through? How many good ones got blocked? Suppose engineers approve ninety out of a hundred comments. A program that passes everything gets ninety percent agreement and misses all ten failures. |
| l18 | 还得看有多少条能判出通过或不通过。要是全都弃判，误放和误拦都是零，可人工一条也没少看。 | Check how many cases get a valid pass or fail. A judge that always abstains makes no wrong calls, but people still have to read every comment. |
| l19 | 如果裁判放过了只给改法的评论，就把开头那条和小林那条写进提示词，说明一条为什么不过，另一条为什么过。改完，再换一批没用过的题验收。 | Did a fix without an explanation slip through? Add our two earlier examples to the prompt. Explain why the one-line fix fails and the comment about Lin passes. Retest on fresh cases. |
| l20 | 两种错误率和人工复核量都能接受了，就固定裁判的模型版本和提示词。下次升级助手，让新旧两版审同一批代码。裁判逐条评，再抽查那些判定变了的评论。 | Once both error rates and the review workload are acceptable, keep the judge’s model version and prompt fixed. Next time you update your assistant, run both versions on the same code. Grade each comment separately and spot-check the cases where verdicts changed. |
| l21 | “按用户编号去重就行。”改法对，原因没讲。人先定好要查什么，再用样本验证裁判也分得清，最后才让它批量评。 | “Count each user ID once.” Good fix. No explanation. Decide which matters, test whether your judge can tell the difference, then use it to grade comments in batches. |
