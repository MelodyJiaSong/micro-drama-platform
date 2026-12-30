# 台词审汇总：socratic_v1_r2

处理状态：待处理 0 · 已改 15 · 不改 0 · 驳回 0（`python tools/edu_review.py fix` 登记；下一轮审稿人按「处理」列逐条复核）

## 各项结论（最终分：双审时裁决过的维度用裁决分，其余取两人较低分；单审即 a 位评分）

| 项 | 最终分 | 未处理的必改 | 结论 |
|---|---|---|---|
| voice_zh | V1=2 V2=3 V3=2 V4=2 V5=2 V6=2 R=2 | 0 | 通过 |
| voice_en | V1=2 V2=3 V3=2 V4=3 V5=1 V6=3 R=2 | 0 | 不通过 |
| screen_zh | P1=3 P2=1 P3=2 P4=1 P5=2 P6=3 R=2 | 0 | 不通过 |
| screen_en | P1=3 P2=3 P3=2 P4=2 P5=3 P6=3 R=2 | 0 | 通过 |

## 问题（来源 a；旧双审时 b、judge = 裁决补充）

| 编号 | 项 | 位置 | 维度 | 级别 | 来源 | 原文 | 问题 | 建议改写 | 裁决人意见 | 处理 |
|---|---|---|---|---|---|---|---|---|---|---|
| I1 | screen_en | l09 | P3, P4 | 建议 | a | “MT-Bench · 1500 / 1500 swaps verified” | This is the one remaining unseparated four-digit numeral pair from I2; l08, l11–l13, and l17 now use commas. | “MT-Bench · 1,500 / 1,500 swaps verified” |  | 已改：完成 r2 全部必改与可选润色：压缩英文数字句、自然片尾、解释碰巧、统一中文身份表达、同步屏幕与口播、消除孤字和统计单位不一致；待 r3 复核。 |
| I2 | screen_en | l11 | P4 | 建议 | a | “scoped pairs” | This technical label is less immediate than the actual role of the 1,500 pairs: the complete starting set before three exclusions. | “Total pairs” |  | 已改：完成 r2 全部必改与可选润色：压缩英文数字句、自然片尾、解释碰巧、统一中文身份表达、同步屏幕与口播、消除孤字和统计单位不一致；待 r3 复核。 |
| I3 | screen_en | l12–l13 | P4 | 建议 | a | “234 pairs changed” / “1,263 pairs agreed” | The headlines are understandable but leave the changing or agreeing element implicit; naming the winner makes the contrast immediate and matches the narration. | “234 pairs changed winners” / “1,263 pairs kept the same winner” |  | 已改：完成 r2 全部必改与可选润色：压缩英文数字句、自然片尾、解释碰巧、统一中文身份表达、同步屏幕与口播、消除孤字和统计单位不一致；待 r3 复核。 |
| I4 | screen_zh | l02 | P5 | 建议 | a | 日本商务礼仪题；两张单行回答卡；GPT-4：甲胜 | 合计 25 字，3.9 秒约需 6.4 字/秒，还要同时看字幕。标题和裁判身份已在前文及口播建立，本屏应只保留换序比较所需信息。 | 本屏起收起重复标题「日本商务礼仪题」，保留两张单行卡，结果改「甲胜」；合计 2 块 16 字。 |  | 已改：完成 r2 全部必改与可选润色：压缩英文数字句、自然片尾、解释碰巧、统一中文身份表达、同步屏幕与口播、消除孤字和统计单位不一致；待 r3 复核。 |
| I5 | screen_zh | l12–l13 | P3 | 建议 | a | l12「234 组改判／组前后改判」；l13「1,263 对一致／对结论一致」 | 相邻两屏统计同一批完整配对，却在「组」和「对」之间换量词；当前口播也统一用「组」。 | l13 标题改「1,263 组一致」，标签改「组结论一致」。 |  | 已改：完成 r2 全部必改与可选润色：压缩英文数字句、自然片尾、解释碰巧、统一中文身份表达、同步屏幕与口播、消除孤字和统计单位不一致；待 r3 复核。 |
| I6 | screen_zh | l17 | P4 | 建议 | a | 首位 1,554 次；后位 1,290 次 | 加千位分隔符后，两个「次」都单独落到第二行，成为孤字；图表分母已写明「条非平局判决」，标签可省略重复量词。 | 首位 1,554；后位 1,290 |  | 已改：完成 r2 全部必改与可选润色：压缩英文数字句、自然片尾、解释碰巧、统一中文身份表达、同步屏幕与口播、消除孤字和统计单位不一致；待 r3 复核。 |
| I7 | screen_zh | l24 | P2 | 必改 | a | 数据分布 | 当前口播说「题目类型变了」，屏幕却保留更宽、更技术化的「数据分布」，重新检查的条件和术语没有同步。 | 题目类型 |  | 已改：完成 r2 全部必改与可选润色：压缩英文数字句、自然片尾、解释碰巧、统一中文身份表达、同步屏幕与口播、消除孤字和统计单位不一致；待 r3 复核。 |
| I8 | screen_zh | l26 | P2、P4 | 必改 | a | 今天，加一次双顺序审计 | 片尾从严项仍有方案标题腔，且当前口播已改成「把答案换个顺序，再评一遍」，屏幕没有同步为直接行动；「双顺序审计」也缺少口播里的「评测」对象。 | 今天，换序再评一次 |  | 已改：完成 r2 全部必改与可选润色：压缩英文数字句、自然片尾、解释碰巧、统一中文身份表达、同步屏幕与口播、消除孤字和统计单位不一致；待 r3 复核。 |
| I9 | voice_en | l11 | V1 | 建议 | a | The second run has three errors. We leave those three pairs out of complete-pair statistics, but report the exclusions instead of quietly dropping them. | Rank 4. “Complete-pair statistics” and “report the exclusions” briefly return to methods-paper prose in an otherwise conversational passage. | The second run has three errors. We’ll leave those three pairs out of the comparison, but we won’t quietly drop them—we’ll report all three exclusions. |  | 已改：完成 r2 全部必改与可选润色：压缩英文数字句、自然片尾、解释碰巧、统一中文身份表达、同步屏幕与口播、消除孤字和统计单位不一致；待 r3 复核。 |
| I10 | voice_en | l17 | V3, V5 | 必改 | a | We have 2,844 judgments that picked a winner. In 1,554 of them, the judge chose whichever answer was listed first. That’s 54.6 percent. The other 1,290 chose the answer listed second, or 45.4 percent. Notice what we’re dividing by here: individual judgments, not answer pairs. | Rank 1. At 18.8 seconds, this is no longer a one-breath line. Five sentences and five numeric values make the rhythm exhaustive even though the revised wording itself is clearer. | Of 2,844 judgments with a winner, 1,554 chose the first answer—54.6 percent—and 1,290 chose the second—45.4 percent. We’re counting judgments, not answer pairs. |  | 已改：完成 r2 全部必改与可选润色：压缩英文数字句、自然片尾、解释碰巧、统一中文身份表达、同步屏幕与口播、消除孤字和统计单位不一致；待 r3 复核。 |
| I11 | voice_en | l18 | V1, V3 | 建议 | a | So the judge seems to favor whichever answer comes first. But this doesn’t tell us why, whether the difference is statistically significant, or whether other models do the same thing. | Rank 3. The research-report structure is fixed, but “statistically significant” remains unexplained technical wording for the stated non-ML listener. | So the judge seems to favor whichever answer comes first. But this doesn’t tell us why, whether the gap could just be chance, or whether other models do the same thing. |  | 已改：完成 r2 全部必改与可选润色：压缩英文数字句、自然片尾、解释碰巧、统一中文身份表达、同步屏幕与口播、消除孤字和统计单位不一致；待 r3 复核。 |
| I12 | voice_en | l26 (outro) | V1 | 必改 | a | If you already evaluate answers this way, add a two-order check today. | Rank 2. In the strict outro, “add a two-order check” sounds like a feature label rather than a natural action; “run each pair in both orders” tells the listener exactly what to do. | If you already evaluate answers this way, run each pair in both orders today. |  | 已改：完成 r2 全部必改与可选润色：压缩英文数字句、自然片尾、解释碰巧、统一中文身份表达、同步屏幕与口播、消除孤字和统计单位不一致；待 r3 复核。 |
| I13 | voice_zh | l08 | V4 | 建议 | a | 我们统一用同一套提示词，只看第一轮。五十道题，每道三十组回答配对。每组按两种顺序各评一次，一共一千五百组记录。 | 「统一用同一套」重复，「每道三十组回答配对」少一个「有」，顺口度略受影响。 | 我们只用同一套提示词，只看第一轮。五十道题，每道有三十组回答配对。每组按两种顺序各评一次，一共一千五百组记录。 |  | 已改：完成 r2 全部必改与可选润色：压缩英文数字句、自然片尾、解释碰巧、统一中文身份表达、同步屏幕与口播、消除孤字和统计单位不一致；待 r3 复核。 |
| I14 | voice_zh | l12 | V1、V3 | 建议 | a | 排除报错后，还剩一千四百九十七组完整记录。把两次结果对应到同一个模型，有二百三十四组判出的胜负不一样，冲突率是百分之十五点六。 | 「两次结果对应到同一个模型」容易听成把两次都归给同一个模型；这里实际是确认每次的胜者身份，再比较前后胜负。 | 排除报错后，还剩一千四百九十七组完整记录。确认每次赢的是哪个模型后，发现有二百三十四组前后胜负不一样，冲突率是百分之十五点六。 |  | 已改：完成 r2 全部必改与可选润色：压缩英文数字句、自然片尾、解释碰巧、统一中文身份表达、同步屏幕与口播、消除孤字和统计单位不一致；待 r3 复核。 |
| I15 | voice_zh | l18 | V1、V3 | 建议 | a | 从这个结果看，选择可能跟位置有关，但看不出原因，也不能证明这个差异不是碰巧出现的，更不能直接套用到其他模型。 | 「不能证明……不是碰巧」是绕口的双重否定，只听一遍要额外转换；「选择」也可直接点明是模型的选择。 | 从这个结果看，模型的选择可能跟位置有关，但不知道为什么会这样，也不能排除只是碰巧，更不能直接套用到其他模型。 |  | 已改：完成 r2 全部必改与可选润色：压缩英文数字句、自然片尾、解释碰巧、统一中文身份表达、同步屏幕与口播、消除孤字和统计单位不一致；待 r3 复核。 |
