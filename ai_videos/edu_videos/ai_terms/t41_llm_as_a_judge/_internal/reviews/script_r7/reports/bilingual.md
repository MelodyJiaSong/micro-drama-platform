# 双语编辑独立审稿报告（script 第 7 轮）

## 结论

已逐句对照 l01–l26，并对照 `learning.json` 的 g1–g3、quiz 与 misconceptions。下表只列本轮仍需处理的语义差异；未列句子的意思、事实、数字和限定语一致。共 0 条必改、3 条建议、0 条记录。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l16 | en | 建议 | **英文弱化了“还是这批完整记录”的限定。** 中文明确首位选择率来自这批完整配对；英文改成 “Now let’s count…” 后，只区分评判次数与答案对数，没有明确把 2,844 次评判限定到 l11 的 1,497 组完整配对。上下文可以推断，但 g2 的关键分母不如中文直接。 | 英文整句替换为：**“Using those same complete pairs, let’s count individual judgments, not answer pairs. There are 2,844 judgments with a winner. A tie has no winner, so we leave those results out.”** |
| l23 | en | 建议 | **上一轮指出的样本来源差异仍未解决。** 中文是“接近真实对话的题”，英文仍是 “real cases”；前者允许仿真的高真实度样本，后者字面上要求真实案例，两版对留出集来源的要求不同。 | 英文整句替换为：**“Customer-service replies may have no single right answer. Hold out realistic cases during development and have people check whether the judge wrongly approved or rejected them. For math, check reference answers. For code, run tests.”** |
| l23 | zh | 建议 | **中文的可能性限定弱于英文。** 英文说客服回答 “may have no single right answer”，中文直接说“客服回答没有唯一标准答案”，更像对整个类别的概括。补上“有些”即可与英文的保留语气一致。 | 中文整句替换为：**“比如，有些客服回答没有唯一标准答案，就留一批没参与调试、又接近真实对话的题，请人检查。看看模型有没有放走不合格的回答，拦下合格的回答。数学题能核对答案，代码能跑测试，就再用这些办法核对。”** |

## R：上一轮双语问题逐条复核

| 上一轮句号 | 状态 | 本轮证据 |
|---|---|---|
| l11：英文漏掉原始记录保留要求 | 已解决 | 英文现有 “while keeping the raw records”，明确保留原始记录；“list every exclusion” 对应单独报告排除项；“no readable winner” 也对应中文的未解析出胜负。 |
| l10：英文未明确固定候选身份映射 | 已解决 | 英文现有 “A and B are just slots, not fixed model identities” 及 “map each winner back to the actual model”，已明确位置标签不是固定身份，并要求映射回实际模型，足以支撑 g1。 |
| l01：英文弱化官方记录出处 | 已解决 | 英文改为 “One question from the official MT-Bench records”，来源比中文更具体，且事实一致。 |
| l23：“real cases” 与“接近真实对话”不一致 | 未解决 | 英文仍使用 “Hold out real cases during development”，没有把 real 改为 realistic；按上表替换即可。 |
| l05：英文用宽泛的 AI 且未展开 LLM | 已解决 | 英文现有 “LLM stands for large language model” 及 “that kind of AI”，术语展开和指代都清楚，与中文的大模型定义一致。 |

上一轮双语条目的处理列均为空，没有作者明确“不采纳”的条目需要判断理由。

## 必查项核对

- **逐句语义：** l01–l26 已全部比较。除表中三处外，未发现走样、漏点或轻重不一；l06、l15、l18、l26 都保留了“评价、稳定或首位选择不等于正确”的边界，l24 也都保留配置或数据变化后重新审计的要求。
- **事实、数字、出处与限定语：** 两版的 50、30、1,500、3,000、3、1,497、234、1,263、15.6%、84.4%、2,844、1,554、1,290、54.6%、45.4% 均一致。1,500×2=3,000；234/1,497、1,263/1,497、1,554/2,844、1,290/2,844 的四舍五入结果均正确。l01 已明确共同出处为 MT-Bench 官方记录；剩余限定语差异见 l16、l23。
- **g1：** 两版都说明位置标签与固定模型身份的区别，并要求把赢家映射回实际模型；冲突率使用 234/1,497，平局转胜负算冲突、双平局算一致，无法解析的整对排除且保留原始记录。两版目标均可达成。
- **g2：** 两版都明确用评判次数而非答案对数作分母，排除平局，并说明 54.6% 不是答案质量或正确率。英文按 l16 补回“同一批完整配对”后，分母来源会更明确。
- **g3：** 两版都有双顺序审计、保存原始输出、记录模型来源，以及冲突、程序错误或无法解析时标为无法判断或交人工的路径；目标均可达成。

## 最重要的 3 条

1. **l23 英文把 “real cases” 改成 “realistic cases”**，解决上一轮遗留的真实案例与接近真实对话之间的差异。
2. **l16 英文补回 “those same complete pairs”**，让首位选择率的完整配对分母与中文及 g2 完全对齐。
3. **l23 中文补上“有些”**，与英文 “may have no single right answer” 的可能性限定一致。

## 做得好的、别改掉的

1. l01 已明确官方 MT-Bench 记录，l05 已展开 LLM；开头出处和术语现在对两种语言的观众都清楚。
2. l09 同时给出 1,500 组与 3,000 次评判，l10 明确映射回实际模型，l11 明确无法解析、整对排除和原始记录保留，直接支撑两个指标的计算。
3. l15、l18、l19、l26 持续区分稳定性、位置选择与正确性，没有把一致结果或首位选择率说成准确率。
