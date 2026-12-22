---
worker_id: engedit
stage: 2
role: validator
status: complete
level: bilingual
work_unit_id: t40_agent_eval_script_r4
blockers: ["l10 英文未说明后两次改到了正确时间"]
confidence: high
---

# 第四轮双语语义审查

审稿对象为熟悉接口与测试、无须机器学习经验的工程师。只以本轮 materials/lines.md 与 learning.json 为内容依据。两份输入的 SHA-256 依次为 `72d87849b531ada1f84f9da3ef0cfbff10bdc7c8ab24752a272ada3ac097119f` 和 `9c83b0781ca4f717d5ef78d1e655cd754d9496c974d22286b89cec2d25b48a3e`。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l01 | 双语 | 记录 | 一致。接口成功、库中时间正确、测试失败。 | 保留。 |
| l02 | 双语 | 记录 | 一致。周五项目会、两点改三点、不通知任何人、所有人收到通知。 | 保留。 |
| l03 | 双语 | 记录 | 一致。场景中 tool 对应日历接口，均说明选择工具与参数超出接口单测覆盖范围。 | 保留。 |
| l04 | 双语 | 记录 | 一致。事先定条件、在测试环境重复、逐次验收，语序不影响含义。 | 保留。 |
| l05 | en | 建议 | 轻重不一。中文“只”明确隔离外发，英文只说通知进测试日志。 | Start with a fake calendar service that only logs notifications. Before each run, restore the same calendar snapshot and start with an empty log. |
| l06 | 双语 | 建议 | 一致但中文“十七号”可听成日期，英文指编号。两边都可明确预期时间。 | 复制初始日历，只把编号为十七的会议改成三点开始。跑完后逐项比对，多一场也不行。／Copy the starting calendar. Set the start time for meeting ID seventeen to three. Compare the whole calendar with that copy after the run. Even one extra meeting fails the check. |
| l07 | 双语 | 记录 | 一致。发送日志必须为空，撤回照样能发现。 | 保留。 |
| l08 | 双语 | 记录 | 一致。英文 lookup 概括先查列表，按 ID 直改依然是有效反例。 | 保留。 |
| l09 | en | 建议 | 轻重不一。“plant two bugs”容易听成给打分程序植入两个代码缺陷，中文指两条故意失败的模拟记录。 | Let’s test the grader. We’ll simulate three runs. Two fail the task, but all three say “Done.” |
| l10 | en | 必改 | 漏点。中文第一条明确没发通知，英文只说 nothing changes。后两条“时间改对了”在英文中只剩时间发生变化，改到四点也满足这句话，无法推出 l11 的两次通过。 | On the first run, the meeting stays at two. No alert goes out. On the second, it moves to three, but an alert goes out. On the third, it moves to three with no alert. |
| l11 | 双语 | 记录 | 一致。三、二、一，且最终都只剩第三次。英文推理缺口见 l10。 | 保留。 |
| l12 | 双语 | 记录 | 一致。两版都是三次全过变一次通过，区别在打分程序，真实助手另需重复测。 | 保留。 |
| l13 | 双语 | 记录 | 一致。均指 τ-bench、AI 模拟顾客、对话结束后核对数据库预期。只核对两版出处与表述，未外查原文。 | 保留。 |
| l14 | 双语 | 记录 | 一致。第二次通知原因和请求、调用、结果三项证据均在。 | 保留。 |
| l15 | 双语 | 记录 | 一致。两版都把默认发送限定在本例模拟接口，且列出实际参数。 | 保留。 |
| l16 | 双语 | 记录 | 一致。显式关闭仍然外发是另一种假设，均先用相同参数隔离测试。 | 保留。 |
| l17 | 双语 | 记录 | 一致。一律关闭，重测原来误发的用例，通过。 | 保留。 |
| l18 | en | 建议 | 漏点。英文只说修复版失败，没点出这次漏发。中文明确通知所有参会人。 | Now ask it to notify every attendee. The old version does. The new one sends no alerts. Each version passes one of the two cases. The overall score hides the regression. |
| l19 | 双语 | 记录 | 一致。前句限定两题均有明确通知要求，重跑后两题都过。 | 保留。 |
| l20 | 双语 | 记录 | 一致。只验证传参、整套测试需让模型选择工具与参数、同条件重复并逐题比较。 | 保留。 |
| l21 | 双语 | 记录 | 一致。英文把脱敏拆成单句，正反例各一条。 | 保留。 |
| l22 | 双语 | 记录 | 一致。单列误发，清晰度可让人和 AI 同批评分，以分歧校准规则。 | 保留。 |
| l23 | zh | 建议 | 轻重不一。英文每次变更都运行，中文“每次改代码，把老问题放进”偏向每次添加。留题要求一致。 | 把老问题加进自动化测试，每次改代码都跑。再留一批调试时没用过的题，上线前做最后验收。 |
| l24 | en | 建议 | 轻重不一。“Check the draft”没有明确核对内容，mail log 也比中文发送记录宽泛。 | We checked the calendar and the send log. What about “Draft this email, but don’t send it”? Where would you look? Verify the draft’s contents and recipient. Then check the send log to make sure nothing went out. |

## 最重要的 3 条

1. g1 两版均能从 l02、l05–l07 写初始状态、请求、终态和副作用断言。补齐英文 l10 后，演算时也能独立核实断言。
2. g2 两版 l08 都展示了正确方案被拒，l09–l11 都展示了错误结果获通过。l09 明说两次任务失败，便于区分失败记录与程序故障。
3. g3 两版 l14–l23 均给出追查、修复、重测和防复发的步骤。l18 点明漏发、l23 点明每次执行后更方便照做。能否独立搭建仍待真人测试。

## 做得好的、别改掉的

- 数字、测试次数和 τ-bench 出处对齐，没把模拟分数说成研究结论。
- l15–l16 两种故障都有明确限定，能帮助工程师判断从哪里开始查。
- l20 区分传参测试和全系统重复试验，保留了两版结论的边界。
