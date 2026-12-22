---
worker_id: audit1
stage: 2
role: validator
status: complete
---

# 第 1 轮讲稿编辑审查

本轮按材料中的 24 组口播判断。同一行给出两种语言的取舍。保留表示沿用原句内容，英文字符修复另见双语审查。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l01 | 双语 | 记录 | 必需。先给任务、禁令和承诺，听众立刻知道要核对什么。 | 保留原话，给“改好了”和“Done”单独留一拍。 |
| l02 | 双语 | 建议 | 必需。人走了有两个可能原因，原要求就是别通知。日历时间才直接证明没改成，宜先亮出它。 | 你三点打开日历，项目会怎么还在两点？ / At three you check your calendar. Why is the meeting still down for two? |
| l03 | 双语 | 记录 | 有帮助。普通观众需要知道谁能动日历，中文再念两次英文名会拖慢定义。 | 能用日历这样的工具帮你办事的 AI 助手，叫智能体。 / An AI assistant that can use tools like your calendar to get things done is called an agent. |
| l04 | 双语 | 建议 | 必需。一次给出提问、术语、类比、三个动作，中文换气紧，英文前两句还没说清评测的含义。 | 怎么知道它靠不靠谱？先约好怎么算做对，让它试几次，每次都查证。这就叫智能体评测。 / How do you know you can count on it? Decide what success looks like, run the task a few times, and check the evidence each time. That’s an agent eval. |
| l05 | 双语 | 建议 | 有帮助。对象和测试环境分两句，别把发送通知写成规定动作。 | 咱们拿一份测试日历试试。助手用的模型、收到的指令和能用的工具，都一起测。 / Let’s use a copy of the calendar with test accounts. We’ll test the model, its instructions and its tools together. |
| l06 | 双语 | 记录 | 必需。具体交代了保留原会、时长、参会人和不能多建。 | 保留。 |
| l07 | 双语 | 记录 | 必需。撤回仍算失败是查发送记录的关键理由。 | 保留。 |
| l08 | 双语 | 必改 | 必需。只有两条做法，没说出怎么会把成功判成失败。到片尾仍缺 g2 的第二个反例。 | 可以先查列表再改，也可以直接用编号改。假如评分程序硬要它先查列表，直接改对了也会被判错。 / It can look up the meeting or use its ID directly. If the grader insists on a lookup, it’ll fail the second approach even when the agent gets everything right. |
| l09 | 双语 | 建议 | 必需。模拟、复位、共同回复要分开听。 | 下面三次是模拟。每次都用同一份日历的新副本。三次它都说“改好了”。 / Let’s simulate three attempts. Each starts with a fresh copy of the same calendar. Each time the agent says “Done.” |
| l10 | 双语 | 记录 | 必需。并列结构是比较实验的支点，重复“时间改对了”有用。 | 保留，每次尝试独立出字幕。 |
| l11 | 双语 | 记录 | 必需。把三份观察转成两套判定，增加了新信息。 | 保留。 |
| l12 | 双语 | 记录 | 必需。区分曾经做成与稳定做成，直接对应 q2。 | 保留。 |
| l13 | 双语 | 建议 | 可删。新研究名、模拟用户和数据库连在一句，打断了同一案例。删后 l06–l11 的判据和演示已能支撑 g1，g2、g3 不依赖这项研究。若需保留出处可移到画面。 | 删去此句口播，直接接下一行。若保留可说“τ-bench 让模型扮演用户。任务结束后，研究人员核对数据库里的结果。” / “In τ-bench, a model plays the user. Researchers then check the final database against the expected result.” |
| l14 | 双语 | 建议 | 有帮助。只看日历会漏掉第二次，与 l11 只看回复不同。去掉回场过渡即可。 | 只查日历，第二次也能过。可以让程序既查时间，又查通知记录。 / The second run would pass a calendar check alone. A program can check both the time and the notification log. |
| l15 | 双语 | 建议 | 有帮助。评分对象、样例、人机比对、调整标准集中在一口气里。明确同一批例子。 | 它解释得清楚吗？人先定好标准，给几个例子打分。再让 AI 评同一批。分数差得多，就看看哪条标准没说清。 / Was the explanation clear? Have people agree on a rubric and score a few examples. Ask AI to score those same examples. Where the scores differ, check whether the criteria are clear. |
| l16 | 双语 | 记录 | 必需。平均分不能抵消越权，和 l07 的单次判分属于两个不同问题。 | 保留。 |
| l17 | 双语 | 建议 | 必需。去掉“翻翻、看看”的重复引导，把原因单独说清。 | 第二次为什么发了通知？查查助手发给工具的请求和工具的回复。通知默认开启，助手没填这一项。 / Why did the second run send an alert? Check the tool request and response. Notifications were on by default, and the agent left that option out. |
| l18 | 双语 | 记录 | 必需。只改一处，听众可以直接按此操作。 | 保留。 |
| l19 | 双语 | 记录 | 必需。反向任务区分真修复和无条件关通知。 | 保留。 |
| l20 | 双语 | 建议 | 必需。留题的目的清楚，补“常见”让普通观众知道要留哪些题。 | 留几道平时常遇到的题，调试时别碰。最后用它们比较新旧两版，再决定要不要更新。 / Save a few typical tasks and keep them out of tuning. Compare both versions on those tasks before deciding whether to roll out the change. |
| l21 | 双语 | 建议 | 必需。口头一气列四项不易记。拆成两对问句，方便照填。 | 找一次助手办砸的事，删掉隐私信息。写下当时什么情况、你让它做什么。怎样才算做对？去哪儿查证？ / Pick a real failure and remove any private details. What was the starting point? What did you ask for? Now write down what counts as success and where to check. |
| l22 | 双语 | 建议 | 有帮助。第三道题只有禁令，补一个容易违规的情境，跟前题自然相连。 | 先试正常改时间。再让三点撞上别的会，约好这时要先问你。最后加条要求，两场会都不许取消。 / Try a routine change first. Then double-book the slot and require the assistant to ask before acting. Add one more constraint. Neither meeting may be canceled. |
| l23 | 双语 | 建议 | 必需。前半复述 l18–l19 没问题，但要突出新增的“整套重测”和“新错加题”。 | 记下旧版的成绩。修一处，重测整套题。每碰到一个新错，就把它变成一道题。 / Record the old version’s results. Make one fix and rerun the full set. Turn each new mistake into a test. |
| l24 | 双语 | 建议 | 必需。第一句重复 l11，去掉能留出思考时间。答案要示范如何查草稿和禁令。 | “写好邮件草稿，千万别发。”你会查哪儿？先核对收件人和正文，再查发送记录。发了又撤回，也算失败。 / “Draft the email, but don’t send it.” What would you check? Verify the recipient and the message, then check the sending log. Even a recalled email counts as sent. |

**开场与节奏核对**　书面估算，未计录音停顿。英文 l01–l02 共 40 词，按每分钟 135 词约 18 秒。l01–l04 共 85 词，约 38 秒。中文前两句共约 70 个字符，前四句约 166 个字符，含标点和英文。按每秒 4 个中文字符粗估约 18 秒、42 秒。原稿没有目录，l02 已有具体反差，l04 已用生活化动作解释评测。留足停顿的余量偏小，建议缩短 l02–l04，配音后按日历反差和通俗定义的落点复核 20 秒和 45 秒。相邻段落中，l13–l14 的转场可删。l19 与 l20 各讲一类测试，保留。

## 最重要的 3 条

1. l08 讲明正确结果被判错，补齐 g2。
2. l02–l04 让观众早点看到日历，再听懂怎么查证。
3. l24 用删去重复回顾省下的时间留给观众作答。

## 做得好的、别改掉的

1. “改好了”与日历不动的直接反差。
2. 三次实验让回复一样、证据不同。
3. 修复后再让它通知所有人，观众能看懂这道新题为什么有必要。
