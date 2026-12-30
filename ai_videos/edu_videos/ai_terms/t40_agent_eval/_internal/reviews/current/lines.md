
### s1 它说改好了（冷开场）
| 句号 | 中文 | English |
|---|---|---|
| l01 | 你跟 AI 助手说，帮我把周五下午两点的项目会挪到三点，别通知任何人。它回你，改好了。 | You ask your AI, “Move Friday’s two p.m. project meeting to three. Don’t notify anyone.” It says, “Done.” |
| l02 | 可你打开日历一看，周五那场会，还是下午两点。 | You open your calendar. Friday’s meeting is still at two. |
| l03 | 这个 AI 助手能自己决定下一步做什么，还能用日历工具帮你改时间。这样的助手叫智能体。 | This kind of assistant can figure out what to do next and use your calendar to do it. That’s an AI agent. |
| l04 | 怎么知道它靠不靠谱？咱们先说好，怎样算改对了。让它试几次，每次都查一查，做到了没有。这就叫智能体评测，英文叫 Agent Eval。 | How do you know it actually did the job? Decide what counts as success. Give it a few tries and check what changed each time. That test is an agent eval. |

### s2 怎样才算改对了（章节 problem）
| 句号 | 中文 | English |
|---|---|---|
| l05 | 先把日历复制到测试账号里。让助手动手改一回，它用的模型、收到的指令、用到的工具，就都测到了。 | Let’s copy the calendar into a test account. Now we can test the whole assistant, including its AI model, instructions and tools. |
| l06 | 这道题，得把原来那场会挪到三点开始，时长、参会人这些都照旧。也不能多出一场会。 | There’s just one project meeting. It should start at three and last just as long, with the same guests. Nothing else should change. We shouldn’t see a second meeting. |
| l07 | 把改动前后的日历一对，再查通知的发送记录。只要发出去过，就算后来撤回了，也得判失败。 | Compare the calendar before and after, then check the notification log. If a notification went out, that’s a fail, even if the agent recalled it. |
| l08 | 助手可以先查列表再改，也可以直接按会议编号改。要是规定它必须先查列表才给分，第二种明明改对了，也得算错。 | The agent could search for the meeting. If it already knows the meeting ID, it can use that to make the change. If we insist on a search, we’d mark that second approach wrong even though it works. |

### s3 三次都说改好了（章节 experiment）
| 句号 | 中文 | English |
|---|---|---|
| l09 | 咱们模拟三次。每次都把测试日历恢复原样，单独记下有没有发通知。三次，助手都说改好了。 | Imagine three tries. We reset the calendar and start a new notification log each time. Every time, the agent says, “Done.” |
| l10 | 第一次，日历没动，也没发通知。第二次，时间改对了，通知也发出去了。第三次，时间改对了，通知一条没发。 | First try, nothing changes. No alerts. Second try, it moves the meeting to three but sends an alert. Third try, the meeting moves to three and no alert goes out. |
| l11 | 只看回复，三次全过。真去查日历和发送记录，就剩第三次能过了。 | If we grade the replies, all three pass. Check the calendar and the notification log, and only the third one passes. |
| l12 | 你看，成功过一次，跟次次都成功，差得可远了。光凭这三次模拟，也看不出助手上线以后能有多大把握。 | It got it right once. Can it do that every time? These are made-up examples, so we still don’t know how often a real agent would get it right. |

### s4 谁来打分（章节 lens）
| 句号 | 中文 | English |
|---|---|---|
| l13 | 研究人员怎么查呢？在一项叫 τ-bench 的测试里，他们让另一个 AI 扮成顾客，跟助手对话。聊完，再查数据库，看结果跟预期对不对得上。 | How do researchers check? In a test called τ-bench, an AI played the customer. After each chat, researchers checked whether the database records matched what they expected. |
| l14 | 回到咱们这道题，光看最后的日历，第二次就蒙混过关了。像时间对不对、通知发没发，都可以交给程序查。 | Back on our calendar, the second try looks fine until you check the log. A simple program can check both for us. |
| l15 | 要是还想知道，助手把事情解释清楚了没有呢？先请人给几段回复打分，再让 AI 照同样的标准打。要是分数不一样，就看看差在哪儿，把标准改明白了再试。 | What if we also want to know how clearly the agent explained what it did? People and an AI can rate the same replies. Where they disagree, clarify the rules and try again. |
| l16 | 有些错，算个平均分就看不出来了。比如擅自发通知，得单独记一笔，话说得再客气也抵不了。 | An average score can hide trouble. Count unwanted alerts separately so a friendly reply can’t make up for sending one. |

### s5 通知怎么发出去了（章节 real）
| 句号 | 中文 | English |
|---|---|---|
| l17 | 第二次怎么发了通知？看看助手给日历下的指令，根本没说要不要发。这个模拟日历有个特点，你不特意关掉通知，它就会自动发出去。 | Why did that alert go out on the second try? Look at what the agent asked the calendar to do. Our test calendar sends alerts unless you switch them off. The agent never told it to turn them off. |
| l18 | 咱们先只改这一点。你说别通知，助手改会的时候，就得选“不发通知”。 | Let’s change just one thing. This time, the agent tells the calendar to turn alerts off for this update. |
| l19 | 新旧两版在同样的条件下各试几遍。再加一道题，要求通知所有参会人，看看它会不会一律关掉通知。 | Let’s try each version a few times with the same setup. Then ask it to notify everyone. Does it still send alerts when we want it to? |
| l20 | 还得留几道题，调试时先别用。最后用它们验收，看看换了新题还管不管用，再决定要不要更新。 | Save a few tasks for later. Don’t use them while you’re working on the fix. Before you release it, see how it handles those new tasks. |

### s6 给自己的助手出道题（章节 fix）
| 句号 | 中文 | English |
|---|---|---|
| l21 | 你也来出道题。找一次助手办砸了的事，删掉姓名、电话这些隐私。写清当时的情况，你让它干什么。再想想，怎样算办成？去哪儿查证？ | Think of a time your assistant got something wrong. Leave out anything private. What was happening? What did you ask for? Write down what should’ve happened and where you’d look to check. |
| l22 | 先让它把会挪到空着的时段。要是三点有别的安排呢？这道题，咱们要求它先问你还挪不挪。再试一次，叮嘱它挪时间的时候别取消任何会议。 | For the calendar, try moving the meeting to an open slot. What if three’s already taken? We want the agent to ask before moving anything. Next, ask it to reschedule without cancelling any meetings. |
| l23 | 先记下旧版的表现，查清原因，改一处，再把练习题全测一遍。碰到新错就加道题，以后再犯就能抓住。 | Write down how the old version did. Find out why it missed something, change one thing, then try the same practice tasks again. If you catch a new mistake, make that a test too. |
| l24 | 刚才咱们查了日历和通知。要是你说，帮我写封邮件，存成草稿，千万别发。你会去哪儿查？先看草稿写了什么，收件人是谁。再查发送记录，确认没发出去。 | We checked the calendar and the log. What about “Draft this email, but don’t send it”? Where would you look? Check the draft and the recipient. Then check the mail log to make sure nothing went out. |
