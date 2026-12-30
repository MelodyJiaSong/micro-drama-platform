# 审稿汇总：script_r6

必改 9 · 存疑 0 · 建议 34 · 记录 35；「多人」= 两个以上角色指到同一句。处理结论写在最后一列（改 / 不改＋理由）。

| 句号 | 语言 | 级别 | 角色 | 多人 | 问题 | 建议改法 | 处理 |
|---|---|---|---|---|---|---|---|
| l01 | 双语 | 记录 | editor | ★ | 必需。用真实记录和“答案未改”直接建立具体悬念。 | 保留。 |  |
| l01 | zh | 记录 | native_zh | ★ | 自然；开场交代清楚，“一个字没改”有口语力度。 | 保留原句。 |  |
| l01 | en | 记录 | native_en | ★ | “One real test asked … and offered two answers” 略像书面概括；“from start to finish” 没有明确所指的时间段。 | In one real test, GPT-4 judged two answers about business etiquette in Japan. The answers themselves stayed the same throughout. |  |
| l02 | 双语 | 必改 | editor | ★ | 三句都必需，但身份标记前后不一致：冷开场的甲、乙随回答移动，是固定回答身份；l10 却说甲、乙只表示位置。观众会无法确定“乙赢”指固定模型还是当前位置，而这正是本片要教的身份映射。 | 中文：l02 改为“第一场，模型一的回答排在前面，GPT-4 判模型一赢。”l03 改为“第二场，只把模型二的回答换到前面，GPT-4 就改判模型二赢。两次，赢的都是排在前面的那个。”l10 改为“统计时，甲、乙只表示当前位置，模型一、模型二才固定不变。比较两场结果前，先确认赢的到底是哪个模型。”<br>English: l02: “First, model 1’s answer appears first, and GPT-4 picks model 1.” l03: “Next, only model 2’s answer moves to the front, and GPT-4 picks model 2. Both times, the answer listed first wins.” l10: “In the records, A and B mark positions; model 1 and model 2 keep fixed identities. Before comparing the two judgments, map each winner back to its model.” |  |
| l02 | zh | 记录 | native_zh | ★ | 自然；语序顺，输赢关系一听就懂。 | 保留原句。 |  |
| l02 | en | 记录 | native_en | ★ | “sees answer A, then answer B” 能懂，但省略结构稍硬；“listed first” 也不如直接说先看到的答案贴合口播。 | First, we show GPT-4 answer A, then answer B. It picks A—the answer it sees first. |  |
| s3 | 双语 | 记录 | editor |  | 铺垫长度可接受。l08–l11 分别承担实验规模、换序设计、身份映射和错误排除，均直接支撑 l12 的计算，没有发现可整段删除的正确废话或空洞过渡。 | 保留四句的信息顺序；采用 l09、l11 的精炼版本即可。 |  |
| l03 | zh | 记录 | native_zh |  | 自然；“那个”承接前面的回答，指代清楚，短句也有节奏。 | 保留原句。 |  |
| l04 | zh | 必改 | native_zh | ★ | 有点怪；“裁判怎么变了”容易听成裁判被换掉，实际变化的是裁判的判断。 | 答案没变，裁判怎么改判了？今天，咱们就给模型裁判做一次检查。 |  |
| l04 | 双语 | 记录 | editor | ★ | 必需。明确提出“裁判为什么变”的问题，并自然引出检查任务，不是目录式开场。 | 保留。 |  |
| l05 | en | 必改 | native_en | ★ | 面向非专业观众却首次直接使用未展开的 “LLM”；定义句也把多个动作和依据压在一句话里，听完可能只记得术语。 | LLM-as-a-Judge means using a large language model—an AI like GPT-4—to score answers, choose a winner, or give feedback based on the question and a set of rules. |  |
| l05 | en | 建议 | teacher | ★ | 面向非专业观众，英文先用宽泛的 “AI”，随后直接给 “LLM-as-a-Judge”，没有展开 LLM，术语与刚才的大模型概念少了一层明确连接。 | 改为：“Asking a large language model, or LLM, to score answers, pick a winner, or give feedback—using the question and a set of rules—is called LLM-as-a-Judge.” |  |
| l05 | zh | 建议 | native_zh | ★ | 有点怪；“给分数”偏书面，句尾直接接“就叫”略紧。 | 大模型根据题目和评分规则来打分、判胜负、写评语，这种做法就叫 LLM-as-a-Judge。 |  |
| l05 | 双语 | 记录 | editor | ★ | 必需。用“打分、判胜负、写评语”给出不含专业解释术语的定义。 | 保留。 |  |
| l06 | zh | 建议 | native_zh | ★ | 有点怪；“评价就是客观真相”的搭配略硬，口语里“代表”更顺。 | 但模型给出的评价还得验证：它不一定符合人的偏好，更不一定代表客观真相。 |  |
| l06 | 双语 | 记录 | editor | ★ | 必需。建立全片核心边界：模型评价需要验证，不等于人的偏好或客观真相。 | 保留。 |  |
| l07 | 双语 | 建议 | teacher | ★ | s2 刚引入 LLM-as-a-Judge，又引入 MT-Bench，一段出现两个新名称；后一个名称对理解本期方法并非必需，会分散注意力。 | 中文改为：“这期我们不重新跑模型，直接检查一项公开评测留下的 GPT-4 记录，看看同一组答案换个顺序，它会怎么判。”英文改为：“We won’t run the models again. We’ll check existing GPT-4 judgments from a public evaluation, where the same answers were tested in both orders.” MT-Bench 的名称与出处留在来源卡即可。 |  |
| l07 | zh | 建议 | native_zh | ★ | 有点怪；“跑模型”对没有专业背景的观众不够直白。 | 这期我们不重新让模型评判，而是直接检查 MT-Bench 官方留下的 GPT-4 记录，看看同一组答案换个顺序，它会怎么判。 |  |
| l07 | 双语 | 记录 | editor | ★ | 有帮助。交代数据来源与“不重新跑模型”的范围，避免把历史官方记录误解为本次实时实验。 | 保留。 |  |
| l08 | zh | 建议 | native_zh | ★ | 有点怪；“第一轮”出现得略突然，补成“第一轮问答”更容易跟上。 | 我们只用同一套提示词，也只分析第一轮问答。五十道题，每道题有三十对回答。 |  |
| l08 | 双语 | 记录 | editor | ★ | 必需。同一提示词、第一轮、题目数与配对数都是复现实验和理解分母所需的信息。 | 保留。 |  |
| l09 | en | 必改 | teacher | ★ | “giving 1,500 records” 单位含混：前文是 1,500 个答案对，每对又评两次；后文还要区分答案对数与评判次数。这里容易让观众把 1,500 当成单次评判数，正好混淆本期的分母。 | 改为：“Each pair is judged in both orders, giving 1,500 paired comparisons. We checked all of them. The answers are identical both times. Only the positions change.” |  |
| l09 | 双语 | 建议 | editor | ★ | 必需，但中文“每组的答案一模一样”可能短暂误读为同一组内两份回答彼此相同；实际指同一对回答跨两种顺序不变。 | 中文：“每对都按两种顺序各评一次，一共一千五百组记录。同一对回答在两种顺序里内容完全相同，只是位置对调；我们逐组核对过。”<br>English: “Each pair is judged in both orders, giving 1,500 records. We checked every pair: the answers stay identical, and only their positions change.” |  |
| l09 | en | 建议 | factcheck | ★ | “Each pair is judged in both orders, giving 1,500 records”中的 records 容易数成 3,000 次单条评判；这里实际是 1,500 个双顺序评判组（原文件 1,500 行）。中文“一千五百组记录”没有这个问题。 | Each pair is judged in both orders, giving 1,500 pairs of judgments. We checked every pair. The answers are identical both times. Only the positions change. |  |
| l09 | zh | 建议 | native_zh | ★ | 有点怪；“每组的答案一模一样”可能被听成不同组之间也相同，宜明确是组内两次评判。 | 每对回答都按两种顺序各评一次，一共一千五百组记录。每组两次评判用的是同样的答案，只是位置对调，我们全都核对过。 |  |
| l10 | en | 建议 | teacher | ★ | 英文说 A/B 是位置，但没有像中文那样明说 Model 1、Model 2 的身份固定；而“换序后映射回固定身份”正是 g1 的关键动作，不能只让观众自行推断。 | 改为：“A and B are only positions; Model 1 and Model 2 keep their identities. Before comparing the two runs, map each winner back to the fixed model, not the slot.” |  |
| l10 | zh | 建议 | native_zh | ★ | 有点怪；“模型一、模型二才固定不变”没说清什么固定不变，需听众自己补全。 | 记录里的甲、乙只表示位置，回答来自哪个模型才是固定的。比较两场结果前，先确认赢的到底是哪个模型。 |  |
| l11 | 双语 | 建议 | editor | ★ | 必需。中文信息完整；英文漏掉“报错单独报告、原始记录保留”，削弱双语内容的一致性和留痕要求。中文也可合并排除与剩余数量，减少同义复述。 | 中文：“第二种顺序里有三条记录报错，对应的三组不纳入后续计算，还剩一千四百九十七组完整记录。报错数量单独报告，原始记录保留。”<br>English: “The second run has three errors. We exclude those three pairs, leaving 1,497 complete pairs. We report the errors separately and keep the raw records.” |  |
| l11 | en | 建议 | teacher | ★ | 中文明确说“原始记录不能直接删掉”，英文只讲排除和列出排除项，没有明确保留报错原始记录；这会削弱英文版对留痕做法的支撑。 | 改为：“The second run has three errors. We’ll leave those three pairs out of the calculations and list every exclusion, but keep the raw records. That leaves 1,497 complete pairs.” |  |
| l11 | 双语 | 建议 | factcheck | ★ | 三条 `g2_winner=error` 的记录都有评价文字，但没有可解析的最终胜负标记；其中文字甚至明确偏好 Assistant A。因此“报错 / errors”容易让人以为程序运行失败，实际可确认的是胜负结果未被解析出来。 | 中文：第二种顺序里，有三条记录没有解析出胜负结果，对应的三组不纳入后续计算。排除后，还剩一千四百九十七组完整记录。排除数量单独报告，原始记录保留。 English: In the second order, three judgments have no readable verdict. We’ll leave those three pairs out and list every exclusion. That leaves 1,497 complete pairs. |  |
| l11 | zh | 建议 | native_zh | ★ | 有点怪；“不纳入后续计算”“单独报告”偏书面，连续听时稍显报表腔。 | 第二种顺序里有三条记录报错，对应的三组不计入后面的统计。排除后，还剩一千四百九十七组完整记录。报错数量会单独说明，原始记录也会保留。 |  |
| l12 | 双语 | 记录 | editor | ★ | 必需。给出核心冲突数与冲突率，承接前文身份映射。 | 保留。 |  |
| l12 | zh | 记录 | native_zh | ★ | 自然；先交代核对对象，再报冲突结果，顺序清楚。 | 保留原句。 |  |
| l13 | 双语 | 记录 | editor | ★ | 有帮助。一致组数与比例是 l15 解释“一致不等于正确”的必要落点。 | 保留。 |  |
| l13 | zh | 记录 | native_zh | ★ | 自然；承接上句，数字关系清楚。 | 保留原句。 |  |
| l14 | 双语 | 记录 | editor | ★ | 必需。明确平局如何计入冲突，是计算口径不可缺少的一句。 | 保留。 |  |
| l14 | zh | 记录 | native_zh | ★ | 自然；两句都短，平局规则容易听明白。 | 保留原句。 |  |
| l14 | en | 记录 | native_en | ★ | “A tie becoming a win” 是偏书面的名词化结构；两句用条件句说出会更顺口。 | If a tie becomes a win, that counts as a conflict. If both judgments are ties, the result is consistent. |  |
| l15 | en | 建议 | native_en | ★ | “include neither human preferences nor objective labels” 有明显论文腔，“objective labels” 对普通观众不够直观；“call the 84.4 percent accuracy” 也不够地道。 | But the conflict rate is not an error rate, and consistency does not mean accuracy. These records don’t include human preferences or objective right answers, so we can’t treat that 84.4 percent as an accuracy score. |  |
| l15 | 双语 | 记录 | editor | ★ | 必需。清楚区分冲突率、一致率与正确率，并说明没有人工偏好或客观标签的证据边界。 | 保留。 |  |
| l15 | zh | 记录 | native_zh | ★ | 自然；“冲突率不是错误率”对比鲜明，后面的限制也说得清楚。 | 保留原句。 |  |
| l16 | en | 建议 | native_en | ★ | “pairs … judgments … answer pairs … judgments” 连续重复，听起来绕；“Ties don’t pick one” 不自然，且 “one” 的指代不如直接说 “a winner” 清楚。 | Now let’s switch from counting answer pairs to counting individual judgments. Of those judgments, 2,844 have a winner; we’ll leave out the ties. |  |
| l16 | 双语 | 记录 | editor | ★ | 必需。明确首位选择率使用非平局评判次数，而非答案组数，正好防止分母误解。 | 保留。 |  |
| l16 | zh | 记录 | native_zh | ★ | 自然；分句节奏适合配音，最后一句能防止把评判次数听成答案组数。 | 保留原句。 |  |
| l17 | 双语 | 记录 | editor | ★ | 必需。给出首位与后位的原始次数和比例。 | 保留。 |  |
| l17 | zh | 记录 | native_zh | ★ | 自然；前后位置、次数和比例的对应关系清楚。 | 保留原句。 |  |
| l18 | 双语 | 建议 | editor | ★ | 必需，但中文长句连续塞入比例解释和三个未知项，配音与字幕负担较重；英文已经拆开，无需改。 | 中文：“百分之五十四点六，只说明模型多少次选了排在前面的回答，不代表这些回答更好，更不是判对的比例。为什么会这样，是不是碰巧，其他模型是否也这样，目前都不能确定。”<br>English: keep the current text. |  |
| l18 | zh | 建议 | native_zh | ★ | 有点怪；“模型多少次选了”少一个“有”，末尾“其他模型是否也这样”与前两个口语问句不够齐。 | 百分之五十四点六，只说明模型有多少次选了排在前面的回答，不代表这些回答更好，更不是判对的比例。为什么会这样、是不是碰巧、其他模型是不是也这样，现在都不能确定。 |  |
| l18 | en | 建议 | native_en | ★ | “We don’t know why” 单独出现时没有明确说出“为什么”所指何事，听觉上要先回找前面的数字；后面的并列成分也不完全对齐。 | That 54.6 percent is just how often the judge picked the first answer. It is not a measure of answer quality or accuracy. We don’t know what caused the gap, whether it could be due to chance, or whether other models would show the same pattern. |  |
| l19 | zh | 必改 | native_zh | ★ | 很怪；“评判结果自动通过”没有说清什么通过，句尾“它”也可能被指向前面的客观测试。 | 两次都选同一个回答，也可能两次都选错。所以，想让系统自动采用评判结果，得先留一些题让人检查，或者用客观测试，确认裁判到底判得对不对。 |  |
| l19 | 双语 | 建议 | editor | ★ | 有帮助，但首句可删。“两次都选同一个回答，也可能两次都选错”第三次重复 l15、l18 的“稳定不等于正确”，删去后仍能由 l18 直接推出人工或客观检查。 | 中文：“所以，想让评判结果自动通过，得先留一些题让人检查，或者用客观测试，确认它到底判得对不对。”<br>English: “So before approving results automatically, check them against independent human reviews or objective tests.” |  |
| l20 | 双语 | 建议 | editor | ★ | 必需，但中文一句同时容纳固定配置、双顺序、原始留痕和身份记录，建议按操作顺序拆开；英文无需改。 | 中文：“具体怎么做？裁判模型、提示词和评分规则都别变。每组答案按两种顺序各评一次，两次原始结果都要保存，还要记清每个回答来自哪个模型。”<br>English: keep the current text. |  |
| l20 | zh | 记录 | native_zh | ★ | 自然；操作顺序明确，“都别变”“各评一次”适合口播。 | 保留原句。 |  |
| l21 | 双语 | 记录 | editor | ★ | 必需。把两个指标和原始计数转化为可执行检查，简洁，无空洞过渡。 | 保留。 |  |
| l21 | zh | 记录 | native_zh | ★ | 自然；“排在前面的”省略“回答”仍容易理解，“赢了多少”也是自然口语。 | 保留原句。 |  |
| l22 | zh | 必改 | native_zh | ★ | 很怪；“这次就别自动通过”的主语和通过对象不清，听众不容易判断是评判、答案还是整个流程。 | 如果两次结果冲突、程序报错，或者程序读不懂模型的输出，这次的结果就别自动采用：交给人工，或者明确标成无法判断。 |  |
| l22 | 双语 | 建议 | editor | ★ | 必需，但中文把三种异常和两种处置塞在一句中，拆成“何时拦截、如何处理”更适合配音和字幕。 | 中文：“如果两次结果冲突、程序报错，或者程序读不懂模型的输出，这次就别自动通过。把它交给人工，或者明确标成无法判断。”<br>English: keep the current text. |  |
| l22 | en | 建议 | native_en | ★ | “the verdicts conflict, something goes wrong, or the output isn’t readable” 把具体与极宽泛的情况并列；两个 “it” 都要听众自行确认是在说 output/result。 | If the two verdicts conflict, the run fails, or either output is unreadable, don’t approve the result automatically. Send it to a human reviewer, or mark it as undecided. |  |
| l23 | zh | 必改 | native_zh | ★ | 很怪；“开发时没拿去调裁判、又接近真实对话的题”长定语拗口，“错放和错拦”没有解释，普通观众难以一次听懂。 | 比如，客服回答没有唯一的标准答案，可以留一些接近真实对话的题，让人检查有没有把该拦的放过去、把该放的拦下来。这些题在开发时不能拿来调整裁判。数学题能核对答案，代码能跑测试，就再用这些办法核对。 |  |
| l23 | en | 必改 | native_en | ★ | 首句过长，且 “held out during development” 是机器学习术语；“for bad approvals and rejections” 的修饰关系听时不清楚。随后两个短句又突然加速，整段呼吸和节奏不均。 | For customer-service replies, there may be no single right answer. Ask people to review real cases that were set aside during development, and check for both incorrect approvals and incorrect rejections. For math, compare the answers with reference solutions. For code, run tests. |  |
| l23 | 双语 | 建议 | editor | ★ | 有帮助，但中文“错放和错拦”较抽象，且长句同时引入留出题、人工检查、数学答案和代码测试。建议用具体行为解释错放错拦，并拆句。 | 中文：“比如客服回答没有唯一标准答案，就留一些接近真实对话、开发时没用来调裁判的题，请人检查。重点看有没有放过差回答、拦住好回答。数学题可以核对答案，代码可以跑测试。”<br>English: “Customer-service replies may have no single right answer, so ask people to review real cases held out during development. Check whether good replies were rejected or bad ones approved. For math, check reference answers. For code, run tests.” |  |
| l23 | zh | 建议 | teacher | ★ | “错放和错拦”是压缩后的业务说法，普通观众需要多想一步才能还原成两类错误；本句已经同时讲留出题和人工检查，宜把这两类错误直接说白。 | 改为：“比如客服回答没有唯一标准答案，就留一些开发时没拿去调裁判、又接近真实对话的题，让人检查：有没有把坏回答放行，有没有把好回答拦下。数学题能核对答案，代码能跑测试，就再用这些办法核对。” |  |
| l23 | zh | 建议 | factcheck | ★ | “客服回答没有唯一标准答案”说得略满；部分客服题可以有明确政策答案。英文的 “may have no single right answer” 已有恰当限定。 | 有些客服回答没有唯一标准答案，就留一些开发时没拿去调裁判、又接近真实对话的题，让人检查错放和错拦。数学题能核对答案，代码能跑测试，就再用这些办法核对。 |  |
| l24 | 双语 | 建议 | editor | ★ | 有帮助。重新审计的触发条件完整；中文在“重新检查一遍”后断句，会更适合字幕。 | 中文：“以后只要换了模型、提示词或评分规则，或者题目类型、数据分布变了，就重新检查一遍。旧结果不能直接套用。”<br>English: keep the current text. |  |
| l24 | 双语 | 建议 | teacher | ★ | “数据分布 / data distribution”没有解释，是本段新术语；用“题目类型和占比”表达同一操作条件，更容易让观众知道什么时候该重审。 | 中文改为：“以后只要换了模型、提示词或评分规则，或者题目类型、各类题目的占比变了，就重新检查一遍，旧结果不能直接套用。”英文改为：“Repeat the audit whenever you change the model, prompt, or scoring rules, or when the types or mix of questions change. Don’t reuse the old audit results.” |  |
| l24 | zh | 建议 | native_zh | ★ | 有点怪；“数据分布”偏术语，面向普通观众可换成更直观的“题目构成”。 | 以后只要换了模型、提示词或评分规则，或者题目类型、题目构成变了，就要重新检查一遍，旧结果不能直接套用。 |  |
| l24 | en | 建议 | native_en | ★ | 多个 “or” 串成长句，“data distribution” 对普通观众偏术语；拆成两句并换成可听懂的表达更稳。 | Repeat the audit whenever you change the model, prompt, or scoring rules. Do the same if the types of questions or the mix of data changes. Don’t reuse the old audit results. |  |
| l25 | 双语 | 记录 | editor | ★ | 必需。回扣冷开场，并用一个可记住的问题收束，不属于冗余重复。 | 保留。 |  |
| l25 | zh | 记录 | native_zh | ★ | 自然；回扣开头，连续两个问句有收束力。 | 保留原句。 |  |
| l26 | 双语 | 记录 | editor | ★ | 必需。给出今天就能执行的双顺序检查，并以一句话区分稳定性与正确性，属于有效的片尾呼应。 | 保留。 |  |
| l26 | zh | 记录 | native_zh | ★ | 自然；行动步骤简短，“稳不稳定”和“判得对不对”区分清楚。 | 保留原句。 |  |
| 全片 | en | 必改 | bilingual | ★ | **l11 漏掉“原始记录不能直接删掉”这一要求。** 英文只说排除三组并列出排除项，没有明确保留报错配对的原始记录；这是中文审计流程中的明确步骤，也关系到 g3 的原始结果留痕。l20 虽要求保存两种顺序的输出，但没有补足这里对报错记录的保留要求。 | l11 英文整句替换为：**“Three records in the second run contain errors. We’ll report those errors separately and exclude their pairs from later calculations, leaving 1,497 complete pairs. Keep the original records; don’t delete them.”** |  |
| 全片 | en | 建议 | bilingual | ★ | **l10 对固定候选身份的说明弱于中文。** 中文明确说甲、乙只是位置，模型一、模型二固定不变；英文只说 A/B 不是模型名，再要求确认实际赢家，没有直接说出“模型身份固定、只随顺序换位置”。现有英文仍能推断做法，但对 g1 的关键映射不够醒目。 | l10 英文整句替换为：**“A and B are just slots. The model identities stay fixed; only their positions change. So before comparing results, map each verdict back to the model that actually won.”** |  |
| 全片 | en | 建议 | bilingual | ★ | **l01 的出处限定被弱化。** 中文是“官方记录里”，英文变成 “One real test”，没有传达官方留存记录这一来源；l07 虽有 MT-Bench，但不能完全消除开头来源表述的差异。 | l01 英文整句替换为：**“The official records include a question about business etiquette in Japan, with two answers. Neither answer changed at all between the two judgments.”** |  |
| 全片 | en | 建议 | bilingual | ★ | **l23 把“接近真实对话”说成了 “real cases”。** 中文要求留出样本接近真实对话，英文则像要求真实案例本身；两者对留出集来源的要求不完全相同。 | l23 英文整句替换为：**“Customer-service replies may have no single right answer, so have people review realistic cases held out during development for bad approvals and rejections. For math, check reference answers. For code, run tests.”** |  |
| 全片 | 双语 | 记录 | editor | ★ | 开头节奏达标：l01–l03 立即展示同一答案换序后赢家改变，l04 在冷开场内抛出问题；l05 紧接着定义。文本顺序满足“前 20 秒具体反差、45 秒内定义”的要求；材料没有成片计时，精确秒数需用配音或成片核实。 | 保留现有 s1–s2 顺序，不要在定义前加目录或背景段。 |  |
| 全片 | 双语 | 记录 | editor | ★ | 分子分母交代完整：冲突率为 234/1497，首位选择率为 1554/2844；平局和报错的处理也在指标前说明。 | 保留这些原始计数，不要只留百分比。 |  |
| 全片 | en | 记录 | bilingual | ★ | **l05 用 “AI” 替代“大模型”，范围稍宽。** LLM 属于 AI，因此不算错误；但这是定义句，英文顺便展开 LLM 会更准确，也更方便非专业观众理解术语。 | l05 英文整句替换为：**“LLM-as-a-Judge means asking a large language model to score answers, pick a winner, or give feedback, using the question and a set of rules.”** |  |
