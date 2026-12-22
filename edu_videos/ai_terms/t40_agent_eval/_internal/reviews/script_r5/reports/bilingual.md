---
worker_id: engedit
stage: 2
role: validator
status: complete
level: bilingual
work_unit_id: t40_agent_eval_script_r5
blockers: ["l18 英文漏两位参会人，中文写成实际收到"]
confidence: high
---

# 第五轮双语语义审查

审稿对象为熟悉接口与测试、无须机器学习经验的工程师。只以本轮 materials/lines.md 与 learning.json 为内容依据。两份输入的 SHA-256 依次为 `876f7fb0dc9624da4c1568864bc935a581e0204ae19754f2476b3d9febc3aace` 和 `9c83b0781ca4f717d5ef78d1e655cd754d9496c974d22286b89cec2d25b48a3e`。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l01 | 双语 | 记录 | 一致。接口成功、时间正确、测试失败。 | 保留。 |
| l02 | 双语 | 记录 | 一致。周五两点改三点，禁止通知却人人收到。 | 保留。 |
| l03 | 双语 | 记录 | 一致。自主选工具与参数，接口单测管不到选择。 | 保留。 |
| l04 | 双语 | 记录 | 一致。事先定义成功，同一任务在测试环境反复跑，逐次验收。 | 保留。 |
| l05 | en | 建议 | 轻重不一。中文明确只记日志，英文未明确排除外发。 | Start with a fake calendar service that only logs notifications. Before each run, restore the same calendar snapshot and start with an empty log. |
| l06 | 双语 | 记录 | 一致。编号十七，三点开始，整份比对，额外会议也失败。 | 保留。 |
| l07 | 双语 | 记录 | 一致。本轮日志只追加，撤回仍留记录。 | 保留。 |
| l08 | 双语 | 记录 | 一致。已知编号，强制查询会拒掉正确解。 | 保留。 |
| l09 | 双语 | 记录 | 一致。模拟三次，两次失败，三次都说完成。 | 保留。 |
| l10 | 双语 | 记录 | 一致。英文明确两点未改且没通知、改三点并通知、改三点未通知，已消除判分歧义。 | 保留。 |
| l11 | 双语 | 记录 | 一致。三次回复、两次日历、仅第三次全部通过。 | 保留。 |
| l12 | 双语 | 记录 | 一致。记录相同而打分规则不同，测可靠性需反复跑。 | 保留。 |
| l13 | 双语 | 记录 | 一致。同指 τ-bench，另一 AI 扮顾客，核对数据库是其中一项检查。仅核双语出处，未外查。 | 保留。 |
| l14 | 双语 | 记录 | 一致。都问第二次误发，执行轨迹含请求、调用与返回结果。 | 保留。 |
| l15 | 双语 | 记录 | 一致。只传编号和新时间，模拟接口默认通知。 | 保留。 |
| l16 | 双语 | 记录 | 一致。关闭仍发送是假设，同参隔离测试优先。 | 保留。 |
| l17 | 双语 | 记录 | 一致。只测传参，一律关闭会让静音题通过。 | 保留。 |
| l18 | 双语 | 必改 | 漏点。英文缺“两位”和漏发结果。中文“收到”把日志计数扩大成实际送达，l05 的假服务无法验收。 | 再要求通知两位参会人。发送日志里，每人得恰好有一条记录。旧版能过，新版一条也没发。两版各过一道，总分没变。／Now ask it to notify both attendees. The send log should show exactly one alert for each. The old version passes. The new one sends none. Both score one out of two. |
| l19 | 双语 | 记录 | 一致。两题均有明确选择，按要求传参后两题通过。 | 保留。 |
| l20 | en | 建议 | 轻重不一。“both agents”没明说同一助手的新旧版本。 | That only tests how the code handles arguments. To test the whole agent, let the model pick the tools and arguments. Run both versions repeatedly under the same conditions and compare them task by task. |
| l21 | 双语 | 记录 | 一致。脱敏、初始状态、请求、条件和一对正反例。 | 保留。 |
| l22 | 双语 | 记录 | 一致。误发单计，人和 AI 用同批回答校准标准。 | 保留。 |
| l23 | 双语 | 记录 | 一致。每次改动跑旧题，留出代表性任务到发布前评估。 | 保留。 |
| l24 | en | 建议 | 轻重不一。英文检查草稿和邮件日志较宽，中文明确草稿内容和发送记录。 | We checked the calendar and the log. What about “Draft this email, but don’t send it”? Where would you look? Verify the draft’s contents and recipient. Then check the send log to make sure nothing went out. |

## 最重要的 3 条

1. g1 两版可从 l02、l05–l07 提取初始状态、请求、终态和副作用断言。反向题 l18 要统一按两位参会人的记录验收。
2. g2 两版 l08 有正确方案被拒，l09–l11 有失败被放过。评分三、二、一均可复算。
3. g3 两版 l14–l23 都解释了定位、试修、重跑和防复发。旧版只过通知题，强制关闭只过静音题，传递用户选择后都过。真人独立搭建能力尚未实测。

## 做得好的、别改掉的

- l04 两版都先讲操作再命名。
- l10 时间和副作用对齐。
- l17 和 l20 都交代了验证的范围。
