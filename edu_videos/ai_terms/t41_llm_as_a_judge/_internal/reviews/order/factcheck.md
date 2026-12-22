---
worker_id: teach305
stage: 2
role: validator
level: factcheck
work_unit_id: t41_llm_as_a_judge_order
status: complete
blockers: []
confidence: high
---

# 事实与演示口径复核

**通过，无必改。** 上轮 l14–l15 的歧义已解决。l14 中英文把判定标为示范，l15 改成条件句，l16–l17 的实际输出均归于关键词程序，模型只给出验收要求。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l02 | en | 建议 | “This saves staff time” 比中文“能省下人力”更确定，本例未计人工复核工时。 | “This can save staff time, though model calls cost money too.” |
| l20 | 双语 | 建议 | “上百次”有条件词，属假设，但没有测出次数，连续发生也不是本例结论。 | 中「要是把申请取消当成已经取消，碰上同类回复，模型就可能反复犯这个错。」英 “If the judge confuses a request with a completed cancellation, it could make the same mistake across many replies.” |

## 最重要的 3 条

1. **fixture**。复跑 scenes/data.py 的 experiment()。中英文在待确认时均为预期“拦、放、拦”，程序“拦、拦、放”。各误拦一条、漏放一条，未运行模型。l07、l14–l17 与数据边界一致。
2. **judge、criteria**。[Zheng 等论文第 3 节](https://arxiv.org/pdf/2306.05685#page=4)支持单条评价和规模化动机。[Husain 指南第 3、5 步与末尾 FAQ](https://hamel.dev/blog/posts/llm-judge/)支持提炼专家标准、二元判断、保留独立测试样例。l11–l13 将店规、证据和判定条件分开，l18 说明改提示用过的题可能高估效果。
3. **calibration**。[OpenAI 评估指南](https://developers.openai.com/api/docs/guides/evaluation-best-practices)支持人工校准、复核分歧和持续评估。l19 的两类误判计数与此一致，l20 是讲者提出的抽查方案。建议 claims.json 的 fixture 注记一并说明“上百次”为风险假设，若删去该数字则无需补记。

## 做得好的、别改掉的

- l01 一万条代表场景工作量，l07 九分是十分制假想评分，没当成模型指标。l09 已把顾客二次下单改成可能性。
- l08–l13 锁定写回复时的订单状态和本店政策。l14 引用的记录与草稿原话均可回查。
- l16–l17 对英文子串 cancel 和中文“取消”的匹配描述与程序一致。三处已登记原文与上轮一致，未发现新增的漏登实测结论。只核对讲稿和程序，未核渲染画面。

order/lines.md SHA-256 为 `4B285DA49BEBF2A40B10EF68B40FAE0EB950BD496D7A8C1FE01DD2303D5AAB0B`。