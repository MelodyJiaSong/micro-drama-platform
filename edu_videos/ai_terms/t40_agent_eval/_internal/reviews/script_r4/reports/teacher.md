---
worker_id: engteach
stage: 2
role: validator
status: complete
level: script
work_unit_id: t40_agent_eval_script_r4
confidence: high
---

# 教学审稿 · 第四轮

面向熟悉接口与测试、未必有机器学习背景的工程师。按本轮双语讲稿逐句核过，结合 learning.json、系列讲解调研和示例代码。以下“留”表示保留原句。实际画面出现顺序和真人理解效果未测。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l01 | 双语 | 记录 | 留。接口成功与验收失败构成具体谜题。 | 原句保留。 |
| l02 | 双语 | 记录 | 留。改时间和不通知是两项独立要求，能直接写测试。 | 原句保留。 |
| l03 | 双语 | 建议 | 改。普通程序也会选择接口，直到 l20 才说出谁在做选择。 | 这个助手靠 AI 模型来选工具、填参数。我们把这样的助手叫智能体。单测日历接口，测不到模型会怎么选。 / Here the AI model decides which tool to use and what arguments to send. We call this assistant an agent. Testing the calendar API alone won’t tell you what the model will choose. |
| l04 | 双语 | 记录 | 留。先说做法后命名，和 l03 各引入一个名字。 | 分开呈现“智能体”和“智能体评测”，口播保留。 |
| l05 | 双语 | 建议 | 改。给日志一条明确规则，才能推导 l07。 | 模拟日历每发一条通知，就往本轮日志里添一条，撤回也保留。每轮从同一份日历和空日志开始。 / Our fake service logs every send, even if the alert is later retracted. Each run starts with the same calendar and a fresh log. |
| l06 | zh | 建议 | 改。“十七号会议”有日期歧义。 | 复制一份初始日历，只把编号为 17 的会从下午两点改到三点。跟实际结果逐项比，多一场会也不行。 |
| l07 | 双语 | 记录 | 留。撤回这一反例说明终态会丢失过程信息，配合 l05 讲清日志前提。 | 第二条，查本轮发送记录，必须是空的。 / Second, check this run’s send log. It has to be empty. |
| l08 | 双语 | 建议 | 改。直改的前提是已有可信 ID，且无强制查询步骤。这样才能说明误杀正确解法。 | 假设已经知道会议编号，业务也没规定必须先查。直接改就能办对的事，非要它先查列表，反倒会把正确答案判错。 / Say the agent already has the meeting ID and a lookup is optional. A test that insists on a lookup would reject a valid direct update. |
| l09 | 双语 | 记录 | 留。明确模拟数据和打分程序，防止误读为真实模型成绩。 | 原句保留。 |
| l10 | 双语 | 记录 | 留。三行分别暴露没做、做了但违规、完整达标。 | 原句保留。 |
| l11 | 双语 | 建议 | 改。给工程师一拍时间预测哪条会被误放。 | 如果只比日历，哪条错的会混过去？第二条。加上发送记录，就只剩第三条过关。 / Which bad run slips through if we check only the calendar? Run two. Check the send log as well and only run three passes. 保留原句开头的回复计数。 |
| l12 | 双语 | 建议 | 改。再点明为什么要重跑、一次成功能说明什么。 | 三条记录没动，换个打分规则，满分就变成三分之一。真模型碰到同一个请求也可能换个做法。一次成功，能说明它每次都行吗？ / Same three records, different checks. Three passes become one. A real model can make a different choice on the next run. How much can one success tell us? |
| l13 | 双语 | 记录 | 留。模拟客服展示结果核验的另一种应用。 | 原句可留，和 l14 分段。 |
| l14 | 双语 | 建议 | 改。紧接论文的“第二次”可能被听成研究中的第二轮。 | 回到咱们的日历。第二条记录为什么发了通知？把这次请求、每次工具调用、返回值和最后的答复按顺序排好，这就是执行轨迹。 / Back to our calendar. Why did run two send an alert? Line up the request, each tool call and its result, and the final reply. That’s the trace. |
| l15 | 双语 | 必改 | 改。只看到工具入口就推断助手漏传，教错了故障定位。适配代码也可能丢字段。 | 接口只收到了会议编号和新时间。没收到通知开关，就按默认值发了。要查哪一步丢的，再把模型输出和接口入参对一下。 / The API got the meeting ID and the new time. With no notification flag, it sent alerts by default. To find where the flag went missing, compare the model’s output with what reached the API. |
| l16 | 双语 | 记录 | 留。固定入参单测工具提供了对照实验，直接反驳“一失败就调提示词”。 | 原句保留。 |
| l17 | 双语 | 建议 | 改。提前给出隔离测试的范围。 | 先绕开模型，只测传参代码。把通知一律关掉，刚才那道题就过了。 / Let’s bypass the model and test the code that builds the API call. Force alerts off and our first case passes. |
| l18 | 双语 | 建议 | 改。用实际验收条件展示如何改进评测。 | 再出一道反过来的题，这次要通知所有参会人。日志里 A 和 B 各出现一次，不能多也不能少。旧版过了，静音版没过。两版都是一分，错的却是不同的题。 / Now require alerts for everyone. The log must show one send to A and one to B, with no extras. The old version passes and the muted one fails. Both score one out of two, but on different cases. |
| l19 | 双语 | 记录 | 留。只透传明确要求，限定了泛化范围。 | 原句保留。 |
| l20 | 双语 | 记录 | 留。说明重放与整套助手评测的边界。 | 原句保留。 |
| l21 | 双语 | 建议 | 改。让观众亲手改一行数据，就能发现评分器漏检。 | 拿刚才那次成功的记录，把 B 换成 C。人数没变，打分程序能抓到发错人吗？ / Take the passing record and swap B for C. The count stays the same. Does your grader catch the wrong recipient? 接在原句之后。 |
| l22 | 双语 | 记录 | 留。单列误发与人工判断表达清晰度是两种适用范围不同的检查。 | 原句保留。 |
| l23 | 双语 | 记录 | 留。回归用例与未参与调试的验收题分工明确。 | 原句保留。 |
| l24 | 双语 | 建议 | 改。迁移题可先让观众自己说出两类证据。 | 写好邮件，只存草稿，绝对别发。你会查哪两处？〔停顿〕跟刚才一样，先查留下了什么，再查做过什么。草稿里核对内容和收件人，发送日志里确认没发过。 / Draft an email and leave it unsent. Which two places would you check? [Pause] As with the calendar, check what’s there and what happened. Verify the draft and recipient, then look for any sends in the log. |

## 目标与边界

- g1 由 l02、l05–07 支撑，输入、初态、期望终态、发送记录齐全。g2 由 l08 和 l10–11 形成误拒与误放的对照。g3 由 l17–21 支撑，加一条故意改坏输入的动手题可检验是否掌握。
- 日历和邮件均为实际任务。日历终态对应草稿，通知记录对应外发记录。可以迁移验收结构，正文质量要另订标准，不能照搬日历的全字段相等。客服研究是独立例证。全篇无须引入额外类比。
- l08、l11、l18 已分别反驳固定路径、相信自述、只看总分。l12 补一次成功的反问会更有力。l14 的 Trace 先讲记录后起名，l13 的论文名只需作来源标注。

## 最重要的 3 条

1. l15 分开工具入参与模型输出。
2. l17–18 先说测哪层，再写清通知谁、几次。
3. l21 给出能当场修改的反例。

## 做得好的、别改掉的

1. 以开发者熟悉的接口成功开场。
2. 三条固定记录只换评分规则。
3. 用相同总分下的相反失败解释逐题比较。
