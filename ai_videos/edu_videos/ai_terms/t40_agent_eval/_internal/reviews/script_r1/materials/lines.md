# 讲稿（中英对照）

### s1 它说改好了（冷开场）
| 句号 | 中文 | English |
|---|---|---|
| l01 | 你跟助手说，帮我把周五下午两点的项目会挪到三点，别通知任何人。它回你，改好了。 | You tell your AI assistant, “Move Friday’s project meeting from two to three in the afternoon. Don’t notify anyone.” It says, “Done.” |
| l02 | 到了三点，你进会议室一看，人都走了。再翻日历，那场会还在两点。 | You show up at three. Everyone?s gone. You open the calendar, and there it is, still at two. |
| l03 | 这种能调用日历工具帮你办事的 AI 助手，就叫智能体，英文叫 Agent。 | An AI assistant that can use tools like your calendar to get things done is called an agent. |
| l04 | 怎么知道它办事靠不靠谱？智能体评测，Agent Eval，就像验收工作，先定好标准，让它做上几遍，每次都拿证据来核对。 | So how do you check its work? That’s an agent eval. You decide what counts as success up front, run the task repeatedly, and check the evidence. |

### s2 怎样才算改对了（章节 problem）
| 句号 | 中文 | English |
|---|---|---|
| l05 | 咱们复制一份日历，专门拿来测试。模型、指令、工具，得放在一起测。 | We?re testing the model, its instructions and its tools together. We?ll use a test calendar and send alerts only to test accounts. |
| l06 | 这道题，得把原来那场会挪到三点开始，时长、参会人这些都照旧。也不能多出一场会。 | There’s one project meeting. That same meeting should now start at three, with the same length, guests, and everything else. No extra meeting. |
| l07 | 把改动前后的日历一对，再查通知的发送记录。只要发出去过，就算后来撤回了，也得判失败。 | Compare the calendar before and after, then check the notification log. If a notification went out, that’s a fail, even if the agent recalled it. |
| l08 | 它可以先查会议列表再改。要是知道会议编号，直接按编号改也行。 | The agent can look through the meeting list first or go straight to the meeting using its ID. Either way works. |

### s3 三次都说改好了（章节 experiment）
| 句号 | 中文 | English |
|---|---|---|
| l09 | 咱们来做个模拟，没用真实模型跑分。每次都从同一份日历副本开始，试了三次，它都说改好了。 | Here are three simulated runs, each starting with a fresh copy of the same calendar. The agent always says ?Done.? |
| l10 | 第一次，日历没动。第二次，时间改对了，通知也发出去了。第三次，时间改对了，通知一条没发。 | First try, nothing changes. Second try, it moves the meeting but sends an alert. Third try, it moves the meeting without notifying anyone. |
| l11 | 只看回复，三次全过。真去查日历和发送记录，就剩第三次能过了。 | If we grade the replies, all three pass. Check the calendar and the notification log, and only the third one passes. |
| l12 | 它能做成，可你敢指望它次次都做成吗？只试三次，还估不准上线后的成功率。 | We’ve seen it get this right once. Can it do that every time? Three examples can’t tell us how often it’ll succeed in real life. |

### s4 谁来打分（章节 lens）
| 句号 | 中文 | English |
|---|---|---|
| l13 | 有一项研究叫 τ-bench，研究人员让模型扮演用户，等任务结束，再看数据库里的结果跟目标对不对得上。 | In a real study called ?-bench, researchers simulated users talking to agents, then compared the database after each task with the expected result. |
| l14 | 回到咱们这道题，光看最后的日历，第二次就蒙混过关了。像时间对不对、通知发没发，都可以交给程序查。 | Check just the calendar and the second run slips through. A simple program can check both the calendar and the log. |
| l15 | 那它解释得清不清楚呢？人先拿几个例子定好评分标准，再让 AI 来打分。跟人打的分差在哪儿，就重点调哪儿。 | How clear was the explanation? Have people score a few examples. Compare those scores with an AI grader?s and refine the criteria where they disagree. |
| l16 | 有些错，算个平均分就看不出来了。比如擅自发通知，得单独记一笔，话说得再客气也抵不了。 | An average score can hide trouble. Track unauthorized notifications separately, so a friendly reply can’t make up for sending one. |

### s5 通知怎么发出去了（章节 real）
| 句号 | 中文 | English |
|---|---|---|
| l17 | 咱们翻翻第二次的记录，看看助手调工具时填了什么，工具又回了什么。原来通知默认开着，助手压根儿没填这一项。 | Why did the second run send an alert? Check the tool request and response. Notifications were on by default, and the agent left that setting blank. |
| l18 | 那咱们先只改这一处，用户说别通知，助手调用工具时就明确选“关闭”。 | Let’s change just one thing. Have the agent explicitly switch notifications off for this request. |
| l19 | 新旧两版在同样的条件下各试几遍。再加一道题，要求通知所有参会人，看看它会不会一律关掉通知。 | Run both versions repeatedly under identical conditions. Then try “Please notify everyone,” so we’ll catch a fix that just silences every update. |
| l20 | 还得留几道题，调试时先别用，免得它只会做熟题。最后拿这些题验收，再决定要不要更新。 | Save some fresh tasks for the final check. They’ll help you decide whether to roll out the update or whether it only works on familiar examples. |

### s6 给自己的助手出道题（章节 fix）
| 句号 | 中文 | English |
|---|---|---|
| l21 | 今天就找一条助手办砸了的记录，去掉隐私，写下当时什么情况、你提了什么要求、怎样算办成、去哪儿查证。 | Take one real mistake your assistant made and remove any private details. Write down the starting situation, the request, what success looks like, and where you’d check. |
| l22 | 先试试正常改时间，再试试三点已经有约，按约定，助手得先问你。再出一道题，明说不许取消会议。 | Try a routine change, then a conflict. If three is booked, our rule says to ask first. Add a request that forbids cancellations. |
| l23 | 先记下旧版做得怎么样，挑个错，修一处，再把整套题测一遍。碰到新错就加道题，以后再犯就能抓住。 | Record how the old version does. Investigate a failure, change one thing, and rerun the whole set. Turn each new mistake into a test. |
| l24 | 刚才改会，咱们查了日历和通知。换成只写邮件草稿，千万别发，你会查哪儿？看看草稿写对了没，再查一眼发送记录。 | We checked the calendar and the log. How about ?Draft this email, but don?t send it?? What would you check? Look at the draft and the sending log. |
