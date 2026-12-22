# 审稿汇总：script_r4

必改 0 · 存疑 0 · 建议 21 · 记录 54；「多人」= 两个以上角色指到同一句。处理结论写在最后一列（改 / 不改＋理由）。

| 句号 | 语言 | 级别 | 角色 | 多人 | 问题 | 建议改法 | 处理 |
|---|---|---|---|---|---|---|---|
| s1 | 双语 | 记录 | editor |  | 已解决。第一句就用“按你定的标准评价一条回答”给出白话定义。首问结束前中文共 50 个汉字加英文题名，英文 35 词。按每秒 4 字、每分钟 150 词估算，中文正文约 12.5 秒另加题名和停顿，英文约 14 秒。实际时间存疑。 | 保留。配音后核对 l02 首个问号的落点是否在 20 秒内。 | 保留，未发现新增必改。 |
| l01 | 双语 | 记录 | editor | ★ | 必需，已解决。删掉后文不用的二选一，保留全称能帮助认词。 | 保留原句。 | 保留，未发现新增必改。 |
| l01 | zh | 记录 | native_zh | ★ | 自然。英文名后立即说明谁当裁判、按什么评、评什么。两处逗号都能自然换气。 | 保留原句。英文名念完停半拍。 | 保留，未发现新增必改。 |
| l01 | en | 记录 | native_en | ★ | 自然。LLM 后面马上接全称，grade an answer against criteria 是地道搭配。把开头的术语作为一个语块，means 前略停即可。 | 保留原句。 | 保留，未发现新增必改。 |
| l02 | en | 建议 | native_en | ★ | 略别扭。The fix works 后面的 that 容易指向「修法有效」这件事。a model again 则默认听众已听到过一次模型调用，前面只提到助手说了一句话。直接点出评论和第二次调用更清楚。 | A coding assistant leaves a comment. “Count each user ID once.” That fixes the bug. But does the comment explain what went wrong? We make a second model call to grade the comment. | 明说评论，第二次模型调用评它。 |
| l02 | 双语 | 记录 | editor | ★ | 必需，已解决。先问改法对是否等于讲清问题，再引出第二次调用。 | 保留原句。 | 保留，未发现新增必改。 |
| l02 | zh | 记录 | native_zh | ★ | 自然。先听见一句真实感很强的代码评论，再被追问“就算把问题讲清楚了吗”，听众有机会先想一下。“它”紧跟“模型”，指代清楚。 | 保留原句。“改法对”稍顿，“就算”加重。 | 保留，未发现新增必改。 |
| l03 | 双语 | 记录 | editor | ★ | 有帮助，已解决。作者保留末句的理由成立。“一个看改法，一个看解释”把两句对话的差异压成两个判断维度，方便后面复用。 | 保留原句。 | 保留，未发现新增必改。 |
| l03 | 双语 | 记录 | teacher | ★ | 已解决。两位工程师听到的笼统问题已经明确，分别从改法与解释出发，分歧有了可见的起因。 | 留现稿。问“能过吗”之后再对照两人依据，取舍成立。 | 保留，未发现新增必改。 |
| l03 | zh | 记录 | native_zh | ★ | 自然。虽然整条长，两位工程师各有完整的一口气。“能过”和“怎么能过”对得上，末尾一句又把分歧点明了。 | 保留原句。第二位工程师接话前留一拍。 | 保留，未发现新增必改。 |
| l03 | en | 记录 | native_en | ★ | 自然。Would you accept 和 Sure 很像实际评审讨论。两个人的回应各有一个清楚的重音，短反问比概括两套标准更容易听进去。 | 保留原句。 | 保留，未发现新增必改。 |
| l04 | 双语 | 记录 | editor | ★ | 必需，已解决。追问与看工单讲完，才比较批量重评和反复犯错。两组内容各自成句。 | 保留原句。 | 保留，未发现新增必改。 |
| l04 | zh | 记录 | native_zh | ★ | 自然。先说能不能追问，再说要看多少条，句子各有落点。接工具、传需求、批量评都是工程师日常说法。 | 保留原句。“它就看不到”后换气，最后一个“几百次”说慢些。 | 保留，未发现新增必改。 |
| l04 | en | 记录 | native_en | ★ | 自然。open the ticket 对开发者很直观。so 后半句立即说明没工具有什么后果，最后一句在 but 处换气，hundreds 的重复有作用。 | 保留原句。 | 保留，未发现新增必改。 |
| l04 | en | 记录 | bilingual | ★ | 英文说一条模糊规则可能造成数百个错误，中文还点明同一个错误会被重复放大。两版都保留了可能性。 | A model can grade in batches, but vague criteria can make it repeat the same mistake hundreds of times. | 保留，未发现新增必改。 |
| l05 | zh | 建议 | native_zh | ★ | 有点怪。“做出第一版”省掉了要做的东西。上一段既说了助手，又说了裁判，单听“第一版”可能先想到助手。“第一版”和“第一步”紧挨着也容易黏在一起。 | 咱们分四步，把这个裁判搭起来。第一步，准备样本和依据。需求单上写着，“今天有多少人登录过？”少了这句话，你怎么知道要统计登录人数，还是登录次数？ | 明确搭裁判，不再省略主语。 |
| l05 | 双语 | 记录 | editor | ★ | 需求必需，四步提示有帮助，已解决。作者保留短提示的理由成立。此时听众已听过反差，四步提示提供进度感，没有拖慢开头。 | 保留原句。 | 保留，未发现新增必改。 |
| l05 | en | 记录 | native_en | ★ | 自然。四步开场后直接进入需求问题。people 与 logins 的对照让 Without it 中的 it 很容易回指工单。 | 保留原句。 | 保留，未发现新增必改。 |
| l06 | 双语 | 记录 | editor | ★ | 必需，已解决。当天记录与唯一编号补齐了能用编号去重的前提，三和二仍能心算。 | 保留原句。 | 保留，未发现新增必改。 |
| l06 | zh | 记录 | native_zh | ★ | 自然。“这张表”虽然没有画面可看，后面立即交代了表里存的内容。两个人、三行记录、去重后两个人，可以边听边算。 | 保留原句。“行数”读 háng shù，“去重”读 qù chóng，“再数”读 zài shǔ。 | 保留，未发现新增必改。 |
| l06 | en | 记录 | native_en | ★ | 自然。先交代每行表示什么，再举两个人的例子，Zhou once 的省略有平行结构支撑。在 twice 后稍停，three 和 two 分别落在两句里，口头好跟。 | 保留原句。 | 保留，未发现新增必改。 |
| l07 | 双语 | 记录 | editor | ★ | 必需，已解决。保留中文末句的理由成立。它把前面两问的评审对象落在“有没有解释多算”，英文也明确说了评的是评论。 | 保留原句。 | 保留，未发现新增必改。 |
| l07 | zh | 记录 | native_zh | ★ | 自然。先说断言能测什么，再念出要评的原句，听众不会把“这才是咱们要评的”误接到查询的返回值上。 | 保留原句。引文结束后稍停，问句重读“为什么”。 | 保留，未发现新增必改。 |
| l07 | en | 记录 | native_en | ★ | 自然。assertion 和 returns two 属于目标观众的常用词。接着直接说 We’re grading the comment，听众能分清自动测查询结果和评评论这两件事。 | 保留原句。 | 保留，未发现新增必改。 |
| l08 | en | 建议 | native_en | ★ | 略别扭。group by ticket 之后的 one set 容易听成只给某一张工单打分。另一组到第三句才出现，末尾又连着两个简短指令。先划出测试用的工单，再交代工程师给剩下的评论打分。 | Group real code and review comments by ticket. Set some tickets aside for testing and leave them out when you’re refining the prompt. For the remaining tickets, ask engineers to grade the comments independently, then compare notes. | 按单分组，两批用途分别说。 |
| l08 | 双语 | 记录 | editor | ★ | 必需，已解决。按需求单留出验收题，两种语言都讲明了用途，l16 交代什么时候拿出来。 | 保留原句。 | 保留，未发现新增必改。 |
| l08 | 双语 | 记录 | teacher | ★ | 已解决。上轮必改。按需求单分组，先用调试题暴露分歧。定好原因和影响两项标准，才让工程师独立评留出题，按原文处理分歧。模型见相同证据且看不到人工结论。 | 留现稿。把正式人工标注放在第四步，前后顺序成立。 | 保留，未发现新增必改。 |
| l08 | zh | 记录 | native_zh | ★ | 自然。“一批”“另一批”随听随分组，“别用”收得干脆。没有需要靠字幕拆开的长定语。 | 保留原句。两批之间换气。 | 保留，未发现新增必改。 |
| l09 | zh | 建议 | native_zh | ★ | 有点怪。“在同一批评审里”搭配生硬，连着听“同一批评审”还可能以为说的是同一批审稿人。“判了两次”容易先听成原样重跑了两遍。 | 第二步，写清评分标准。这轮评审，咱们让模型按两种标准，分别评了同一句话，“按用户编号去重就行。”改法对不对？通过。有没有解释人数为什么偏高？不通过。 | 模型按两种标准判同句，英文指出原始中文；“同批”放在来源行。 |
| l09 | en | 建议 | native_en | ★ | 略别扭。此前听到的是英文评论，the same Chinese comment 突然出现，有一瞬像换了例子。Did it give 的 it 也可能指 model。标明是原文语言，第一问让 comment 做主语。 | Second, decide what counts as a pass. Our first comment was originally in Chinese. In a single batch, we asked the judge two questions about it. Did the comment suggest the right fix? Yes. Did it explain why the count was too high? No. | 模型按两种标准判同句，英文指出原始中文；“同批”放在来源行。 |
| l09 | 双语 | 记录 | editor | ★ | 必需，已解决。l03 是人的分歧，这里是模型对同一句话的两种判定。相似处有实质增量。 | 保留原句。 | 保留，未发现新增必改。 |
| l10 | en | 建议 | native_en | ★ | 略别扭。Our rubric requires two points 在评分语境里很像「得两分才能过」。下一句直接开始讲查询，听众要自己推断这是评论必须讲出的两个要点。 | If you ask, “Was it helpful?” a fix might be enough. Under our rubric, the comment has to explain two things. The query counts the same person again each time they log in. That makes the user count too high. | 明确两项都须讲出，英文去掉得分歧义。 |
| l10 | 双语 | 记录 | editor | ★ | 必需，已解决。英文已经分别说出原因和影响。中文把术语放到例子后面，读者可以先听懂两条标准。 | 保留原句。 | 保留，未发现新增必改。 |
| l10 | en | 记录 | teacher | ★ | 已解决。英文保留先说 rubric 的语序，前一句已用“有没有帮助”演示模糊问法，紧接着给出两条具体条件。工程师可从上下文理解这个词，原语序可以保留。 | 留现稿。此处只判断口播是否可懂，未依据未提供的画面推断效果。 | 保留，未发现新增必改。 |
| l10 | zh | 记录 | native_zh | ★ | 自然。两点分别是发生了什么、带来什么影响。“这会让人数偏高”里的“这”紧接重复计算，所指明确。需要读出两点之间的停顿。 | 保留原句。“重复计算了”后停一拍，下一句重读“人数偏高”。 | 保留，未发现新增必改。 |
| l11 | 双语 | 记录 | editor | ★ | 必需，已解决。没给改法仍通过，能排除“评论一定要给修法”的误解。 | 保留原句。 | 保留，未发现新增必改。 |
| l11 | zh | 记录 | native_zh | ★ | 自然。引文里“两次”和“两个人”一听就能分辨。后面的“没提怎么改”也能靠换气同引文分开。 | 保留原句。“多算了一个”之后换回讲解语气。 | 保留，未发现新增必改。 |
| l11 | en | 记录 | native_en | ★ | 自然。got counted as two people 是口语，one too high 在刚讲过三和二的语境里好懂。引语结束后略停，再用旁白语气读出判定。 | 保留原句。 | 保留，未发现新增必改。 |
| l12 | 双语 | 记录 | editor | ★ | 必需，已解决。保留检查返回结果的提示有后文承接。三类输入各有停顿，工程师能据此组织请求。 | 保留原句。 | 保留，未发现新增必改。 |
| l12 | zh | 记录 | native_zh | ★ | 自然。背景、标准、评论分开说，工程师能跟上。“一个字段”能帮助听众想象怎么传评论。“待评的内容”略书面，放在接口说明里能听懂。 | 保留原句。四项背景材料在“原查询”后稍停。 | 保留，未发现新增必改。 |
| l12 | en | 记录 | native_en | ★ | 自然。四项输入可以顺着列出来，接下来各用一句讲标准和评论的位置。field 和 data 对开发者足够具体，短句在这里适合操作说明。 | 保留原句。 | 保留，未发现新增必改。 |
| l13 | zh | 建议 | native_zh | ★ | 有点怪。“第一条判了不通过”紧跟三项返回内容，容易被理解成 JSON 里的第一项。“判了不通过”念起来也生硬。 | 让模型用 JSON 返回判定、引文和理由。拿开头那条评论来说，模型判的是“不通过”。它引用了“按用户编号去重就行”这句原话。理由是只给了改法，没解释为什么多算。 | 以开头评论为主语，引用来自原文并说出理由。 |
| l13 | en | 建议 | native_en | ★ | 略别扭。verdict 和 quote 都说得清楚，末句 It gave a fix 却可能让人听成裁判给了修法。这里顺势点出第三个字段 reason，能让听众把三个字段听全。 | Ask for a verdict, a quote, and a reason in JSON. The judge marked our first comment as a fail. The quote translates to “Count each user ID once.” The reason? The comment suggests a fix but never explains why the count was too high. | 以开头评论为主语，引用来自原文并说出理由。 |
| l13 | 双语 | 记录 | editor | ★ | 必需，已解决。先报三个字段，再读实例，理由另起一句。英文说明引文是译述，与后文查原文相容。 | 保留原句。 | 保留，未发现新增必改。 |
| l13 | 双语 | 记录 | teacher | ★ | 已解决。上轮必改。三个字段、三种合法判定、判过或不过须有评论原话、弃判可无引文都已交代。测试原话来自错误位置，直接判输出无效。l16 还点明引文匹配不足以证明判断正确。 | 留现稿。英文明确引文是译述，能分清给观众看的译文和程序要校验的原话。 | 保留，未发现新增必改。 |
| l14 | zh | 建议 | native_zh | ★ | 有点怪。“判定只收三种”像在念字段说明。前一句的主语是程序，后面“假如它引用”实际上换成了裁判。再接一个长条件句，听到结尾才知道哪一步出错。 | 程序先查格式。裁判只能给出三种结果，通过、不通过，或者弃判。前两种都得引用评论原话。假如裁判引用了“测试返回三，预期二”呢？这话出自测试，在评论里找不到。所以，裁判这次的输出无效。 | 点明程序检格式及评论出处，明确无效的对象。 |
| l14 | en | 建议 | native_en | ★ | 略别扭。that response 前面只有孤立的测试引文。听众能猜到问题，但要自己补上「裁判把测试输出当成评论原文引用」这个动作。测试里的 actual 和 expected 可以照原样保留。 | Check the response format. The only valid verdicts are pass, fail, and abstain. For a pass or a fail, the judge must quote the comment exactly. Suppose it quotes “Actual three, expected two.” That’s from the test output, so the response is invalid. | 点明程序检格式及评论出处，明确无效的对象。 |
| l14 | 双语 | 记录 | editor | ★ | 必需，上轮必改已解决。现在直接说明从测试里摘的内容在评论中找不到，裁判输出无效。 | 保留原句。 | 保留，未发现新增必改。 |
| l15 | zh | 建议 | factcheck | ★ | “引文可以留空”可能被实现为省略字段或传空字符串。实际检查器要求保留 quote 字段，弃判时可填 JSON 的 null。英文已说清。 | 「缺了需求，没法判断，就让模型弃判，说明缺什么。没有可引用的原话，引文字段就填 null。」 | 明确弃判、null、无效及人工分流。 |
| l15 | zh | 建议 | native_zh | ★ | 有点怪。第一句把缺材料、怎么处理、缺什么、引文怎么填串在一起。第一次解释“弃判”时，需要给它一个清楚的停顿。 | 比如没传需求，模型没法判断，就让它先不下结论。这就叫弃判。让模型说明缺什么，引文可以留空。弃判和无效输出分开记，都交给人复核。材料齐全，评论没讲清楚，那就判不通过。 | 明确弃判、null、无效及人工分流。 |
| l15 | zh | 建议 | bilingual | ★ | 英文说弃判时引文可以为 JSON 的 null。中文“留空”对工程师还可能指空字符串或省略字段，口头约定的精度略有不同。 | 缺了需求，没法判断，就让模型弃判，说明缺什么。这时引文字段可以填 null。 | 明确弃判、null、无效及人工分流。 |
| l15 | 双语 | 记录 | editor | ★ | 必需，已解决。材料不足可以弃判，弃判和无效都转人工，材料齐而没解释则不通过。三条路径可以区分。 | 保留原句。 | 保留，未发现新增必改。 |
| l15 | en | 记录 | native_en | ★ | 自然。第一句把 abstain 放在缺证据的情境中解释，null 对开发者也直观。最后一句起首的 With all the evidence available 清楚标明条件已经变了。 | 保留原句。 | 保留，未发现新增必改。 |
| l16 | en | 建议 | native_en | ★ | 略别扭。Resolve disagreements against the original text 像把 check against 和 resolve disagreements 两个搭配拼在一起。最后的 then compare 缺少可听见的比较对象。把工程师和裁判各做什么拆开，会比一连串命令顺口。 | Fourth, test the judge. An exact quote doesn’t guarantee a correct verdict. Ask engineers to grade the comments you set aside. Have them apply both criteria independently. If they disagree, go back to the original text and settle on a verdict together. Give the judge the same evidence, but keep the engineers’ verdicts hidden. Then compare the judge’s verdict with theirs on each comment. | 按同样材料和判据独立评分，逐条核对。 |
| l16 | 双语 | 记录 | editor | ★ | 必需，上轮 l16 的盲评部分已解决，分母问题见现 l17。引文匹配仍可能判错，恰好说明为何还得验收。 | 保留原句。 | 保留，未发现新增必改。 |
| l16 | 双语 | 记录 | teacher | ★ | 已解决。按人工判定分两组查误放与误拦，英文明确评的是解释。九十条合格、十条不合格，全部放行会误放十条中的十条。足以推出 q4 的分母是人工判不合格的五条。 | 留现稿。先确定人工标准，再把两组数量放在下一句比较，取舍成立。 | 保留，未发现新增必改。 |
| l16 | 双语 | 记录 | factcheck | ★ | 前文出现两种评审任务，验收时说“那两条标准”可能让人想起改法与解释。此处只验解释里有没有原因和影响。 | 中「拿出留好的题，让工程师各自评，评论把重复计数的原因和影响都讲清楚了吗？意见不同，就回到原文讨论。」英 “Have engineers independently check the saved comments. Does each one explain why someone was counted twice and how that affected the total? Resolve disagreements against the original text.” | 保留，未发现新增必改。 |
| l16 | zh | 记录 | native_zh | ★ | 自然。“引文对得上，判定也可能错”是个很好的提醒。“模型看同样的材料，看不到人工结论”说清了双方各能看到什么。“两边”有明确所指。 | 保留原句。读到“各自评”后换气。 | 保留，未发现新增必改。 |
| l17 | 双语 | 建议 | editor | ★ | 必需。上轮 l16–l17 的分组已解决，比例的说法未解决。作者所说的“十条全漏”能推出分母，但英文两问都是 How many，中文也是“多少”。到 l20 才说“两种错误率”。听众容易报出漏了十条，写统计时仍按全部一百条作分母。 | **中** 人工判不合格的，模型放过了几成？人工判合格的，模型又错拦了几成？假设一百条里，九十条合格，十条不合格。裁判一律放行，一致率有九成。可那十条不合格的全漏了，误放率是百分之百。<br>**英** Of the comments engineers failed, what fraction did the judge pass? Of the ones they passed, what fraction did it block? Imagine ninety good comments and ten bad ones. A judge that passes everything agrees with the engineers ninety percent of the time. But it lets through ten out of ten bad comments. | 用“几成”指明各自分母，图上显示三组分数。 |
| l17 | en | 建议 | native_en | ★ | 略别扭。inadequate explanations 接 slipped through 稍显书面，gets ninety percent agreement 也像读指标名。让程序和工程师直接作比较，九成一致仍然漏掉全部错误这个反差会更响亮。 | How many weak explanations slipped through? How many good ones got rejected? Say engineers approve ninety out of a hundred comments. A program that approves everything would agree with the engineers ninety percent of the time and still miss all ten bad comments. | 用“几成”指明各自分母，图上显示三组分数。 |
| l17 | zh | 记录 | native_zh | ★ | 有点怪。“又错拦了多少”像为了凑成一对临时缩短的说法。听众已经知道这些评论合格，说“被拦下来了”就够了。后半段数字能跟上。 | 工程师判不合格的评论，有多少被模型放过了？合格的呢，又有多少被拦下来了？假设一百条里，九十条合格，十条不合格。写个程序，全部放行。跟人工判断一致的有九成，可该拦的十条全放过了。 | 保留，未发现新增必改。 |
| l18 | 双语 | 建议 | editor | ★ | 新增，必需。全弃判反例直观。与 l17 同一处措辞问题，前句只问有多少条，学习目标 g4 要的是占全部样本的比例。 | 只换第一句，保留全弃判的后果。<br>**中** 再看全部样本里，有几成拿到了有效的通过或不通过判定。<br>**英** What fraction of all cases got a valid pass or fail? | 明确全部样本中产生有效判定的比例。 |
| l18 | zh | 建议 | native_zh | ★ | 有点怪。“有多少条能判出通过或不通过”把量词和两个判定名挤到一个问句里，“判出通过”不太像平时说话。后一句“人工一条也没少看”很清楚。 | 还得数一数，模型到底给多少条评论下了结论。不管判通过还是不通过，都算。要是全都弃判，误放和误拦都是零，可人工一条也没少看。 | 明确全部样本中产生有效判定的比例。 |
| l18 | 双语 | 记录 | teacher | ★ | 已解决。上轮必改。有效判定只算通过或不通过。全弃判时无人获判，人工仍要重看全部。l20 明确两种错误率和复核量均须可接受，才固定裁判比较助手版本。 | 留现稿。全弃判反例说的是错判条数为零，未把零次作答说成准确率满分。 | 保留，未发现新增必改。 |
| l18 | en | 记录 | native_en | ★ | 自然。makes no wrong calls 是常用口语。but 后直接落到人还得读每一条，观众听一次就能明白为什么要数有效判定。 | 保留原句。 | 保留，未发现新增必改。 |
| l19 | zh | 建议 | native_zh | ★ | 有点怪。“小林那条”乍听像是小林写的评论。紧接着“一条”“另一条”又得往回找，整句直到“为什么过”才有完整的停顿。 | 如果裁判放过了只给改法的评论，就往提示词里加两个例子。开头那条只给了改法，没说原因，所以不通过。另一条提到小林登录了两次，把原因和影响都说清了，所以通过。改完，再换一批没用过的题验收。 | 点明两个例子哪些信息缺失，另换新题验收。 |
| l19 | 双语 | 记录 | editor | ★ | 必需，上轮 l18 已解决。点明使用开头和小林两个例子，再换新题，调试和验收分开了。 | 保留原句。 | 保留，未发现新增必改。 |
| l19 | en | 记录 | native_en | ★ | 自然。the one-line fix 和 the comment about Lin 各有清楚的指向，问句后接做法，Retest on fresh cases 作为操作收尾简短得当。 | 保留原句。 | 保留，未发现新增必改。 |
| l20 | zh | 建议 | native_zh | ★ | 有点怪。“裁判逐条评，再抽查”按普通口语会沿用前面的主语，听成裁判自己再抽查一次。“判定变了的评论”也像同一条评论被改判了。这里比较的是两版助手各自写的评论。 | 两种错误率和人工复核量都能接受了，就固定裁判的模型版本和提示词。下次升级助手，让新旧两版审同一批代码。让裁判分别评两版助手写的评论。哪些地方一版通过了，另一版没通过？咱们再从中抽几条看看。 | 明确由人抽查新旧版本判定不同的评论。 |
| l20 | 双语 | 记录 | editor | ★ | 必需，上轮 l19 已解决。固定裁判、同样代码、逐条对照、抽查变化，各有实际动作。 | 保留原句。 | 保留，未发现新增必改。 |
| l20 | en | 记录 | native_en | ★ | 自然。Next time you update your assistant 给 both versions 提供了清楚的时间参照，能听出固定裁判、更新助手。首句在 acceptable 后换气，末句在 separately 后轻停即可。 | 保留原句。 | 保留，未发现新增必改。 |
| l21 | en | 建议 | native_en | ★ | 略别扭。Good fix. No explanation. 很有节奏，紧跟的 Decide which matters 却字面上变成在「好修法」和「没解释」中选一个。用完整问题点出需要评价的内容，也能给最后三个动作留出气口。 | “Count each user ID once.” Good fix. No explanation. What do you want the comment to do? Suggest a fix, explain the bug, or both? Once you’ve decided, check that your judge can tell the difference. Then you can use it to grade comments in batches. | 短句回扣开场。 |
| l21 | 双语 | 记录 | editor | ★ | 有帮助，上轮 l20 已解决。原评论回扣有意为之，结尾没有再展开新概念。 | 保留原句。 | 保留，未发现新增必改。 |
| l21 | 双语 | 记录 | teacher | ★ | 已解决。作者保留原例回扣，把跨业务迁移留给 q2。理由成立，片内已有两条相反评论的比较，片外还能独立测“秒与毫秒”。 | 留现稿。无需把额外的日期边界例子塞进结尾。 | 保留，未发现新增必改。 |
| l21 | zh | 记录 | native_zh | ★ | 自然。开头那句评论再出现时，“改法对，原因没讲”就是对开头问题的直接回答。结尾“先、再、最后”能划出三口气。 | 保留原句。“原因没讲”后停一拍，再收束做法。 | 保留，未发现新增必改。 |
