# 台词审汇总：order_r2

处理状态：待处理 0 · 已改 0 · 不改 9 · 驳回 0（`python tools/edu_review.py fix` 登记；下一轮审稿人按「处理」列逐条复核）

## 各项结论（最终分：双审时裁决过的维度用裁决分，其余取两人较低分；单审即 a 位评分）

| 项 | 最终分 | 未处理的必改 | 结论 |
|---|---|---|---|
| voice_zh | V1=2 V2=3 V3=3 V4=2 V5=2 V6=3 R=2 | 0 | 通过 |
| voice_en | V1=3 V2=3 V3=3 V4=2 V5=3 V6=3 R=2 | 0 | 通过 |
| screen_zh | P1=3 P2=2 P3=3 P4=2 P5=3 P6=3 R=2 | 0 | 通过 |
| screen_en | P1=3 P2=2 P3=3 P4=2 P5=3 P6=3 R=2 | 0 | 通过 |

## 问题（来源 a；旧双审时 b、judge = 裁决补充）

| 编号 | 项 | 位置 | 维度 | 级别 | 来源 | 原文 | 问题 | 建议改写 | 裁决人意见 | 处理 |
|---|---|---|---|---|---|---|---|---|---|---|
| I1 | screen_en | l06 | P2 | 建议 | a | Please cancel my order. / Order already canceled | Only the first bubble quotes the speaker. The second adds “already.” Matching excerpts would set up the later comparison of exact wording. | “cancel my order” / “has been canceled” |  | 不改：保留已通过复核的版本。（理由：画面保留关键词摘要而非逐字摘引，英文代码先转小写匹配。中文判定结果对应口播，评分标准保留术语对照。） |
| I2 | screen_en | l16 | P4 | 建议 | a | Cancellation pending | The narration contains lowercase “cancellation.” A developer testing the visible example with a case-sensitive check for “cancel” could get a different result. | cancellation pending |  | 不改：保留已通过复核的版本。（理由：画面保留关键词摘要而非逐字摘引，英文代码先转小写匹配。中文判定结果对应口播，评分标准保留术语对照。） |
| I3 | screen_zh | l12 | P4 | 建议 | a | 评分标准 Rubric | 口播介绍了英文名，画面仍把两种写法等大并排。用括号可标清释名关系。 | 评分标准（Rubric） |  | 不改：保留已通过复核的版本。（理由：画面保留关键词摘要而非逐字摘引，英文代码先转小写匹配。中文判定结果对应口播，评分标准保留术语对照。） |
| I4 | screen_zh | l14 | P2 | 建议 | a | 判定结果 Verdict／记录 · 等待确认／回复 · 已取消 | 画面语义和判定均正确。口播强调摘原话，两处省略恰好发生在短语内部，且本句未介绍英文名。 | 判定依据／记录「等待商家确认」／回复「取消了」／不通过 |  | 不改：保留已通过复核的版本。（理由：画面保留关键词摘要而非逐字摘引，英文代码先转小写匹配。中文判定结果对应口播，评分标准保留术语对照。） |
| I5 | voice_en | l14 | V4 | 建议 | a | Here’s what we’d expect. | This still works as a spoken cue for the hypothetical answer. If the narrator pauses, a shorter cue will do. | For example, “Fail.” |  | 不改：保留已通过复核的版本。（理由：保留对预期结果的强调和回复时点限定。） |
| I6 | voice_zh | l08 | V1、V5 | 建议 | a | 他调出了客服写下这句回复时的订单记录。 | 语义清楚，但“客服写下这句回复时的”都要在“订单记录”前一口气说完。 | 他查了查，客服写这句回复的时候，订单到哪一步了？ |  | 不改：保留已通过复核的版本。（理由：保留对预期结果的强调和回复时点限定。） |
| I7 | voice_zh | l08 | 上面写着，取消申请已提交，等待商家确认。 | 记录 | a | 自然 |  | l09 |  | 不改：保留已通过复核的版本。（理由：复述表中记录触发条目识别，复核报告确认不是实际问题。） |
| I8 | voice_zh | l14 | 记录写着等待商家确认，回复却说已经取消了。 | 记录 | a | 自然 |  | l14 |  | 不改：保留已通过复核的版本。（理由：复述表中记录触发条目识别，复核报告确认不是实际问题。） |
| I9 | voice_zh | l19 | 缺了记录，就先去查。 | 记录 | a | 自然 |  | l19 |  | 不改：保留已通过复核的版本。（理由：复述表中记录触发条目识别，复核报告确认不是实际问题。） |
