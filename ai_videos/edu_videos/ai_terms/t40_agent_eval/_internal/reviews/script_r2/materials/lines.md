# 讲稿（中英对照）

### s1 它说改好了（冷开场）
| 句号 | 中文 | English |
|---|---|---|
| l01 | 你跟 AI 助手说，帮我把周五下午两点的项目会挪到三点，别通知任何人。它回你，改好了。 | You tell your AI assistant, “Move Friday’s project meeting from two to three in the afternoon. Don’t notify anyone.” It says, “Done.” |
| l02 | 可你打开日历一看，周五那场会，还是下午两点。 | You open your calendar. Friday’s meeting is still at two. |
| l03 | 能自己决定下一步做什么，还能用日历这样的工具帮你办事，这种 AI 助手叫智能体，英文叫 Agent。 | An AI assistant that can decide what to do next and use tools like your calendar is called an agent. |
| l04 | 怎么知道它靠不靠谱？这就要做智能体评测，英文叫 Agent Eval。就像验收工作，先定标准，让它做几遍，每次都拿证据核对。 | How do you check its work? That’s where an agent eval comes in. Decide what counts as success, run the task several times, and check the evidence. |

### s2 怎样才算改对了（章节 problem）
| 句号 | 中文 | English |
|---|---|---|
| l05 | 咱们在测试账号里复制一份日历，把模型、指令和工具放在一起测。 | Let’s copy the calendar into a test account. We’ll test the model, its instructions and its tools together. |
| l06 | 这道题，得把原来那场会挪到三点开始，时长、参会人这些都照旧。也不能多出一场会。 | There’s one project meeting. That same meeting should now start at three, with the same length, guests, and everything else. No extra meeting. |
| l07 | 把改动前后的日历一对，再查通知的发送记录。只要发出去过，就算后来撤回了，也得判失败。 | Compare the calendar before and after, then check the notification log. If a notification went out, that’s a fail, even if the agent recalled it. |
| l08 | 先查列表再改，或者直接按会议编号改，都行。打分时要是非得先查列表，就会把第二种做法判错。 | The agent can look up the meeting or go straight to its ID. If your test insists on a lookup first, it’ll reject a valid solution. |

### s3 三次都说改好了（章节 experiment）
| 句号 | 中文 | English |
|---|---|---|
| l09 | 咱们模拟三次，每次都从同一份日历副本重新开始。三次，助手都说改好了。 | Here are three simulated runs, each starting with a fresh copy of the same calendar. Each time the agent says “Done.” |
| l10 | 第一次，日历没动。第二次，时间改对了，通知也发出去了。第三次，时间改对了，通知一条没发。 | First try, nothing changes. Second try, it moves the meeting but sends an alert. Third try, it moves the meeting without notifying anyone. |
| l11 | 只看回复，三次全过。真去查日历和发送记录，就剩第三次能过了。 | If we grade the replies, all three pass. Check the calendar and the notification log, and only the third one passes. |
| l12 | 在这组模拟里，成功过一次，跟每次都成功，差得可远了。也不能拿这个分数去猜上线后的成功率。 | In this simulation, passing once is a long way from passing every time. These examples can’t tell us how often a real agent would succeed. |

### s4 谁来打分（章节 lens）
| 句号 | 中文 | English |
|---|---|---|
| l13 | 有一项研究叫 τ-bench。研究人员让模型扮演用户。对话结束后，再看数据库里的结果跟目标对不对得上。 | In a study called τ-bench, a language model played the user. After each conversation, researchers compared the database with the expected result. |
| l14 | 回到咱们这道题，光看最后的日历，第二次就蒙混过关了。像时间对不对、通知发没发，都可以交给程序查。 | Check just the calendar and the second run slips through. A simple program can check both the calendar and the log. |
| l15 | 那解释得清不清楚呢？先请人给几个例子打分，再让 AI 按同样的标准打。两边意见不一样，就一起看看分歧在哪儿，改完标准再试。 | How clear was the explanation? Have people and an AI grader score the same examples. Review disagreements, refine the criteria and try again. |
| l16 | 有些错，算个平均分就看不出来了。比如擅自发通知，得单独记一笔，话说得再客气也抵不了。 | An average score can hide trouble. Track unauthorized notifications separately, so a friendly reply can’t make up for sending one. |

### s5 通知怎么发出去了（章节 real）
| 句号 | 中文 | English |
|---|---|---|
| l17 | 第二次为什么发了通知？咱们看看助手填了什么，工具又回了什么。原来这个模拟工具默认发通知，助手没填这一项。 | Why did the second run send an alert? Check the tool request and response. Our simulated tool defaults to sending alerts. The agent left that setting blank. |
| l18 | 那咱们先只改这一处，用户说别通知，助手调用工具时就明确选“关闭”。 | Let’s change just one thing. Have the agent explicitly switch notifications off for this request. |
| l19 | 新旧两版在同样的条件下各试几遍。再加一道题，要求通知所有参会人，看看它会不会一律关掉通知。 | Run both versions repeatedly under identical conditions. Then try “Please notify everyone,” so we’ll catch a fix that just silences every update. |
| l20 | 还得留几道题，调试时先别用。最后用它们验收，看看换了新题还管不管用，再决定要不要更新。 | Keep some tasks out of the tuning process. Use them at the end to check whether the fix works on fresh tasks before you roll it out. |

### s6 给自己的助手出道题（章节 fix）
| 句号 | 中文 | English |
|---|---|---|
| l21 | 今天就找一条助手办砸了的记录，去掉隐私，写下当时什么情况、你提了什么要求、怎样算办成、去哪儿查证。 | Take one real mistake your assistant made and remove any private details. Write down the starting situation, the request, what success looks like, and where you’d check. |
| l22 | 先试试正常改时间，再试试三点已经有约，按约定，助手得先问你。再出一道题，明说不许取消会议。 | Try a routine change, then a conflict. If three is booked, our rule says to ask first. Add a request that forbids cancellations. |
| l23 | 先记下旧版的表现，查清原因，改一处，再把练习题全测一遍。碰到新错就加道题，以后再犯就能抓住。 | Record how the old version does. Investigate a failure, change one thing and rerun the practice set. Turn new mistakes into tests so you’ll catch them next time. |
| l24 | 改会议时间，咱们查了日历和通知。换成只写邮件草稿，千万别发，你会查哪儿？看看草稿内容和收件人，再查发送记录。 | We checked the calendar and the log. Now try “Draft this email, but don’t send it.” What would you check? The draft, the recipient and the sending log. |
