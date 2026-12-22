---
worker_id: teach305
stage: 2
role: validator
level: teacher
work_unit_id: t41_llm_as_a_judge_order
status: complete
blockers: []
confidence: high
---

# 教学顺序复核

**通过，无必改。** 按工程师观众复核双语 l01–l20。先比较人和模型，再把观察变成审核步骤，最后用同一订单验证两种做法的差异。保留一条主线即可。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l16 | 双语 | 建议 | “考考模型”可能让观众期待接下来展示模型跑分，虽然后句明确主体是代码，仍可先邀请观众定出预期。 | 中「订单记录不变。换两句回复，你先猜猜，哪句该过、哪句该拦？」英 “Keep the order record the same. Which of these two replies should pass, and which should fail?” |
| l19 | 双语 | 建议 | q3 已有“先去查”，可点明缺记录时暂不判错。 | 中「缺了记录，先别判错，请人去查。」英 “If a record is missing, have someone check before marking the reply wrong.” |

## 最重要的 3 条

1. l01–l05 与 l11–l13 因果完整。人逐条查有时间成本，程序能批量送审。人查后台，程序就得传当时记录。人有业务经验，提示里就得写店规和评分标准。对应 g1、g2。
2. l06–l14 先请观众比较九分与不能发送，再揭示信息缺口和标准缺口。l10 把人放到同样条件下，驳倒只靠角色就能查证的误解。l14 的“比如”和 “we’d expect” 让示范可复核。
3. l15–l20 从一次判对不足以托付一万条，推到换题、留题、独立评判、检查两类错误，再推到抽查已放行回复。对照和推理都成立，覆盖 g3。

## 做得好的、别改掉的

- l15–l17 固定订单状态，同时展示含关键词却准确、不含关键词却错误的两条回复。给定同一案例的要求，这两条构成有效对照。代码只是反例，没有推断模型内部机制。
- l02、l12 先讲动作再命名。裁判的权限止于给出判断，l20 明确人还要复核。l12、l19 也处理了人工分歧。
- q1 有 l03、l10 的直接支撑，q2 可由 l09、l13 迁移，q3 见 l19，q4 在 l18 直接解释。未审渲染时序，未做真人理解测试。

order/lines.md SHA-256 为 `4B285DA49BEBF2A40B10EF68B40FAE0EB950BD496D7A8C1FE01DD2303D5AAB0B`。