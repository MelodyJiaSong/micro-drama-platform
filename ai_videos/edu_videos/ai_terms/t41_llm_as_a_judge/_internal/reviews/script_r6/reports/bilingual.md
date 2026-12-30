# 双语编辑独立审稿报告（script 第 6 轮）

## 结论

已逐句对照 l01–l26，并对照 `learning.json` 的 g1–g3、quiz 与 misconceptions。下表只列有需要处理或记录的差异；未列句子的语义、事实、数字和限定语一致。共 1 条必改、3 条建议、1 条记录。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| 全片 | en | 必改 | **l11 漏掉“原始记录不能直接删掉”这一要求。** 英文只说排除三组并列出排除项，没有明确保留报错配对的原始记录；这是中文审计流程中的明确步骤，也关系到 g3 的原始结果留痕。l20 虽要求保存两种顺序的输出，但没有补足这里对报错记录的保留要求。 | l11 英文整句替换为：**“Three records in the second run contain errors. We’ll report those errors separately and exclude their pairs from later calculations, leaving 1,497 complete pairs. Keep the original records; don’t delete them.”** |
| 全片 | en | 建议 | **l10 对固定候选身份的说明弱于中文。** 中文明确说甲、乙只是位置，模型一、模型二固定不变；英文只说 A/B 不是模型名，再要求确认实际赢家，没有直接说出“模型身份固定、只随顺序换位置”。现有英文仍能推断做法，但对 g1 的关键映射不够醒目。 | l10 英文整句替换为：**“A and B are just slots. The model identities stay fixed; only their positions change. So before comparing results, map each verdict back to the model that actually won.”** |
| 全片 | en | 建议 | **l01 的出处限定被弱化。** 中文是“官方记录里”，英文变成 “One real test”，没有传达官方留存记录这一来源；l07 虽有 MT-Bench，但不能完全消除开头来源表述的差异。 | l01 英文整句替换为：**“The official records include a question about business etiquette in Japan, with two answers. Neither answer changed at all between the two judgments.”** |
| 全片 | en | 建议 | **l23 把“接近真实对话”说成了 “real cases”。** 中文要求留出样本接近真实对话，英文则像要求真实案例本身；两者对留出集来源的要求不完全相同。 | l23 英文整句替换为：**“Customer-service replies may have no single right answer, so have people review realistic cases held out during development for bad approvals and rejections. For math, check reference answers. For code, run tests.”** |
| 全片 | en | 记录 | **l05 用 “AI” 替代“大模型”，范围稍宽。** LLM 属于 AI，因此不算错误；但这是定义句，英文顺便展开 LLM 会更准确，也更方便非专业观众理解术语。 | l05 英文整句替换为：**“LLM-as-a-Judge means asking a large language model to score answers, pick a winner, or give feedback, using the question and a set of rules.”** |

## 必查项核对

- **逐句语义：** l01–l26 已全部比较。除表中五项外，未发现走样、漏点或轻重不一；尤其 l15、l18、l19 都保留了“稳定或首位选择不等于正确”的限定，l24 也都要求配置或数据变化后重新审计。
- **事实、数字、出处与限定语：** 两版的 50、30、1,500、3、1,497、234、1,263、15.6%、84.4%、2,844、1,554、1,290、54.6%、45.4% 均一致，分子分母对应一致。234/1,497 与 1,263/1,497 的四舍五入结果正确，1,554/2,844 与 1,290/2,844 也正确。出处差异仅 l01，样本限定差异仅 l23，已列入表中。
- **g1：** 两版都给出身份确认、完整配对分母、平局转胜负算冲突、双平局算一致及错误整对排除。中文完整达成；英文可以达成，按 l10 建议补明固定身份后更直接。
- **g2：** 两版都明确以完整配对中的非平局判决为分母，给出 2,844 次判决及 1,554/2,844，并明确首位选择率不是答案质量或正确率；目标达成。
- **g3：** 两版都有双顺序、保存两次输出、记录模型来源、冲突或解析失败交人工或标无法判断。英文需按 l11 补明报错配对的原始记录也保留，才能与中文完整对齐。
- **上一轮问题 R：存疑。** 任务指定的 `edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/script_r5/issues.md` 不存在，因此无法读取上一轮问题及作者处理结论，也不能可靠标注“已解决 / 未解决 / 改出了新问题”。需补齐该指定文件后逐条复核；本轮未读取其他审稿报告。

## 最重要的 3 条

1. **l11 英文补回原始记录保留与错误单独报告**，避免英文版漏掉审计留痕要求。
2. **l10 英文明确模型身份固定、判决需映射回固定身份**，让 g1 的关键操作不被省略。
3. **l01 英文恢复“官方记录”的出处限定**；同时建议把 l23 的 “real cases” 改成 “realistic cases”，与中文的接近真实对话一致。

## 做得好的、别改掉的

1. l08–l18 把完整配对、非平局判决、两个指标的分母及原始计数讲得很清楚，数字完全对应。
2. l14–l15、l18–l19 明确区分冲突率、一致率、首位选择率与正确率，没有夸大结论。
3. l20–l24 给出了可执行的双顺序审计、原始输出与模型身份留痕、人工升级及配置变化后重审流程。
