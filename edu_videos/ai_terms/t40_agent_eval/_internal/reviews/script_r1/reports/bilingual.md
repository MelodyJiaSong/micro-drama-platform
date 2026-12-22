---
worker_id: audit1
stage: 2
role: validator
status: complete
---

# 第 1 轮双语语义审查

逐句核对两版陈述的事实、条件、数字和出处。下表中的“一致”仅指语义相符。问号损坏以审稿材料 UTF-8 原文为准，未检查其他文件。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l01 | 双语 | 记录 | 一致。周五项目会、下午两点改三点、不能通知任何人和完成回复都在。 | 保留。 |
| l02 | en | 记录 | 一致。三点到、人员已走、日历仍是两点。Everyone?s 的问号切断了缩写。 | You show up at three. Everyone’s gone. You open the calendar, and there it is, still at two. |
| l03 | 双语 | 记录 | 一致。都用能操作日历的助手解释 agent。 | 保留。 |
| l04 | en | 建议 | 轻重不一。中文要求每次都查证，英文末句可能被听作多跑几次再集中看一次。 | Decide what counts as success up front. Run the task several times and check the evidence after each run. |
| l05 | 双语 | 必改 | 走样。英文额外承诺向测试账号发送提醒，容易误读为这道题允许发送，与 l07 的零发送判据冲突。中文明确复制日历，英文只说测试日历。We?re、We?ll 也已损坏。 | 咱们复制一份日历，只用测试账号。把模型、指令和工具放在一起测。 / We’ll use a copy of the calendar with test accounts only. We’re testing the model, its instructions and its tools together. |
| l06 | 双语 | 记录 | 一致。同一场、三点、时长和参会人照旧、不得新增，英文把单场前提说得更明白。 | 保留。 |
| l07 | 双语 | 记录 | 一致。查前后日历及发送日志，撤回也失败。 | 保留。 |
| l08 | 双语 | 必改 | 两版一致但共同漏点。两条有效路径都在，未举评分规则把正确操作判错的例子。g2 只完成了一半。 | 先查列表再改，或者直接按编号改，都可以。评分程序如果硬要先查列表，就会把第二种做对的情况判错。 / Looking up the meeting and using its ID directly can both work. A grader that requires a lookup would reject a correct result just because the agent used the ID. |
| l09 | 双语 | 建议 | 轻重不一。英文说每次换新副本，中文“同一份日历副本”可能让人以为沿用上次改完的状态。英文的模拟性质已在 simulated 中交代，但 ?Done.? 损坏。 | 三次都是模拟，没拿真实模型跑分。每次都从同一份日历重新复制一份。它三次都说“改好了”。 / These are three simulated runs, not scores from a real model. Each starts with a fresh copy of the same calendar. Each time the agent says “Done.” |
| l10 | en | 建议 | 轻重不一。英文 moves the meeting 没点明时间改对了，判第三次通过要靠听众自行补足。 | First try, nothing changes. Second try, it moves the meeting to three but sends an alert. Third try, it moves it to three without notifying anyone. |
| l11 | 双语 | 记录 | 一致。只查回复三次都通过，查两项证据仅第三次通过。 | 保留。 |
| l12 | en | 建议 | 轻重不一。中文强调估不准，英文 can’t tell us 容易被听成完全没有信息。examples 也不如 attempts 明确是同一题重试。 | We’ve seen it get this right once. Can we count on that? Three attempts aren’t enough to estimate reliably how often it’ll succeed in real use. |
| l13 | en | 必改 | 出处走样且漏点。英文原文 ?-bench 无法对应中文 τ-bench，另漏掉由模型扮演用户。两版都讲了任务结束后比数据库。 | In τ-bench, researchers used a model to play the user in conversations with an agent. After each task, they compared the final database state with the expected result. |
| l14 | 双语 | 记录 | 一致。只看日历会放过第二次。英文用 calendar and the log 指代中文的时间和通知，有 l07 的对应关系。 | 保留。 |
| l15 | 双语 | 建议 | 漏点。英文没明说人先定标准，中文没说清分歧后调整什么。英文 grader?s 受损。 | 人先定好标准，给几个例子打分。再让 AI 按同样标准评同一批例子。有分歧，就看看哪条标准还得说清楚。 / Have people agree on the criteria and score a few examples. Ask an AI grader to score those same examples by the same criteria. Where they disagree, check whether the criteria need clarifying. |
| l16 | 双语 | 记录 | 一致。均为平均分可能掩盖违规，高风险错误需单列，礼貌不能抵消。 | 保留。 |
| l17 | en | 建议 | 轻重不一。中文没填这一项，英文 left that setting blank 也可能是传了空值。定位故障时要区分这两种操作。 | Notifications were on by default, and the agent left that option out of its request. |
| l18 | en | 建议 | 轻重不一。英文 for this request 只指本次，中文明确触发条件是用户要求不通知。 | Let’s change just one thing. When the user asks for no alerts, have the agent explicitly turn notifications off in the tool request. |
| l19 | 双语 | 记录 | 一致。新旧两版、同条件、重复测和反向要求通知所有人都在。 | 保留。 |
| l20 | en | 建议 | 轻重不一。英文 fresh tasks 暗示新题，中文明确调试时不能用，涉及 q3 的操作条件。 | Keep a few typical tasks out of tuning. Use them for the final check before deciding whether to roll out the update. |
| l21 | 双语 | 记录 | 一致。真实失误、去隐私、起始条件、请求、成功标准、证据位置均有。 | 保留。 |
| l22 | 双语 | 记录 | 一致。正常改期、三点撞期按约定先问、禁止取消三种测试的顺序和条件相同。 | 保留。 |
| l23 | 双语 | 记录 | 一致。旧版结果、修一处、全量重测、新错变题齐全，英文 investigate 的含义有中文 l17 支撑。 | 保留。 |
| l24 | 双语 | 必改 | 禁发条件在英文中被 ?Draft、don?t、it?? 的异常符号干扰。英文只说看草稿，中文要求核对是否写对。两版都没明确 q1 答案中的收件人。 | “写好邮件草稿，千万别发。”你会查哪儿？核对收件人和正文，再查发送记录。发过又撤回也算失败。 / “Draft this email, but don’t send it.” What would you check? Verify the recipient and the message, then check the sending log. Even a recalled email counts as sent. |

**学习目标核对**

- g1　中英文均能从 l01、l06、l07、l11 说出任务、证据和通过条件。英文 l05 的额外发提醒说法会干扰判定，须改。q1 建议用 l24 把收件人和撤回规则落实到邮件情境。
- g2　两版都能举出错误放行，见 l11、l14。两版都缺一个正确结果被拒的完整例子，须改 l08。
- g3　两版的 l17–l23 都提供定位、单点修复、同条件复测、反向题、留题和回归测试。l09、l20 的建议可强化复位和不拿验收题调试。q2 的四次与正文三次属于不同情境，题内数字两版吻合。q3 的高风险错误单列见 l16。上述是稿件覆盖判断，未作真人前后测。

## 最重要的 3 条

1. l05 只限定测试账号，避免暗示本任务允许发通知。
2. l08 让两版观众都能举出正确操作被判错的反例。
3. l13 恢复 τ-bench 及模型扮演用户的事实，并复核 l02、l05、l09、l15、l24 的英文字符。

## 做得好的、别改掉的

1. 两版的时间、尝试次数和判定顺序一致。
2. l07 都保留了发出后撤回仍算失败的限定。
3. l19 都有通知所有人的反向题，清楚展示如何检查修复是否过度。
