---
worker_id: en311b
stage: script
role: validator
work_unit_id: native_en
status: complete
---

# T41 第四轮英文旁白盲审

按熟悉代码评审、没有机器学习训练的开发者第一次听讲来判断。只审英文文字，未听录音。21 句均能理解，未见必改项。9 句略别扭，12 句自然。表中对前者给出可直接替换的整句，对后者记录听感依据。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l01 | en | 记录 | 自然。LLM 后面马上接全称，grade an answer against criteria 是地道搭配。把开头的术语作为一个语块，means 前略停即可。 | 保留原句。 |
| l02 | en | 建议 | 略别扭。The fix works 后面的 that 容易指向「修法有效」这件事。a model again 则默认听众已听到过一次模型调用，前面只提到助手说了一句话。直接点出评论和第二次调用更清楚。 | A coding assistant leaves a comment. “Count each user ID once.” That fixes the bug. But does the comment explain what went wrong? We make a second model call to grade the comment. |
| l03 | en | 记录 | 自然。Would you accept 和 Sure 很像实际评审讨论。两个人的回应各有一个清楚的重音，短反问比概括两套标准更容易听进去。 | 保留原句。 |
| l04 | en | 记录 | 自然。open the ticket 对开发者很直观。so 后半句立即说明没工具有什么后果，最后一句在 but 处换气，hundreds 的重复有作用。 | 保留原句。 |
| l05 | en | 记录 | 自然。四步开场后直接进入需求问题。people 与 logins 的对照让 Without it 中的 it 很容易回指工单。 | 保留原句。 |
| l06 | en | 记录 | 自然。先交代每行表示什么，再举两个人的例子，Zhou once 的省略有平行结构支撑。在 twice 后稍停，three 和 two 分别落在两句里，口头好跟。 | 保留原句。 |
| l07 | en | 记录 | 自然。assertion 和 returns two 属于目标观众的常用词。接着直接说 We’re grading the comment，听众能分清自动测查询结果和评评论这两件事。 | 保留原句。 |
| l08 | en | 建议 | 略别扭。group by ticket 之后的 one set 容易听成只给某一张工单打分。另一组到第三句才出现，末尾又连着两个简短指令。先划出测试用的工单，再交代工程师给剩下的评论打分。 | Group real code and review comments by ticket. Set some tickets aside for testing and leave them out when you’re refining the prompt. For the remaining tickets, ask engineers to grade the comments independently, then compare notes. |
| l09 | en | 建议 | 略别扭。此前听到的是英文评论，the same Chinese comment 突然出现，有一瞬像换了例子。Did it give 的 it 也可能指 model。标明是原文语言，第一问让 comment 做主语。 | Second, decide what counts as a pass. Our first comment was originally in Chinese. In a single batch, we asked the judge two questions about it. Did the comment suggest the right fix? Yes. Did it explain why the count was too high? No. |
| l10 | en | 建议 | 略别扭。Our rubric requires two points 在评分语境里很像「得两分才能过」。下一句直接开始讲查询，听众要自己推断这是评论必须讲出的两个要点。 | If you ask, “Was it helpful?” a fix might be enough. Under our rubric, the comment has to explain two things. The query counts the same person again each time they log in. That makes the user count too high. |
| l11 | en | 记录 | 自然。got counted as two people 是口语，one too high 在刚讲过三和二的语境里好懂。引语结束后略停，再用旁白语气读出判定。 | 保留原句。 |
| l12 | en | 记录 | 自然。四项输入可以顺着列出来，接下来各用一句讲标准和评论的位置。field 和 data 对开发者足够具体，短句在这里适合操作说明。 | 保留原句。 |
| l13 | en | 建议 | 略别扭。verdict 和 quote 都说得清楚，末句 It gave a fix 却可能让人听成裁判给了修法。这里顺势点出第三个字段 reason，能让听众把三个字段听全。 | Ask for a verdict, a quote, and a reason in JSON. The judge marked our first comment as a fail. The quote translates to “Count each user ID once.” The reason? The comment suggests a fix but never explains why the count was too high. |
| l14 | en | 建议 | 略别扭。that response 前面只有孤立的测试引文。听众能猜到问题，但要自己补上「裁判把测试输出当成评论原文引用」这个动作。测试里的 actual 和 expected 可以照原样保留。 | Check the response format. The only valid verdicts are pass, fail, and abstain. For a pass or a fail, the judge must quote the comment exactly. Suppose it quotes “Actual three, expected two.” That’s from the test output, so the response is invalid. |
| l15 | en | 记录 | 自然。第一句把 abstain 放在缺证据的情境中解释，null 对开发者也直观。最后一句起首的 With all the evidence available 清楚标明条件已经变了。 | 保留原句。 |
| l16 | en | 建议 | 略别扭。Resolve disagreements against the original text 像把 check against 和 resolve disagreements 两个搭配拼在一起。最后的 then compare 缺少可听见的比较对象。把工程师和裁判各做什么拆开，会比一连串命令顺口。 | Fourth, test the judge. An exact quote doesn’t guarantee a correct verdict. Ask engineers to grade the comments you set aside. Have them apply both criteria independently. If they disagree, go back to the original text and settle on a verdict together. Give the judge the same evidence, but keep the engineers’ verdicts hidden. Then compare the judge’s verdict with theirs on each comment. |
| l17 | en | 建议 | 略别扭。inadequate explanations 接 slipped through 稍显书面，gets ninety percent agreement 也像读指标名。让程序和工程师直接作比较，九成一致仍然漏掉全部错误这个反差会更响亮。 | How many weak explanations slipped through? How many good ones got rejected? Say engineers approve ninety out of a hundred comments. A program that approves everything would agree with the engineers ninety percent of the time and still miss all ten bad comments. |
| l18 | en | 记录 | 自然。makes no wrong calls 是常用口语。but 后直接落到人还得读每一条，观众听一次就能明白为什么要数有效判定。 | 保留原句。 |
| l19 | en | 记录 | 自然。the one-line fix 和 the comment about Lin 各有清楚的指向，问句后接做法，Retest on fresh cases 作为操作收尾简短得当。 | 保留原句。 |
| l20 | en | 记录 | 自然。Next time you update your assistant 给 both versions 提供了清楚的时间参照，能听出固定裁判、更新助手。首句在 acceptable 后换气，末句在 separately 后轻停即可。 | 保留原句。 |
| l21 | en | 建议 | 略别扭。Good fix. No explanation. 很有节奏，紧跟的 Decide which matters 却字面上变成在「好修法」和「没解释」中选一个。用完整问题点出需要评价的内容，也能给最后三个动作留出气口。 | “Count each user ID once.” Good fix. No explanation. What do you want the comment to do? Suggest a fix, explain the bug, or both? Once you’ve decided, check that your judge can tell the difference. Then you can use it to grade comments in batches. |

