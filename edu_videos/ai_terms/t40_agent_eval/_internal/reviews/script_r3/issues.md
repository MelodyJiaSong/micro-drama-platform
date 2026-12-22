# 审稿汇总：script_r3

必改 2 · 存疑 0 · 建议 5 · 记录 41；「多人」= 两个以上角色指到同一句。处理结论写在最后一列（改 / 不改＋理由）。

| 句号 | 语言 | 级别 | 角色 | 多人 | 问题 | 建议改法 | 处理 |
|---|---|---|---|---|---|---|---|
| l01 | zh | 记录 | native_zh | ★ | 自然。像当面给助手交代改会的事，起止时间听得清。 | 保留原句，「它回你」前换气。 | 任务约束与助手承诺保留，英文明确例会原定时间。 |
| l01 | en | 记录 | native_en | ★ | natural. The old start time precedes the meeting name. I hear two distinct times. | You ask your AI, “Move Friday’s two p.m. project meeting to three. Don’t notify anyone.” It says, “Done.” | 任务约束与助手承诺保留，英文明确例会原定时间。 |
| l02 | zh | 记录 | native_zh | ★ | 自然。「还是下午两点」能马上让人意识到没改成。 | 保留原句。 | 只用日历证据，删除人走光的歧义。 |
| l02 | en | 记录 | native_en | ★ | natural. The second sentence lands cleanly on “two.” | You open your calendar. Friday’s meeting is still at two. | 只用日历证据，删除人走光的歧义。 |
| l03 | zh | 记录 | native_zh | ★ | 自然。主语开头就出现，两种能力用「还能」衔接，一口气说得完。 | 保留原句。 | 补自主决策，短句引出术语。 |
| l03 | en | 记录 | native_en | ★ | natural. The term gets its own short sentence after the example. | This kind of assistant can figure out what to do next and use your calendar to do it. That’s an AI agent. | 补自主决策，短句引出术语。 |
| l04 | zh | 记录 | native_zh | ★ | 自然。问题接做法，再给术语，几处停顿足够换气。 | 保留原句。 | 先给动作，再引出评测名称。 |
| l04 | en | 记录 | native_en | ★ | natural. “Test” immediately gives “eval” a familiar meaning. | How do you know it actually did the job? Decide what counts as success. Give it a few tries and check what changed each time. That test is an agent eval. | 先给动作，再引出评测名称。 |
| l05 | zh | 记录 | native_zh | ★ | 自然。「让助手动手改一回」之后再分说测到了什么，三项各自有动词。 | 保留原句，「改一回」后短停。 | 只在测试账号使用副本，无发送例外。 |
| l05 | en | 记录 | native_en | ★ | natural. The three items belong to an assistant we know. | Let’s copy the calendar into a test account. Now we can test the whole assistant, including its AI model, instructions and tools. | 只在测试账号使用副本，无发送例外。 |
| l06 | zh | 记录 | native_zh | ★ | 自然。「原来那场」与「也不能多出一场」前后照应。 | 保留原句。 | 保留同一场会及其他字段。 |
| l06 | en | 记录 | native_en | ★ | natural. “Just as long” and “same guests” are easy to track. | There’s just one project meeting. It should start at three and last just as long, with the same guests. Nothing else should change. We shouldn’t see a second meeting. | 保留同一场会及其他字段。 |
| l07 | zh | 记录 | native_zh | ★ | 自然。撤回也算失败，说得明白。 | 保留原句。 | 保留撤回仍算失败。 |
| l07 | en | 记录 | native_en | ★ | natural. “Even if” makes the recall condition clear. | Compare the calendar before and after, then check the notification log. If a notification went out, that’s a fail, even if the agent recalled it. | 保留撤回仍算失败。 |
| l08 | en | 建议 | native_en | ★ | a bit off. The ID example works. Only “Require a search and you’d fail a perfectly good solution” sounds stilted. I’d say we marked it wrong. | The agent could search for the meeting. If it already knows the meeting ID, it can use that to make the change. If we insist on a search, we’d mark that second approach wrong even though it works. | 补先查列表导致正确路径被错判。 |
| l08 | zh | 记录 | native_zh | ★ | 自然。「助手可以」交代了谁去查列表，两种办法听得出差别。 | 保留原句。 | 补先查列表导致正确路径被错判。 |
| l09 | zh | 记录 | native_zh | ★ | 自然。「恢复原样」让人能想象三次开始前怎么准备。 | 保留原句。 | 模拟每轮复位，通知独立记录。 |
| l09 | en | 记录 | native_en | ★ | natural. “Imagine” signals an illustration, and “every time” puts stress on the answer. | Imagine three tries. We reset the calendar and start a new notification log each time. Every time, the agent says, “Done.” | 模拟每轮复位，通知独立记录。 |
| l10 | en | 建议 | native_en | ★ | a bit off. The two instances of “it” in “it moves it” change referent in three words. Give the meeting the stress in the last beat. | First try, nothing changes. No alerts. Second try, it moves the meeting to three but sends an alert. Third try, the meeting moves to three and no alert goes out. | 补第一次通知未发、英文三点。 |
| l10 | zh | 记录 | native_zh | ★ | 自然。每次都说清日历和通知，短句结构一致，适合三口气。 | 保留原句。 | 补第一次通知未发、英文三点。 |
| l11 | zh | 记录 | native_zh | ★ | 自然。「三次全过」「就剩第三次」数字不会混。 | 保留原句。 | 同一组回复都是已改好，判法已在上句限定。 |
| l11 | en | 记录 | native_en | ★ | natural. “All three” and “only the third” make good contrasting stresses. | If we grade the replies, all three pass. Check the calendar and the notification log, and only the third one passes. | 同一组回复都是已改好，判法已在上句限定。 |
| l12 | zh | 记录 | native_zh | ★ | 自然。「光凭这三次模拟」直接指出证据范围。 | 保留原句。 | 限定模拟，不能推断线上表现。 |
| l12 | en | 记录 | native_en | ★ | natural. One short question leads into a clear caution. | It got it right once. Can it do that every time? These are made-up examples, so we still don’t know how often a real agent would get it right. | 限定模拟，不能推断线上表现。 |
| l13 | zh | 记录 | native_zh | ★ | 自然。先提问题再给名字，顾客和助手角色清楚。「对不对得上」快速连读略挤。 | 聊完，再查数据库，看看结果跟预期一样吗？ | 保留研究作现实依据，恢复 τ-bench，补用户角色与过渡。 |
| l13 | en | 记录 | native_en | ★ | natural. The question sets up a specific check. Say τ-bench as “Tau Bench.” | How do researchers check? In a test called τ-bench, an AI played the customer. After each chat, researchers checked whether the database records matched what they expected. | 保留研究作现实依据，恢复 τ-bench，补用户角色与过渡。 |
| l14 | zh | 记录 | native_zh | ★ | 自然。「蒙混过关」把前面的第二次模拟带回来了。 | 保留原句。 | 明确回到自编日历，再查发送记录。 |
| l14 | en | 记录 | native_en | ★ | natural. “Back on our calendar” makes both checks easy to identify. | Back on our calendar, the second try looks fine until you check the log. A simple program can check both for us. | 明确回到自编日历，再查发送记录。 |
| l15 | zh | 建议 | native_zh | ★ | 有点怪。「分数不一样，就找出分歧」两个「分」接得近，后半句像工作指示。 | 那助手把事情说清楚没有，怎么评？先请人给几段回复打分，再让 AI 照同样的标准打。要是分数不一样，就看看差在哪儿，把标准改明白了再试。 | 区分解释清晰度，拿同一批例子对照人工评分。 |
| l15 | en | 记录 | native_en | ★ | natural. “What if” signals a new question about an explanation. | What if we also want to know how clearly the agent explained what it did? People and an AI can rate the same replies. Where they disagree, clarify the rules and try again. | 区分解释清晰度，拿同一批例子对照人工评分。 |
| l16 | en | 建议 | native_en | ★ | a bit off. “Track unauthorized notifications separately” is quite formal for a narrator who just asked me to imagine three tries. “Count unwanted alerts” is easier to say. | An average score can hide trouble. Count unwanted alerts separately so a friendly reply can’t make up for sending one. | 保留违规单列。 |
| l16 | zh | 记录 | native_zh | ★ | 自然。「话说得再客气也抵不了」有聊天的口气。 | 保留原句。 | 保留违规单列。 |
| l17 | zh | 必改 | native_zh | ★ | 有点怪且有误导风险。「没选通知开关」像是没勾选通知，听众会以为已经关了。下句又容易听成日历本身开着，因果关系不清。 | 第二次怎么发了通知？一查记录，助手根本没说要不要发。咱们用的这个模拟日历，你不特意关掉通知，它就会自动发出去。 | 查助手发给日历的指令，说明模拟日历缺省行为。 |
| l17 | en | 必改 | native_en | ★ | a bit off. “The record” could easily mean the notification log. That tells me an alert went out. To know why, I need to check what the agent asked the calendar to do. This chapter opener needs that distinction. | Why did that alert go out on the second try? Look at what the agent asked the calendar to do. Our test calendar sends alerts unless you switch them off. The agent never told it to turn them off. | 查助手发给日历的指令，说明模拟日历缺省行为。 |
| l18 | zh | 记录 | native_zh | ★ | 自然。「选不发通知」听得出具体动作。 | 保留原句。 | 指定本次静音操作。 |
| l18 | en | 记录 | native_en | ★ | natural. The sentence identifies the agent, the calendar and the update. | Let’s change just one thing. This time, the agent tells the calendar to turn alerts off for this update. | 指定本次静音操作。 |
| l19 | zh | 记录 | native_zh | ★ | 自然。故意要求通知所有人，听者容易明白在查什么。 | 保留原句。 | 反向请求验证仍可正常发送。 |
| l19 | en | 记录 | native_en | ★ | natural. The final question explains the point of testing the opposite request. | Let’s try each version a few times with the same setup. Then ask it to notify everyone. Does it still send alerts when we want it to? | 反向请求验证仍可正常发送。 |
| l20 | zh | 记录 | native_zh | ★ | 自然。「它们」能顺着前句找到「几道题」，调试和验收顺序清楚。 | 保留原句。 | 留题到最后，避免用来调试。 |
| l20 | en | 记录 | native_en | ★ | natural. The timing of the last test comes through in everyday language. | Save a few tasks for later. Don’t use them while you’re working on the fix. Before you release it, see how it handles those new tasks. | 留题到最后，避免用来调试。 |
| l21 | zh | 记录 | native_zh | ★ | 自然。姓名、电话是实际例子，最后两个短问可以分别停顿。 | 保留原句。 | 拆分隐私处理与验收问题。 |
| l21 | en | 记录 | native_en | ★ | natural. Two short questions give listeners room to think. | Think of a time your assistant got something wrong. Leave out anything private. What was happening? What did you ask for? Write down what should’ve happened and where you’d look to check. | 拆分隐私处理与验收问题。 |
| l22 | en | 建议 | native_en | ★ | a bit off. After imagining my own mistake, it takes a moment to realize we’re back to scheduling. Name the meeting in the first sentence. | For the calendar, try moving the meeting to an open slot. What if three’s already taken? We want the agent to ask before moving anything. Next, ask it to reschedule without cancelling any meetings. | 约定冲突先问，并补禁止取消的改期题。 |
| l22 | zh | 记录 | native_zh | ★ | 自然。「还挪不挪」问得明确。末句「改时间时」连着两个「时」，略绕口。 | 再试一次，叮嘱它挪时间的时候别取消任何会议。 | 约定冲突先问，并补禁止取消的改期题。 |
| l23 | zh | 记录 | native_zh | ★ | 自然。动作虽多，次序和对象都清楚。 | 保留原句，「改一处」后换气。 | 复测练习题，新错加题。 |
| l23 | en | 记录 | native_en | ★ | natural. Take a breath after “did” and another after “again.” | Write down how the old version did. Find out why it missed something, change one thing, then try the same practice tasks again. If you catch a new mistake, make that a test too. | 复测练习题，新错加题。 |
| l24 | zh | 记录 | native_zh | ★ | 自然。「要是你说」能听出谁在发指令。「你会去哪儿查」要留出思考时间。 | 保留原句，问后停一拍。 | 写清草稿、对象、日志，撤回规则前文已讲。 |
| l24 | en | 记录 | native_en | ★ | natural. The last sentence tells me exactly what to verify. | We checked the calendar and the log. What about “Draft this email, but don’t send it”? Where would you look? Check the draft and the recipient. Then check the mail log to make sure nothing went out. | 写清草稿、对象、日志，撤回规则前文已讲。 |

本轮只汇总已审项。首轮为编辑、教学、事实、双语，后续两轮为中英口语。最终口播及画面结论以 lines_r3 本人勾选为准。
