---
worker_id: fact311b
stage: script
role: validator
level: factcheck
work_unit_id: factcheck
status: complete
blockers: []
confidence: high
---

# t41 · 第 4 轮独立事实复核

**中英讲稿 l01–l21 无事实性必改。上轮 5 项均已解决。** 本轮重跑了两条 SQL、六条原始判定回放、全通过和全弃判两组对照。下表两项可进一步降低工程实现时的歧义。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l15 | zh | 建议 | “引文可以留空”可能被实现为省略字段或传空字符串。实际检查器要求保留 quote 字段，弃判时可填 JSON 的 null。英文已说清。 | 「缺了需求，没法判断，就让模型弃判，说明缺什么。没有可引用的原话，引文字段就填 null。」 |
| l16 | 双语 | 记录 | 前文出现两种评审任务，验收时说“那两条标准”可能让人想起改法与解释。此处只验解释里有没有原因和影响。 | 中「拿出留好的题，让工程师各自评，评论把重复计数的原因和影响都讲清楚了吗？意见不同，就回到原文讨论。」英 “Have engineers independently check the saved comments. Does each one explain why someone was counted twice and how that affected the total? Resolve disagreements against the original text.” |

## 最重要的 3 条

1. l18、l20 补足了有效判定和人工复核量。全弃判时误放与误拦的件数均为零，送审的 100 条仍全部需要人工处理。
2. l09、l13 交代同批中文评审和英文译述，实验归属成立。
3. 中文 l15 可照英文明确填 null，避免工程师误传空字符串。

## 做得好的、别改掉的

1. l06 先交代数据范围和编号约束，再给出三行、两人的结果。
2. l11 不给修复建议也能通过，证实本例评的是解释。
3. l17–l18 分开讲全通过与全弃判，数值都来自构造样本，没有冒充模型成绩。

## R · 仅复核上轮本人项

- l06 **已解决**。双语均明确是当天记录、每人编号唯一。表定义对编号另有非空约束。
- l08 **已解决**。按需求单隔离，调试不碰验收题。l16 补足验收集独立人工标注。
- l09 **已解决**。明确同批两种判据，英文标注原样本为中文。
- l13 **已解决**。讲稿要求三个判分字段，未断言原始数组不含 id。英文标注引文是译述，程序先核对 id、再校验三个字段。
- 原 l19，现 l18、l20 **已解决**。每条弃判和无效结果按 l15 进入人工复核，验收同时考虑有效判定数量、两类错误和人工负担。上轮没有被明确拒绝的本人项，作者的取舍均成立。

## 七条事实登记与核查依据

- **definition**　[Zheng 等，§3.1](https://arxiv.org/pdf/2306.05685#page=4)确有单条回答评分的原句。l01 选用单条评价场景，未排除其他评判形式。
- **scenario**　l02–l05 是假设的工程团队和无工具裁判。数百条指示例工作量，未引用为实际模型吞吐量。l12–l16 的输入组织、人工复核和判分格式是本例设计。
- **count**　[SQLite 聚合函数文档](https://www.sqlite.org/lang_aggfunc.html)核对了行数、去重、非空语义。SQLite 3.45.1 内存执行得到 3 和 2，人数确实多算 1。
- **case**　原输入和回复显示 a 至 f 依次为 FAIL、PASS、PASS、FAIL、FAIL、FAIL。a/c 同文异判，b 的评论只解释原因和影响。英文引文意思相符，未当成英语调用结果。l14 的测试数字来自背景，伪引文在原评论找不到，程序判无效。另测 l15，弃判时 null 有效，空串无效。
- **test**　[Hamel Husain 的验证问答](https://hamel.dev/blog/posts/llm-judge/#how-do-you-validate-an-llm-judge-against-human-labels)要求保留未参与调优的测试样本。l08 以调试和验收两组说明隔离原则，l19 另取开头的演示例进入提示词，修改后改用新题。未声称原文仅设两组。
- **always-pass**　按原脚本 `experiment()` 复算。90 条合格、10 条不合格时，全放行得到 90/100 一致，误放 10/10，误拦 0/90。全弃判得到 0 次误放、0 次误拦、100 次弃判、0 次无效，有效判定 0/100。按 l15 的复核规则，人工待查 100/100。这里没有将零次错误解释为已判样本准确率 100%。
- **calibration**　[OpenAI 评估指南](https://developers.openai.com/api/docs/guides/evaluation-best-practices)支持用人工反馈校准自动评分。l20 的固定版本与同题比较是实验设计，未把判定翻转直接说成助手能力改变。

公开来源四条引句均可逐字定位。21 句均有登记，未发现遗漏的外部事实。l16 的“引文正确仍可能误判”也能由脚本中同一句评论换成 PASS 仍通过结构检查的反例验证。仅复核讲稿及指定依据，未提供成片画面，未审屏幕实显，配套练习与提示词不在本轮范围。

## 输入 SHA-256

```text
97a45d6e917c028459363996a521c8e02ec0af461deca1bcdc71c58861f75139  _internal/reviews/script_r4/materials/lines.md
33cb1009fa26ed0d7f60c494f775fde441665e9785adcfc68b4375b6252f3aae  claims.json
df28f05546ba1c159950e6bf9dfeac354f1671eca780217f42dc092454787c1d  research.md
0c12722897d106c47ec432824d4f376a905328e4155ea78a5603643397ecf29e  scenes/data.py
1b60e657b3bd786248ef3d87b62890ceb930bbeb59b49824c61f13479f533af9  _internal/reviews/engineering/judge_input.txt
0d7791a401fff121c077fc83a9d1d70118796159a853f99e35cc964cdf04b6b4  _internal/reviews/engineering/judge_output.md
```
