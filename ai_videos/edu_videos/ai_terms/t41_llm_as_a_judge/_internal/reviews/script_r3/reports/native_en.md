---
worker_id: en311
stage: script
role: validator
work_unit_id: native_en
status: complete
---

# T41 英文台词盲审

按没有机器学习背景的软件工程师第一次听英文旁白的情境判断。只读了英文台词，以下是朗读判断，未听录音。共 20 句，1 句必改、9 句建议、10 句记录。表内「自然」表示可原样保留，「略别扭」和「明显不顺」均给出整句替换稿。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l01 | en | 记录 | 自然。术语一出口就展开了 LLM，又用两个答案选一个讲清另一种用法。首句略长，重音落在 grade 和 you set，句末换气即可。 | 保留原句。 |
| l02 | en | 记录 | 自然。两次 call 是工程师熟悉的说法，两句引语分别是建议和提问，听得出谁在说话。引语前略停即可。 | 保留原句。 |
| l03 | en | 记录 | 自然。两位工程师都说 pass，恰好能听出他们心里的及格标准不一样。第二位的反问适合一口说完。 | 保留原句。 |
| l04 | en | 建议 | 略别扭。rereading 暗示同一人已读过这批评论。后两句又从批处理跳回工单，再跳到规模，听众得自己把三件事接起来。把人和模型能否查工单放在一起，后面再讲批量判错。 | A teammate can look up the ticket or ask you what you meant. Our judge has no tools, so it can only use what we give it. Reading hundreds of comments takes time. A model can grade them in batches, but if the criteria are vague, it can make the same mistake hundreds of times. |
| l05 | en | 记录 | 自然。four steps 后立即进第一步，没让听众先记一份目录。people 和 logins 的对照能界定两种需求。 | 保留原句。 |
| l06 | en | 建议 | 略别扭。Three records. 后面紧接 Zhou once，两次省略连在一起像念表格。把两人的动作说全，听众更容易记住「三次、两人」。 | Here are three login records. Lin logged in twice, and Zhou logged in once. The original query counts all three rows. Count distinct user IDs and you get two. |
| l07 | en | 记录 | 自然。对这批观众，assertion 无需另开定义。whether the query returns two 和 Did that explain 分成两个问题，最后的 That’s what we’re grading 有清楚的近指。 | 保留原句。 |
| l08 | en | 建议 | 略别扭。code and review comments 后面的 grade them 听来像代码和评论都要打分。命令句连续四次起拍，也略像念操作手册。 | Start with real code reviews. Ask engineers to grade the comments independently. If they disagree, look at the ticket and the test results together. Before you start tweaking the prompt, set aside some examples for testing. |
| l09 | en | 建议 | 略别扭。听到 The model passed it，英语母语者容易先理解成模型自己通过了测试。紧接着的 Does it explain 又要把 it 还原成评论。这里最好让评论做 pass 和 fail 的主语。 | Second, decide what counts as a pass. We asked the judge two questions about that same comment. When we asked, “Is the fix correct?” the comment passed. When we asked, “Does the comment explain why the count was too high?” it failed. |
| l10 | en | 建议 | 略别扭。repeat logins count the same person 把登录行为说成了执行计数的主体。最后一口气里 count、counted 的概念反复出现，两个评分点却只隔一个 and that。让 query 执行动作，因果各占一句。 | “Was this helpful?” is too vague. Here’s our rubric. To pass, a comment has to make two things clear. The query counts the same person again each time they log in. That makes the user count too high. |
| l11 | en | 记录 | 自然。one too high 在给定三和二的例子里听得懂，Lin 的名字把听众带回具体数据。Try this one 之后留个停顿，让听众听出接下来是评论原文。 | 保留原句。 |
| l12 | en | 记录 | 自然。这里的短祈使句适合讲工程操作。ticket、original query、data、test results 是一组并列输入，后面两句说明另两个字段，能分开换气。 | 保留原句。 |
| l13 | en | 建议 | 略别扭。the verdict was fail 需要听众自行补上字段值的引号，接下来的 The quote was 和 The reason? 像逐项读表。开头直接说出三个字段，随后用正常语序讲这次结果。 | Ask the judge to return a verdict, a quote, and a reason in JSON. It marked our first comment as a fail and quoted “Count each user ID once.” Why? The comment tells us how to fix the query but never says why the count was too high. |
| l14 | en | 记录 | 自然。Actual three, expected two 是工程师常听到的测试输出，故意保留短促的引文合理。actual 和 expected 后各稍停，听众就能分清两个数。末句也交代了匹配引文的局限。 | 保留原句。 |
| l15 | en | 建议 | 略别扭。abstain 紧接 abstentions，再接 invalid responses separately for human review，连续抽象名词让人费力区分谁没答、谁答错。先说明该返回什么，再说明怎样分开记录。 | If the ticket is missing and the judge can’t decide, have it return “abstain.” Keep those cases separate from invalid responses so a person can review both groups. If the judge has enough context and the comment leaves out the explanation, the comment fails. |
| l16 | en | 记录 | 自然。human labels 前面有工程师独立评分作铺垫。最后两个问题长度对称，听感上强调 bad 和 good 就能带出两个错误方向。 | 保留原句。 |
| l17 | en | 建议 | 略别扭。Why separate them? 可能是问为什么要把好坏评论分开，也可能指两种错误。passed ninety comments and failed ten 能懂，但补出总数会让九成的例子更容易口算。 | Why count those two kinds of mistakes separately? Say engineers review a hundred comments and approve ninety of them. I could write a program that approves every comment. It would agree with the engineers ninety percent of the time and still miss all ten bad comments. |
| l18 | en | 记录 | 自然。slip through 和 fresh cases 都是贴合工程讨论的常用说法。our two contrasting examples 能回指只给修法、只讲原因和后果的那对评论。 | 保留原句。 |
| l19 | en | 必改 | 明显不顺。前文只有一个编码助手，紧接 judge’s model version 就出现 both assistant versions，听众尚不知道要比较哪两个版本。Which got better? Which got worse? 又可能指版本、评论或错误率。这里切换了评测对象，须先引入助手更新，再明确看同一段代码上的两条评论。 | Once both error rates are acceptable, keep the judge’s model version and prompt fixed. Now say you’ve updated your coding assistant. Have the old and new versions review the same code. Ask the judge to grade each comment separately. Pick a few cases where the verdict changed and read both comments. Did the new version explain the bug better or worse? |
| l20 | en | 建议 | 略别扭。开头的两个短句是有意的收束，值得留。后半句 gets it too, you can use it 里两个 it 分别指区别和裁判，随后还有 checked 和 check，收尾一口气太长。 | Remember “Count each user ID once”? Good fix. No explanation. Make sure your team agrees on why that comment fails. Check that the judge can spot the difference too. Then you can have it grade hundreds of review comments. |

