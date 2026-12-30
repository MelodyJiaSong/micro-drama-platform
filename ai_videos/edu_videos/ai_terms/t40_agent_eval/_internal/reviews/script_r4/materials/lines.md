# 讲稿（中英对照）

### s1 请求成功，任务失败（冷开场）
| 句号 | 中文 | English |
|---|---|---|
| l01 | 日历接口返回成功，数据库里的时间也改对了。可这次测试，还是没过。 | The calendar API returned success. The database shows the right time. And yet our test failed. |
| l02 | 你让助手把周五的项目会从两点挪到三点，还特意说了别通知任何人。现在，所有人的手机都响了。 | You asked your assistant to move Friday’s project meeting from two to three without notifying anyone. Now everyone’s phone is buzzing. |
| l03 | 这个助手能自己决定调哪个接口、传什么参数。我们叫它智能体。光给日历接口写单元测试，测不到它会怎么选。 | The assistant picks which tool to call and what arguments to send. That makes it an AI agent. A unit test for the calendar API won’t tell you what the agent will choose. |
| l04 | 怎么测它的判断？给它一个任务，让它在测试环境里跑几次，按事先写好的条件逐次验收。这就是智能体评测，英文叫 Agent Eval。 | So how do you test those decisions? Define success up front. Give the agent a task in a test environment, run it several times, and grade each attempt. That’s an agent eval. |

### s2 把需求写成断言（章节 problem）
| 句号 | 中文 | English |
|---|---|---|
| l05 | 先搭个假的日历服务，通知只写进测试日志。每次开跑前，都恢复同一份日历，清空这次用的日志。 | Start with a fake calendar service. Notifications go to a test log. Before each run, restore the same calendar snapshot and start with an empty log. |
| l06 | 第一条断言，拿初始日历复制一份，只改十七号会议的开始时间。再跟跑完的日历逐项比。多建了一场，也通不过。 | For the first assertion, copy the original calendar. Change just the start time for meeting seventeen. Compare the whole result against that copy. Even an extra meeting will fail this check. |
| l07 | 第二条断言，发送记录必须为空。就算发完又撤回，最后日历里一点痕迹都没有，这条也能抓到。 | Second assertion. The send log must be empty. Send an alert and then retract it, and the log will still catch it, even if the calendar looks perfect. |
| l08 | 助手可以先查列表再改，也可以直接按会议编号改。要是规定它必须先查列表才给分，第二种明明改对了，也得算错。 | The agent could look up the meeting first, or update it directly by ID. Require the lookup, and you’d fail a perfectly good solution. |

### s3 同一批记录，三种分数（章节 experiment）
| 句号 | 中文 | English |
|---|---|---|
| l09 | 来测测打分程序本身。咱们写三条模拟记录，故意放两个错进去。三次回复都是，改好了。 | Let’s test the grader itself. We’ll simulate three runs and plant two bugs. All three replies say “Done.” |
| l10 | 第一次，日历没动，也没发通知。第二次，时间改对了，通知也发出去了。第三次，时间改对了，通知一条没发。 | On the first run, nothing changes. On the second, the time changes, but an alert goes out. On the third, the time changes and nobody gets an alert. |
| l11 | 只看回复，三次都过。核对日历，剩两次。再查发送记录，就只有第三次通过。 | Check the replies alone and all three pass. Check the calendar and two pass. Add the send log and only the third run passes. |
| l12 | 同一批数据，分数从三分之三掉到三分之一。变的是打分规则。换成真的智能体，同一道题也得多跑几次，才看得出它稳不稳。 | We went from three out of three to one out of three just by changing the grader. To see how reliable a real agent is, you need repeated runs of the same task. |

### s4 追到出错的那一步（章节 lens）
| 句号 | 中文 | English |
|---|---|---|
| l13 | 研究人员怎么查呢？在一项叫 τ-bench 的测试里，他们让另一个 AI 扮成顾客，跟助手对话。聊完，再查数据库，看结果跟预期对不对得上。 | How do researchers check? In a test called τ-bench, an AI played the customer. After each chat, researchers checked whether the database records matched what they expected. |
| l14 | 可光看数据库，解释不了第二次为什么发了通知。把用户请求、工具调用和返回结果串起来，就有了一条执行轨迹，英文叫 Trace。 | But the database alone can’t tell us why the second run sent an alert. Link the user’s request, the tool call, and its result. That record is called a trace. |
| l15 | 顺着这条记录查，助手只传了会议编号和新时间。通知参数漏了。咱们这个模拟接口，省略它就默认发送。 | Look at the arguments. The agent supplied a meeting ID and a new time. It left out the notification setting. Our fake API sends alerts by default. |
| l16 | 如果助手明明传了不发送，通知还是出去了呢？先拿同样的参数单测工具。别一看到失败，就去改提示词。 | What if the agent explicitly turned alerts off and one still went out? Test the tool in isolation with those same arguments before you touch the prompt. |

### s5 修好了吗（章节 real）
| 句号 | 中文 | English |
|---|---|---|
| l17 | 先试个看似管用的修法。在调用接口前，一律关掉通知。刚才误发的那条，重放一次，过了。 | Here’s a tempting fix. Always switch alerts off before calling the API. Replay the case that sent the unwanted alert and it passes. |
| l18 | 再加一道反过来的题，要求通知所有参会人。旧版能过，刚改的版本却漏发了。两版各过一道，只看总分，根本看不出变化。 | Now ask it to notify everyone. The old version passes. Our fix fails. Each version passes one of the two cases. The overall score hides the regression. |
| l19 | 这两道题里，用户都明确说了要不要通知。把这个选择传给接口，再跑一遍。现在两道都过了。 | In both cases the user told us exactly what to do. Pass that choice through to the API. Run the tests again and both pass. |
| l20 | 这只验证了传参逻辑。要测整套助手，还得让模型自己选工具、填参数。固定测试条件，新旧两版都重复跑，逐题对照。 | That only tests how we pass arguments. To evaluate the whole agent, let the model pick tools and supply arguments. Run both versions repeatedly under the same conditions and compare each task. |

### s6 从一条失败记录开始（章节 fix）
| 句号 | 中文 | English |
|---|---|---|
| l21 | 你可以从一条脱敏的失败记录开始。写清初始状态、用户要求和验收条件。再拿一对正反例，先验证打分程序。 | Start with one failure. Remove personal data. Capture the starting state, the request, and the checks. Test your grader with one good result and one bad one. |
| l22 | 像误发通知这种错，单独统计。至于助手有没有把话解释清楚，可以让人和 AI 给同一批回答打分，找出分歧，校准评分标准。 | Track unwanted alerts separately. For something subjective, like clarity, have people and an AI grade the same replies. Use disagreements to refine the scoring rules. |
| l23 | 每次改代码，把老问题放进自动化测试，防止再犯。再留一批没拿来调试的题，上线前做最后验收。 | Add past failures to your automated tests so each code change gets checked. Save some fresh tasks for a final evaluation before release. Keep those out of your tuning loop. |
| l24 | 刚才咱们查了日历和通知。要是你说，帮我写封邮件，存成草稿，千万别发。你会去哪儿查？先看草稿写了什么，收件人是谁。再查发送记录，确认没发出去。 | We checked the calendar and the log. What about “Draft this email, but don’t send it”? Where would you look? Check the draft and the recipient, then check the mail log to make sure nothing went out. |
