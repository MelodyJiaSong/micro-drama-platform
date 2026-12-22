# 台词审汇总：engineering_r2

处理状态：待处理 0 · 已改 9 · 不改 0 · 驳回 0（`python tools/edu_review.py fix` 登记；下一轮审稿人按「处理」列逐条复核）

## 各项结论（最终分：双审时裁决过的维度用裁决分，其余取两人较低分；单审即 a 位评分）

| 项 | 最终分 | 未处理的必改 | 结论 |
|---|---|---|---|
| voice_zh | V1=2 V2=3 V3=3 V4=2 V5=2 V6=3 R=3 | 0 | 通过 |
| voice_en | V1=2 V2=2 V3=1 V4=2 V5=2 V6=3 R=1 | 0 | 不通过 |
| screen_zh | P1=3 P2=3 P3=3 P4=2 P5=3 P6=3 R=3 | 0 | 通过 |
| screen_en | P1=3 P2=3 P3=3 P4=2 P5=2 P6=3 R=2 | 0 | 通过 |

## 问题（来源 a；旧双审时 b、judge = 裁决补充）

| 编号 | 项 | 位置 | 维度 | 级别 | 来源 | 原文 | 问题 | 建议改写 | 裁决人意见 | 处理 |
|---|---|---|---|---|---|---|---|---|---|---|
| I1 | screen_en | l13 | P4 | 建议 | a | Count each user ID once. | Only this English rendering adds a period. The translation notice explains why the displayed English is illustrative. Matching the other three excerpts would make the exact-quote check at l14 easier to follow. | Count each user ID once |  | 已改：l02、09、13、21 都显示带句号的原文和相同英文译文，保留 l13 的真实连续引文。 |
| I2 | screen_zh | l12 | P4 | 建议 | a | 待评评论 | 上轮建议的这四个字排成大字后，两个“评”紧挨着容易让人回看。标题已经问“裁判收到什么”。 | 评论 |  | 已改：把待评评论简化为评论，判定标题去掉 JSON，避免误读为格式校验失败。 |
| I3 | screen_zh | l13 | P4 | 建议 | a | JSON 判定 · FAIL | 工程师扫到标题时，可能先想到 JSON 格式校验失败。口播已交代返回格式，图中还有 quote 和 reason 两个字段。 | 判定 · FAIL |  | 已改：把待评评论简化为评论，判定标题去掉 JSON，避免误读为格式校验失败。 |
| I4 | voice_en | l04 | V1, V2, V4, V5 | 建议 | a | A teammate can check the ticket or ask you. Reading hundreds of comments takes time. A judge can grade in batches, but ours has no tools. | The missing ticket now makes sense. The sequence still jumps from access to speed, back to access, then back to scale. The sentence about reading hundreds of comments can go if the time saving is folded into the batch example. | A teammate can check the ticket or ask you. Our judge has no tools, so we have to give it the ticket. Grading hundreds of comments in batches saves time. But one vague rule can make the judge repeat the same mistake across the whole batch. |  | 已改：l04 按上下文与批量评的顺序讲。l09 明问两次，分别回答。l10 明说是原查询把同一人登录两次算两次。l17 从工程师的两组判定引出各自分母。 |
| I5 | voice_en | l09 | V1, V2, V3, R | 必改 | a | For step two, what counts as a pass? … The judge passed it for suggesting a good fix, but failed it for leaving out the explanation. | The first question hangs awkwardly on “For step two.” I then heard one comment getting a pass and a fail from one judge. A developer needs to hear that the grading question changed, especially before l14 restricts each reply to a single verdict. | In step two, we decide what counts as a pass. We tried two questions on that same comment in the original Chinese. Does it suggest a fix that works? The judge said yes. Does it explain the bug? The judge said no. |  | 已改：l04 按上下文与批量评的顺序讲。l09 明问两次，分别回答。l10 明说是原查询把同一人登录两次算两次。l17 从工程师的两组判定引出各自分母。 |
| I6 | voice_en | l10 | V1, V3, R | 必改 | a | Each login counts the same person again. | I heard this as a claim about every login. Lin’s first login counts Lin once, and Zhou’s login counts a different person. The old query causes the error when a person logs in again. This is the very explanation the software is supposed to recognize. | Ask “Was it helpful?” and a fix alone might pass. Our grading rule asks for two things. When someone logs in twice, the query counts them twice. That makes the user count too high. |  | 已改：l04 按上下文与批量评的顺序讲。l09 明问两次，分别回答。l10 明说是原查询把同一人登录两次算两次。l17 从工程师的两组判定引出各自分母。 |
| I7 | voice_en | l17 | V1, V3 | 建议 | a | What fraction of rejected comments did the judge let through? What fraction of approved ones did it block? | The listener learns who approved the ninety in the next sentence. Naming the engineers slightly earlier would also identify the two groups used for the rates before listeners start doing the math. | What fraction of the comments the engineers rejected did the judge let through? And what fraction of the ones they approved did it block? Say the engineers passed ninety and failed ten. Approve everything and you agree ninety percent of the time, even though you miss all ten failures. |  | 已改：l04 按上下文与批量评的顺序讲。l09 明问两次，分别回答。l10 明说是原查询把同一人登录两次算两次。l17 从工程师的两组判定引出各自分母。 |
| I8 | voice_zh | l13 | V1、V4 | 建议 | a | 开头那条评论，模型判的是不通过。引文是“按用户编号去重就行”。理由是只给了改法，没解释为什么多算。 | l12 刚点过开头那条评论。这里依次读三个「是」，容易拖成同一种句尾。字段本身对工程师有用，保留一次即可。 | 让模型用 JSON 返回判定、引文和理由。这条，模型判了不通过。它引的是「按用户编号去重就行」，说这句话只给了改法，没解释为什么多算。 |  | 已改：l13 删掉重复的“是”，保留模型判定、原话、理由。l16 先断句，再用顿号拆开验收的两点。 |
| I9 | voice_zh | l16 | V5 | 记录 | a | 请工程师各自看留好的评论，讲清了重复计数和人数偏高吗？ | 两个词都是工程师熟悉的说法。录音时在两点之间留个小停顿，听感会更接近 l10 的两句话。原句意思已清楚。 | 请工程师各自看留好的评论。重复计数、人数偏高，这两点都讲清楚了吗？ |  | 已改：l13 删掉重复的“是”，保留模型判定、原话、理由。l16 先断句，再用顿号拆开验收的两点。 |
