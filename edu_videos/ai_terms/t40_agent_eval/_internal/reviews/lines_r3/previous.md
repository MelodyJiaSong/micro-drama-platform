# 台词审汇总：lines_r2

处理状态：待处理 0 · 已改 9 · 不改 2 · 驳回 0（`python tools/edu_review.py fix` 登记；下一轮审稿人按「处理」列逐条复核）

## 各项结论（最终分：双审时裁决过的维度用裁决分，其余取两人较低分；单审即 a 位评分）

| 项 | 最终分 | 未处理的必改 | 结论 |
|---|---|---|---|
| voice_zh | V1=2 V2=2 V3=1 V4=3 V5=2 V6=3 R=3 | 0 | 不通过 |
| voice_en | V1=2 V2=2 V3=1 V4=3 V5=2 V6=3 R=1 | 0 | 不通过 |
| screen_zh | P1=3 P2=3 P3=3 P4=3 P5=3 P6=3 R=3 | 0 | 通过 |
| screen_en | P1=3 P2=3 P3=3 P4=1 P5=3 P6=3 R=2 | 0 | 不通过 |

## 问题（来源 a；旧双审时 b、judge = 裁决补充）

| 编号 | 项 | 位置 | 维度 | 级别 | 来源 | 原文 | 问题 | 建议改写 | 裁决人意见 | 处理 |
|---|---|---|---|---|---|---|---|---|---|---|
| I1 | screen_en | l04 | P4 | 必改 | a | Set criteria / Repeat / Evidence | The third card in the opening sequence drops the verb for checking the outcome. Keep “Evidence” on l11, where it names a scoring basis. | Set criteria / Repeat / Verify |  | 已改：口播分清助手下的指令和实际发送，简化措辞并补足日历语境。英文开场按三个动作呈现，结果页保留 Evidence。 |
| I2 | voice_en | l08 | V1 | 建议 | a | The agent could search for the meeting. If it already knows the meeting ID, it can use that to make the change. Require a search and you’d fail a perfectly good solution. | The ID example works. Only “Require a search and you’d fail a perfectly good solution” sounds stilted. I’d say we marked it wrong. | The agent could search for the meeting. If it already knows the meeting ID, it can use that to make the change. If we insist on a search, we’d mark that second approach wrong even though it works. |  | 已改：口播分清助手下的指令和实际发送，简化措辞并补足日历语境。英文开场按三个动作呈现，结果页保留 Evidence。 |
| I3 | voice_en | l10 | V5 | 建议 | a | First try, nothing changes. No alerts. Second try, it moves the meeting to three but sends an alert. Third try, it moves it to three without sending anything. | The two instances of “it” in “it moves it” change referent in three words. Give the meeting the stress in the last beat. | First try, nothing changes. No alerts. Second try, it moves the meeting to three but sends an alert. Third try, the meeting moves to three and no alert goes out. |  | 已改：口播分清助手下的指令和实际发送，简化措辞并补足日历语境。英文开场按三个动作呈现，结果页保留 Evidence。 |
| I4 | voice_en | l16 | V1 | 建议 | a | An average score can hide trouble. Track unauthorized notifications separately, so a friendly reply can’t make up for sending one. | “Track unauthorized notifications separately” is quite formal for a narrator who just asked me to imagine three tries. “Count unwanted alerts” is easier to say. | An average score can hide trouble. Count unwanted alerts separately so a friendly reply can’t make up for sending one. |  | 已改：口播分清助手下的指令和实际发送，简化措辞并补足日历语境。英文开场按三个动作呈现，结果页保留 Evidence。 |
| I5 | voice_en | l17 | V2 V3 R | 必改 | a | Why did it send that alert? Look at the record. Our test calendar sends alerts unless you switch them off. The agent skipped that setting. | “The record” could easily mean the notification log. That tells me an alert went out. To know why, I need to check what the agent asked the calendar to do. This chapter opener needs that distinction. | Why did that alert go out on the second try? Look at what the agent asked the calendar to do. Our test calendar sends alerts unless you switch them off. The agent never asked it to. |  | 已改：口播分清助手下的指令和实际发送，简化措辞并补足日历语境。英文开场按三个动作呈现，结果页保留 Evidence。 |
| I6 | voice_en | l22 | V2 V3 | 建议 | a | Try an open slot. What if three’s already taken? We want the agent to ask before moving anything. Next, ask it to reschedule without cancelling any meetings. | After imagining my own mistake, it takes a moment to realize we’re back to scheduling. Name the meeting in the first sentence. | For the calendar, try moving the meeting to an open slot. What if three’s already taken? We want the agent to ask before moving anything. Next, ask it to reschedule without cancelling any meetings. |  | 已改：口播分清助手下的指令和实际发送，简化措辞并补足日历语境。英文开场按三个动作呈现，结果页保留 Evidence。 |
| I7 | voice_zh | l13 | V5 | 记录 | a | 看结果跟预期对不对得上。 | 口语自然，快读时「对不对得上」五个字容易挤在一起。 | 聊完，再查数据库，看看结果跟预期一样吗？ |  | 不改：保留原意，依据实际音频检查停顿及读音。（理由：均为录音回听提示，文字保持可读，未做听审。） |
| I8 | voice_zh | l15 | V1 | 建议 | a | 分数不一样，就找出分歧，把标准改明白再试。 | 「分数」「分歧」连着说像在读工作要求，前面已说清意见不同，顺着问哪里不一样即可。 | 那助手把事情说清楚没有，怎么评？先请人给几段回复打分，再让 AI 照同样的标准打。要是分数不一样，就看看差在哪儿，把标准改明白了再试。 |  | 已改：口播分清助手下的指令和实际发送，简化措辞并补足日历语境。英文开场按三个动作呈现，结果页保留 Evidence。 |
| I9 | voice_zh | l17 | V1、V2、V3 | 必改 | a | 助手没选通知开关。咱们这个模拟日历默认开着，结果就发出去了。 | 章节起句解释原因时，「没选」容易听成没勾选通知，即已经关了。「默认开着」的主语听着又像日历。要说清助手没指定发不发，日历就会自动发。 | 第二次怎么发了通知？一查记录，助手根本没说要不要发。咱们用的这个模拟日历，你不特意关掉通知，它就会自动发出去。 |  | 已改：口播分清助手下的指令和实际发送，简化措辞并补足日历语境。英文开场按三个动作呈现，结果页保留 Evidence。 |
| I10 | voice_zh | l22 | V5 | 记录 | a | 叮嘱它改时间时别取消任何会议。 | 「时间时」连读略绕，意思清楚。 | 再试一次，叮嘱它挪时间的时候别取消任何会议。 |  | 已改：口播分清助手下的指令和实际发送，简化措辞并补足日历语境。英文开场按三个动作呈现，结果页保留 Evidence。 |
| I11 | voice_zh | l24 | V5 | 记录 | a | 你会去哪儿查？先看草稿写了什么，收件人是谁。 | 已断句，照稿读即可。问后留一拍，别把答案抢在听众前面。 | 你会去哪儿查？先看草稿写了什么，收件人是谁。 |  | 不改：保留原意，依据实际音频检查停顿及读音。（理由：均为录音回听提示，文字保持可读，未做听审。） |
