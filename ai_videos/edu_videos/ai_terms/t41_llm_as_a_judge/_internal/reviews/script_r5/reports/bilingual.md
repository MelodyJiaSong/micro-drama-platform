# 双语编辑独立审稿报告（script 第 5 轮）

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l23 | 双语 | 必改 | 两版各漏了正确性验证样本的一项要求：中文只说“和实际任务相近”，没有明确留出；英文只说“开发时没见过”，没有要求贴近实际任务。仅满足其中一项，可能让验证样本失去代表性或失去独立性。 | zh：再留一些和实际任务相近、开发时没有用于调试的题，让人检查有没有把错的放过去、把对的拦下来。数学、代码这类能核对答案或跑测试的任务，就再用这些办法核对。<br>en：Have people check cases close to the real task that were held out during development, so you can catch bad approvals and rejections. For math, code, and other tasks with checkable answers, add reference answers, tests, or automated checkers. |
| l24 | 双语 | 建议 | 重审触发条件不完全一致：中文仅说“题目类型变了”，英文的“data starts looking different”还包含其他数据分布变化；英文也未明说旧结果不能沿用。学习材料要求配置或数据分布变化后重跑，宜把范围和旧结果处理方式都说清。 | zh：以后只要换了模型、提示词或评分规则，或者题目类型、数据分布变了，就重新检查一遍，旧结果不能直接套用。<br>en：Repeat the audit whenever you change the model, prompt, or rubric, or when the question types or data distribution change. Don’t reuse the old audit results. |
| l26 | en | 必改 | 英文漏掉中文第二个动作：“先看两次结果稳不稳定，再另外检查判得对不对”。这使英文结尾只要求换序重评，没有保留“稳定性与正确性分开检查”的收束。 | If you already evaluate answers this way, run each pair in both orders today. First check whether the two verdicts agree, then separately check whether the judge is actually right. |

## 必查项核验

- **逐句语义**：已逐句对照 l01–l26；除表列三项外，未发现会改变意思的走样、漏点或轻重不一。两版自然措辞及信息前后衔接的差异未作为问题。
- **事实、数字、出处、限定语**：两版均指向 MT-Bench 保存的 GPT-4 记录；1,500 组、3 条报错、1,497 组完整配对、234 组冲突（15.6%）、1,263 组一致（84.4%）、2,844 次非平局判决、首位 1,554 次（54.6%）、后位 1,290 次（45.4%）均一致。除 l23、l24 所列范围差异外，其他关键限定一致。
- **学习目标**：两版都能支持 g1–g3。g1 由 l08–l14 给出固定身份映射、完整配对分母、平局及报错处理；g2 由 l15–l19 给出非平局判决分母、首位选择率及其不等于正确率；g3 由 l20–l22 给出双顺序审计、原始结果与模型身份留痕、冲突和解析失败的人工升级路径。l23 影响正确性验证样本的完整性，l26 影响英文结尾的行动要求，已分别列为必改。

## 最重要的 3 条

1. **l26（en，必改）**：补回“先查稳定性，再另外查正确性”，避免英文结尾只剩换序重跑。
2. **l23（双语，必改）**：人工验证样本同时满足“贴近实际任务”和“开发期留出”。
3. **l24（双语，建议）**：统一数据分布变化的重审范围，并明确旧审计结果不能沿用。

## 做得好的、别改掉的

1. **l10–l14**：甲、乙位置与固定模型身份区分清楚，报错排除并单独报告，平局规则和两个分母都明确。
2. **l15–l19**：两版都明确区分冲突率、稳定一致与正确率，没有把手上的位置选择结果包装成客观正确性。
3. **l20–l22**：双顺序、原始输出留痕、模型身份记录及人工升级路径具体可执行，直接支撑 g3。
