# 台词审汇总：lines_r2

处理状态：待处理 15 · 已改 0 · 不改 0 · 驳回 0（`python tools/edu_review.py fix` 登记；下一轮审稿人按「处理」列逐条复核）

## 各项结论（最终分：双审时裁决过的维度用裁决分，其余取两人较低分；单审即 a 位评分）

| 项 | 最终分 | 未处理的必改 | 结论 |
|---|---|---|---|
| voice_zh | V1=2 V2=3 V3=2 V4=2 V5=2 V6=3 R=3 | 0 | 通过 |
| voice_en | V1=3 V2=3 V3=3 V4=3 V5=3 V6=3 R=3 | 0 | 通过 |
| screen_zh | P1=0 P2=0 P3=0 P4=0 P5=0 P6=2 R=2 | 4 | 不通过 |
| screen_en | P1=0 P2=0 P3=0 P4=0 P5=0 P6=2 R=2 | 5 | 不通过 |

## 问题（来源 a；旧双审时 b、judge = 裁决补充）

| 编号 | 项 | 位置 | 维度 | 级别 | 来源 | 原文 | 问题 | 建议改写 | 裁决人意见 | 处理 |
|---|---|---|---|---|---|---|---|---|---|---|
| I1 | screen_en | l01–l13 | P1/P2/P3/P4/P5 | 必改 | a | no screenshot | No formal on-screen blocks, counts or screenshots were dispatched | Dispatch the current screenshots and exact visible blocks; retain this missing-material record |  | 待处理 |
| I2 | screen_en | l03 (actual PNG preflight) | P1 | 必改 | a | Time between cities / Chengdu station / 292 km / Chongqing North / About 50 min / Existing fastest: about 1 hour / Planned station-to-station time | Five main blocks, before the bottom planning/different-stations caveat. The caveat is an explanatory qualifier, not a source citation, and must not be silently exempted | Title “Chengdu–Chongqing”; chart “Chengdu / Chongqing”; block “Planned: about 50 min”; block “Existing fastest: about 1 hour”; short qualifier “Different stations”. Remove 292 km and combine the qualifier with the comparison block; recount the actual grouped layout |  | 待处理 |
| I3 | screen_en | l08 (actual PNG preflight) | P3 | 必改 | a | CR450 | Black label overlaps the enlarged video image and its lower-left news strap | Remove the repeated CR450 label |  | 待处理 |
| I4 | screen_en | l09 (actual PNG preflight) | P1 | 必改 | a | Emergency braking requirement · Conceptual, not measured · Speeds: km/h | The footer itself is eight words and within its block limit. The full screen is 24 words: title 5, speed endpoints 2, distance 2, main requirement label 3, conditions 4, footer 8. That exceeds 22, and the footer is not a source citation. It repeats the three-word main label | Title “Emergency braking”; chart “400→0 km/h / ≤6,500 m”; condition/identity block “Dry, straight, level track · Schematic, not measured”. Remove the repeated emergency-braking label and separate speed-unit footer |  | 待处理 |
| I5 | screen_en | l10 (actual PNG preflight) | P1 | 必改 | a | The same distance limit / Emergency braking · Conceptual, not measured / Dry, straight, level track · Speeds: km/h | The factual condition and conceptual identity must count as content even when located beside the source. Counting title, chart, limit, identity and conditions exceeds 22 words and can exceed four blocks | Title “Same emergency-braking limit”; chart labels “CR400: 350→0 km/h” and “CR450: 400→0 km/h”; limit “≤6,500 m”; combined note “Dry, straight, level · Schematic, not measured”. Keep the genuine citation separate and exempt; verify actual word grouping |  | 待处理 |
| I6 | screen_zh | l01–l13 | P1/P2/P3/P4/P5 | 必改 | a | （无截图） | 正式逐屏任务没有屏幕文字、计字和截图；无法据此审通过 | 重新派发当前PNG与逐块文字，保持本轮缺失回执 |  | 待处理 |
| I7 | screen_zh | l03（实际设计PNG预检） | P1 | 必改 | a | 城市之间的时间／成都站／约292公里／重庆北站／约50分钟／现有最快约1小时／规划站间时间 | 不含页眉和底部限定，正文已39字、5块；图字须计入，规划/站点差异不是单纯出处，仍要压缩 | 标题“成渝站间时间”；图内只留“成都—重庆”；主体“规划约50分钟”；次行“现有最快约1小时”；注“站点不同”。292公里可删，具体站名交来源页 |  | 待处理 |
| I8 | screen_zh | l08（实际设计PNG预检） | P3/P4 | 必改 | a | CR450 | 放大新闻窗后独立车型标签压到新闻图左下角条幅上 | 删除该重复标签 |  | 待处理 |
| I9 | screen_zh | l09/l10（实际设计PNG预检） | P1 | 必改 | a | 紧急制动要求／干燥、平直线路／紧急制动要求·原理示意，非实测·速度单位km/h | 条件、示意身份与单位是正文限定，不能全部伪装成免计字的出处；l09重复“紧急制动要求”，l10还须计两行车型速度文字 | l09标题“紧急制动”；数字“400→0 km/h”“≤6500米”；条件“干燥平直”；身份“示意，非实测”。l10标题“同一制动上限”；同构两行“CR400 350→0”“CR450 400→0”与单位纳入图表，删重复大数字或把上限移入标题后重计；车型可用图形配色与既有叙述承接，必要完整限定留同块短注 |  | 待处理 |
| I10 | voice_zh | l01、l07新闻评价可删（建议） | 本轮未改。 | 建议 | a | ## 问题表 | 位置 | 维度 |  | 待处理 |
| I11 | voice_zh | l01 | V4 | 建议 | a | 十二月五日消息，C R 四五零已完成设计定型，中国高铁又往前走了一步。 | 后半句可删以更利落；现有开场语气自然，不触发开场必改规则。 | 十二月五日消息，C R 四五零已完成设计定型。 |  | 待处理 |
| I12 | voice_zh | l05 | V3 | 建议 | a | 不过，到站、候车、接驳也要时间。 | “接驳”不如具体动作直接。 | 不过，去车站、等车，下车后再换车，也都要时间。 |  | 待处理 |
| I13 | voice_zh | l07 | V4 | 建议 | a | 中国高铁已经按每小时三百五十公里运营，处在世界领先行列。 | 后半句可删，数字比较已足以说明此处意思。 | 中国高铁已经按每小时三百五十公里运营。 |  | 待处理 |
| I14 | voice_zh | l10技术文件措辞、信息密度高（建议） | 本轮未改。 | 建议 | a |  | l05“接驳”偏行业词（建议） | 本轮未改。 |  | 待处理 |
| I15 | voice_zh | l10 | V1、V3、V5 | 建议 | a | 这是干燥、平直线路下的要求，和C R 四零零从时速三百五十公里紧急制动的上限一样。 | 条件和比较挤在一句，“线路下的要求”偏文件表达；有上下句解释，能听懂，未构成必改。 | 这是说，在干燥、平直的线路上刹车。C R 四零零从时速三百五十公里刹停，距离上限也是这么多。 |  | 待处理 |
