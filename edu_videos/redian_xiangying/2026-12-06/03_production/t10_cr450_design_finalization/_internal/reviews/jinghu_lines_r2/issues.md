# 台词审汇总：jinghu_lines_r2

处理状态：待处理 0 · 已改 2 · 不改 5 · 驳回 0（`python tools/edu_review.py fix` 登记；下一轮审稿人按「处理」列逐条复核）

## 各项结论（最终分：双审时裁决过的维度用裁决分，其余取两人较低分；单审即 a 位评分）

| 项 | 最终分 | 未处理的必改 | 结论 |
|---|---|---|---|
| voice_zh | V1=2 V2=3 V3=3 V4=3 V5=2 V6=3 R=3 | 0 | 通过 |
| voice_en | V1=2 V2=3 V3=2 V4=3 V5=2 V6=3 R=3 | 0 | 通过 |
| screen_zh | P1=3 P2=3 P3=3 P4=3 P5=2 P6=3 R=3 | 0 | 通过 |
| screen_en | P1=3 P2=3 P3=3 P4=3 P5=2 P6=3 R=3 | 0 | 通过 |

## 问题（来源 a；旧双审时 b、judge = 裁决补充）

| 编号 | 项 | 位置 | 维度 | 级别 | 来源 | 原文 | 问题 | 建议改写 | 裁决人意见 | 处理 |
|---|---|---|---|---|---|---|---|---|---|---|
| I1 | screen_en | l03/l05 | P5 | 记录 | a | Route and constant-speed illustration, not a timetable | New audio/subtitle UI is not supplied; static approval does not certify the later overlay | Keep wording; inspect actual subtitle placement after generation |  | 已改：已生成80/86秒新音轨并实际加载Chrome预览；V03/V05出处上移至365避开字幕，必要匀速示意限定保留。当前UI补充审由同一独立视觉上下文处理，非动态或听审放行。 |
| I2 | screen_zh | l03/l05 | P5 | 记录 | a | 线路及匀速示意，非时刻表 | 只审设计PNG，新音轨字幕UI未生成；未证实碰撞，也未核实际字幕 | 保持原文，生成后检查实际字幕位置 |  | 已改：已生成80/86秒新音轨并实际加载Chrome预览；V03/V05出处上移至365避开字幕，必要匀速示意限定保留。当前UI补充审由同一独立视觉上下文处理，非动态或听审放行。 |
| I3 | voice_en | l03 | V1/V3/V5 | 建议 | a | At constant speed, going from three fifty to four hundred kilometers an hour saves nearly half an hour. | No failure: the compact numerical comparison is intelligible. A slightly more explicit spoken assumption would make the mental calculation easier to follow; it would require more room in delivery. | If a train kept the same speed all the way, four hundred kilometers an hour instead of three fifty would save nearly half an hour. |  | 不改（理由：仅口语风格建议，最低分均达2分；保留已通过、条件明确的当前稿，不为非必改重生成。） |
| I4 | voice_en | l03/l06/l09 | V5 | 记录 | a | 8.8s / 6.2s / 10.0s printed durations | Text review cannot certify that the rendered voice comfortably fits these numerical lines. This is an unperformed audio check, not evidence of a timing defect. | Keep the words if the actual delivery is clear; check the generated audio separately. |  | 不改（理由：文字审不冒充实际听审；生成后检查解码与实际时长，声音和停顿仍交用户实际听审。） |
| I5 | voice_en | l05 | V1 | 建议 | a | That's a constant-speed illustration. Actual savings depend on the line, stops, and your whole journey. | No failure: the calculation and limitation connect. The compound phrase is more formal than the surrounding speech, so a plain conditional is an optional polish. | That's assuming the train keeps the same speed all the way. How much time you actually save depends on the route, the stops, and the rest of your trip. |  | 不改（理由：仅口语风格建议，最低分均达2分；保留已通过、条件明确的当前稿，不为非必改重生成。） |
| I6 | voice_zh | l03 | V1 | 建议 | a | 拿北京到上海这一千三百多公里作示意。 | 「作示意」略书面，但本句在解释计算例子，听懂没有障碍，不是必改项。 | 拿北京到上海这一千三百多公里举个例子。 |  | 不改（理由：仅口语风格建议，最低分均达2分；保留已通过、条件明确的当前稿，不为非必改重生成。） |
| I7 | voice_zh | l03 | V5 | 记录 | a | 时速从三百五十提高到四百，按全程匀速算，能省近半小时。 | 数字与计算条件连续出现，实际配音应保留停顿；仅凭文字无法验证 7.4 秒标注下的播读节奏。 | 无需文字替换；在「四百」「按全程匀速算」后保留自然停顿。 |  | 不改（理由：文字审不冒充实际听审；生成后检查解码与实际时长，声音和停顿仍交用户实际听审。） |
