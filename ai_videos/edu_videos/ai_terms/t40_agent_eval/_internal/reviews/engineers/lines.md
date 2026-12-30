
### s1 请求成功，任务失败（冷开场）
| 句号 | 中文 | English |
|---|---|---|
| l01 | 日历接口返回成功，数据库里的时间也改对了。可这次测试，还是没过。 | The calendar API returned success. The database shows the right time. And yet our test failed. |
| l02 | 你让助手把周五的项目会从两点挪到三点，还特意说了别通知任何人。现在，所有人的手机都响了。 | You asked your assistant to move Friday’s project meeting from two to three without notifying anyone. Now everyone’s phone is buzzing. |
| l03 | 这个 AI 助手能自己选接口、填参数。咱们叫它智能体。你要是只测接口本身，怎么知道助手会不会选错？ | This AI assistant picks tools and fills in arguments. That makes it an agent. Testing the API alone won’t tell you what it chooses. |
| l04 | 那怎么测？先写清怎样算完成。让助手在测试环境里把同一件事做几次，每次都按这些条件检查。这就是智能体评测，英文叫 Agent Eval。 | How do we test the agent? First we agree on what counts as success. Then we give it the same task a few times in a test environment and judge each run by the same rules. That’s an agent eval. |

### s2 把需求写成断言（章节 problem）
| 句号 | 中文 | English |
|---|---|---|
| l05 | 先搭个假的日历服务，通知只写进测试日志。每次开跑前，都恢复同一份日历，清空这次用的日志。 | Let’s use a fake calendar. It only logs alerts. Before each run, restore the same calendar and start with an empty log. |
| l06 | 先看日历对不对。咱们把原来的日历复制一份，在副本里只把编号是十七的那场会挪到三点。助手跑完，整份日历都得跟副本一样。多一场也算错。 | What should the calendar look like? Copy the original and move meeting seventeen to three in that copy. The agent’s final calendar must match it. Even one extra meeting fails. |
| l07 | 再看有没有发通知。这次的发送日志得是空的。咱们的日志只能加，不能删。就算发完又撤回，也能查到。 | And did it send any alerts? This run’s send log must be empty. We only add entries, so even a retracted alert would leave a record. |
| l08 | 助手已经知道会议编号了。它可以直接改，也可以先查列表再改。要是非得先查列表才给分，直接改对的那次就判错了。 | The agent already has the meeting ID. It can update the meeting directly or look it up first. If we insist on that lookup, we’ll mark a perfectly good solution wrong. |

### s3 同一批记录，三种分数（章节 experiment）
| 句号 | 中文 | English |
|---|---|---|
| l09 | 咱们先测测打分程序。编三条模拟记录，三次助手都说改好了。 | Can our grader tell the difference? Let’s simulate three runs where the agent always says “Done.” |
| l10 | 第一次，日历没动，也没发通知。第二次，时间改对了，通知也发出去了。第三次，时间改对了，通知一条没发。 | First run, the meeting stays at two. No alerts. Second run, it moves to three, but alerts go out. Third run, it moves to three with no alerts. |
| l11 | 只看回复，三次都过。核对日历，剩两次。再查发送记录，就只有第三次通过。 | Check the replies alone and all three pass. Check the calendar and two pass. Add the send log and only the third run passes. |
| l12 | 记录没变，变的是打分规则。真要看助手稳不稳，同一道题得让它自己多跑几次。 | Same records, different grading rules. To measure reliability, have the real agent try the same task repeatedly. |

### s4 核对结果，追查原因（章节 lens）
| 句号 | 中文 | English |
|---|---|---|
| l13 | 那每跑完一次，怎么判断它做对了没？拿一个叫 τ-bench 的测试来说，另一个 AI 扮演顾客。聊完后，有一项检查就是看数据库里的结果跟预期是否一致。 | What do you check after each run? In a test called τ-bench, another AI plays the customer. After the chat, one check compares the database with the expected result. |
| l14 | 回到咱们的日历。第二次为什么发了通知？把用户请求、工具调用和返回结果串起来，就是执行轨迹，英文叫 Trace。 | Back to the calendar. Why did the second run send alerts? Link the user’s request, the tool call and its result. That record is called a trace. |
| l15 | 看接口收到的参数，只有会议编号和新时间。通知开关没传。咱们的模拟接口就按默认值，发了通知。 | The API got a meeting ID and a new time. The notification setting was missing. Our fake API sends alerts by default. |
| l16 | 要是助手明明把通知开关关了，通知还是发出去了呢？先拿同样的参数单独测测这个工具。别一看到失败就去改提示词。 | What if the agent explicitly turned alerts off and one still went out? Test the tool in isolation with those same arguments before you touch the prompt. |

### s5 修好了吗（章节 real）
| 句号 | 中文 | English |
|---|---|---|
| l17 | 现在只测填参数的那段代码。先试试把通知全关了。再跑刚才那道不许发通知的题，过了。 | Let’s test just the code that fills in the arguments. What if we turn alerts off for every request? Rerun the case where nobody should get an alert. It passes. |
| l18 | 再要求通知两位参会人。发送日志里，每人得恰好有一条记录。旧版能过，新版一条也没发。两版各过一道，总分没变。 | Now ask it to notify both attendees. The send log should show one alert each. The old version gets that right, but the new one sends nothing. They both score one out of two. |
| l19 | 这两道题里，用户都明确说了要不要通知。把这个选择传给接口，再跑一遍。现在两道都过了。 | Both requests specify whether to send alerts. Pass that choice to the API. Rerun the tests and both pass. |
| l20 | 这只能说明传参那段代码通过了测试。要测整个助手，得让模型自己选工具、填参数。让新旧两版在同样的条件下各跑几遍，再一道题一道题地比。 | So far we’ve only tested the code that fills in the arguments. Now let the model choose tools and arguments. Run both versions of the agent several times under identical conditions. Compare them task by task. |

### s6 从一条失败记录开始（章节 fix）
| 句号 | 中文 | English |
|---|---|---|
| l21 | 你手上有没有一条失败记录？先删掉个人信息。当时是什么情况？用户想让它做什么？做到什么程度才算过？把这几点写下来。再拿一次成功、一次失败的结果，看程序能不能判对。 | Got a run that went wrong? Remove personal data. Write down how things started, what the user wanted and what counts as success. Can your grader tell a good result from a bad one? |
| l22 | 误发了几次通知，咱们单独数。那助手把话讲清楚了没？让人和 AI 给同一批回答打分。哪条打得不一样，就看看评分规则哪儿还要写得更清楚。 | Count unwanted alerts separately. What about clarity? Have people and an AI grade the same replies. Where they disagree, see which part of the grading rules needs work. |
| l23 | 把老问题加进自动化测试，以后每次改代码都跑。再留一批有代表性的题，调试时不用，上线前再测。 | Turn past failures into tests that run whenever you change the code. Save a few typical tasks for the final check before you ship. Leave those out while you’re tuning the agent. |
| l24 | 刚才咱们查了日历和通知。要是你说，帮我写封邮件，存成草稿，千万别发。你会去哪儿查？先看草稿写了什么，收件人是谁。再查发送记录，确认没发出去。 | We checked the calendar and the log. What about “Draft this email, but don’t send it”? Where would you look? Check the draft and the recipient, then check the mail log to make sure nothing went out. |