### 最别扭的 5 句

1. **l16** 搭配不自然，且 compare 的两方只在上下文中隐含。
2. **l09** 英文听众第一次听说原文是中文，紧接着还要判断 it 指谁。
3. **l10** two points 在评分场景里很容易被听成两分。
4. **l21** which 的两个语言先行项不平行，收束时把最想问的选择说模糊了。
5. **l13** 听到末句才需要判断到底是谁提出了修法。

### 最重要的 3 条

1. **l09、l13** 先说明评论原文是中文，再明确由评论给修法、裁判给判定。这样即使只听英文，也能理解为什么后面需要翻译引文。
2. **l10、l21** 两处都把关注点落在听众想让评论说清什么，避免把「两项要求」听成分值，或把「没解释」听成可选目标。
3. **l16** 让工程师回看原文、商定判定，再和裁判逐条比较。把动作双方说出来，听众能跟住先后关系。

### 做得好的、别改掉的

1. **l03、l05、l06** 工程师的分歧、工单里的问句和三条登录记录互相照应，日常开发语感自然，没有明显翻译腔。
2. **l15、l18** 用缺工单和全都弃判的后果讲清 abstain，没要求听众预先掌握机器学习术语。
3. **l19 至 l21** Lin 的例子和开头的短引语都回来了。Good fix. No explanation. 有明确落点，适合保留。逐句检查未发现需要为绕口音串换词的地方，较长句都有可用的停顿位置。
