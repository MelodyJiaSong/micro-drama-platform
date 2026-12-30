# 台词审汇总：socratic_v2_r3

处理状态：待处理 0 · 已改 10 · 不改 0 · 驳回 0（`python tools/edu_review.py fix` 登记；下一轮审稿人按「处理」列逐条复核）

## 各项结论（最终分：双审时裁决过的维度用裁决分，其余取两人较低分；单审即 a 位评分）

| 项 | 最终分 | 未处理的必改 | 结论 |
|---|---|---|---|
| voice_zh | V1=1 V2=3 V3=2 V4=2 V5=2 V6=3 R=1 | 0 | 不通过 |
| voice_en | V1=2 V2=3 V3=2 V4=3 V5=3 V6=3 R=2 | 0 | 通过 |
| screen_zh | P1=2 P2=1 P3=1 P4=3 P5=2 P6=3 R=1 | 0 | 不通过 |
| screen_en | P1=3 P2=1 P3=1 P4=1 P5=3 P6=3 R=2 | 0 | 不通过 |

## 问题（来源 a；旧双审时 b、judge = 裁决补充）

| 编号 | 项 | 位置 | 维度 | 级别 | 来源 | 原文 | 问题 | 建议改写 | 裁决人意见 | 处理 |
|---|---|---|---|---|---|---|---|---|---|---|
| I1 | screen_en | l11 / s3 | P2, P3, P4 | 必改 | a | unreadable winners; MT-Bench · 3 unreadable winners in g2 | The narration says three records have no readable winner; it does not identify three “unreadable winners.” The phrase is semantically awkward and conflicts with l22’s correct “No readable winner.” | No readable winner; MT-Bench · 3 unreadable records in g2 |  | 已改：完成最终必改：修正外推主语、去除重复排除、拆开长定语、统一读不出胜负、清理重复数字和英文标签。 |
| I2 | screen_en | l23 / s6 | P2 | 建议 | a | Math: answers · Code: tests | I4 remains unresolved: the card still omits “reference,” making the validation instruction less precise than the narration. | Math: reference answers · Code: tests |  | 已改：完成最终必改：修正外推主语、去除重复排除、拆开长定语、统一读不出胜负、清理重复数字和英文标签。 |
| I3 | screen_zh | l09 | P1、P3 | 建议 | a | 1,500 组 · 3,000 次评判／三千次评判 · 内容相同 | 大标题与下方卡片重复报告三千次，且同屏混用阿拉伯数字与中文数字；下方卡片只需保留内容相同的实验条件。 | 回答内容相同 |  | 已改：完成最终必改：修正外推主语、去除重复排除、拆开长定语、统一读不出胜负、清理重复数字和英文标签。 |
| I4 | screen_zh | l11 | P2、P3 | 必改 | a | 错误单独报告／未解析，排除 | 上一轮问题只改了一部分：口播与 l22 都说「读不出胜负」，本屏却仍并列使用「错误」「未解析」，归类和术语仍未统一。 | 读不出，单列／读不出，排除 |  | 已改：完成最终必改：修正外推主语、去除重复排除、拆开长定语、统一读不出胜负、清理重复数字和英文标签。 |
| I5 | voice_en | l23b | V1, V3 | 建议 | a | While developing the judge, keep some real customer conversations out of tuning. | “Out of tuning” still sounds like machine-learning jargon. The target listener needs the plain action: reserve these conversations and do not use them to adjust the judge. | While developing the judge, set aside some real customer conversations and don’t use them to adjust it. |  | 已改：完成最终必改：修正外推主语、去除重复排除、拆开长定语、统一读不出胜负、清理重复数字和英文标签。 |
| I6 | voice_zh | l10 | 记录里的甲、乙只表示位置，回答来自哪个模型才固定不变。比较两场结果前，先确认赢的到底是哪个模型。 | 记录 | a | 自然；把固定不变的对象直接说出来了。 |  | l11 |  | 已改：完成最终必改：修正外推主语、去除重复排除、拆开长定语、统一读不出胜负、清理重复数字和英文标签。 |
| I7 | voice_zh | l11 | V1、V4、V5 | 建议 | a | 第二种顺序里，有三条记录，程序读不出胜负，对应的三组不纳入后续计算。排除后，还剩一千四百九十七组完整记录。读不出的数量会单独报告，原始记录不能直接删掉。 | 「程序读不出胜负」已比「解析」自然；但「不纳入／排除」重复，「会单独报告／不能直接删掉」仍是流程承诺腔。 | 换成第二种顺序时，有三条记录，程序看不出谁赢，这三组不算进后面的结果，还剩一千四百九十七组完整记录。这三条单独记下来，原始记录也保留。 |  | 已改：完成最终必改：修正外推主语、去除重复排除、拆开长定语、统一读不出胜负、清理重复数字和英文标签。 |
| I8 | voice_zh | l14 | V1 | 建议 | a | 平局变成某方获胜，也算冲突。两场都平局，才算一致。 | 「某方」仍是书面词，口头会直接说「有一方赢了」。 | 一场平局、另一场有一方获胜，也算冲突；两场都平局，才算一致。 |  | 已改：完成最终必改：修正外推主语、去除重复排除、拆开长定语、统一读不出胜负、清理重复数字和英文标签。 |
| I9 | voice_zh | l18 | V1、V3、V5 | 必改 | a | 百分之五十四点六，只说明模型多少次选了排在前面的回答。它不代表回答更好，更不是判对的比例。为什么会这样，现在还不知道。这个结果也可能只是碰巧，其他模型更不能直接套用。 | 「其他模型更不能直接套用」让模型成了套用动作的主体，还把「这个结果」与「其他模型」硬接在一起；听众需自行纠正为「结果不能套用到其他模型」。 | 百分之五十四点六，只说明模型更常选排在前面的回答。它不代表回答更好，更不是判对的比例。为什么会这样，现在还不知道，这个结果也可能只是碰巧。换成别的模型，也不能直接套用这个结果。 |  | 已改：完成最终必改：修正外推主语、去除重复排除、拆开长定语、统一读不出胜负、清理重复数字和英文标签。 |
| I10 | voice_zh | l23 | V1、V5 | 建议 | a | 有些客服回答没有唯一标准答案，就留一批没参与调试、又接近真实对话的题，请人检查。看看模型有没有放走不合格的回答，拦下合格的回答。数学题能核对答案，代码能跑测试，就再用这些办法核对。 | 「放走不合格／拦下合格」自然清楚；仅首句双定语仍挤在一起，拆成两句更像当面讲。 | 有些客服回答没有唯一标准答案，那就留一批接近真实对话的题。这些题不能参与调试，要专门请人检查，看看模型有没有放走不合格的回答，拦下合格的回答。数学题能核对答案，代码能跑测试，就再用这些办法核对。 |  | 已改：完成最终必改：修正外推主语、去除重复排除、拆开长定语、统一读不出胜负、清理重复数字和英文标签。 |
