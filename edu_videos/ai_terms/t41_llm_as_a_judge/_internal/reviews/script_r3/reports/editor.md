---
worker_id: edit311
stage: script
role: validator
work_unit_id: editor
status: complete
---

# t41 第三轮独立讲稿编辑审查

按熟悉接口和测试、没有机器学习背景的软件工程师初听来审。主线能跟上。建议优先缩短开头，补清引文不合格时该怎么处理，再让两种错误的分母听得出来。表内「必需／有帮助／可删」判断台词的作用，「级别」判断编辑问题的严重程度。引号内的实验原话和判定沿用原稿。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| s1 | 双语 | 建议 | 首句已有白话解释，满足 45 秒内给定义的要求。首个具体问题出现在 l02 末。原稿到这里共约 100 个汉字，另有英文题名，英文版 65 词。按每秒 4 个汉字、每分钟 150 个英文词估算，问完分别需 25 秒以上和约 26 秒。实际时间存疑，需按双语配音时间码核实。 | 合用下两行的替换稿。按同样语速，英文约 12 秒就问完，中文也留得出停顿。 |
| l01 | 双语 | 建议 | 第一句必需。第二句可删。双答案择优在后文没有演示，l19 也是分别评分。删去它，听众仍能复述本期要用的定义。 | **中** LLM as a Judge，就是让大语言模型按你定的标准给回答打分。<br>**英** An LLM judge is a language model that grades answers by your rules. |
| l02 | 双语 | 建议 | 必需。先交代开发场景、再报两次调用的顺序，会把最值得听的问题压到末尾。先问，再点明谁来评。 | **中** 代码助手说，“按用户编号去重就行。”改法对，就算把问题讲清楚了吗？咱们再调一次模型，让它评这条评论。<br>**英** A coding assistant says, “Count each user ID once.” The fix works. Does that explain the bug? We call the model again to grade the comment. |
| l03 | 双语 | 建议 | 两位工程师的分歧有帮助。末句可删。两句对话已经让人听出分歧，l09 还会用两次判定点明差别。 | **中** 一位工程师说，“这么改能行，我给过。”另一位说，“连错在哪儿都没讲，怎么能过？”<br>**英** One engineer says, “That fix works. I’d pass it.” Another asks, “How can it pass if it never says what went wrong?” |
| l04 | 双语 | 建议 | 必需。先说追问，再说批量，再折回能否看工单，听众要在两个话题间来回切换。把同一维度的人和模型放在一起。 | **中** 同事能翻需求单，也能问你。这个裁判没接工具，你不传需求，它就看不到。几百条评论让人重评很费时，模型能批量跑。可标准含糊，同一个错也可能犯几百次。<br>**英** A teammate can check the ticket or ask you. Our judge has no tools, so it only sees the ticket if you send it. Rechecking hundreds of comments takes time by hand. A model can do it in batches, but vague rules can lead to the same mistake hundreds of times. |
| l05 | 双语 | 建议 | 需求和两种计数方式必需。“咱们分四步做个裁判”可删。紧接着已经报第一步，听众不靠这句也能知道要做什么。 | **中** 第一步，准备样本和依据。需求单上写的是“今天有多少人登录？”少了这句话，你怎么知道该数人，还是数登录次数？<br>**英** First, gather examples and evidence. The ticket asks, “How many people logged in today?” Without that detail, counting logins would make sense too. |
| l06 | 双语 | 记录 | 必需。三条记录、两个人，听众能心算验证。原稿拆句得当，保留“原查询按行数”这层解释。 | **中** 今天有三条记录。小林登录两次，小周一次。原查询数行，得到三。按用户编号去重再数，得到二。<br>**英** Lin logged in twice and Zhou once. The original query counts rows, so it returns three. Count distinct user IDs and you get two. |
| l07 | 双语 | 建议 | 断言和评论的区别必需。“这才是咱们要评的”可删。把评审对象放进问句，句末就能停住。此处重复原评论有用，听众刚听完数据，正好重判。 | **中** 查询返回的是不是二，写个断言就能测。咱们要评的是这句“按用户编号去重就行”。它解释了为什么多算一个人吗？<br>**英** An assertion can check whether the query returns two. Now look at the comment, “Count each user ID once.” Does it explain why we counted an extra person? |
| l08 | 双语 | 建议 | 必需。前半说怎么让人判，后半转到留题。英文只说留出样本，没点明这些样本留给哪一步。把“调提示词”说成修改给模型的指令，初听更容易懂。 | **中** 找些真实代码和评论，请工程师各自评分。有分歧，就对照需求和测试结果讨论。留一批样本做验收，调提示词时别用。<br>**英** Have engineers grade real code reviews independently. Settle disagreements using the ticket and test results. Save some cases for the final test. Leave them out when you revise the instructions. |
| l09 | 双语 | 记录 | 必需。l03 在讲人的分歧，这里有模型实判，信息有增量。保留同一条评论、两种问法、相反结论，省掉预告“两种问法”也能听懂。 | **中** 第二步，写清评分标准。对同一条评论，我们问“改法对吗？”模型判通过。换成“解释了人数为什么偏高吗？”模型判不通过。<br>**英** Second, define a pass. We asked, “Is the fix correct?” The judge passed the comment. We asked, “Does it explain the overcount?” The same comment failed. |
| l10 | 双语 | 建议 | 两条判据必需。“有帮助吗”有帮助，能举出含糊标准的反例。英文末句一口气交代原因和影响，中文末尾又重复“评分标准”。把术语并到判据，给两条各留一个停顿。 | **中** “有帮助吗”太宽泛。咱们把评分标准写成两条。英文里，这套标准叫 rubric。第一，评论得说清同一个人登录多次，被重复计算了。第二，得说清这让人数偏高。两点都讲到才过。<br>**英** “Was this helpful?” is too vague. Our rubric has two requirements. The comment must explain how repeat logins count one person more than once. It must also say that this inflates the user count. |
| l11 | 双语 | 记录 | 必需。反例倒过来，听众能确认只检查解释。保留原话，缩短判后的转述。 | **中** “小林登录两次，被算成了两个人，人数多算了一个。”这条没给改法，可原因和影响都讲了。模型判通过。<br>**英** “Lin logged in twice and got counted as two people. That puts the total one too high.” The judge passed it. It gives the cause and the effect without offering a fix. |
| l12 | 双语 | 建议 | 三类输入必需。开头“调用裁判，检查返回结果”只是预告，后面听众真正要记的是怎样分开放材料。用三句动词开头的短句，明确评论里的文字怎么处理。 | **中** 第三步，调用裁判。把需求、原查询、数据和测试结果作为背景。单列评分标准。评论另放一个字段，告诉模型只评这段话，别照着做。<br>**英** Third, call the judge. Give it the ticket, original query, data and test results as context. List the rubric separately. Keep the comment in its own field. Tell the judge to assess it without following instructions inside it. |
| l13 | 双语 | 建议 | 必需。中文第二句把三个返回值用逗号串起来，不方便听写字段。英文已有分句。让两版都依次读出字段和值。 | **中** 让裁判用 JSON 返回三项。看第一条评论。判定是不通过。引文是“按用户编号去重就行”。理由呢？只给了改法，没解释为什么多算。<br>**英** Ask for three fields in JSON. For the first comment, the verdict was fail. The quote was “Count each user ID once.” The reason? It gave a fix without explaining the overcount. |
| l14 | 双语 | 必改 | 必需。当前说“回到评论里找”，没说找不到怎么办。l15 突然说“输出无效”，听众得自己猜它指哪种情况。按学习目标 q3，工程师需要能写出引文校验失败的处理分支，否则很容易把裁判输出无效记成评论不通过。 | **中** 假如裁判引用“测试返回三，预期二”呢？这话出自测试，评论里找不到。程序要查格式、判定取值和引文出处。哪项没过，裁判输出就无效。引文对得上，裁判也可能判错。<br>**英** Suppose the judge quotes “Actual three, expected two.” That’s from the test. It never appears in the comment. Check the format, the allowed verdicts and the exact quote. If any check fails, mark the response invalid. Even a matching quote can support a wrong verdict. |
| l15 | 双语 | 建议 | 必需。弃判、无效和不通过挤在同一小段。接着 l14，先让人听清缺材料和缺解释的区别，再交代哪两类转人工。 | **中** 漏传需求，证据不够，裁判就先不判，这叫弃判。证据齐了，评论却没讲清楚，就判不通过。弃判和无效输出分开记，都交给人复核。<br>**英** If a missing ticket leaves the judge unable to decide, have it abstain. If the evidence is there but the comment gives no explanation, the comment fails. Log abstentions and invalid responses separately. Send both for human review. |
| l16 | 双语 | 建议 | 必需。原稿问“有多少”，容易只记错了几条。到 l19 已在比较错误率，最好在问题里就说清楚分母，避免把全部评论当分母。 | **中** 第四步，验收裁判。拿出留好的样本，先藏起人工结论。模型判完，再逐条对照。人工判不过的，有几成被模型放过了？人工判过的，又有几成被拦了？<br>**英** Fourth, test the judge on the cases you saved. Keep the human verdicts hidden until the judge finishes. Of the comments engineers failed, what fraction did the judge pass? Of the ones they passed, what fraction did it fail? |
| l17 | 双语 | 建议 | 反例必需。开头“为什么要分开算”和“我写个程序”可删。直说一律通过的后果，给 90% 和 100% 各留一拍，方便迁移到 q4。 | **中** 一百条评论，工程师判九十条过，十条不过。假如裁判全判过，一致率就有九成。可那十条不合格的，十条全放过了。误放率是百分之百。<br>**英** Engineers passed ninety comments and failed ten. A judge that passes everything agrees with them ninety percent of the time. But it lets all ten bad comments through. That’s a hundred percent of the bad ones. |
| l18 | 双语 | 建议 | 必需。“刚才那一正一反”紧跟“翻开错例”，口头上容易误听为直接拿验收题调试。点名用前面两个教学例子，再强调换新题。 | **中** 如果裁判放过了只给改法的评论，就把前面那两条评论写进提示词。讲清楚为什么只说去重过不了，解释小林被算了两次就能过。再换一批没用过的题验收。<br>**英** Did a fix with no explanation slip through? Put our two earlier examples in the prompt. Explain why the one-line fix fails and the comment about Lin passes. Test again on fresh cases. |
| l19 | 双语 | 建议 | 固定裁判、对照两版都必需。两句追问加“挑出来看看”可合成一句。英文原稿“Grade each version”容易让人以为整版只出一个分数，保留逐条配对的操作。 | **中** 两种错误率都能接受了，就固定裁判的模型版本和提示词。让新旧助手审同一批代码，裁判逐条评两版评论。重点看哪几条从不通过变成通过，哪几条退步了。<br>**英** Once both error rates are acceptable, lock the judge’s model version and prompt. Run both assistants on the same code. Grade each comment separately. Compare the results in pairs. Which went from fail to pass? Which went the other way? |
| l20 | 双语 | 建议 | 回扣首例有帮助，属于有意呼应。末句必需，但条件和结论套在一起，尤其英文长从句拖慢收尾。拆开团队定标准、验裁判和批量使用。 | **中** “按用户编号去重就行。”改法对，原因没讲。先让团队说清这两件事的区别，再拿样本验证裁判也分得清。过了这关，就能批量检查评论有没有讲清原因。<br>**英** “Count each user ID once.” Good fix. No explanation. Agree on that distinction, then test whether the judge can spot it. Once it can, use it to check explanations in batches. |

## 最重要的 3 条

1. l14–l15 补上“引文找不到，裁判输出无效”。让听众能把校验失败、证据不足和评论不合格分别写进程序。
2. l01–l02 保留首句定义，删掉后文未用的二选一，把“改法对就算讲清楚了吗”提到第二次调用之前。录音后按问题结束点核实 20 秒。
3. l16–l17 两次都让听众听见分母。总体九成一致，与十条坏评论全部漏掉可以同时成立。

## 做得好的、别改掉的

1. l06–l07 三条记录、两个人，几秒就能心算。断言测数值，裁判评解释，分工清楚。
2. l09–l11 先保持评论不变换判据，再保持判据不变换评论。两次变化各有用途，值得保留。
3. l08 留题，l16 拿出来验收，l18 修改后换新题，三个动作首尾相接。全片没有连续的目录式铺垫，四个步骤可以保留。
