---
worker_id: engedit
stage: 2
role: validator
status: complete
level: bilingual
work_unit_id: t40_agent_eval_script_r6
blockers: []
confidence: high
---

# 第六轮双语语义审查

审稿对象为熟悉开发与测试、无须机器学习经验的工程师。仅依据本轮 materials/lines.md 和 learning.json，SHA-256 依次为 `7b3ad929b00e3b91683570caa24aac62a3a11b5160bfe23e27d521f83fee4086` 和 `9c83b0781ca4f717d5ef78d1e655cd754d9496c974d22286b89cec2d25b48a3e`。两版各核 24 句，按组列出依据。**无必改。**

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l01–l04 | 双语 | 记录 | 一致。接口成功、周五两点改三点、禁止通知、手机响、自主选参、预定条件后重复评测逐次验收。 | 保留。 |
| l05–l08 | 双语 | 记录 | 一致。模拟通知只记日志，每次复位。编号十七移到三点，整份日历比对，撤回也留记录，已知编号可直改。 | 保留。 |
| l09–l12 | 双语 | 记录 | 一致。三次均说完成，第一次未改未发，第二次改对却发出，第三次改对且未发。逐层通过三、二、一。测可靠性需真实重复。 | 保留。 |
| l13–l16 | 双语 | 记录 | 一致。均指 τ-bench、另一个 AI 扮顾客、查数据库是其中一项。误发追到缺参和模拟默认值，明确关闭仍发送时先单测工具。仅核两版出处，未外查。 | 保留。 |
| l17–l18 | 双语 | 记录 | 一致。只测传参。两位对应 both，发送日志每人一条对应 one alert each。旧版只过通知题，强制关闭版一条也没发，只过静音题。各得一分，满分两分。 | 保留。 |
| l19–l20 | 双语 | 记录 | 一致。按明确要求传参后两题都过。模型自主选择工具和参数时，两个版本需同条件重复并逐题对照。 | 保留。 |
| l21–l23 | 双语 | 记录 | 一致。去除个人信息、正反例测打分、误发单计、人和 AI 校准、每次改动回归、代表性留题不用来调试。 | 保留。 |
| l24 | en | 建议 | 轻重不一。“Check the draft”与“mail log”基本达意，中文更明确指出内容与发送记录。 | We checked the calendar and the log. What about “Draft this email, but don’t send it”? Where would you look? Verify the draft’s contents and recipient. Then check the send log to make sure nothing went out. |

## 最重要的 3 条

1. g1 两版 l02、l05–l07、l18 足以写初始状态、请求、终态与副作用断言。
2. g2 两版 l08 与 l09–l11 分别展示正确操作被拒和错误结果被放过。
3. g3 两版 l14–l23 给出定位、修改、重测、防复发的步骤。真人能否独立搭建仍待实测。

## 做得好的、别改掉的

- l05 模拟服务隔离外发，l18 对齐可观察的日志。
- l10 事实足以复算分数。
- l20 两版都明确同条件重复和逐题比较。
