# 审稿汇总：script_r8

必改 2 · 存疑 0 · 建议 17 · 记录 49；「多人」= 两个以上角色指到同一句。处理结论写在最后一列（改 / 不改＋理由）。

| 句号 | 语言 | 级别 | 角色 | 多人 | 问题 | 建议改法 | 处理 |
|---|---|---|---|---|---|---|---|
| l01 | 双语 | 记录 | editor | ★ | 必需。具体题目、官方来源和“两份回答没有改”立即建立事实与悬念。 | 保留。 |  |
| l01 | zh | 记录 | native_zh | ★ | 自然；事实交代简短，“一个字没改”有口语力度。 | 保留原句。 |  |
| l01 | en | 记录 | native_en | ★ | “from start to finish” 没有明确对应哪段过程；直接说答案本身不变更利落。 | One question from an official public dataset asks about business etiquette in Japan. The two answers themselves never change. |  |
| l02 | 双语 | 记录 | editor | ★ | 必需。“回答一、回答二”作为固定回答身份，与后文甲、乙表示位置不再冲突。 | 保留。 |  |
| l02 | zh | 记录 | native_zh | ★ | 自然；“回答一”重复一次略显正式，但盲听时有助于分清标签。 | 保留原句。 |  |
| l02 | en | 记录 | native_en | ★ | “answer one” 与 “one” 连续重复，意思清楚，但口播略显笨拙。 | First, GPT-4 sees answer one, then answer two. It chooses the first one it sees. |  |
| l03 | 双语 | 记录 | editor | ★ | 必需。只换顺序就改判，具体反差在前三句内完成。 | 保留。 |  |
| s3 | 双语 | 记录 | editor |  | 铺垫长度可接受。l08–l11 分别说明规模、双顺序、身份映射与排除规则，都是理解结果和分母的必要信息，没有可整段删除的正确废话。 | 保留信息顺序，只精炼 l09。 |  |
| l03 | zh | 记录 | native_zh | ★ | 自然；换序与改判的因果清楚，结尾短句有节奏。 | 保留原句。 |  |
| l04 | 双语 | 记录 | editor | ★ | 必需。“改判”已明确变化的是判断，而不是裁判被换掉；随后自然进入检查任务。 | 保留。 |  |
| l04 | zh | 记录 | native_zh | ★ | 自然；“怎么改判了”准确点出变化的是判断，冷开场顺畅。 | 保留原句。 |  |
| l05 | zh | 建议 | native_zh | ★ | 有点怪；“给分数”偏书面，句尾直接接“就叫”略紧。 | 大模型根据题目和评分规则来打分、判胜负、写评语，这种做法就叫 LLM-as-a-Judge。 |  |
| l05 | 双语 | 记录 | editor | ★ | 必需。英文先展开 LLM，中文也用具体动作定义，普通观众无需先懂术语即可理解。 | 保留。 |  |
| l06 | zh | 建议 | native_zh | ★ | 有点怪；“评价就是客观真相”的搭配略硬，口语里“代表”更顺。 | 但模型给出的评价还得验证：它不一定符合人的偏好，更不一定代表客观真相。 |  |
| l06 | 双语 | 记录 | editor | ★ | 必需。建立模型评价仍需验证、不等于人的偏好或客观真相的核心边界。 | 保留。 |  |
| l07 | 双语 | 建议 | teacher | ★ | s2 刚引入并解释 LLM-as-a-Judge，又口头引入 MT-Bench，一段仍有两个新名称。后者是数据来源，不是理解本集方法所必需的术语，宜让观众把注意力留在“模型裁判需要验证”。 | 中文改为：“这期我们不重新让模型评判，直接检查一项公开评测留下的 GPT-4 记录，看看同一组答案换个顺序，它会怎么判。”英文改为：“We won’t run new judgments. We’ll check existing GPT-4 records from a public evaluation, where the same answers were tested in both orders.” MT-Bench 的全名与出处放在来源卡。 |  |
| l07 | zh | 建议 | native_zh | ★ | 有点怪；“跑模型”对没有专业背景的观众不够直白。 | 这期我们不重新让模型评判，直接检查 MT-Bench 官方留下的记录，看看同一组答案换个顺序，GPT-4 会怎么判。 |  |
| l07 | 双语 | 记录 | editor | ★ | 有帮助。说明使用既有官方记录而非重新运行，限定证据范围，并承接换序检查。 | 保留。 |  |
| l08 | zh | 建议 | native_zh | ★ | 有点怪；“第一轮”出现得略突然，补成“第一轮问答”更容易跟上。 | 我们只用同一套提示词，也只分析第一轮问答。五十道题，每道题有三十对回答。 |  |
| l08 | 双语 | 记录 | editor | ★ | 必需。固定提示词、只看第一轮及题目和配对数量，都是复现统计口径所需的信息。 | 保留。 |  |
| l09 | zh | 建议 | editor | ★ | 必需。“每组的回答内容完全相同”仍可能短暂听成同组两份回答相同；实际指同一对回答在两种顺序中的内容不变。英文 “both times” 已明确。 | 中文：“每对都按两种顺序各评一次，一共一千五百组、三千次评判。每组两次评判用的是同样的回答，只是位置对调，我们全都核对过。”<br>English: keep the current text. |  |
| l09 | zh | 建议 | teacher | ★ | “每组的回答内容完全相同”仍可能听成同一组里的两份回答彼此相同；真正要表达的是同一对回答在两次评判中不变。若在这里误解，冷开场的换序逻辑也会跟着摇晃。 | 改为：“每对都按两种顺序各评一次，一共一千五百组、三千次评判。同一对回答在两次评判中内容完全相同，只是位置对调，我们全都核对过。” |  |
| l09 | en | 建议 | native_en | ★ | “Each pair … giving 1,500 pairs” 把单对与全集总数直接连在一起，逻辑和口播都绕；现在时的 “is judged” 后突然接过去时的 “checked” 也略跳。 | Across all 50 questions, that gives us 1,500 answer pairs. Judging each pair in both orders produces 3,000 judgments. We checked every record. The answers are identical both times; only their positions change. |  |
| l09 | zh | 记录 | native_zh | ★ | 自然；“每组的回答内容完全相同”明确限定在组内，组数与评判次数也分得清楚。 | 保留原句。 |  |
| l10 | zh | 建议 | native_zh | ★ | 有点怪；“回答来自哪个模型才固定不变”的语序略拧，容易听成模型本身固定不变。 | 记录里的甲、乙只表示位置，回答来自哪个模型是固定的。比较两场结果前，先确认赢的到底是哪个模型。 |  |
| l10 | 双语 | 记录 | editor | ★ | 必需。位置标记与固定模型身份已经分清，比较前先映射回实际模型，直接服务核心方法。 | 保留。 |  |
| l11 | 双语 | 记录 | editor | ★ | 必需。解析失败、整组排除、剩余数量、单独报告和原始留痕均完整，英文也没有遗漏。 | 保留。 |  |
| l11 | zh | 记录 | native_zh | ★ | 自然；先说“有三条记录”，再补“程序读不出胜负”，是清楚的口语话题结构，后续处置也完整。 | 保留原句。 |  |
| l12 | 双语 | 记录 | editor | ★ | 必需。给出映射身份后的冲突组数与冲突率。 | 保留。 |  |
| l12 | zh | 记录 | native_zh | ★ | 自然；先交代核对对象，再报冲突结果，顺序清楚。 | 保留原句。 |  |
| l13 | 双语 | 记录 | editor | ★ | 有帮助。一致组数和比例是 l15 解释“一致不等于正确”的直接落点。 | 保留。 |  |
| l13 | zh | 记录 | native_zh | ★ | 自然；承接上句，数字关系清楚。 | 保留原句。 |  |
| l14 | 双语 | 记录 | editor | ★ | 必需。两句短句把平局变胜负、双平局的计算规则说清。 | 保留。 |  |
| l14 | zh | 记录 | native_zh | ★ | 自然；两句都短，平局规则容易听明白。 | 保留原句。 |  |
| l14 | en | 记录 | native_en | ★ | “A tie becoming a win” 仍偏书面名词化；条件句说出来更自然。 | If a tie becomes a win, that counts as a conflict. If both judgments are ties, the result is consistent. |  |
| l15 | 双语 | 记录 | editor | ★ | 必需。冲突率、一致率和正确率的边界清楚，不能把 84.4% 当正确率的理由也完整。 | 保留。 |  |
| l15 | zh | 记录 | native_zh | ★ | 自然；“冲突率不是错误率”对比鲜明，后面的限制也说得清楚。 | 保留原句。 |  |
| l16 | 双语 | 记录 | editor | ★ | 必需。从答案组切换到单次评判，并明确排除平局，首位选择率的分母不含混。 | 保留。 |  |
| l16 | zh | 记录 | native_zh | ★ | 自然；分句节奏适合配音，最后一句能防止把评判次数听成答案组数。 | 保留原句。 |  |
| l17 | 双语 | 记录 | editor | ★ | 必需。前后位置的次数和比例对应清楚，保留原始计数。 | 保留。 |  |
| l17 | zh | 记录 | native_zh | ★ | 自然；前后位置、次数和比例的对应关系清楚。 | 保留原句。 |  |
| l18 | zh | 必改 | native_zh | ★ | 很怪；末句“其他模型更不能直接套用”把套用关系说反了，听起来像其他模型去套用某物，且缺少套用对象。 | 百分之五十四点六，只说明模型有多少次选了排在前面的回答。它不代表回答更好，更不是判对的比例。为什么会这样，现在还不知道。这个结果也可能只是碰巧，其他模型是不是也这样，还不能确定。 |  |
| l18 | zh | 建议 | editor | ★ | 必需。拆句后节奏已改善，但“其他模型更不能直接套用”的主语成了“其他模型”，意思不顺；应说本结果不能套用到其他模型。英文表意完整。 | 中文：“百分之五十四点六，只说明模型有多少次选了排在前面的回答。它不代表回答更好，也不是判对的比例。为什么会这样，现在还不知道。这个结果也可能只是碰巧，不能直接套用到其他模型。”<br>English: keep the current text. |  |
| l19 | 双语 | 建议 | editor | ★ | 有帮助，但首句可删。“两次都选同一个回答，也可能两次都选错”再次重复 l15 的“一致不等于正确”和 l18 的“不是判对比例”；删去后，从 l18 直接进入人工或客观检查，论证完整且更紧。 | 中文：“所以，别急着让模型直接决定通不通过。先留一些题让人检查，或者用客观测试，看看它判得对不对。”<br>English: “So don’t let the judge decide what passes on its own. Have people review cases, or use objective tests to check whether it is actually right.” |  |
| l19 | zh | 记录 | native_zh | ★ | 自然；“别急着”符合口语提醒的语气，“它”明确承接模型。 | 保留原句。 |  |
| l20 | zh | 建议 | editor | ★ | 必需，但“裁判模型……各评一次”仍把固定配置与双顺序操作塞在一句，宜在“都别变”后断开。英文两句的节奏合适。 | 中文：“具体怎么做？裁判模型、提示词和评分规则都别变。每组答案按两种顺序各评一次，两次原始结果都要保存，还要记清每个回答来自哪个模型。”<br>English: keep the current text. |  |
| l20 | zh | 记录 | native_zh | ★ | 自然；操作顺序明确，“都别变”“各评一次”适合口播。 | 保留原句。 |  |
| l21 | 双语 | 记录 | editor | ★ | 必需。两个检查指标及原始计数要求简洁明确，不是空洞过渡。 | 保留。 |  |
| l21 | zh | 记录 | native_zh | ★ | 自然；“排在前面的”省略“回答”仍容易理解，“赢了多少”也是自然口语。 | 保留原句。 |  |
| l22 | 双语 | 记录 | editor | ★ | 必需。中文已拆成异常处置与禁止自动通过两句，处理对象“这组”清楚；英文也保持同样顺序。 | 保留。 |  |
| l22 | zh | 记录 | native_zh | ★ | 自然；异常处置分两句后更稳，“这组”和“模型”的行为都清楚。 | 保留原句。 |  |
| l23 | en | 必改 | native_en | ★ | “tuning” 是未解释的技术术语，普通观众未必知道它指用数据调整模型；这也让“保留真实对话”的具体做法不够清楚。 | Customer-service replies may have no single right answer. While developing the judge, set aside some real customer conversations. Don’t use them to adjust the judge. Have people check whether it wrongly approved or rejected those replies. For math, check the reference answers. For code, run tests. |  |
| l23 | en | 建议 | editor | ★ | 有帮助。中文已用具体行为解释错放错拦；英文 “keep … out of tuning” 对普通观众偏术语，“real customer conversations” 也把中文的“接近真实对话”说成了必须是真实对话。 | 中文：保留。<br>English: “Customer-service replies may have no single right answer. Set aside some realistic cases while developing the judge, and don’t use them to adjust it. Then have people check whether it approved bad replies or rejected good ones. For math, check reference answers. For code, run tests.” |  |
| l23 | en | 建议 | teacher | ★ | “keep … out of tuning”仍含未解释的开发术语 “tuning”，普通观众未必知道它等于“没拿去调整裁判”；“real customer conversations”也比中文“接近真实对话”更窄，像限定必须使用真实对话。 | 改为：“Customer-service replies may have no single right answer. While developing the judge, set aside some realistic customer-service cases and don’t use them to adjust the judge. Then have people check whether it wrongly approved or rejected the replies. For math, check reference answers. For code, run tests.” |  |
| l23 | en | 建议 | bilingual | ★ | **英文把“接近真实对话的题”写成了 “real customer conversations”。** 中文允许接近真实对话的留出题，英文则明确要求真实客户对话，样本来源不同；“real customer conversations” 比上一版的 “real cases” 更具体，但并未解决两版差异。 | 英文整句替换为：**“Customer-service replies may have no single right answer. While developing the judge, keep some realistic customer-service cases out of tuning. Then have people check whether it wrongly approved or rejected the replies. For math, check reference answers. For code, run tests.”** |  |
| l23 | zh | 记录 | native_zh | ★ | 自然；保留题的要求可一口气听完，“放走不合格、拦下合格”把检查目标说得很直观。 | 保留原句。 |  |
| l24 | 双语 | 建议 | teacher | ★ | “数据跟以前不一样 / data start looking different”虽然口语化，却没有告诉观众要看什么变化，重审触发条件不够可执行。说成题型或各类题目的占比变化，既直白又保留原意。 | 中文改为：“以后换了模型、提示词或评分规则，要重新检查。题目类型或各类题目的占比变了，也要重新检查，旧结果不能直接套用。”英文改为：“Repeat the audit whenever you change the model, prompt, or scoring rules. Do the same when the types of questions or their mix changes. Don’t reuse the old audit results.” |  |
| l24 | en | 建议 | native_en | ★ | “questions or data start looking different” 太含糊，没有说明是相较于上一轮审计发生变化；多个 “or” 也使句子偏长。 | Repeat the audit whenever you change the model, prompt, or scoring rules. Run it again if the types of questions or the mix of data changes. Don’t reuse the old audit results. |  |
| l24 | 双语 | 记录 | editor | ★ | 有帮助。中文按配置变化与数据变化拆开，英文保持自然口语；旧结果不能直接套用的结论明确。 | 保留。 |  |
| l24 | zh | 记录 | native_zh | ★ | 自然；“数据跟以前不一样了”是易懂的口语表达，重新检查的触发条件清楚。 | 保留原句。 |  |
| l25 | 双语 | 记录 | editor | ★ | 必需。回扣开头并留下一个可记住的问题；“回到开头”承担明确呼应，不是空转场。 | 保留。 |  |
| l25 | zh | 记录 | native_zh | ★ | 自然；回扣开头，连续两个问句有收束力。 | 保留原句。 |  |
| l26 | 双语 | 记录 | editor | ★ | 必需。给出今天可执行的双顺序检查，并在片尾一次呼应“稳定”和“正确”要分别检查，属于有意收束。 | 保留。 |  |
| l26 | zh | 记录 | native_zh | ★ | 自然；行动步骤简短，“稳不稳定”和“判得对不对”区分清楚。 | 保留原句。 |  |
| 全片 | 双语 | 记录 | editor | ★ | 开头结构达标：l01–l03 直接展示同一答案换序改判，l04 抛出问题，没有目录式铺垫；l05 随即用打分、判胜负、写评语解释概念。文本顺序符合前 20 秒出现反差、45 秒内给出白话定义的要求；材料没有配音或成片计时，精确秒数需据此核实。 | 保留 s1–s2 的顺序，不增加目录或背景段。 |  |
| 全片 | 双语 | 记录 | editor | ★ | 数字口径完整：冲突率为 234/1497，首位选择率为 1554/2844；l09 明确区分 1500 组与 3000 次评判。 | 保留原始计数，不要只留百分比。 |  |
| 全片 | 双语 | 记录 | editor | ★ | 除 l19 外，没有发现相邻段落同义复述：l15 解释概念边界，l18 解释具体指标，l26 只作片尾一句话呼应。s3 与 s6 的留痕要求分别针对本次记录和观众操作，语境不同。 | 删除 l19 首句后，保持当前详略，不再增加“稳定不等于正确”的解释。 |  |
| 全片 | 双语 | 记录 | factcheck | ★ | 未发现事实性错误、误导、口径混淆或中英事实冲突；上一轮 l23 的中文范围限定也已补齐。 | 保留当前事实表述、原始计数、分母及正确性边界，无需替换。 |  |
