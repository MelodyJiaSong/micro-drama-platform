---
worker_id: teach305
stage: 2
role: validator
level: factcheck
work_unit_id: t41_llm_as_a_judge_script_r2
status: complete
blockers: ["l14–l15 示范结果被说成模型已判对"]
confidence: high
---

# 事实核查 · 第 2 轮

按两版讲稿、claims.json、research.md、scenes/data.py 和三份公开原文核对。唯一必改项与教学审稿相同。未提供渲染画面，本报告只核对文字和程序数据。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l09 | zh | 建议 | “很可能”暗示较高概率。示例没有实际顾客行为数据，英文 might 合适。 | 中「顾客一听已经取消了，可能就去别家又下了一单。」 |
| l14–l15 | 双语 | 必改 | “为什么判不通过”“可模型判对了这一条”及英文对应句预设发生过一次成功评判。fixture 注释明确没测模型，程序也没有调用模型。 | 中「比如，我们期待模型这样判。不通过。记录里是‘等待商家确认’，回复里却是‘已经取消了’。就算它这次判对了，够吗？」英 “Here’s the result we’d expect. Fail. The record says ‘Waiting for the seller to confirm.’ The reply says ‘your order has been canceled.’ Suppose the judge got that right. Could it be a fluke?” |
| l18–l19 | 双语 | 建议 | 写标准时没用过的样例仍可能参与过提示调试。衡量误判时应保留各类样本的分母。 | 中「先留一批回复，写标准、调提示时都别用。等提示定下来，再让人和模型独立判。人工判不通过的里头，模型放过了几条？人工判通过的里头，模型又错拦了几条？」英 “Keep a test set out of rubric design and prompt tuning. Once the prompt is final, have humans and the model grade independently. Of the replies reviewers failed, how many did the judge pass? Of those they passed, how many did it fail?” |
| l19 | 双语 | 记录 | calibration 可支持人工对照，两类错误的直接依据在 Husain 文末 FAQ。 | 在 criteria 的 lines 里加 l19，注记可写「按人工通过和不通过分组核对误判。」英 “Check errors separately for human passes and human failures.” |

## 最重要的 3 条

1. 区分预期模型标签、手写标准答案、实测关键词输出。
2. l18 说明留出的样例也不参与调提示。
3. l19 说清各组里错几条，便于判断错误规模。

## 做得好的、别改掉的

1. l01 的一万条是虚构团队每日工作量，l07 的九分是设想的十分制得分，没有宣称吞吐量、花费或准确率。
2. l08–l10 指明查看回复时点的记录，商家确认是本店规则，且信息不足时人也不能验证，未把工具权限差异说成模型固有限制。
3. l16–l17 匹配的是子串。英文 canceled 和 cancellation 都含 cancel，voided 不含，英文与中文实验方向一致。

## 逐项证据

- **fixture**。只通过 runpy 调用 experiment()，两种语言均返回待确认状态。按原句、准确回复、同义错误承诺排序，手写预期通过值为假、真、假，关键词程序给出假、假、真。每版漏放 1 条、误拦 1 条。两版是翻译对照，不能当作六条独立模型测评。代码中没有一万条的批量实验或九分的模型输出。
- **judge**。[Zheng 等论文第 3.1–3.2 节](https://arxiv.org/pdf/2306.05685#page=4)明确包括单条打分、成对比较、参考答案辅助评判，并说明规模化动机。登记的单条评分引文准确，l02 定义成立，不意味着真实系统一定能按时审完一万条。
- **criteria**。[Hamel Husain 指南第 3、5 步及 FAQ](https://hamel.dev/blog/posts/llm-judge/)支持从业务专家判断和理由提炼标准，初期使用二元判定。登记引文与第 3 步小标题一致。文末讨论独立测试集和按类别衡量表现。l14 摘取两句原文是本例的复核设计，不能由此保证判定准确。
- **calibration**。[OpenAI 评估指南](https://developers.openai.com/api/docs/guides/evaluation-best-practices)的评估提示与登记的人工校准引文相符。人工评审部分承认专家间可能有分歧，举出共识投票。l05 的先讨论分歧、l18 各自独立判属于本例设计，可分别用于定标准和测新题。
- l01–l20 均有登记。未见把引文错误翻译为定量结论的情况。l09 消费者反应属于情境推断，宜减少确定性。稿本 SHA-256 为 `3BF42F52E65209FD076A02C1BA12655F2B0921204C063109A3491060931DE1CA`，数据脚本 SHA-256 为 `28921E6708F981049FB82BD5FAE607D4318E4F115130585A304B2575A9CB197D`。