### 最别扭的 5 句

1. **l19** 先说 both，后面也没交代哪两个助手版本，结尾的 Which 失去明确对象。
2. **l09** The model passed it 最容易听成模型自己过了关。
3. **l10** 计数动作的主语不自然，因果两个要点挤在一句里。
4. **l17** them 在关键追问里有两种听法。
5. **l06** 连续两次省略把具体小故事读成数据摘要。

### 最重要的 3 条

1. **l19** 先用一句话引入助手升级，让听众知道固定的是裁判，比较的是升级前后的评论。
2. **l08、l09、l13** 用 comment 明说评分对象，让 judge 负责判，comment 负责通过或失败。
3. **l10、l17** 在首次讲两个评分点和两种错误时，把两者各自说清。听众无法像读表一样回看上一个指代。

### 做得好的、别改掉的

1. **l02、l07、l20** 同一句 “Count each user ID once” 贯穿开头、示范和结尾，最后的 Good fix. No explanation. 有清楚的节拍和落点。
2. **l03、l11** 用工程师的反问和另一条真实感很强的评论演示分歧，英语听感自然，没有明显逐字翻译腔。
3. **l14、l16、l17** 测试输出、两个短问和九成一致率的例子都适合这批听众。逐句朗读未发现必须绕开或换词的拗口音串，主要节奏风险是长句里连续换指代。
