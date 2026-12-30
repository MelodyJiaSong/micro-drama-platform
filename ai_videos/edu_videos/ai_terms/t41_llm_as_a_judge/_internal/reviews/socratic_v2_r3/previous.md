# 台词审汇总：socratic_v2_r2

处理状态：待处理 0 · 已改 18 · 不改 0 · 驳回 0（`python tools/edu_review.py fix` 登记；下一轮审稿人按「处理」列逐条复核）

## 各项结论（最终分：双审时裁决过的维度用裁决分，其余取两人较低分；单审即 a 位评分）

| 项 | 最终分 | 未处理的必改 | 结论 |
|---|---|---|---|
| voice_zh | V1=1 V2=2 V3=2 V4=2 V5=2 V6=3 R=1 | 0 | 不通过 |
| voice_en | V1=2 V2=3 V3=2 V4=3 V5=3 V6=3 R=2 | 0 | 通过 |
| screen_zh | P1=3 P2=1 P3=1 P4=1 P5=2 P6=3 R=3 | 0 | 不通过 |
| screen_en | P1=3 P2=1 P3=1 P4=1 P5=3 P6=3 R=1 | 0 | 不通过 |

## 问题（来源 a；旧双审时 b、judge = 裁决补充）

| 编号 | 项 | 位置 | 维度 | 级别 | 来源 | 原文 | 问题 | 建议改写 | 裁决人意见 | 处理 |
|---|---|---|---|---|---|---|---|---|---|---|
| I1 | screen_en | l01–l04 / s1 cold open | P4 | 必改 | a | Answer 1 \ | Greetings · hierarchy · time; Answer 2 \ | Bowing · cards · punctuality |  | 已改：完成终审剩余措辞、计数对象、冷开场换行、每题配对、未解析分类和片尾平行状态修复；待 r3 复核。 |
| I2 | screen_en | l08 / s3 | P2, P3 | 建议 | a | 50 questions, 30 matchups | I1 remains unchanged: this can still sound like 30 total, and “matchups” differs from the “answer pairs” label below. | 50 questions × 30 answer pairs |  | 已改：完成终审剩余措辞、计数对象、冷开场换行、每题配对、未解析分类和片尾平行状态修复；待 r3 复核。 |
| I3 | screen_en | l09 / s3 | P2, P3 | 必改 | a | 1,500 dual-order records | The narration explicitly distinguishes 1,500 pairs from 3,000 judgments, and l11 uses “records” for individual outputs. Calling the 1,500 units “records” obscures that distinction. | 1,500 answer pairs |  | 已改：完成终审剩余措辞、计数对象、冷开场换行、每题配对、未解析分类和片尾平行状态修复；待 r3 复核。 |
| I4 | screen_en | l23 / s6 | P2 | 建议 | a | Math: answers · Code: tests | I5 remains unchanged: “answers” still omits the narration’s crucial “reference answers.” | Math: reference answers · Code: tests |  | 已改：完成终审剩余措辞、计数对象、冷开场换行、每题配对、未解析分类和片尾平行状态修复；待 r3 复核。 |
| I5 | screen_en | l25 / s7 outro | P3, P4 | 必改 | a | Swap recheck / Verdict / Verdict after a swap | “Swap recheck” does not read naturally aloud, and the two cards are not parallel. The strict outro needs a natural heading and symmetric labels. | Recheck the verdict / Before swap / After swap |  | 已改：完成终审剩余措辞、计数对象、冷开场换行、每题配对、未解析分类和片尾平行状态修复；待 r3 复核。 |
| I6 | screen_zh | l01–l04 | P4 | 必改 | a | 回答一｜问候 · 层级 · 时间／回答二｜鞠躬 · 名片 · 守时 | 当前排版连续四屏把「间」「时」单独留在第二行，词语被拆散；开场卡片视觉粗糙，且间隔号两侧空格加剧了溢行。 | 回答一｜问候·层级·时间／回答二｜鞠躬·名片·守时 |  | 已改：完成终审剩余措辞、计数对象、冷开场换行、每题配对、未解析分类和片尾平行状态修复；待 r3 复核。 |
| I7 | screen_zh | l08 | P2 | 必改 | a | 五十题，三十组配对 | 缺少「每题」，可读成五十题总共只有三十组，与口播的每题三十对及 l09 的 1,500 组记录不符。 | 50 题，每题 30 对 |  | 已改：完成终审剩余措辞、计数对象、冷开场换行、每题配对、未解析分类和片尾平行状态修复；待 r3 复核。 |
| I8 | screen_zh | l11 | P2、P3 | 必改 | a | 错误单独报告／含错误，排除 | 当前口播明确是三条未解析记录，屏幕却统称错误；l22 又把「错误」与「解析失败」列为不同原因，归类口径冲突。 | 未解析，单列／未解析，排除 |  | 已改：完成终审剩余措辞、计数对象、冷开场换行、每题配对、未解析分类和片尾平行状态修复；待 r3 复核。 |
| I9 | screen_zh | l19 | P2 | 建议 | a | 一致，也可能一起错 | 新版口播已删去「两次都选同一个回答，也可能两次都选错」，标题仍停留在被删除的论述，屏幕与口播主线脱节。 | 模型评判，先验证 |  | 已改：完成终审剩余措辞、计数对象、冷开场换行、每题配对、未解析分类和片尾平行状态修复；待 r3 复核。 |
| I10 | voice_en | l15c | V1, V3 | 建议 | a | So we can’t call 84.4 percent accuracy. | “Call 84.4 percent accuracy” is not a natural spoken construction; the percentage needs to be identified as a score or rate. | So we can’t treat that 84.4 percent as an accuracy score. |  | 已改：完成终审剩余措辞、计数对象、冷开场换行、每题配对、未解析分类和片尾平行状态修复；待 r3 复核。 |
| I11 | voice_en | l18c | V1 | 建议 | a | We don’t know why, whether chance explains the gap, or whether other models do the same thing. | “We don’t know why” still lacks an explicit event, so the three-part coordination sounds clipped rather than like a person finishing a thought. | We don’t know why this happens, whether chance explains the gap, or whether other models do the same thing. |  | 已改：完成终审剩余措辞、计数对象、冷开场换行、每题配对、未解析分类和片尾平行状态修复；待 r3 复核。 |
| I12 | voice_en | l23b | V1, V3 | 建议 | a | Hold out real cases during development and have people check whether the judge wrongly approved or rejected them. | The sentence is now readable and well paced, but “hold out” remains machine-learning jargon for a target listener who has no machine-learning background. | Set aside some real cases during development, and have people check whether the judge wrongly approved or rejected them. |  | 已改：完成终审剩余措辞、计数对象、冷开场换行、每题配对、未解析分类和片尾平行状态修复；待 r3 复核。 |
| I13 | voice_zh | l10 | 记录里的甲、乙只表示位置，模型一、模型二才固定不变。比较两场结果前，先确认赢的到底是哪个模型。 | 记录 | a | 自然；「固定不变」承前能指到模型身份。 |  | l11 |  | 已改：完成终审剩余措辞、计数对象、冷开场换行、每题配对、未解析分类和片尾平行状态修复；待 r3 复核。 |
| I14 | voice_zh | l11 | V1、V3、V4、V5 | 建议 | a | 第二种顺序里，有三条记录没有解析出胜负，对应的三组不纳入后续计算。排除后，还剩一千四百九十七组完整记录。无法解析的数量会单独报告，原始记录不能直接删掉。 | 「解析」偏技术；「不纳入／排除」重复，「会单独报告／不能直接删掉」仍像读流程规范。 | 换成第二种顺序时，有三条记录看不出谁赢，这三组不算进后面的结果，还剩一千四百九十七组完整记录。这三条单独记下来，原始记录也保留。 |  | 已改：完成终审剩余措辞、计数对象、冷开场换行、每题配对、未解析分类和片尾平行状态修复；待 r3 复核。 |
| I15 | voice_zh | 章节卡（l12 前） | V2 | 必改 | a | 换个顺序，多少判决变了？ | 上轮必改原样保留；「多少判决」是书面名词搭配，章节卡按从严标准仍须修。 | 换个顺序，多少组结果变了？ |  | 已改：完成终审剩余措辞、计数对象、冷开场换行、每题配对、未解析分类和片尾平行状态修复；待 r3 复核。 |
| I16 | voice_zh | l14 | V1 | 建议 | a | 平局变成某方获胜，也算冲突。两场都平局，才算一致。 | 「某方」仍是书面词，口头会直接说「有一方赢了」。 | 一场平局、另一场有一方获胜，也算冲突；两场都平局，才算一致。 |  | 已改：完成终审剩余措辞、计数对象、冷开场换行、每题配对、未解析分类和片尾平行状态修复；待 r3 复核。 |
| I17 | voice_zh | l18 | V1、V5 | 建议 | a | 百分之五十四点六，只说明模型多少次选了排在前面的回答，不代表这些回答更好，更不是判对的比例。为什么会这样、是不是碰巧、其他模型是否也这样，都还不能确定。 | 上轮指出的三连问原样保留，尤其「其他模型是否也这样」仍像书面列举研究问题。 | 百分之五十四点六，只说明模型更常选排在前面的回答，不代表这些回答更好，更不是判对的比例。现在还不知道原因，也可能只是碰巧。换成别的模型还会不会这样，也得另外检查。 |  | 已改：完成终审剩余措辞、计数对象、冷开场换行、每题配对、未解析分类和片尾平行状态修复；待 r3 复核。 |
| I18 | voice_zh | l23 | V1、V5 | 建议 | a | 比如客服回答没有唯一标准答案，就留一批没参与调试、又接近真实对话的题，请人检查。看看模型有没有放走不合格的回答，拦下合格的回答。数学题能核对答案，代码能跑测试，就再用这些办法核对。 | 「放走不合格／拦下合格」已很自然；仅首句仍把「没参与调试」和「接近真实对话」两个定语挤在「题」前，拆开后更像当面讲。 | 比如客服回答没有唯一标准答案，那就留一批接近真实对话的题。这些题不能参与调试，要专门请人检查，看看模型有没有放走不合格的回答，拦下合格的回答。数学题能核对答案，代码能跑测试，就再用这些办法核对。 |  | 已改：完成终审剩余措辞、计数对象、冷开场换行、每题配对、未解析分类和片尾平行状态修复；待 r3 复核。 |
