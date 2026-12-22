---
worker_id: engedit
stage: 2
role: validator
status: complete
level: editor
work_unit_id: t40_agent_eval_script_r4
blockers: ["l10 英文缺少判分依据"]
confidence: high
---

# 第四轮讲稿精炼审查

审稿对象为熟悉接口与测试、无须机器学习经验的工程师。只以本轮 materials/lines.md 与 learning.json 为内容依据。两份输入的 SHA-256 依次为 `72d87849b531ada1f84f9da3ef0cfbff10bdc7c8ab24752a272ada3ac097119f` 和 `9c83b0781ca4f717d5ef78d1e655cd754d9496c974d22286b89cec2d25b48a3e`。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l01 | 双语 | 记录 | 必需。接口成功、测试失败，反差第一句就成立。 | 保留。 |
| l02 | 双语 | 记录 | 必需。补足用户限制，手机响让人听见后果。 | 保留。 |
| l03 | 双语 | 建议 | 必需。先解释助手能做什么，再讲单测边界。英文最长一句推迟定义。 | 这个 AI 助手能自己选接口、填参数。我们叫它智能体。单测接口，测不到它怎么选。／An AI agent picks the tools and arguments. Testing the API alone won’t tell you what the agent will choose. |
| l04 | 双语 | 建议 | 必需。“怎么测它的判断”可删，l03 已提出缺口。将预设条件与逐次验收分开。 | 先写清怎样算完成。让助手在测试环境里把同一件事做几次，每次都按这些条件检查。这就叫智能体评测，英文叫 Agent Eval。／Decide what counts as success. Give the agent the same task several times in a test environment. Check each attempt. That’s an agent eval. |
| l05 | 双语 | 记录 | 必需。隔离外发、复位日历、清空日志各有用途。 | 保留。 |
| l06 | 双语 | 建议 | 必需。“十七号会议”像日期，预期值也要靠回想。让听者能直接写出断言。 | 复制一份初始日历，只把编号为十七的会议改成三点开始。跑完后，把整份日历跟这份副本比。多一场也算错。／Copy the starting calendar. Set the start time for meeting ID seventeen to three. Compare the entire calendar with that copy after the run. Even one extra meeting fails the check. |
| l07 | 双语 | 记录 | 必需。撤回例子解释为什么还要查日志。 | 保留。 |
| l08 | 双语 | 记录 | 必需。直接按编号更新是被错误拒绝的有效方案。 | 保留。 |
| l09 | 双语 | 建议 | 必需。“两个错”可能听成打分程序故障。 | 咱们先测打分程序。造三条运行记录，其中两次没完成任务。三次回复都说“改好了”。／Let’s test the grader. We’ll simulate three runs. Two fail the task, but all three say “Done.” |
| l10 | en | 必改 | 必需。“the time changes”包括改错时间，无法推出 l11 两次通过日历检查。 | On the first run, the meeting stays at two. No alert goes out. On the second, it moves to three, but an alert goes out. On the third, it moves to three with no alert. |
| l10 | zh | 记录 | 必需。三个结果都明确交代时间和通知。 | 保留。 |
| l11 | 双语 | 记录 | 必需。三次、两次、一次，观众可以自己算。 | 保留。 |
| l12 | 双语 | 建议 | 必需。同组数据与真实重复试验须区分。分数首尾重报可删，l11 已算清。 | 记录没变，变的是打分规则。真要看助手稳不稳，同一道题得让它自己多跑几次。／Same records, different grading rules. To test reliability, have the actual agent run the same task several times. |
| l13 | 双语 | 建议 | 有帮助。研究例证可以保留。“研究人员怎么查呢”可删，紧接 l12 容易被理解为研究如何测稳定性。 | 还有谁用数据库验收？在 τ-bench 里，另一个 AI 扮顾客。对话结束后，研究人员核对数据库，看结果是否符合预期。／Researchers also check final results this way. In τ-bench, another AI plays the customer. After each chat, researchers compare the database with the expected result. |
| l14 | 双语 | 建议 | 必需。刚转到研究案例又说“第二次”，补一句指向日历。 | 回到咱们的日历。第二次为什么发了通知？光看数据库还不够。把请求、工具调用和返回结果串起来，就是执行轨迹，英文叫 Trace。／Back to our calendar. Why did the second run send an alert? The database can’t tell us. A trace links the request to the tool call and its result. |
| l15 | 双语 | 记录 | 必需。缺参和模拟接口默认行为合在一起才能解释结果。 | 保留。 |
| l16 | 双语 | 记录 | 必需。相反情形说明先隔离工具复现的理由。 | 保留。 |
| l17 | 双语 | 建议 | 必需。刚说单测工具就说“重放”，容易误以为重放相同的旧参数就能测到修复。 | 现在只测填参数这段代码。先试试把通知一律设成关闭。拿刚才要求静音的请求再跑一次，过了。／Let’s test the code that sets the arguments. Try hardcoding alerts to off. Rerun the original request. It passes. |
| l18 | 双语 | 记录 | 必需。反向需求使相同总分背后的退步一目了然。 | 保留。 |
| l19 | 双语 | 记录 | 必需。明确用户给过选择，修法有边界。 | 保留。 |
| l20 | 双语 | 记录 | 必需。从参数逻辑过渡到模型自主决策，重复运行的目的转为比较版本。 | 保留。 |
| l21 | 双语 | 记录 | 有帮助。从脱敏失败记录起步，把演示变成具体行动。 | 保留。 |
| l22 | 双语 | 建议 | 前句必需。后句可删。主观评分与校准新开话题，删后仍能完成三项目标，且紧接自动化回归。 | 像误发通知这样的错误，单独统计。／Track unwanted alerts separately. |
| l23 | 双语 | 建议 | 必需。中文“每次改代码，把老问题放进”把加入用例和运行用例混在一起。 | 把老问题加进自动化测试，以后每次改代码都跑。另留一批有代表性的题，调试时不用，上线前再测。／Add past failures to your automated tests. Run them on every change. Save a representative set of tasks for release testing and keep them out of tuning. |
| l24 | 双语 | 建议 | 必需。首句可删，紧接迁移题，问后留停顿给观众作答。 | 换成邮件助手呢？“帮我写封邮件，存成草稿，千万别发。”你会查哪儿？先核对草稿内容和收件人，再查发送日志，确认一封也没发。／Suppose you ask, “Draft this email, but don’t send it.” What would you check? Verify the draft’s contents and recipient. Then check the send log for any outgoing mail. |

## 最重要的 3 条

1. l10 英文明确两次都改到三点，才能让观众独立复算。
2. l03–l04 压紧定义。按每秒 4 个汉字、英文每分钟 130 词粗估，l01 反差约 7 秒，l04 命名前的白话解释约在中文 37 秒、英文 45 秒说完。英文停顿余量不足，实际时长待录音验证。
3. l17 提前框定参数测试。l12 的重复计分与 l22 的主观评分都可以省下，给 l24 留作答时间。

## 做得好的、别改掉的

- l07–l08 分别示范漏查副作用和错杀有效方案。
- l09–l11 先揭示模拟条件，再让观众算分。
- l18–l20 同分退步与整套助手复测互相衔接。其余相邻段落未见重复铺垫。
