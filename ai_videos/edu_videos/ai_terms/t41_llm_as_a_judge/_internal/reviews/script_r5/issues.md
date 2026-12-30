# 审稿汇总：script_r5

必改 7 · 存疑 0 · 建议 29 · 记录 63；「多人」= 两个以上角色指到同一句。处理结论写在最后一列（改 / 不改＋理由）。

| 句号 | 语言 | 级别 | 角色 | 多人 | 问题 | 建议改法 | 处理 |
|---|---|---|---|---|---|---|---|
| s1 | 双语 | 记录 | editor |  | 开头检查：l01-l03 直接给出“答案没变、换序后赢家改变”的具体反差，l04 随即提问，不是目录式开场；l05 紧接定义。按正常配音语速，结构上能在前 20 秒抛出反差、45 秒内进入定义。精确秒点存疑：材料没有时间码，需用最终配音计时复核。 | 保留冷开场顺序；l05 英文按下一行修改。 |  |
| l01 | 双语 | 记录 | editor | ★ | 必需；用真实题目和“两份回答一个字没改”建立悬念，具体且短。 | 保留原文。 |  |
| l01 | zh | 记录 | native_zh | ★ | 自然；冷开场短句顺畅，“从头至尾一个字没改”口语成立。 | 保留原句。 |  |
| l01 | en | 记录 | native_en | ★ | 自然；“offered two answers”与“stayed exactly the same”都是清楚的口语。 | 保留原句。 |  |
| l02 | 双语 | 记录 | editor | ★ | 必需；给出第一次判决，是反差成立的必要信息。 | 保留原文。 |  |
| l02 | zh | 记录 | native_zh | ★ | 自然；“第一场”承接清楚，读起来干脆。 | 保留原句。 |  |
| l02 | en | 记录 | native_en | ★ | 自然；短句有节奏，“the answer listed first”把位置说得清楚。 | 保留原句。 |  |
| l03 | 双语 | 记录 | editor | ★ | 必需；第二次判决立即完成反转，并点出首位答案两次都赢。 | 保留原文。 |  |
| l03 | zh | 记录 | native_zh | ★ | 自然；两句之间节奏好，“两次”后的停顿能突出共同点。 | 保留原句。 |  |
| l03 | en | 记录 | native_en | ★ | 自然；“swap their positions”指代 answers 明确，听觉上也能立刻理解。 | 保留原句。 |  |
| l04 | 双语 | 记录 | editor | ★ | 必需；把反差转成观众问题，并自然引出“检查裁判”。 | 保留原文。 |  |
| l04 | zh | 记录 | native_zh | ★ | 自然；问句和“咱们”适合口播，没有讲解腔。 | 保留原句。 |  |
| l04 | en | 记录 | native_en | ★ | 自然；对比和收束都顺口，“needs checking”符合英语口播。 | 保留原句。 |  |
| l05 | en | 必改 | editor | ★ | 必需；但 `language model` 和 `rubric` 都是术语，使这句不满足“45 秒内给出不含术语的定义”。 | LLM-as-a-Judge means asking an AI to score answers, pick a winner, or give feedback, using the question and a set of rules. |  |
| l05 | en | 建议 | teacher | ★ | 用未解释的 **rubric** 定义 LLM-as-a-Judge，对普通观众是“用术语解释术语”；同段还有 MT-Bench 等名称，理解负担偏高。 | 英文替换为：**LLM-as-a-Judge means asking a language model to score answers, choose a winner, or write feedback, using the question and a set of scoring rules.** |  |
| l05 | en | 建议 | native_en | ★ | 略不自然；句尾“using a question and a rubric”像附加说明，且“rubric”对普通观众偏术语，长串动作也增加了听力负担。 | LLM-as-a-Judge means giving a language model a question and a set of scoring rules, then asking it to score answers, pick a winner, or write feedback. |  |
| l05 | zh | 记录 | editor | ★ | 必需；“给分数、判胜负、写评语”是直观定义，且紧跟冷开场。 | 保留原文。 |  |
| l05 | zh | 记录 | native_zh | ★ | 自然；“给分数、判胜负、写评语”三个短动作并排，容易跟上。 | 保留原句。 |  |
| l06 | 双语 | 记录 | editor | ★ | 必需；尽早建立“模型评价需要验证”的全片边界。 | 保留原文。 |  |
| l06 | zh | 记录 | native_zh | ★ | 自然；“符合人的偏好”到“客观真相”的递进清楚，没有指代问题。 | 保留原句。 |  |
| l06 | en | 记录 | native_en | ★ | 自然；“It”明确指代“a verdict like that”，两个分句长度适合口播。 | 保留原句。 |  |
| l07 | en | 建议 | native_en | ★ | 略不自然；“old … judgments saved by MT-Bench”带有直译感，“old”也不如“existing”准确自然。 | We won’t run the models again. We’ll check existing GPT-4 judgments from MT-Bench, where the same answers were tested in both orders. |  |
| l07 | 双语 | 记录 | editor | ★ | 有帮助；交代不重跑模型及官方记录来源，避免观众误以为这是新跑的实验，也承接开头的换序问题。 | 保留原文。 |  |
| l07 | zh | 记录 | native_zh | ★ | 自然；“它”承接前面的 GPT-4，指代明确。专名较多，但按短语停顿即可一口气念完。 | 保留原句。 |  |
| l08 | en | 建议 | editor | ★ | 必需；但英文把测试口径和三个数字塞进一句，`50 questions and 30 model matchups` 还可能被听成总共只有 30 组，而中文明确是每题 30 组。 | We keep the test instructions the same and use only the first round of each conversation. There are 50 questions, with 30 model matchups for each. Every matchup is judged in both orders, giving 1,500 pairs. |  |
| l08 | 双语 | 建议 | teacher | ★ | “1,500 records / 一千五百组记录”首次出现时容易被当成 1,500 次评判，实际是每个顺序各一次、共 3,000 次评判。英文的 **prompt template、first turn、model matchups** 连续出现，也不够口语。计数单位直到 l12、l17 才完全澄清。 | 中文替换为：**评分要求保持不变，只看每道题里各模型的第一次回答。五十道题，每道三十组回答配对，共一千五百组；每组按两种顺序各评一次，所以总共是三千次评判。** 英文替换为：**We’ll keep the same judging instructions and use only each model’s first answer. Each of the 50 questions has 30 answer pairs, so there are 1,500 pairs. Each pair is judged in both orders, giving 3,000 judgments in all.** |  |
| l08 | zh | 建议 | native_zh | ★ | 有点怪：“三十组回答配对”偏书面，名词堆叠；连续三句都在交代计数，宜把“每道”和“每组”说得更顺口。 | 我们只用同一套提示词，也只看第一轮。五十道题，每道题有三十对回答。每对都按两种顺序各评一次，一共一千五百组记录。 |  |
| l08 | en | 建议 | native_en | ★ | 明显不自然；把 prompt、turn、两组数量及 1,500 个 records 压在一个句子里，像书面实验记录。“prompt template”“first turn”“model matchups”连续出现，对普通观众偏术语，一口气说完也较累。 | We used one prompt format and only the first exchange in each conversation. With 50 questions and 30 model pairings, that gives us 1,500 records. Each record tests the same answers in both orders. |  |
| l08 | zh | 记录 | editor | ★ | 必需；提示词、第一轮、题目数、配对数和双顺序共同界定计算口径，中文已经拆成短句。 | 保留原文。 |  |
| l09 | 双语 | 记录 | editor | ★ | 必需；明确配对内只有位置改变，并说明全部记录都经过这一检查，不是对 l08 的空泛重复。 | 保留原文。 |  |
| l09 | zh | 记录 | native_zh | ★ | 自然；“答案都一模一样，只是位置对调”是清楚的口语对照。 | 保留原句。 |  |
| l09 | en | 记录 | native_en | ★ | 自然；三句短而有递进，“both times”和“positions”没有听觉歧义。 | 保留原句。 |  |
| l10 | 双语 | 记录 | editor | ★ | 必需；位置标签与固定模型身份的区别是后续正确计算冲突率的前提。 | 保留原文。 |  |
| l10 | zh | 记录 | native_zh | ★ | 自然；甲、乙与模型一、模型二的区别说得直接，“赢的到底是哪个模型”听起来顺。 | 保留原句。 |  |
| l10 | en | 记录 | native_en | ★ | 自然；“slots, not model names”直接解决标签误解，“work out”是顺口口语。 | 保留原句。 |  |
| l11 | zh | 建议 | editor | ★ | 必需；但“不算进完整配对”后紧跟“不能直接删掉”，口头上像前后矛盾，实际想说的是不纳入计算但保留并报告。 | 第二种顺序里有三条报错，对应的三组不纳入后续计算。原始记录仍然保留，报错数量也单独报告，不能悄悄略去。 |  |
| l11 | zh | 建议 | native_zh | ★ | 有点怪：“三条报错”量词搭配生硬，“不算进完整配对”像书面说明，不像当下口述。 | 第二种顺序里有三条记录报错，对应的三组就不算完整配对。报错数量会单独列出来，不能把这些记录直接删掉。 |  |
| l11 | en | 记录 | editor | ★ | 必需；英文的 `leave out of the comparison` 与 `won’t quietly drop them` 已清楚区分为计算排除和结果留痕。 | 保留原文。 |  |
| l11 | en | 记录 | native_en | ★ | 基本自然；“report all three exclusions”稍像行政措辞，与前半句的口语“quietly drop”语域不完全一致。 | The second run has three errors. We’ll leave those three pairs out of the comparison, and we’ll list every exclusion in our report. |  |
| l12 | zh | 建议 | editor | ★ | 必需；主结果一句连续放入完整配对数、冲突数、身份映射和冲突率，配音与字幕都偏挤。 | 排除报错后，还剩一千四百九十七组完整记录。把胜负对应回固定模型，有二百三十四组前后结果不同。冲突率是百分之十五点六。 |  |
| l12 | en | 记录 | editor | ★ | 必需；英文已经拆成三句，数字出现的节奏清楚。 | 保留原文。 |  |
| l12 | zh | 记录 | native_zh | ★ | 自然；数字虽密，但原稿已拆成两句，“前后胜负不一样”也很口语。 | 保留原句。 |  |
| l12 | en | 记录 | native_en | ★ | 自然；数字分三句给出，叙述顺序清楚，容易跟听。 | 保留原句。 |  |
| l13 | 双语 | 建议 | editor | ★ | 可删；一千二百六十三组和百分之八十四点四都是 l12 的互补数，删掉不影响冲突率及“一致不等于正确”的理解。中文 l15 同步去掉对百分之八十四点四的指代即可，见 l15。 | 中英整句删除。 |  |
| l13 | en | 建议 | native_en | ★ | 略不自然；句尾“or 84.4 percent”像电报式补数，不像完整口播，和此前抓到过的 clipped agenda 属于同类节奏问题。 | The other 1,263 pairs, or 84.4 percent, stay consistent. |  |
| l13 | zh | 记录 | native_zh | ★ | 自然；承接上句，数字和占比都清楚。 | 保留原句。 |  |
| l14 | 双语 | 记录 | editor | ★ | 必需；平局如何计入冲突是一致计算所必需的规则。 | 保留原文。 |  |
| l14 | zh | 记录 | native_zh | ★ | 自然；“也算”“才算”对照鲜明，适合重读。 | 保留原句。 |  |
| l14 | en | 记录 | native_en | ★ | 自然；两个对仗短句容易朗读，“A tie becoming a win”在上下文中没有歧义。 | 保留原句。 |  |
| l15 | zh | 建议 | editor | ★ | 必需；概念区分很清楚，但末句再报一次百分之八十四点四会强化数字复述，也妨碍压缩 l13。 | 但冲突率不是错误率，一致率也不是正确率。这里没有人工结论或客观答案，所以不能把一致的结果说成判对了。 |  |
| l15 | en | 建议 | factcheck | ★ | “This dataset”可能泛指整个 MT-Bench，而原论文还发布了 MT-Bench 专家投票；本期没有人工或客观标签的是这里选用的 GPT-4 判决记录。英文还未像中文一样直接点明不能把 84.4% 当成正确率。 | But conflict is not an error rate, and consistency is not accuracy. These judgment records include neither human preferences nor objective labels, so we cannot call the 84.4 percent “accuracy.” |  |
| l15 | en | 建议 | native_en | ★ | 略不自然；“conflict is not an error rate”把一种现象和一个比率直接比较，英语里应明确说成“conflict rate”；后一句自然且清楚。 | But the conflict rate is not an error rate, and consistency does not mean accuracy. This dataset doesn’t tell us which answers people preferred or which ones were actually right. |  |
| l15 | en | 记录 | editor | ★ | 必需；两句分别完成概念区分和数据边界说明，没有重复报数。 | 保留原文。 |  |
| l15 | zh | 记录 | native_zh | ★ | 自然；连续两个“不是”能清楚划开概念，“判对了这么多”也有口语感。 | 保留原句。 |  |
| l16 | 双语 | 记录 | editor | ★ | 必需；交代首位选择率仍使用完整配对，并排除平局，是分母口径的必要铺垫。 | 保留原文。 |  |
| l16 | zh | 记录 | native_zh | ★ | 有点怪（轻微）：“判决”偏书面，“只算分出输赢的判决”不如“统计结果”顺口；不影响理解。 | 再看位置。还是用这批完整记录，只统计分出了输赢的结果。平局没有赢家，不算进去。 |  |
| l16 | en | 记录 | native_en | ★ | 自然；“Ties don’t pick one”口语化但意思明确，“one”承接“a winner”。 | 保留原句。 |  |
| l17 | zh | 建议 | editor | ★ | 必需；一句连续给出三个总数或次数、两个百分比和计数单位，听感过密，也不利字幕断行。 | 不算平局，一共有两千八百四十四次判决。排在前面的赢了一千五百五十四次，占百分之五十四点六。排在后面的赢了一千二百九十次，占百分之四十五点四。注意，这里数的是判决次数，不是答案组数。 |  |
| l17 | en | 建议 | native_en | ★ | 明显不自然；一个长句连续塞入四个大数字和两个百分比，破折号又切断口播节奏，旁白难以换气，观众也难以边听边核对。 | There are 2,844 judgments with a winner. The first answer wins 1,554 times, or 54.6 percent. The second answer wins 1,290 times, or 45.4 percent. These counts are for individual judgments, not answer pairs. |  |
| l17 | en | 记录 | editor | ★ | 必需；英文已把计数单位和数字结果分开，长句中的两组胜负也形成清楚对仗。 | 保留原文。 |  |
| l17 | zh | 记录 | native_zh | ★ | 有点怪（轻微）：多次使用“判决”偏书面；最后“按有多少组答案来算”绕口。数字本身已分句，长句可念。 | 去掉平局，一共有两千八百四十四次评判。排在前面的回答赢了一千五百五十四次，占百分之五十四点六。排在后面的回答赢了一千二百九十次，占百分之四十五点四。这里算的是评判次数，不是答案的组数。 |  |
| l18 | 双语 | 必改 | teacher | ★ | 这里只解释了位置效应不能推出原因、显著性或其他模型，却没有明确说 **54.6% 的首位选择率不是答案正确率**。l15 区分的是冲突率、一致率与正确率，不能替代 g2 要求的这一层区分；观众仍可能把“选前面的比例”理解成回答质量或判对比例。 | 中文替换为：**从这个结果看，模型的选择可能跟位置有关。但百分之五十四点六只说明它多少次选了排在前面的回答，不代表这些回答有多好，更不是判对的比例。为什么会这样、是否只是碰巧、其他模型是否也这样，都还不能确定。** 英文替换为：**This suggests that position may affect the judge’s choices. But 54.6 percent only tells us how often it picked the first answer, not how good that answer was or how often the judge was right. We still don’t know why this happens, whether chance explains the gap, or whether other models behave the same way.** |  |
| l18 | en | 建议 | native_en | ★ | 略不自然；“tell us why, whether …, or whether …”并列得笨重，“why”单独悬空；“could just be chance”也不如“could just be due to chance”地道。 | So the judge seems to favor whichever answer comes first. But these results don’t explain why. They also don’t tell us whether the gap is just due to chance, or whether other models behave the same way. |  |
| l18 | 双语 | 记录 | editor | ★ | 必需；同时限制原因推断、偶然性和跨模型外推，避免把位置现象说过头；并列三项语气顺，不必再拆。 | 保留原文。 |  |
| l18 | zh | 记录 | native_zh | ★ | 自然；“可能”“不能排除”“更不能”的程度递进清楚，句长适合一次口播。 | 保留原句。 |  |
| l19 | zh | 建议 | native_zh | ★ | 有点怪：“自动通过之前”突然省略主语，什么自动通过不够顺耳；从“两次都选错”跳到自动通过，也缺一个口语衔接。 | 就算两场都选了同一个回答，也可能两次都选错。所以，想让评判结果自动通过，得先留一些题让人检查，或者用客观测试，确认它到底判得对不对。 |  |
| l19 | 双语 | 记录 | editor | ★ | 必需；用“两次都选错”把抽象的一致性问题说具体，并引出独立人工检查或客观测试。 | 保留原文。 |  |
| l19 | en | 记录 | native_en | ★ | 自然；“choosing wrong twice”简洁、有记忆点，第二句的“them”明确指代 results。 | 保留原句。 |  |
| l20 | zh | 建议 | native_zh | ★ | 有点怪：“两场原始结果”搭配不自然，“两场”不能直接修饰“结果”，口播时会让人短暂停顿。 | 具体怎么做？裁判模型、提示词和评分规则都别变，每组答案按两种顺序各评一次。两次评判的原始结果都要保存，还要记清每个回答来自哪个模型。 |  |
| l20 | 双语 | 记录 | editor | ★ | 必需；直接给出固定配置、双顺序评测、原始结果和身份留痕，是全片可执行方案的第一步。 | 保留原文。 |  |
| l20 | en | 记录 | native_en | ★ | 自然；指令平行，句长适中，“with the model names attached”在听觉上容易理解。 | 保留原句。 |  |
| l21 | en | 建议 | native_en | ★ | 略不自然；“give the totals and what you divided by”像把书面公式说明直译成口语，结尾松散。 | Count how often the verdict flips and how often the first answer wins. Always give the raw counts and explain what each percentage is based on. |  |
| l21 | 双语 | 记录 | editor | ★ | 必需；把前面两个指标转成操作要求，并强调报告分子分母，不属于空洞复述。 | 保留原文。 |  |
| l21 | zh | 记录 | native_zh | ★ | 自然；“再算算”有口语感，两个并列问题能顺着说下来，“排在前面的”省略“回答”不影响理解。 | 保留原句。 |  |
| l22 | 双语 | 建议 | editor | ★ | 必需；但“先别判或交给人工”与下一句“别让这类结果直接自动通过”在相邻句中重复同一处置意思，可合并。 | zh：如果两次结果冲突、程序报错，或者读不懂模型的输出，这次就别自动通过：交给人工，或者明确标成无法判断。<br>en：If the verdicts conflict, the program errors, or the output is unreadable, don’t approve it automatically. Send it to a person or mark it as undecided. |  |
| l22 | zh | 建议 | native_zh | ★ | 有点怪：前两个分句的主语是结果和程序，第三个“读不懂”突然省略主语；“先别判，或者交给人工”两个选项之间的连接也不够利落。 | 如果两次结果冲突、程序报错，或者程序读不懂模型的输出，这次就先别自动判：要么暂不评判，要么交给人工。别让这类结果直接通过。 |  |
| l22 | en | 建议 | native_en | ★ | 略不自然；“send that case to a person”能懂，但英语工作流语境里更自然的是“a human reviewer”；其余“Don’t wave it through automatically”很地道，应保留。 | If the verdicts conflict, something goes wrong, or the output isn’t readable, send that case to a human reviewer—or let the system say it can’t decide. Don’t wave it through automatically. |  |
| l23 | 双语 | 必改 | factcheck | ★ | 中文只要求“和实际任务相近”，英文只要求“裁判开发时没见过”，两个条件并不等价；研究材料支持的是任务相关的人工留出样本，两个条件都应在两种语言中保留。 | 中文：再留一些和实际任务相近、开发时没有拿去调裁判的题，让人检查有没有把错的放过去、把对的拦下来。数学、代码这类能核对答案或跑测试的任务，就再用这些办法核对。 English: Set aside task-like cases that were not used to develop the judge, and have people check for bad approvals and rejections. For tasks with a right answer, add reference answers, tests, or automated checkers. |  |
| l23 | 双语 | 必改 | bilingual | ★ | 两版各漏了正确性验证样本的一项要求：中文只说“和实际任务相近”，没有明确留出；英文只说“开发时没见过”，没有要求贴近实际任务。仅满足其中一项，可能让验证样本失去代表性或失去独立性。 | zh：再留一些和实际任务相近、开发时没有用于调试的题，让人检查有没有把错的放过去、把对的拦下来。数学、代码这类能核对答案或跑测试的任务，就再用这些办法核对。<br>en：Have people check cases close to the real task that were held out during development, so you can catch bad approvals and rejections. For math, code, and other tasks with checkable answers, add reference answers, tests, or automated checkers. |  |
| l23 | zh | 建议 | editor | ★ | 必需；“再留一些”没有明确是开发时未用的留出样本，后句“这些办法”也可能被误解成仍指人工检查。 | 再留一些开发时没用过、又接近实际任务的题，让人检查有没有把错的放过去、把对的拦下来。数学、代码这类任务，再用标准答案或测试核对。 |  |
| l23 | 双语 | 建议 | teacher | ★ | 全片真正展开的只有 MT-Bench 一个例子。这里虽列出人工检查、数学和代码，却没有把两个完整例子并排比较，观众不容易迁移到“换序检查相同，正确性检查因任务而异”。 | 中文替换为：**换序检查对哪种任务都一样，检查判得对不对却要分情况。比如客服回答没有唯一标准答案，就留一批没参与调试的题，请人检查有没有错放、错拦；数学题能核对答案，代码能跑测试，就再用这些办法核对。两种任务都不能只信模型裁判。** 英文替换为：**Swapping the order is useful for every task, but checking correctness depends on the task. Customer-service replies may have no single right answer, so have people review cases kept out of development for bad approvals and rejections. For math, check reference answers; for code, run tests. In every case, the model judge needs an independent check.** |  |
| l23 | en | 建议 | native_en | ★ | 明显不自然；“cases the judge hasn’t seen during development”修饰关系含混，听来像“judge 在 development 期间没看见案例”，不易判断是哪些案例；“bad approvals and rejections”也偏压缩。 | Have people review cases the judge didn’t see while you were developing it, so you can catch cases it wrongly approved or rejected. For tasks with a right answer, add reference answers, tests, or automated checkers. |  |
| l23 | en | 记录 | editor | ★ | 必需；`hasn’t seen during development` 明确留出样本，后句也直接列出参考答案、测试和自动检查器。 | 保留原文。 |  |
| l23 | zh | 记录 | native_zh | ★ | 自然；“把错的放过去、把对的拦下来”形象顺口；“这些办法”紧承“核对答案或跑测试”，指代清楚。 | 保留原句。 |  |
| l24 | 双语 | 建议 | bilingual | ★ | 重审触发条件不完全一致：中文仅说“题目类型变了”，英文的“data starts looking different”还包含其他数据分布变化；英文也未明说旧结果不能沿用。学习材料要求配置或数据分布变化后重跑，宜把范围和旧结果处理方式都说清。 | zh：以后只要换了模型、提示词或评分规则，或者题目类型、数据分布变了，就重新检查一遍，旧结果不能直接套用。<br>en：Repeat the audit whenever you change the model, prompt, or rubric, or when the question types or data distribution change. Don’t reuse the old audit results. |  |
| l24 | 双语 | 记录 | editor | ★ | 必需；说明配置或数据变化后必须重审，防止旧结果被直接套用。 | 保留原文。 |  |
| l24 | zh | 记录 | native_zh | ★ | 自然；条件虽多，但“只要……就……”能一次念完，旧结果的处理也明确。 | 保留原句。 |  |
| l24 | en | 记录 | native_en | ★ | 基本自然；“rubric”仍是普通观众可能不熟的术语，与 l05 一样宜统一为“scoring rules”。 | Repeat the audit whenever you change the model, prompt, or scoring rules, or when the data starts looking different. |  |
| l25 | 双语 | 记录 | editor | ★ | 必需；用一句“换个顺序，它还这么判吗”回扣冷开场，是有意的片尾呼应。 | 保留原文。 |  |
| l25 | zh | 记录 | native_zh | ★ | 自然；结尾问句简短有力，“它还这么判吗”很符合中文口语。 | 保留原句。 |  |
| l25 | en | 记录 | native_en | ★ | 自然；“answers trade places”形象、简洁，是很适合收束的英语口语。 | 保留原句。 |  |
| l26 | en | 必改 | teacher | ★ | 英文结尾只让观众再跑两种顺序，漏掉中文的“先看稳不稳定，再另外检查判得对不对”。这会让英文版最后留下的行动建议像是“双顺序通过就足够”，削弱全片最重要的“稳定性与正确性要分开验证”。 | 英文替换为：**If you already evaluate answers this way, run each pair in both orders today. First check whether the two verdicts agree; then independently check whether the judge is actually right.** |  |
| l26 | en | 必改 | factcheck | ★ | 英文漏掉“先看两次结果稳不稳定，再另外检查判得对不对”，只留下换序复评；这会丢掉全片区分稳定性与正确性的关键收束。 | If you already evaluate answers this way, run each pair in both orders today. First check whether the verdicts are stable, then separately check whether they are correct. |  |
| l26 | en | 必改 | bilingual | ★ | 英文漏掉中文第二个动作：“先看两次结果稳不稳定，再另外检查判得对不对”。这使英文结尾只要求换序重评，没有保留“稳定性与正确性分开检查”的收束。 | If you already evaluate answers this way, run each pair in both orders today. First check whether the two verdicts agree, then separately check whether the judge is actually right. |  |
| l26 | zh | 建议 | native_zh | ★ | 有点怪：“现有的评测试一次”中“评测试”连读拗口，听感上容易把“评测”和“试一次”挤在一起。 | 今天就可以用现有的评测做一次检查：把答案换个顺序，再评一遍。先看两次结果稳不稳定，再另外检查判得对不对。 |  |
| l26 | 双语 | 记录 | editor | ★ | 有帮助；把回扣变成今天能执行的动作，中文再补一句“稳定性之外还要查正确性”，收束完整，不算空洞总结。 | 保留原文。 |  |
| l26 | en | 记录 | native_en | ★ | 自然；行动指令直接，“today”收尾有力度，没有听觉歧义。 | 保留原句。 |  |
| 全片 | 双语 | 记录 | editor | ★ | 重复与铺垫检查：l06 提出“评价要验证”，l15 解释“一致不等于正确”，l19 再落到人工或客观检查，是递进而非同义重复；s7 是片尾回扣和行动召唤。除下表所列 l13、l22 外，未发现相邻段落把同一意思说两遍，也没有过长铺垫或空洞过渡。 | 保留现有六段推进结构。 |  |
| 全片 | 双语 | 记录 | teacher | ★ | “先画面后名字”只能核对文本顺序：l01–l04 先给换序改判的实例，l05 才命名 LLM-as-a-Judge，顺序合适；但所给材料没有分镜或成片，实际画面是否同步 **存疑**。 | 无需改稿；核片时确认 l01–l04 先呈现两份不变答案及换序结果，再出现术语卡，且标签贴近对应的答案位置与固定模型身份。 |  |
