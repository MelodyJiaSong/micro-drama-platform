# 审稿汇总：script_r7

必改 2 · 存疑 0 · 建议 28 · 记录 44；「多人」= 两个以上角色指到同一句。处理结论写在最后一列（改 / 不改＋理由）。

| 句号 | 语言 | 级别 | 角色 | 多人 | 问题 | 建议改法 | 处理 |
|---|---|---|---|---|---|---|---|
| l01 | en | 建议 | teacher | ★ | 英文冷开场第一句就抛出未解释的 “MT-Bench”，观众还未进入换序谜题就先遇到一个机构式名称；中文此处只保留“官方记录”，更聚焦。 | 改为：“One question from the official evaluation records asks about business etiquette in Japan. The two answers stay exactly the same from start to finish.” 名称可在 l07 之后的来源卡中保留。 |  |
| l01 | 双语 | 记录 | editor | ★ | 必需。官方记录、具体题目和“两份回答没有改”立即建立事实与悬念。 | 保留。 |  |
| l01 | zh | 记录 | native_zh | ★ | 自然；事实交代简短，“一个字没改”有口语力度。 | 保留原句。 |  |
| l01 | en | 记录 | native_en | ★ | “from start to finish” 没有明确对应哪段过程；这里直接说两次判断中答案不变更自然。 | One question from the official MT-Bench records asks about business etiquette in Japan. The two answers themselves never change. |  |
| l02 | 双语 | 记录 | editor | ★ | 必需。“回答一、回答二”在这里作为固定回答身份，与后文甲、乙作为位置标记不再冲突。 | 保留。 |  |
| l02 | zh | 记录 | native_zh | ★ | 自然；“回答一”重复一次略显正式，但盲听时有助于分清标签。 | 保留原句。 |  |
| l02 | en | 记录 | native_en | ★ | “answer one” 与 “one” 连续重复，虽能听懂，但口播略显笨拙。 | First, GPT-4 sees answer one, then answer two. It chooses the first one it sees. |  |
| l03 | 双语 | 记录 | editor | ★ | 必需。只移动回答二并发生改判，具体反差在前三句内完成。 | 保留。 |  |
| s3 | 双语 | 记录 | editor |  | 铺垫长度可接受。l08–l11 分别说明规模、双顺序、身份映射与排除规则，都是理解 l12 及后续分母的必要信息，没有可整段删除的正确废话。 | 保留信息顺序，只精炼 l09。 |  |
| l03 | zh | 记录 | native_zh | ★ | 自然；换序与改判的因果清楚，结尾短句有节奏。 | 保留原句。 |  |
| l04 | zh | 必改 | native_zh | ★ | 有点怪；“裁判怎么变了”容易听成裁判被换掉，实际变化的是裁判的判断。 | 答案没变，裁判怎么改判了？今天，咱们就给模型裁判做一次检查。 |  |
| l04 | zh | 建议 | editor | ★ | 必需，但“裁判怎么变了”可被听成裁判被换掉；实际变化的是同一位裁判的判断。英文 “Nothing changed except the order” 已把变化说清。 | 中文：“答案没变，裁判怎么改判了？今天，咱们就给模型裁判做一次检查。”<br>English: keep the current text. |  |
| l05 | zh | 建议 | native_zh | ★ | 有点怪；“给分数”偏书面，句尾直接接“就叫”略紧。 | 大模型根据题目和评分规则来打分、判胜负、写评语，这种做法就叫 LLM-as-a-Judge。 |  |
| l05 | 双语 | 记录 | editor | ★ | 必需。英文先展开 LLM，再解释 LLM-as-a-Judge；中文也用具体动作定义，普通观众能跟上。 | 保留。 |  |
| l06 | zh | 建议 | native_zh | ★ | 有点怪；“评价就是客观真相”的搭配略硬，口语里“代表”更顺。 | 但模型给出的评价还得验证：它不一定符合人的偏好，更不一定代表客观真相。 |  |
| l06 | 双语 | 记录 | editor | ★ | 必需。明确模型评价仍需验证，不等于人的偏好或客观真相。 | 保留。 |  |
| l07 | 双语 | 建议 | teacher | ★ | 上一轮指出的 s2 术语密度问题仍在：l05 刚解释 LLM 与 LLM-as-a-Judge，l07 又口头引入 MT-Bench；英文还在 l01 提前出现一次。普通观众需要记的名称多过本段真正要学的概念。 | 中文改为：“这期我们不重新让模型评判，直接检查一项公开评测留下的 GPT-4 记录，看看同一组答案换个顺序，它会怎么判。”英文改为：“We won’t run new judgments. We’ll check existing GPT-4 records from a public evaluation, where the same answers were tested in both orders.” MT-Bench 的全名与出处放在来源卡。 |  |
| l07 | zh | 建议 | native_zh | ★ | 有点怪；“跑模型”对没有专业背景的观众不够直白。 | 这期我们不重新让模型评判，直接检查 MT-Bench 官方留下的记录，看看同一组答案换个顺序，GPT-4 会怎么判。 |  |
| l07 | 双语 | 记录 | editor | ★ | 有帮助。说明使用既有官方记录而非重新运行，限定证据范围；句尾的换序检查直接承接开头。 | 保留。 |  |
| l08 | zh | 建议 | native_zh | ★ | 有点怪；“第一轮”出现得略突然，补成“第一轮问答”更容易跟上。 | 我们只用同一套提示词，也只分析第一轮问答。五十道题，每道题有三十对回答。 |  |
| l08 | 双语 | 记录 | editor | ★ | 必需。固定提示词、只看第一轮以及题目和配对数量，都是复现统计口径所需的信息。 | 保留。 |  |
| l09 | zh | 建议 | editor | ★ | 必需，但上一轮歧义仍在：“每组的答案一模一样”可能听成同一组内两份回答相同，或不同组都相同；实际指同一对回答在两种顺序中内容不变。英文已明确 “both times”。 | 中文：“每对都按两种顺序各评一次，一共一千五百组、三千次评判。每组两次评判用的是同样的回答，只是位置对调，我们全都核对过。”<br>English: keep the current text. |  |
| l09 | zh | 建议 | teacher | ★ | “每组的答案一模一样”仍可能短暂听成同一组里的两份回答彼此相同；实际要表达的是同一对回答在两次评判中内容不变。这个歧义会削弱冷开场建立的换序逻辑。 | 改为：“每对都按两种顺序各评一次，一共一千五百组、三千次评判。同一对回答在两次评判中内容完全相同，只是位置对调，我们全都核对过。” |  |
| l09 | zh | 建议 | native_zh | ★ | 有点怪；“每组的答案一模一样”可能被听成不同组之间也相同，宜明确是组内两次评判。 | 每对回答都按两种顺序各评一次，一共一千五百组、三千次评判。每组两次评判用的是同样的答案，只是位置对调，我们全都核对过。 |  |
| l10 | zh | 建议 | native_zh | ★ | 有点怪；“模型一、模型二才固定不变”没说清什么固定不变，听众需要自己补出“回答来源”。 | 记录里的甲、乙只表示位置，回答来自哪个模型才是固定的。比较两场结果前，先确认赢的到底是哪个模型。 |  |
| l10 | en | 建议 | native_en | ★ | “slots” 和 “map each winner back” 都偏技术行话；普通观众需要直接听到“位置标签”和“找出获胜答案来自哪个模型”。 | A and B are just position labels, not fixed model identities. Before comparing verdicts, check which model actually produced each winning answer. |  |
| l10 | 双语 | 记录 | editor | ★ | 必需。甲、乙表示位置，固定身份需映射回模型；冷开场已改用回答一、回答二，前后标记体系现在可以共存。 | 保留。 |  |
| l11 | zh | 建议 | native_zh | ★ | 有点怪；“记录没有解析出胜负”和“无法解析的数量”偏技术书面语，也没有点明是程序在读结果。 | 第二种顺序里，程序没能从三条记录中读出胜负，对应的三组不计入后面的统计。排除后，还剩一千四百九十七组完整记录。无法读出结果的数量会单独说明，原始记录也会保留。 |  |
| l11 | 双语 | 记录 | editor | ★ | 必需。解析失败、整组排除、剩余数量、单独列出和原始留痕均交代完整；英文已补齐保留原始记录。 | 保留。 |  |
| l12 | 双语 | 记录 | editor | ★ | 必需。给出映射身份后的冲突组数与冲突率。 | 保留。 |  |
| l12 | zh | 记录 | native_zh | ★ | 自然；先交代核对对象，再报冲突结果，顺序清楚。 | 保留原句。 |  |
| l13 | 双语 | 记录 | editor | ★ | 有帮助。一致组数和比例是 l15 解释“一致不等于正确”的直接落点。 | 保留。 |  |
| l13 | zh | 记录 | native_zh | ★ | 自然；承接上句，数字关系清楚。 | 保留原句。 |  |
| l14 | 双语 | 记录 | editor | ★ | 必需。两句短句把平局变胜负、双平局的计算规则说清。 | 保留。 |  |
| l14 | zh | 记录 | native_zh | ★ | 自然；两句都短，平局规则容易听明白。 | 保留原句。 |  |
| l14 | en | 记录 | native_en | ★ | “A tie becoming a win” 是偏书面的名词化结构；改成条件句更符合自然口播。 | If a tie becomes a win, that counts as a conflict. If both judgments are ties, the result is consistent. |  |
| l15 | en | 建议 | native_en | ★ | “call 84.4 percent accuracy” 搭配不地道，听感像逐字翻译；应明确说不能把这个比例当作准确率。 | But the conflict rate is not an error rate, and consistency does not mean accuracy. These records don’t tell us which answers people preferred, or which answers were actually right. So we can’t treat that 84.4 percent as an accuracy score. |  |
| l15 | 双语 | 记录 | editor | ★ | 必需。冲突率、一致率和正确率的边界清楚，也解释了为什么不能把 84.4% 当正确率。 | 保留。 |  |
| l15 | zh | 记录 | native_zh | ★ | 自然；“冲突率不是错误率”对比鲜明，后面的限制也说得清楚。 | 保留原句。 |  |
| l16 | en | 建议 | bilingual | ★ | **英文弱化了“还是这批完整记录”的限定。** 中文明确首位选择率来自这批完整配对；英文改成 “Now let’s count…” 后，只区分评判次数与答案对数，没有明确把 2,844 次评判限定到 l11 的 1,497 组完整配对。上下文可以推断，但 g2 的关键分母不如中文直接。 | 英文整句替换为：**“Using those same complete pairs, let’s count individual judgments, not answer pairs. There are 2,844 judgments with a winner. A tie has no winner, so we leave those results out.”** |  |
| l16 | 双语 | 记录 | editor | ★ | 必需。从答案组切换到单次评判，并明确排除平局，首位选择率的分母不含混。 | 保留。 |  |
| l16 | zh | 记录 | native_zh | ★ | 自然；分句节奏适合配音，最后一句能防止把评判次数听成答案组数。 | 保留原句。 |  |
| l17 | 双语 | 记录 | editor | ★ | 必需。前后位置的次数和比例对应清楚，保留原始计数。 | 保留。 |  |
| l17 | zh | 记录 | native_zh | ★ | 自然；前后位置、次数和比例的对应关系清楚。 | 保留原句。 |  |
| l18 | zh | 建议 | editor | ★ | 必需，但上一轮节奏问题未改：首句同时解释首位比例、回答质量和正确率，第二句又连列三个未知项，字幕与口播仍偏挤。英文三句的节奏合适。 | 中文：“百分之五十四点六，只说明模型有多少次选了排在前面的回答。它不代表回答更好，也不是判对的比例。为什么会这样、是不是碰巧、其他模型是否也这样，目前都不能确定。”<br>English: keep the current text. |  |
| l18 | zh | 建议 | native_zh | ★ | 有点怪；“模型多少次选了”少一个“有”，末尾“其他模型是否也这样”与前两个口语问句不够齐。 | 百分之五十四点六，只说明模型有多少次选了排在前面的回答，不代表这些回答更好，更不是判对的比例。为什么会这样、是不是碰巧、其他模型是不是也这样，现在都不能确定。 |  |
| l18 | en | 建议 | native_en | ★ | “We don’t know why” 没有直接说出“为什么”所指何事；随后接两个 “whether”，并列结构不齐，听觉上需要回找前文。 | That 54.6 percent is just how often the judge picked the first answer. It is not a measure of answer quality or accuracy. We don’t know what caused the gap, whether it could be due to chance, or whether other models would show the same pattern. |  |
| l19 | 双语 | 建议 | teacher | ★ | 本轮删掉了“同一个回答可能两次都选错”，剩下“一致不等于正确”的结论和检查要求，却少了最直观的理由。这个例子正好能驳倒“换序稳定就能自动放行”，也是全片核心心智模型，不宜当重复删掉。 | 中文改为：“两次都选同一个回答，也可能两次都选错。所以，别急着让模型直接决定通不通过。先留一些题让人检查，或者用客观测试，看看它判得对不对。”英文改为：“Picking the same answer twice can still mean picking wrong twice. So don’t let the judge decide what passes on its own. Have people review cases, or use objective tests to check whether it is actually right.” |  |
| l19 | 双语 | 记录 | editor | ★ | 有帮助。上一轮重复的首句已删，现在直接从指标边界进入人工或客观检查，不再第三次复述“稳定不等于正确”。 | 保留。 |  |
| l19 | zh | 记录 | native_zh | ★ | 自然；“别急着”符合口语提醒的语气，“它”明确承接模型。 | 保留原句。 |  |
| l20 | zh | 建议 | editor | ★ | 必需，但上一轮长句问题未改：“裁判模型……各评一次”同时装入固定配置和双顺序操作，宜在“都别变”后断开。英文无需改。 | 中文：“具体怎么做？裁判模型、提示词和评分规则都别变。每组答案按两种顺序各评一次，两次原始结果都要保存，还要记清每个回答来自哪个模型。”<br>English: keep the current text. |  |
| l20 | zh | 记录 | native_zh | ★ | 自然；操作顺序明确，“都别变”“各评一次”适合口播。 | 保留原句。 |  |
| l21 | 双语 | 记录 | editor | ★ | 必需。两个检查指标及原始计数要求简洁明确，不是空洞过渡。 | 保留。 |  |
| l21 | zh | 记录 | native_zh | ★ | 自然；“排在前面的”省略“回答”仍容易理解，“赢了多少”也是自然口语。 | 保留原句。 |  |
| l22 | zh | 建议 | editor | ★ | 必需。处理对象已改成“这组”，意思比上轮清楚；但三种异常、两种处置和禁止自动通过仍挤在一句，上一轮节奏问题未完全解决。英文已拆成三句。 | 中文：“如果两次结果冲突、程序出错，或者程序读不出模型选了谁，就别自动判为通过。把这组标成无法判断，或者交给人工。”<br>English: keep the current text. |  |
| l22 | zh | 记录 | native_zh | ★ | 自然；“这组”承接清楚，冲突、出错、读不出结果三种情况容易跟上。 | 保留原句。 |  |
| l23 | en | 必改 | native_en | ★ | “Hold out real cases during development” 仍是未解释的机器学习行话；字面上也容易被听成“在开发过程中暂时保留”，没有清楚表达这些案例不能参与开发。 | Customer-service replies may have no single right answer. Keep some real cases out of development, and have people check whether the judge wrongly approved or rejected them. For math, check the reference answers. For code, run tests. |  |
| l23 | en | 建议 | editor | ★ | 有帮助。中文已拆句，并把错放错拦说成“放走不合格、拦下合格”，容易理解；英文 “Hold out real cases during development” 仍是专业压缩表达，“real cases” 也没有准确传达中文的“接近真实对话”。 | 中文：保留。<br>English: “Customer-service replies may have no single right answer. Ask people to review realistic cases that were not used while tuning the judge. Check whether it approved bad replies or rejected good ones. For math, check reference answers. For code, run tests.” |  |
| l23 | 双语 | 建议 | teacher | ★ | 客服例子的边界和英文说法还可收紧：中文“客服回答没有唯一标准答案”容易泛化成所有客服题；英文 “Hold out” 是开发术语，“real cases” 又比中文“接近真实对话”要求更窄。 | 中文改为：“有些客服回答没有唯一标准答案，就留一批没参与调试、又接近真实对话的题，请人检查。看看模型有没有放走不合格的回答，拦下合格的回答。数学题能核对答案，代码能跑测试，就再用这些办法核对。”英文改为：“Customer-service replies may have no single right answer. Set aside realistic cases during development, and have people check whether the judge wrongly approved or rejected them. For math, check reference answers. For code, run tests.” |  |
| l23 | zh | 建议 | factcheck | ★ | 上一轮指出的问题仍在：“客服回答没有唯一标准答案”说得略满，部分客服题可以有明确的政策答案；英文 “may have no single right answer” 已有恰当限定。上轮处理栏为空，没有可评估的“不采纳”理由。 | 比如，有些客服回答没有唯一标准答案，就留一批没参与调试、又接近真实对话的题，请人检查。看看模型有没有放走不合格的回答，拦下合格的回答。数学题能核对答案，代码能跑测试，就再用这些办法核对。 |  |
| l23 | en | 建议 | bilingual | ★ | **上一轮指出的样本来源差异仍未解决。** 中文是“接近真实对话的题”，英文仍是 “real cases”；前者允许仿真的高真实度样本，后者字面上要求真实案例，两版对留出集来源的要求不同。 | 英文整句替换为：**“Customer-service replies may have no single right answer. Hold out realistic cases during development and have people check whether the judge wrongly approved or rejected them. For math, check reference answers. For code, run tests.”** |  |
| l23 | zh | 建议 | bilingual | ★ | **中文的可能性限定弱于英文。** 英文说客服回答 “may have no single right answer”，中文直接说“客服回答没有唯一标准答案”，更像对整个类别的概括。补上“有些”即可与英文的保留语气一致。 | 中文整句替换为：**“比如，有些客服回答没有唯一标准答案，就留一批没参与调试、又接近真实对话的题，请人检查。看看模型有没有放走不合格的回答，拦下合格的回答。数学题能核对答案，代码能跑测试，就再用这些办法核对。”** |  |
| l23 | zh | 记录 | native_zh | ★ | 自然；长定语已控制在可一口气听完的范围内，后两句用“放走不合格、拦下合格”把检查目标说得很直观。 | 保留原句。 |  |
| l24 | 双语 | 建议 | teacher | ★ | “数据分布 / data distribution”虽已换成口语，但“数据情况变了 / data start looking different”过于含混，观众不知道要观察什么变化才触发重审；这是把术语换成了模糊表述。 | 中文改为：“以后换了模型、提示词或评分规则，要重新检查。题目类型或各类题目的占比变了，也要重新检查，旧结果不能直接套用。”英文改为：“Repeat the audit whenever you change the model, prompt, or scoring rules. Do the same when the types of questions or their mix changes. Don’t reuse the old audit results.” |  |
| l24 | en | 建议 | native_en | ★ | “questions or data start looking different” 太含糊：不同于此前的什么，听众只能自行推断；多个 “or” 也让长句不够利落。 | Repeat the audit whenever you change the model, prompt, or scoring rules. Run it again if the types of questions or the mix of data changes. Don’t reuse the old audit results. |  |
| l24 | 双语 | 记录 | editor | ★ | 有帮助。中文已按触发条件拆句，并用“数据情况”替代“数据分布”；英文也保持自然口语，重审条件完整。 | 保留。 |  |
| l24 | zh | 记录 | native_zh | ★ | 自然；拆成两句后节奏清楚，“数据情况”也便于普通观众理解。 | 保留原句。 |  |
| l25 | 双语 | 记录 | editor | ★ | 必需。回扣开头并留下一个可记住的问题；“回到开头”承担明确的呼应作用，不是空转场。 | 保留。 |  |
| l25 | zh | 记录 | native_zh | ★ | 自然；回扣开头，连续两个问句有收束力。 | 保留原句。 |  |
| l26 | 双语 | 记录 | editor | ★ | 必需。给出今天可执行的双顺序检查，并在片尾一次呼应“稳定”和“正确”要分别检查，属于有意收束。 | 保留。 |  |
| l26 | zh | 记录 | native_zh | ★ | 自然；行动步骤简短，“稳不稳定”和“判得对不对”区分清楚。 | 保留原句。 |  |
| 全片 | 双语 | 记录 | editor |  | 开头结构达标：l01–l03 直接展示同一答案换序改判，l04 抛出问题，没有目录式铺垫；l05 随即用打分、判胜负、写评语解释概念。文本顺序符合前 20 秒出现反差、45 秒内给出白话定义的要求；材料没有配音或成片计时，精确秒数需据此核实。 | 保留 s1–s2 的顺序，不在开头增加背景或目录。 |  |
| 全片 | 双语 | 记录 | editor |  | 数字口径完整：冲突率为 234/1497，首位选择率为 1554/2844；l09 还明确区分 1500 组与 3000 次评判。 | 保留这些原始计数，不要只留百分比。 |  |
| 全片 | 双语 | 记录 | editor |  | 重复检查通过：l19 的第三次同义复述已删除；l15、l18 分别承担概念边界和指标解释，l26 只作片尾一句话呼应。s3 与 s6 的留痕要求一次针对本次记录、一次针对观众操作，语境不同，不属于相邻段落重复。 | 保持当前详略，不再增加“稳定不等于正确”的解释句。 |  |
