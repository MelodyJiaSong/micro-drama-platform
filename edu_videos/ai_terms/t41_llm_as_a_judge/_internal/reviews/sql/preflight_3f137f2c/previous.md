# 台词审汇总：sql_r1

处理状态：待处理 0 · 已改 24 · 不改 0 · 驳回 0（`python tools/edu_review.py fix` 登记；下一轮审稿人按「处理」列逐条复核）

## 各项结论（最终分：双审时裁决过的维度用裁决分，其余取两人较低分；单审即 a 位评分）

| 项 | 最终分 | 未处理的必改 | 结论 |
|---|---|---|---|
| voice_zh | V1=2 V2=1 V3=2 V4=3 V5=2 V6=3 | 0 | 不通过 |
| voice_en | V1=1 V2=1 V3=1 V4=2 V5=2 V6=3 | 0 | 不通过 |
| screen_zh | P1=1 P2=2 P3=1 P4=1 P5=3 P6=3 | 0 | 不通过 |
| screen_en | P1=1 P2=2 P3=1 P4=2 P5=3 P6=3 | 0 | 不通过 |

## 问题（来源 a；旧双审时 b、judge = 裁决补充）

| 编号 | 项 | 位置 | 维度 | 级别 | 来源 | 原文 | 问题 | 建议改写 | 裁决人意见 | 处理 |
|---|---|---|---|---|---|---|---|---|---|---|
| I1 | screen_en | l01 | P3 | 必改 | a | People / Reported · AI review / Logic is correct | The opening comparison needs parallel labels. The last line nearly touches both card borders at full size. | Actual / Reported · AI review / Logic OK |  | 已改：减少字数，修改中英文双栏及开头结尾，去掉时分，修改章节转场。 |
| I2 | screen_en | l02 | P3 | 必改 | a | Engineers / Hundreds of reviews · This time / Clearer? | “This time” gives no cue about what improved. Viewers could read this as a question about the engineers’ writing. | Workload / Hundreds to read · Goal / Clearer reviews |  | 已改：减少字数，修改中英文双栏及开头结尾，去掉时分，修改章节转场。 |
| I3 | screen_en | l04 | P4 | 建议 | a | Reads ticket / Sees only review | These abbreviated verbs force the viewer to supply the articles. A pair of input labels makes the missing context visible. | Ticket + comment / Comment only |  | 已改：减少字数，修改中英文双栏及开头结尾，去掉时分，修改章节转场。 |
| I4 | screen_en | l06 | P1 | 必改 | a | Lin, Lin, Zhou · 09:00, 14:00, 16:00 · Same person, Another | Each time is a data value worth two words in the supplied count. The chart totals 3+6+3=12. Grouping already identifies the repeat login. | Keep three cards reading “Lin”, “Lin”, “Zhou” and the group labels “Same person” and “Another”. Drop the times. |  | 已改：减少字数，修改中英文双栏及开头结尾，去掉时分，修改章节转场。 |
| I5 | screen_en | l09 | P4 | 建议 | a | Grading / AI comment · Explain why / Count too high | The right column reads as a broken sentence and switches to an imperative. | Target / AI comment · Question / Why the overcount? |  | 已改：减少字数，修改中英文双栏及开头结尾，去掉时分，修改章节转场。 |
| I6 | screen_en | l17 | P4 | 建议 | a | One counted twice, total too high | “One” could refer to a login or a user. Name the person the audience knows. | Lin counted twice → inflated total |  | 已改：减少字数，修改中英文双栏及开头结尾，去掉时分，修改章节转场。 |
| I7 | screen_en | l20 | P1 | 必改 | a | Unit test / How many users? · Same judge / Who explained it? | The closing graphic totals 2+3+2+3=10. “Who” also leaves the two versions implicit. | Unit test / How many? · Same judge / Which explains why? |  | 已改：减少字数，修改中英文双栏及开头结尾，去掉时分，修改章节转场。 |
| I8 | screen_zh | c_real | P4 | 必改 | a | 换句评论试试 | 章名读来像只换一句话，l16 换的是整条评论。 | 换条评论试试 |  | 已改：减少字数，修改中英文双栏及开头结尾，去掉时分，修改章节转场。 |
| I9 | screen_zh | l02 | P3 | 必改 | a | 同事／几百条评论 · 这一次／讲清楚了吗？ | 开场读完左栏后，容易以为是问同事讲清了没有。 | 人工复查／几百条评论 · 效果／讲清几条？ |  | 已改：减少字数，修改中英文双栏及开头结尾，去掉时分，修改章节转场。 |
| I10 | screen_zh | l06 | P1 | 必改 | a | 小林、小林、小周，09:00、14:00、16:00，同一人、另一人 | 3 个时刻是登录记录，各计 2 字，合图 18 字。口播只交代先后，具体时刻可以省。 | 三卡只写「小林」「小林」「小周」，下方保留「同一人」「另一人」 |  | 已改：减少字数，修改中英文双栏及开头结尾，去掉时分，修改章节转场。 |
| I11 | screen_zh | l09 | P1 | 必改 | a | 被评对象／助手的评论 · 能否解释／人数偏高 | 整图 4+5+4+4=17 字，超过单块上限。 | 对象／助手评论 · 问题／为何多算？ |  | 已改：减少字数，修改中英文双栏及开头结尾，去掉时分，修改章节转场。 |
| I12 | screen_zh | l10 | P4 | 建议 | a | 表名建议具体／漏了错误 | 「表名建议」压缩后不易读出改名的动作，「漏了错误」不够具体。 | 改名建议具体／漏掉多算问题 |  | 已改：减少字数，修改中英文双栏及开头结尾，去掉时分，修改章节转场。 |
| I13 | screen_zh | l12 | P4 | 建议 | a | 评论／解释清楚？ · 判据／怎样算通过？ | 「判据」和标题「评分标准」指同一件事，右栏又把章卡的问题问了一遍。 | 评论／讲清错误了吗？ · 标准／只看解释 |  | 已改：减少字数，修改中英文双栏及开头结尾，去掉时分，修改章节转场。 |
| I14 | screen_zh | l20 | P1 | 必改 | a | 单元测试／算出几个人？ · 同一个裁判／谁解释清楚了？ | 片尾整图 4+5+5+6=20 字，超 4 字。「谁」也可直接点明是哪版助手。 | 单元测试／几个人？ · 同一裁判／哪版说清了？ |  | 已改：减少字数，修改中英文双栏及开头结尾，去掉时分，修改章节转场。 |
| I15 | voice_en | l02 | V3 | 必改 | a | After each prompt change, you want to know how many bugs it now explains clearly that it struggled to explain before. | The cold open makes me go back and attach “that” to “bugs” across another clause. Establish the old failures first. | You tweak the prompt. Think of all the bugs the assistant struggled to explain last time. How many can it explain clearly now? |  | 已改：拆分从句，明确比较双方的判定，避免清单式转场。 |
| I16 | voice_en | l08 | V4 | 建议 | a | Absolutely. | Slightly awkward answer to “why not”. The test has a clear but limited use. | You can. |  | 已改：拆分从句，明确比较双方的判定，避免清单式转场。 |
| I17 | voice_en | l10 | V3 | 建议 | a | It might give it an eight for suggesting a specific improvement. | Two different referents for “it” in four words, with the actual suggestion now several lines back. | The judge might give that review an eight because it suggests a clearer table name. |  | 已改：拆分从句，明确比较双方的判定，避免清单式转场。 |
| I18 | voice_en | l11 | V2 | 必改 | a | Give the judge what the engineer saw. Include the ticket, the original query, the three rows, the test results, and the assistant’s comment. | A chapter turn becomes a checklist. The test is easier to picture if the rows and the result are linked by an action. | Show the judge the ticket and the original query. Let it see what happened when you ran the test on those three rows. Then give it the assistant’s comment. |  | 已改：拆分从句，明确比较双方的判定，避免清单式转场。 |
| I19 | voice_en | l19 | V1 | 必改 | a | Resolve disagreements among engineers using the ticket and test results. Compare the judge with their decisions. | The second command compares an actor to a set of outcomes. The first sounds like a written instruction and leaves the listener to infer who settles the dispute. | If the engineers disagree, have them check the ticket and the test results together until they agree. How often did the judge and the engineers make the same call? |  | 已改：拆分从句，明确比较双方的判定，避免清单式转场。 |
| I20 | voice_zh | l10 | V1 | 建议 | a | 假设只问裁判，这条评论写得怎么样，满分十分。 | 问句收完才补量表，耳朵要倒回去拼。 | 假设你只问裁判，这条评论写得怎么样？满分十分，你给几分？ |  | 已改：按观众问题过渡，把材料串成动作，明确指代及人工对照。 |
| I21 | voice_zh | l11 | V2 | 必改 | a | 把同事刚才看的材料也交给裁判。需求、原来的 SQL、三行数据、实际跑出来的结果，还有助手写的评论。 | 章首把动作提前讲完，再单念清单，听感像在读幻灯片。 | 怎么让裁判看出这个错？把需求和原来的 SQL 给它，再让它看看用这三行数据跑出来的结果。最后，把助手的评论也给它。 |  | 已改：按观众问题过渡，把材料串成动作，明确指代及人工对照。 |
| I22 | voice_zh | l14 | V1 | 建议 | a | 咱们希望裁判给出判定，再引用原话说明理由。 | 「给出判定」比前面的「算通过」端着。 | 让裁判先说过没过，再引一句评论里的原话，说说为什么。 |  | 已改：按观众问题过渡，把材料串成动作，明确指代及人工对照。 |
| I23 | voice_zh | l17 | V3 | 建议 | a | 可它把问题讲明白了，裁判应该让它通过。 | 刚说「代码给拦了」，第一个「它」容易被听成代码。 | 可这条评论把问题讲明白了，裁判就该让它通过。 |  | 已改：按观众问题过渡，把材料串成动作，明确指代及人工对照。 |
| I24 | voice_zh | l19 | V5 | 建议 | a | 拿大家达成一致的结论做对照，看模型放过了多少条坏评论，误拦了多少条好评论。 | 「大家」可能包含模型，连续两种误判挤在一口气里。 | 等工程师们意见一致了，再拿他们的结论一对。模型放过了几条坏评论？又错拦了几条好评论？ |  | 已改：按观众问题过渡，把材料串成动作，明确指代及人工对照。 |
