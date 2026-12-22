# 台词审汇总：engineering_r2

处理状态：待处理 0 · 已改 6 · 不改 0 · 驳回 0（`python tools/edu_review.py fix` 登记；下一轮审稿人按「处理」列逐条复核）

## 各项结论（最终分：双审时裁决过的维度用裁决分，其余取两人较低分；单审即 a 位评分）

| 项 | 最终分 | 未处理的必改 | 结论 |
|---|---|---|---|
| voice_zh | V1=1 V2=1 V3=2 V4=3 V5=2 V6=3 R=1 | 0 | 不通过 |
| voice_en | V1=1 V2=2 V3=2 V4=3 V5=2 V6=3 R=1 | 0 | 不通过 |
| screen_zh | P1=3 P2=3 P3=3 P4=3 P5=3 P6=3 R=3 | 0 | 通过 |
| screen_en | P1=3 P2=3 P3=3 P4=3 P5=3 P6=3 R=3 | 0 | 通过 |

## 问题（来源 a；旧双审时 b、judge = 裁决补充）

| 编号 | 项 | 位置 | 维度 | 级别 | 来源 | 原文 | 问题 | 建议改写 | 裁决人意见 | 处理 |
|---|---|---|---|---|---|---|---|---|---|---|
| I1 | voice_en | l04 | V1、V2、V3、R | 必改 | a | How do we test the agent? Define success first. Give it the same task a few times in a test environment. Check each run against those rules. That’s an agent eval. | The question now works, but three commands follow it. The listener has heard “success” and has to infer what “those rules” refers to. Use a shared subject and the same test throughout. | How do we test the agent? First we agree on what counts as success. Then we give it the same task a few times in a test environment and judge each run by the same rules. That’s an agent eval. |  | 已改：采用本轮口语化改法，完整语境见对应句。How do we test the agent? First we agree on what counts as success. Then we give it the same task a few times in a test environment and judge each run by the same rules. That’s an agent eval. |
| I2 | voice_en | l08 | V1、R | 建议 | a | The agent already has the meeting ID. It can update the meeting directly or look it up first. Insist on the lookup and we’d reject a valid solution. | The meeting is now clearly the object. The final sentence still switches from an implied “you” giving an instruction to “we’d” in a hypothetical. | The agent already has the meeting ID. It can update the meeting directly or look it up first. If we insist on that lookup, we’ll mark a perfectly good answer wrong. |  | 已改：采用本轮口语化改法，完整语境见对应句。The agent already has the meeting ID. It can update the meeting directly or look it up first. If we insist on that lookup, we’ll mark a perfectly good answer wrong. |
| I3 | voice_en | l18 | V5、R | 建议 | a | Now ask it to notify both attendees. The send log should show one alert each. The old version passes. The new one sends none. Both score one out of two. | The three equal beats at the end make the score sound like just another event. Connect the versions to emphasize the surprise. | Now ask it to notify both attendees. The send log should show one alert each. The old version gets that right, but the new one sends nothing. They both score one out of two. |  | 已改：采用本轮口语化改法，完整语境见对应句。Now ask it to notify both attendees. The send log should show one alert each. The old version gets that right, but the new one sends nothing. They both score one out of two. |
| I4 | voice_zh | l06 | V1、V5 | 建议 | a | 第一条断言，检查日历。先复制一份初始日历，在副本里只把编号十七的会议挪到三点。助手跑完，整个日历得跟副本一样。多一场也算错。 | 「第一条断言，检查日历」仍像读标签，下句也没有第二条编号。可直接说要核对什么。 | 先看日历对不对。咱们把原来的日历复制一份，在副本里只把编号是十七的那场会挪到三点。助手跑完，整份日历都得跟副本一样。多一场也算错。 |  | 已改：采用本轮口语化改法，完整语境见对应句。先看日历对不对。咱们把原来的日历复制一份，在副本里只把编号是十七的那场会挪到三点。助手跑完，整份日历都得跟副本一样。多一场也算错。 |
| I5 | voice_zh | l16 | V3、R | 建议 | a | 要是助手明明传了不发送，通知还是出去了呢？先拿同样的参数单独测测这个工具。别一看到失败就去改提示词。 | 「传了不发送」缺少能听出来的边界。可以让听众直接听见开关状态。 | 要是助手明明把通知开关关了，通知还是发出去了呢？先拿同样的参数单独测测这个工具。别一看到失败就去改提示词。 |  | 已改：采用本轮口语化改法，完整语境见对应句。要是助手明明把通知开关关了，通知还是发出去了呢？先拿同样的参数单独测测这个工具。别一看到失败就去改提示词。 |
| I6 | voice_zh | l21 | V1、V2、R | 必改 | a | 你手上有没有一条失败记录？先删掉个人信息。把当时的情况、用户的要求、怎样才算办成写下来。再拿一次成功、一次失败的结果，看程序能不能判对。 | 串场把两个名词和一个问句放在「把」后，听到「办成写下来」得回头断句。 | 你手上有没有一条失败记录？先删掉个人信息。当时是什么情况？用户想让它做什么？做到什么程度才算过？把这几点写下来。再拿一次成功、一次失败的结果，看程序能不能判对。 |  | 已改：采用本轮口语化改法，完整语境见对应句。你手上有没有一条失败记录？先删掉个人信息。当时是什么情况？用户想让它做什么？做到什么程度才算过？把这几点写下来。再拿一次成功、一次失败的结果，看程序能不能判对。 |
