# 讲稿（中英对照）

### s1 请求成功，任务失败（冷开场）
| 句号 | 中文 | English |
|---|---|---|
| l01 | 日历接口返回成功，数据库里的时间也改对了。可这次测试，还是没过。 | The calendar API returned success. The database shows the right time. And yet our test failed. |
| l02 | 你让助手把周五的项目会从两点挪到三点，还特意说了别通知任何人。现在，所有人的手机都响了。 | You asked your assistant to move Friday’s project meeting from two to three without notifying anyone. Now everyone’s phone is buzzing. |
| l03 | 这个 AI 助手能自己选接口、填参数。我们叫它智能体。单测接口，测不到它怎么选。 | This AI assistant picks tools and fills in arguments. That makes it an agent. Testing the API alone won’t tell you what it chooses. |
| l04 | 那怎么测？先写清怎样算完成。让助手在测试环境里把同一件事做几次，每次都按这些条件检查。这就是智能体评测，英文叫 Agent Eval。 | Decide what counts as success. Give the agent the same task several times in a test environment. Check each attempt against those criteria. That’s an agent eval. |

### s2 把需求写成断言（章节 problem）
| 句号 | 中文 | English |
|---|---|---|
| l05 | 先搭个假的日历服务，通知只写进测试日志。每次开跑前，都恢复同一份日历，清空这次用的日志。 | Start with a fake calendar service. Notifications go to a test log. Before each run, restore the same calendar snapshot and start with an empty log. |
| l06 | 第一条断言，复制一份初始日历，只把编号为十七的会议改成三点开始。跑完后，拿整份日历跟副本比。多一场也算错。 | First assertion. Copy the starting calendar. Set meeting seventeen to start at three. Compare the entire final calendar with that copy. Even one extra meeting fails the test. |
| l07 | 第二条断言，这次的发送日志必须为空。咱们的日志只追加，不删除。这样，就算发完又撤回，也会留下记录。 | Second assertion. This run’s send log must be empty. We only append to the log, so even a retracted alert would leave a record. |
| l08 | 已知会议编号，助手可以直接改，也可以先查列表再改。要是规定必须先查列表才给分，直接改对的那次就被误判了。 | With the meeting ID available, the agent can update it directly or look it up first. Require the lookup and you’d reject a valid solution. |

### s3 同一批记录，三种分数（章节 experiment）
| 句号 | 中文 | English |
|---|---|---|
| l09 | 咱们先测打分程序。造三条模拟记录，其中两次没完成任务，可三次回复都说改好了。 | Let’s test the grader. We’ll simulate three runs. Two fail the task, but all three replies say “Done.” |
| l10 | 第一次，日历没动，也没发通知。第二次，时间改对了，通知也发出去了。第三次，时间改对了，通知一条没发。 | First run, the meeting stays at two. No alerts. Second run, it moves to three, but alerts go out. Third run, it moves to three with no alerts. |
| l11 | 只看回复，三次都过。核对日历，剩两次。再查发送记录，就只有第三次通过。 | Check the replies alone and all three pass. Check the calendar and two pass. Add the send log and only the third run passes. |
| l12 | 记录没变，变的是打分规则。真要看助手稳不稳，同一道题得让它自己多跑几次。 | Same records, different grading rules. To measure reliability, have the real agent try the same task repeatedly. |

### s4 追到出错的那一步（章节 lens）
| 句号 | 中文 | English |
|---|---|---|
| l13 | 研究里也会查数据库。比如在 τ-bench 里，另一个 AI 扮演顾客。对话结束后，有一项检查就是看数据库里的结果跟预期是否一致。 | Researchers check databases too. In τ-bench, another AI plays the customer. After the conversation, one check compares the database state with the expected result. |
| l14 | 回到咱们的日历。第二次为什么发了通知？把用户请求、工具调用和返回结果串起来，就是执行轨迹，英文叫 Trace。 | Back to the calendar. Why did the second run send alerts? Link the user’s request, the tool call and its result. That record is called a trace. |
| l15 | 看接口收到的参数，只有会议编号和新时间。通知开关没传。咱们的模拟接口就按默认值，发了通知。 | The API got a meeting ID and a new time. The notification setting was missing. Our fake API sends alerts by default. |
| l16 | 如果助手明明传了不发送，通知还是出去了呢？先拿同样的参数单测工具。别一看到失败，就去改提示词。 | What if the agent explicitly turned alerts off and one still went out? Test the tool in isolation with those same arguments before you touch the prompt. |

### s5 修好了吗（章节 real）
| 句号 | 中文 | English |
|---|---|---|
| l17 | 现在只测填参数这段代码。先试个简单的修法，一律关掉通知。把刚才要求静音的那道题再跑一遍，过了。 | Now let’s test just the code that sets the arguments. Try switching alerts off for every request. Rerun the silent case. It passes. |
| l18 | 把要求反过来，两位参会人得各收到一条通知。旧版能过，新版却漏发了。两版各过一道，只看总分，根本看不出变化。 | Now require exactly one alert per attendee. The old version passes. Our fix fails. Each passes one of the two tests. The overall score hides the regression. |
| l19 | 这两道题里，用户都明确说了要不要通知。把这个选择传给接口，再跑一遍。现在两道都过了。 | Both requests specify whether to send alerts. Pass that choice to the API. Rerun the tests and both pass. |
| l20 | 这只验证了传参逻辑。要测整套助手，还得让模型自己选工具、填参数。固定测试条件，新旧两版都重复跑，逐题对照。 | That only tests the argument handling. Now let the model choose tools and arguments. Run both agents repeatedly under the same conditions. Compare them task by task. |

### s6 从一条失败记录开始（章节 fix）
| 句号 | 中文 | English |
|---|---|---|
| l21 | 你可以从一条脱敏的失败记录开始。写清初始状态、用户要求和验收条件。再拿一对正反例，先验证打分程序。 | Start with one failure. Remove personal data. Capture the starting state, the request, and the checks. Test your grader with one good result and one bad one. |
| l22 | 像误发通知这种错，单独统计。至于助手有没有把话解释清楚，可以让人和 AI 给同一批回答打分，找出分歧，校准评分标准。 | Track unwanted alerts separately. For something subjective, like clarity, have people and an AI grade the same replies. Use disagreements to refine the scoring rules. |
| l23 | 把老问题加进自动化测试，以后每次改代码都跑。再留一批有代表性的题，调试时不用，上线前再测。 | Add past failures to automated tests. Run them on every code change. Hold back some representative tasks for release testing. Keep them out of the tuning loop. |
| l24 | 刚才咱们查了日历和通知。要是你说，帮我写封邮件，存成草稿，千万别发。你会去哪儿查？先看草稿写了什么，收件人是谁。再查发送记录，确认没发出去。 | We checked the calendar and the log. What about “Draft this email, but don’t send it”? Where would you look? Check the draft and the recipient, then check the mail log to make sure nothing went out. |
