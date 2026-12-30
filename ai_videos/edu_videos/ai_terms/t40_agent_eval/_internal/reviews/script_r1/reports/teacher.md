---
worker_id: audit2
stage: 2
role: validator
status: complete
level: teacher
work_unit_id: script_r1
confidence: high
---

# 好老师审查 · 第 1 轮

依据本轮双语讲稿、learning.json、explainer_benchmark.md。讲稿 SHA-256 为 `31DF04276D99937BACBBA5F89940CF7819D6C8C7803F30B40E240A102ED0F0C6`。只审教学设计，未作真人测验或画面验收。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l01 | 双语 | 记录 | 留。改时间是目标，禁通知是约束，两项可以分别查证。 | 保留原句。 |
| l02 | 双语 | 建议 | 删“人都走了”。即使改对了，没收到通知的人也可能两点赴会。观众易把出席情况当判据。 | 到了三点，你打开日历，那场会怎么还在两点？ / At three, you open your calendar. Why is the meeting still down for two? |
| l03 | 双语 | 建议 | 改。只讲能用工具，容易把固定流程也当成这里讨论的智能体。与下一句连抛两个名称。 | 这个 AI 助手能自己决定先查哪场会、再怎么改。这样的助手叫智能体，英文叫 agent。 / This assistant can decide how to find the meeting and update it. That's an AI agent. |
| l04 | 双语 | 建议 | 改。“验收工作”对应先定标准再查证，局限是验完一次还不知道下次稳不稳。先讲动作再报名称，可与 l03 隔开。 | 怎么验收它干的活儿？先说清怎样才算做对，每次做完都查证。想知道稳不稳，就多试几次。这叫智能体评测，Agent Eval。 / How do you check its work? Decide what counts as success and look for evidence after each try. Repeat the task to see how consistent it is. That's an agent eval. |
| l05 | 双语 | 建议 | 改。复制真实日历未必隔离通知。英文说要发给测试账号，容易误听成测试的目标是发信。 | 咱们用虚构的会议和测试账号，连同助手背后的模型、指令和工具一起测。 / We'll use a made-up meeting and test accounts to check how the model, instructions and tools work together. |
| l06 | 双语 | 记录 | 留。原会议身份、时间、时长、名单和禁止重复都具体可查。 | 保留原句。 |
| l07 | 双语 | 记录 | 留。撤回反例说明为什么查终态还要查历史。 | 保留原句。 |
| l08 | 双语 | 必改 | 改。g2 缺“做对却被判错”。这里只说两条路都行，没有演示判分规则如何错杀。 | 知道会议编号，就能直接改。要是评分程序非得看它先查一遍列表，明明改对了也会被判错。 / If the agent knows the meeting ID, it can update the meeting directly. A grader that insists on a search first would fail a perfectly good solution. |
| l09 | 双语 | 建议 | 改。三次的通知记录也得分开，否则第二次的发送记录会影响第三次。 | 咱们模拟三次，每次都把日历复原，通知记录清空。三次都回“改好了”。 / Imagine three runs. Each starts with the original calendar and an empty notification log. Each reply says “Done.” |
| l10 | 双语 | 记录 | 留。未改、改了却违规、全部符合，三条记录分别隔离两个判据。 | 保留原句。 |
| l11 | 双语 | 建议 | 留对比，先让观众试判。明确把“改好了”当通过信号，免得误以为所有回复评分都如此。 | 你会让哪几次过关？听到“改好了”就给分，三次全过。查日历和通知，只有第三次过。 / Which runs would you pass? Give credit for saying “Done,” and all three pass. Check the calendar and the log, and only the third passes. |
| l12 | 双语 | 必改 | 改。“它能做成”把模拟中的一次成功转成实际能力判断。 | 这三条模拟记录能看出两套判法差在哪儿。换成真助手，它能多常做对？光看这三条可不知道。 / These examples show how the two grading rules differ. How often would a real agent get this right? We haven't tested that. |
| l13 | 双语 | 必改 | 改。英文题名损坏。“数据库”可先用具体情境介绍。 | τ-bench 里，研究人员让模型扮演用户。对话结束后，他们查系统里存下的记录，看跟预期是否一致。 / In a study called τ-bench, a language model played the user. Researchers checked whether the records in the database matched the goal after the conversation. |
| l14 | 双语 | 记录 | 留。回指第二次，给出了只查结果时误放的具体反例，也说清研究做法迁移到本题的限度。 | 保留原句。 |
| l15 | 双语 | 建议 | 改。三次回复相同，突然评解释清晰度，没有可比较的例子。 | 如果三点有冲突，助手说清楚为什么要问你了吗？先请人和 AI 各自给同一批回答打分，分歧大的再一起查。 / Suppose three is taken. Does the reply explain why the agent needs your input? Have people and an AI grader score the same replies independently, then look into disagreements. |
| l16 | 双语 | 记录 | 留。例子说明越权单独记、不能用礼貌加分抵消。 | 保留原句。 |
| l17 | 双语 | 建议 | 改。要说出从哪里知道默认值，免得学生把没填等同于开。 | 第二次的请求里没写要不要通知。查这个模拟工具的说明，原来不填就会发。 / The second request left out the notification setting. The instructions for our mock tool say it sends alerts by default. |
| l18 | 双语 | 记录 | 留。只有用户明确禁止通知时才关闭，与 l19 构成反向检查。 | 保留原句。 |
| l19 | 双语 | 建议 | 改。把正反例的共同判据点明，防止把题意当“关掉越多越好”。 | 同一批题，新旧版本各试几遍。再把要求改成“通知所有人”，查发送记录，看有没有漏掉哪位参会人。 / Try both versions several times on the same tasks. Then ask the agent to notify everyone and check the log for every guest. |
| l20 | 双语 | 建议 | 改。验收题要像真实任务。留题能检验改法能否迁移，不能保证不会只会做熟题。 | 先留几道日常会遇到的题，调试时别碰。最后让新旧版都做一遍，看看换了题还有没有进步。 / Set aside a few typical tasks before you start tuning. At the end, compare both versions on those unseen tasks. |
| l21 | 双语 | 记录 | 留。起点、要求、标准、证据与脱敏足够搭第一道题。 | 保留原句。 |
| l22 | 双语 | 建议 | 改。冲突题要查先问时有没有擅改。单说“不许取消”没有正向任务。 | 三点有约，按约定要先问你。它问的时候，原来的会还在两点吗？再试试“挪到三点，别取消重建”。 / If three is booked, the agent should ask first. Is the original meeting still at two while it waits? Then try “Move it to three without canceling and recreating it.” |
| l23 | 双语 | 必改 | 改。“整套题”会让观众把 l20 留出的验收题也用于反复调试，损害 g3。 | 记下旧版成绩。每修一个错，就重跑练习题，遇到新错再加题。留出的题等最后验收再用。 / Record the baseline. After each fix, rerun the practice set and add a case for any new failure. Save the unseen tasks for the final check. |
| l24 | 双语 | 建议 | 留迁移题，给思考停顿。日历对应草稿，通知记录对应发件记录。补 q1 的收件人和撤回边界。 | 只写邮件草稿，千万别发。你会查什么？……核对草稿内容和收件人，再查发送记录。发过又撤回也算发过。 / “Draft this email, but don't send it.” Where would you look? … Check the text and the recipients in the draft. Look for any send event, even if the message was recalled. |

## 最重要的 3 条

1. g2 要让学生看见判分的两种错。l11、l14 已演示误放，l08 应补错杀。
2. l12 回答模拟究竟说明了什么，别让学生把三条虚构记录当成能力证据。
3. l20、l23 明确哪些题可反复用，哪些题留到最后。

## 做得好的、别改掉的

1. g1 在 l01、l06–07、l21 有完整支撑。l11、l14 解释了为什么要找独立证据，l16 解释了为什么越权单列。
2. g3 在 l17–23 有排错、单点修改、新旧对照和反向测试。l19 的相反指令能检验助手究竟有没有看懂条件。
3. l24 明确比较日历与邮件，给观众一道能迁移的问题。全片没有必须另补的抽象比喻。术语先有日历场景，后文沿用助手和智能体，结尾没有新增专名。l03–04 两个名称可分段引入。画面先后仍待实片验证。
