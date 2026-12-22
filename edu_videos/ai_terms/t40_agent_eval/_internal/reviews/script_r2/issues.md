# 审稿汇总：script_r2

必改 5 · 存疑 0 · 建议 26 · 记录 17；「多人」= 两个以上角色指到同一句。处理结论写在最后一列（改 / 不改＋理由）。

| 句号 | 语言 | 级别 | 角色 | 多人 | 问题 | 建议改法 | 处理 |
|---|---|---|---|---|---|---|---|
| l01 | en | 建议 | native_en | ★ | a bit off. “From two to three in the afternoon” can sound like a one-hour slot. Give the original meeting a time before naming its new start. | You ask your AI, “Move Friday’s two o’clock project meeting to three. Don’t tell anyone.” It says, “Done.” | 任务约束与助手承诺保留，英文明确例会原定时间。 |
| l01 | zh | 记录 | native_zh | ★ | 自然。「挪到三点」和「别通知任何人」都像在交代事情。 | 保留原句。「它回你」前换气。 | 任务约束与助手承诺保留，英文明确例会原定时间。 |
| l02 | zh | 记录 | native_zh | ★ | 自然。「还是下午两点」接得干脆，前后两个时间听得清。 | 保留原句。 | 只用日历证据，删除人走光的歧义。 |
| l02 | en | 记录 | native_en | ★ | natural. Two short sentences let the listener register the failure. | You open your calendar. Friday’s meeting is still at two. | 只用日历证据，删除人走光的歧义。 |
| l03 | zh | 建议 | native_zh | ★ | 有点怪。前两截都省主语，直到「这种 AI 助手」才知道在下定义。 | 你用的这个 AI 助手，自己就能决定下一步干什么，还能用日历帮你改会。这样的助手叫智能体，英文叫 Agent。 | 补自主决策，短句引出术语。 |
| l03 | en | 建议 | native_en | ★ | a bit off. The definition keeps the listener waiting through two verbs and a calendar example before the main verb. Give the name its own beat. | This kind of assistant can figure out what to do next and use your calendar to do it. That’s an AI agent. | 补自主决策，短句引出术语。 |
| l04 | en | 必改 | native_en | ★ | clearly off. The hook turns into three instructions. I need the everyday word “test” when I first hear “eval,” and a reason to keep listening. | So how can you tell if it actually did the job? Give it a test. That’s an agent eval. We’ll decide what counts, try it a few times and see what changed. | 先给动作，再引出评测名称。 |
| l04 | zh | 建议 | native_zh | ★ | 有点怪。连着两次「英文叫」，「就像验收工作」又接三个动作，容易念成讲义。 | 怎么知道它靠不靠谱？咱们先说好，怎样才算改对了。让它试几次，每次都查一查，它到底做到了没有。这就叫智能体评测，英文叫 Agent Eval。 | 先给动作，再引出评测名称。 |
| l05 | zh | 建议 | native_zh | ★ | 有点怪。「把模型、指令和工具放在一起测」没有说清楚三样东西怎么一起测。 | 咱们先把日历复制到测试账号里。让助手照你的要求，自己动手改一回。这样，它用的 AI 模型、收到的指令、用到的日历工具，就都测到了。 | 只在测试账号使用副本，无发送例外。 |
| l05 | en | 建议 | native_en | ★ | a bit off. “The model” is new. Anchor it in the assistant we already know. | Let’s use a copy of your calendar in a test account. We’ll test the whole assistant, including the AI model, the instructions it gets and the tools it uses. | 只在测试账号使用副本，无发送例外。 |
| l06 | en | 建议 | native_en | ★ | a bit off. “With the same length, guests, and everything else” forces length and people into one awkward list. | There’s just one project meeting. It should start at three and last just as long, with the same guests. Nothing else should change. We shouldn’t see a second meeting. | 保留同一场会及其他字段。 |
| l06 | zh | 记录 | native_zh | ★ | 自然。短句另起「也不能多出一场会」，能听出最后这条限制。 | 保留原句。 | 保留同一场会及其他字段。 |
| l07 | zh | 记录 | native_zh | ★ | 自然。「就算后来撤回了」很直白，指的是通知。 | 保留原句。 | 保留撤回仍算失败。 |
| l07 | en | 记录 | native_en | ★ | natural. The conditional spells out what counts as a failure. Pause at “that’s a fail.” | Compare the calendar before and after, then check the notification log. If a notification went out, that’s a fail, even if the agent recalled it. | 保留撤回仍算失败。 |
| l08 | en | 必改 | native_en | ★ | clearly off. “Go straight to its ID” leaves me wondering where the ID comes from and what the agent does with it. “A lookup” then names an action I haven’t heard described that way. | The agent could search for the meeting. Or maybe it already knows the meeting ID and can use that to make the change. If we require a search, we’d fail it for skipping a step it didn’t need. | 补先查列表导致正确路径被错判。 |
| l08 | zh | 建议 | native_zh | ★ | 有点怪。「打分时要是非得先查列表」一听像打分的人要查列表。 | 助手可以先查列表再改，也可以直接按会议编号改。要是咱们规定，助手必须先查列表才给分，那第二种明明改对了，也得算错。 | 补先查列表导致正确路径被错判。 |
| l09 | zh | 建议 | native_zh | ★ | 有点怪。「同一份日历副本重新开始」连读拗口，也可能听成接着上次改。 | 咱们模拟三次。每次开始前，都把日历恢复原样。三次，助手都说改好了。 | 模拟每轮复位，通知独立记录。 |
| l09 | en | 建议 | native_en | ★ | a bit off. “Here are three simulated runs, each starting ... Each time” sounds like a slide caption at a chapter change. “Imagine” keeps the example hypothetical. | Let’s imagine three tries. Each time, we start with a fresh copy of the same calendar. And every time, the agent says, “Done.” | 模拟每轮复位，通知独立记录。 |
| l10 | zh | 记录 | native_zh | ★ | 自然。分三口气念，数字顺序清楚，两个「时间改对了」让通知的差别更突出。 | 保留原句。 | 补第一次通知未发、英文三点。 |
| l10 | en | 记录 | native_en | ★ | natural. Three parallel beats make three different outcomes easy to remember. | First try, nothing changes. Second try, it moves the meeting but sends an alert. Third try, it moves the meeting without notifying anyone. | 补第一次通知未发、英文三点。 |
| l11 | zh | 记录 | native_zh | ★ | 自然。「三次全过」「就剩第三次」的轻重合适。 | 保留原句。 | 同一组回复都是已改好，判法已在上句限定。 |
| l11 | en | 记录 | native_en | ★ | natural. The switch from “all three” to “only the third” is easy to hear. | If we grade the replies, all three pass. Check the calendar and the notification log, and only the third one passes. | 同一组回复都是已改好，判法已在上句限定。 |
| l12 | zh | 建议 | native_zh | ★ | 有点怪。「这个分数」前面有两个可能的指代。 | 你看，成功过一次，跟次次都成功，差得可远了。光凭这三次模拟，也看不出助手上线以后能有多大把握。 | 限定模拟，不能推断线上表现。 |
| l12 | en | 建议 | native_en | ★ | a bit off. “In this simulation” repeats the setup and “a long way from” spends a breath on what we just saw. Keep the limit on what we can infer. | It got it right once. Can it do that every time? These are made-up examples, so we still don’t know how often a real agent would get it right. | 限定模拟，不能推断线上表现。 |
| l13 | zh | 建议 | native_zh | ★ | 有点怪。先抛生词，接着「模型扮演用户」没说它跟谁聊。「跟目标对不对得上」连着两个「对」难念。 | 那谁来查助手到底办成了没有？拿一项叫 τ-bench 的研究来说，研究人员让另一个 AI 扮成用户，跟助手对话。聊完，再查数据库，看该改的地方改对了没有。 | 保留研究作现实依据，恢复 τ-bench，补用户角色与过渡。 |
| l13 | en | 建议 | native_en | ★ | a bit off. The new chapter starts with a study name before I know what question it answers. “Compared the database” obscures the actual check on the records. | How do researchers check the result? In a test called Tau Bench, an AI model played the user. After each chat, the researchers checked whether the records in the database matched what they expected. | 保留研究作现实依据，恢复 τ-bench，补用户角色与过渡。 |
| l14 | en | 建议 | native_en | ★ | a bit off. After the study, “the second run” briefly sounds like a run of Tau Bench. Signal the return to our own example. | Back on our calendar, the second try looks fine until you check the log. A simple program can check both for us. | 明确回到自编日历，再查发送记录。 |
| l14 | zh | 记录 | native_zh | ★ | 自然。「第二次就蒙混过关了」点名具体哪次，能接上前面的模拟。 | 保留原句。 | 明确回到自编日历，再查发送记录。 |
| l15 | en | 必改 | native_en | ★ | clearly off. What explanation? We’ve only heard “Done.” A new grading question arrives with no setup, followed by a compressed checklist. | What if we want to know how clearly the agent explained what it did? We can ask people and an AI to rate the same replies. Where they disagree, we can make the rules clearer and try again. | 区分解释清晰度，拿同一批例子对照人工评分。 |
| l15 | zh | 建议 | native_zh | ★ | 有点怪。「解释」缺主语，「一起看看」听着像人和 AI 要商量着打分。 | 那助手把事情说清楚了没有，怎么打分？先请人给几段回复打分，再让 AI 照同样的标准打。要是分数不一样，咱们就看看差在哪儿，把标准改明白了再试。 | 区分解释清晰度，拿同一批例子对照人工评分。 |
| l16 | zh | 记录 | native_zh | ★ | 自然。听到「话说得再客气也抵不了」就明白为什么要单独记。 | 保留原句。 | 保留违规单列。 |
| l16 | en | 记录 | native_en | ★ | natural. “Sending one” points straight back to an unwanted notification. | An average score can hide trouble. Track unauthorized notifications separately, so a friendly reply can’t make up for sending one. | 保留违规单列。 |
| l17 | en | 建议 | native_en | ★ | a bit off. “Request and response” and “defaults” stack technical terms at the transition. Leaving a box blank can also sound different from never specifying an option. | So why did the agent send that alert on the second try? Look at what it asked the calendar to do and what came back. Our test calendar sends alerts unless you tell it otherwise. The agent never did. | 查助手发给日历的指令，说明模拟日历缺省行为。 |
| l17 | zh | 记录 | native_zh | ★ | 自然。「填了什么」「回了什么」成对，末句的「这一项」能听出是通知。 | 保留原句。 | 查助手发给日历的指令，说明模拟日历缺省行为。 |
| l18 | zh | 建议 | native_zh | ★ | 有点怪。「调用工具」偏技术，「关闭」得猜要关什么。 | 咱们先只改这一点。你说别通知，助手改会的时候，就得选“不发通知”。 | 指定本次静音操作。 |
| l18 | en | 建议 | native_en | ★ | a bit off. “Explicitly switch notifications off for this request” is heavy on the tongue. Name who tells the calendar to do it. | Let’s change just one thing. This time, the agent tells the calendar to turn alerts off for this update. | 指定本次静音操作。 |
| l19 | en | 建议 | native_en | ★ | a bit off. “Repeatedly under identical conditions” reads like a lab protocol. A direct question makes the opposite test easier to picture. | Let’s try each version a few times with the same setup. Then ask it to notify everyone. Does it still send alerts when we want it to? | 反向请求验证仍可正常发送。 |
| l19 | zh | 记录 | native_zh | ★ | 自然。让它通知所有人，能听出是故意把条件反过来。 | 保留原句。 | 反向请求验证仍可正常发送。 |
| l20 | en | 建议 | native_en | ★ | a bit off. “Tuning process” is unexplained. The repeated “tasks” hides why we save some for later. | Save a few tasks for later. Don’t use them while you’re working on the fix. Before you release it, see how it handles those new tasks. | 留题到最后，避免用来调试。 |
| l20 | zh | 记录 | native_zh | ★ | 自然。「它们」紧跟「几道题」，调试和验收的先后能听明白。 | 保留原句。 | 留题到最后，避免用来调试。 |
| l21 | zh | 建议 | native_zh | ★ | 很怪。「去掉隐私」书面，后半句四问连读，第三问起容易跟丢。 | 找一次助手办砸了的事，把记录里的姓名、电话这些删掉。先写清当时是什么情况，你让它干什么。再想想，做到哪一步才算成？上哪儿能查到？ | 拆分隐私处理与验收问题。 |
| l21 | en | 建议 | native_en | ★ | a bit off. The chapter opener ends with four unlike items in one breath. “Where you’d check” leaves the final thought hanging. | Think of a time your assistant got something wrong. Leave out anything private. What was happening? What did you ask for? Write down what should’ve happened and where you’d look to check. | 拆分隐私处理与验收问题。 |
| l22 | zh | 必改 | native_zh | ★ | 很怪。「再试试三点已经有约」句子没说完，「有约，按约定」同字连读，两种意思混在一起，听不出助手遇到冲突要问什么。 | 先挑个空着的时间，让助手把会挪过去。要是三点已经有别的安排呢？这道题咱们规定，助手得先问你还要不要挪。再试一次，特意叮嘱它，千万别把会取消了。 | 约定冲突先问，并补禁止取消的改期题。 |
| l22 | en | 必改 | native_en | ★ | clearly off. “A conflict” and “our rule” arrive as labels. Who should ask before doing what? The third test runs into the second. | Try moving a meeting to an open slot. Then try a time that’s taken. If three’s booked, we want the agent to ask before it moves anything. For a third test, add “Don’t cancel any meetings.” | 约定冲突先问，并补禁止取消的改期题。 |
| l23 | en | 建议 | native_en | ★ | a bit off. “Investigate a failure” and “rerun the practice set” sound like checklist headings when put back to back. | Write down how the old version did. Find out why it missed something, change one thing, then try the same practice tasks again. If you catch a new mistake, make that a test too. | 复测练习题，新错加题。 |
| l23 | zh | 记录 | native_zh | ★ | 自然。动作虽多，顺序清楚，「以后再犯就能抓住」跟上句有因果。 | 保留原句。「改一处」后短停。 | 复测练习题，新错加题。 |
| l24 | zh | 建议 | native_zh | ★ | 有点怪。「换成」后面是观众的要求还是讲解者在下指令，得听到后面才知道。 | 刚才改会，咱们查了日历和通知。要是你跟助手说，“帮我写封邮件，存成草稿，千万别发。”你会去哪儿查？先看看草稿写了什么，收件人填的是谁。别忘了再查查发送记录。 | 写清草稿、对象、日志，撤回规则前文已讲。 |
| l24 | en | 建议 | native_en | ★ | a bit off. The closing answer is a list of nouns. “Sending log” sounds awkward and the listener has to supply the decisive check, whether anything went out. | We checked the calendar and the log. What if you say, “Draft this email, but don’t send it”? Where would you look? I’d check the draft, see who it’s addressed to, then check the mail log to make sure nothing went out. | 写清草稿、对象、日志，撤回规则前文已讲。 |

本轮只汇总已审项。首轮为编辑、教学、事实、双语，后续两轮为中英口语。最终口播及画面结论以 lines_r3 本人勾选为准。
