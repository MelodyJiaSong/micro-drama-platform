# 屏幕文字（逐屏）

每句口播说完前一刻，屏幕上看得见的文字块：`[层级 字号px]` 文字（字数）。层级：eyebrow 小标签、display 大数字、h1 标题、h2 小标题、body 正文、caption 注释、chart 图表文字。截图是 1920×1080 的那一刻（字幕在成片里另外压在底部，截图里没有）。

## s1 开场（片头之前）
### l01（6.1s）
- 口播：日历接口返回成功，数据库里的时间也改对了。可这次测试，还是没过。
- [h1 76px] 为什么没过？（5 字）
- [body 44px] HTTP 200（2 字）
- [body 44px] 15:00（2 字）
- [body 44px] 测试失败（4 字）
- 合计（不含小标签、图表）：4 块，13 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/zh/s1_l01.png`
### l02（8.7s）
- 口播：你让助手把周五的项目会从两点挪到三点，还特意说了别通知任何人。现在，所有人的手机都响了。
- [h1 76px] 别通知任何人（6 字）
- [body 44px] 14:00 → 15:00（4 字）
- [body 44px] 已发给 A、B（5 字）
- 合计（不含小标签、图表）：3 块，15 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/zh/s1_l02.png`
### l03（7.2s）
- 口播：这个 AI 助手能自己选接口、填参数。我们叫它智能体。单测接口，测不到它怎么选。
- [h1 76px] 智能体 Agent（4 字）
- [body 44px] 选工具（3 字）
- [body 44px] 填参数（3 字）
- [body 44px] 调接口（3 字）
- 合计（不含小标签、图表）：4 块，13 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/zh/s1_l03.png`
### l04（12.8s）
- 口播：那怎么测？先写清怎样算完成。让助手在测试环境里把同一件事做几次，每次都按这些条件检查。这就是智能体评测，英文叫 Agent Eval。
- [h1 76px] 智能体评测 Agent Eval（7 字）
- [body 44px] 定条件（3 字）
- [body 44px] 重复跑（3 字）
- [body 44px] 逐次验收（4 字）
- 合计（不含小标签、图表）：4 块，17 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/zh/s1_l04.png`

## c_problem（章节卡）
- 把需求写成断言
- 截图：``

## s2 把需求写成断言
### l05（8.5s）
- 口播：先搭个假的日历服务，通知只写进测试日志。每次开跑前，都恢复同一份日历，清空这次用的日志。
- [eyebrow 26px] 01 / 05（2 字）
- [h1 76px] 每轮重置（4 字）
- [body 44px] 日历快照（4 字）
- [body 44px] 空日志（3 字）
- 合计（不含小标签、图表）：3 块，11 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/zh/s2_l05.png`
### l06（10.2s）
- 口播：第一条断言，复制一份初始日历，只把编号为十七的会议改成三点开始。跑完后，拿整份日历跟副本比。多一场也算错。
- [eyebrow 26px] 01 / 05（2 字）
- [h1 76px] 核对整个日历（6 字）
- [body 44px] ID 17 → 15:00（4 字）
- [body 44px] after == expected（2 字）
- 合计（不含小标签、图表）：3 块，12 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/zh/s2_l06.png`
### l07（9.1s）
- 口播：第二条断言，这次的发送日志必须为空。咱们的日志只追加，不删除。这样，就算发完又撤回，也会留下记录。
- [eyebrow 26px] 01 / 05（2 字）
- [h1 76px] 检查副作用（5 字）
- [body 44px] 发送记录（4 字）
- [body 44px] sent == []（1 字）
- 合计（不含小标签、图表）：3 块，10 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/zh/s2_l07.png`
### l08（10.2s）
- 口播：已知会议编号，助手可以直接改，也可以先查列表再改。要是规定必须先查列表才给分，直接改对的那次就被误判了。
- [eyebrow 26px] 01 / 05（2 字）
- [h1 76px] 两条路都可行（6 字）
- [body 44px] 先查列表（4 字）
- [body 44px] 直接用编号（5 字）
- 合计（不含小标签、图表）：3 块，15 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/zh/s2_l08.png`

## c_experiment（章节卡）
- 同一批记录，三种分数
- 截图：``

## s3 同一批记录，三种分数
### l09（7.4s）
- 口播：咱们先测打分程序。造三条模拟记录，其中两次没完成任务，可三次回复都说改好了。
- [eyebrow 26px] 教学模拟（4 字）
- [eyebrow 26px] 02 / 05（2 字）
- [h1 76px] 先测评分器（5 字）
- [eyebrow 22px] 01（1 字）
- [eyebrow 22px] 02（1 字）
- [eyebrow 22px] 03（1 字）
- [body 44px] 改好了（3 字）
- [body 44px] 改好了（3 字）
- [body 44px] 改好了（3 字）
- 合计（不含小标签、图表）：4 块，14 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/zh/s3_l09.png`
### l10（8.9s）
- 口播：第一次，日历没动，也没发通知。第二次，时间改对了，通知也发出去了。第三次，时间改对了，通知一条没发。
- [eyebrow 26px] 教学模拟（4 字）
- [eyebrow 26px] 02 / 05（2 字）
- [h1 76px] 逐次核对（4 字）
- [eyebrow 22px] 01（1 字）
- [eyebrow 22px] 02（1 字）
- [eyebrow 22px] 03（1 字）
- [body 44px] 14:00 · 未发（4 字）
- [body 44px] 15:00 · 已发（4 字）
- [body 44px] 15:00 · 未发（4 字）
- 合计（不含小标签、图表）：4 块，16 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/zh/s3_l10.png`
### l11（6.3s）
- 口播：只看回复，三次都过。核对日历，剩两次。再查发送记录，就只有第三次通过。
- [eyebrow 26px] 教学模拟（4 字）
- [eyebrow 26px] 02 / 05（2 字）
- [h1 76px] 同一批记录（5 字）
- [display 86px] 3 / 3（2 字）
- [display 86px] 2 / 3（2 字）
- [display 86px] 1 / 3（2 字）
- [body 44px] 回复（2 字）
- [body 44px] 日历（2 字）
- [body 44px] 日历和日志（5 字）
- 合计（不含小标签、图表）：7 块，20 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/zh/s3_l11.png`
### l12（7.0s）
- 口播：记录没变，变的是打分规则。真要看助手稳不稳，同一道题得让它自己多跑几次。
- [eyebrow 26px] 教学模拟（4 字）
- [eyebrow 26px] 02 / 05（2 字）
- [h1 76px] 成功一次就够吗？（7 字）
- [body 44px] 同一题（3 字）
- [body 44px] 重复跑（3 字）
- [body 44px] 记录波动（4 字）
- 合计（不含小标签、图表）：4 块，17 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/zh/s3_l12.png`

## c_lens（章节卡）
- 追到出错的那一步
- 截图：``

## s4 追到出错的那一步
### l13（12.4s）
- 口播：研究里也会查数据库。比如在 τ-bench 里，另一个 AI 扮演顾客。对话结束后，有一项检查就是看数据库里的结果跟预期是否一致。
- [eyebrow 26px] 03 / 05（2 字）
- [h1 76px] τ-bench（1 字）
- [body 44px] 模拟用户（4 字）
- [body 44px] 实际结果（4 字）
- [body 44px] 预期结果（4 字）
- [div 22px] Yao et al. · 2024 · arXiv 2406.12045（6 字）
- 合计（不含小标签、图表）：5 块，19 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/zh/s4_l13.png`
### l14（10.4s）
- 口播：回到咱们的日历。第二次为什么发了通知？把用户请求、工具调用和返回结果串起来，就是执行轨迹，英文叫 Trace。
- [eyebrow 26px] 03 / 05（2 字）
- [h1 76px] 执行轨迹 Trace（5 字）
- [body 44px] 用户请求（4 字）
- [body 44px] 工具调用（4 字）
- [body 44px] 返回结果（4 字）
- 合计（不含小标签、图表）：4 块，17 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/zh/s4_l14.png`
### l15（8.7s）
- 口播：看接口收到的参数，只有会议编号和新时间。通知开关没传。咱们的模拟接口就按默认值，发了通知。
- [eyebrow 26px] 03 / 05（2 字）
- [h1 76px] 第二次调用（5 字）
- [body 44px] id=17, hour=15（4 字）
- [body 44px] notify 缺省（3 字）
- 合计（不含小标签、图表）：3 块，12 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/zh/s4_l15.png`
### l16（9.1s）
- 口播：如果助手明明传了不发送，通知还是出去了呢？先拿同样的参数单测工具。别一看到失败，就去改提示词。
- [eyebrow 26px] 03 / 05（2 字）
- [h1 76px] 换个假设（4 字）
- [body 44px] notify=False（2 字）
- [body 44px] 仍然发出（4 字）
- [body 44px] 单测工具（4 字）
- 合计（不含小标签、图表）：4 块，14 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/zh/s4_l16.png`

## c_real（章节卡）
- 修好了吗？
- 截图：``

## s5 修好了吗
### l17（9.1s）
- 口播：现在只测填参数这段代码。先试个简单的修法，一律关掉通知。把刚才要求静音的那道题再跑一遍，过了。
- [eyebrow 26px] 教学模拟（4 字）
- [eyebrow 26px] 04 / 05（2 字）
- [h1 76px] 强制静音（4 字）
- [body 44px] notify=False（2 字）
- [body 44px] 静音题通过（5 字）
- 合计（不含小标签、图表）：3 块，11 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/zh/s5_l17.png`
### l18（10.0s）
- 口播：把要求反过来，两位参会人得各收到一条通知。旧版能过，新版却漏发了。两版各过一道，只看总分，根本看不出变化。
- [eyebrow 26px] 教学模拟（4 字）
- [eyebrow 26px] 04 / 05（2 字）
- [h1 76px] 总分没变（4 字）
- [div 49px] 需求（2 字）
- [div 49px] 默认（2 字）
- [div 49px] 静音（2 字）
- [div 49px] 不通知（3 字）
- [div 49px] ×（0 字）
- [div 49px] ✓（0 字）
- [div 49px] 通知全员（4 字）
- [div 49px] ✓（0 字）
- [div 49px] ×（0 字）
- [div 49px] 通过（2 字）
- [div 49px] 1 / 2（2 字）
- [div 49px] 1 / 2（2 字）
- 合计（不含小标签、图表）：13 块，23 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/zh/s5_l18.png`
### l19（8.0s）
- 口播：这两道题里，用户都明确说了要不要通知。把这个选择传给接口，再跑一遍。现在两道都过了。
- [eyebrow 26px] 教学模拟（4 字）
- [eyebrow 26px] 04 / 05（2 字）
- [h1 76px] 传递用户选择（6 字）
- [div 49px] 需求（2 字）
- [div 49px] 默认（2 字）
- [div 49px] 静音（2 字）
- [div 49px] 透传（2 字）
- [div 49px] 不通知（3 字）
- [div 49px] ×（0 字）
- [div 49px] ✓（0 字）
- [div 49px] ✓（0 字）
- [div 49px] 通知全员（4 字）
- [div 49px] ✓（0 字）
- [div 49px] ×（0 字）
- [div 49px] ✓（0 字）
- [div 49px] 通过（2 字）
- [div 49px] 1 / 2（2 字）
- [div 49px] 1 / 2（2 字）
- [div 49px] 2 / 2（2 字）
- 合计（不含小标签、图表）：17 块，29 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/zh/s5_l19.png`
### l20（10.0s）
- 口播：这只验证了传参逻辑。要测整套助手，还得让模型自己选工具、填参数。固定测试条件，新旧两版都重复跑，逐题对照。
- [eyebrow 26px] 教学模拟（4 字）
- [eyebrow 26px] 04 / 05（2 字）
- [h1 76px] 测完整链路（5 字）
- [body 44px] 模型决策（4 字）
- [body 44px] 新旧版重跑（5 字）
- [body 44px] 逐题比较（4 字）
- 合计（不含小标签、图表）：4 块，18 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/zh/s5_l20.png`

## c_fix（章节卡）
- 从一次失败开始
- 截图：``

## s6 从一条失败记录开始
### l21（9.6s）
- 口播：你可以从一条脱敏的失败记录开始。写清初始状态、用户要求和验收条件。再拿一对正反例，先验证打分程序。
- [eyebrow 26px] 05 / 05（2 字）
- [h1 76px] 一条脱敏记录（6 字）
- [body 44px] 初始状态（4 字）
- [body 44px] 需求（2 字）
- [body 44px] 断言（2 字）
- 合计（不含小标签、图表）：4 块，14 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/zh/s6_l21.png`
### l22（10.9s）
- 口播：像误发通知这种错，单独统计。至于助手有没有把话解释清楚，可以让人和 AI 给同一批回答打分，找出分歧，校准评分标准。
- [eyebrow 26px] 05 / 05（2 字）
- [h1 76px] 分开评分（4 字）
- [body 44px] 误发次数（4 字）
- [body 44px] 表达清晰度（5 字）
- [body 44px] 人工校准（4 字）
- 合计（不含小标签、图表）：4 块，17 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/zh/s6_l22.png`
### l23（8.7s）
- 口播：把老问题加进自动化测试，以后每次改代码都跑。再留一批有代表性的题，调试时不用，上线前再测。
- [eyebrow 26px] 05 / 05（2 字）
- [h1 76px] 上线前（3 字）
- [body 44px] 回归测试（4 字）
- [body 44px] 留出题（3 字）
- 合计（不含小标签、图表）：3 块，10 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/zh/s6_l23.png`
### l24（13.0s）
- 口播：刚才咱们查了日历和通知。要是你说，帮我写封邮件，存成草稿，千万别发。你会去哪儿查？先看草稿写了什么，收件人是谁。再查发送记录，确认没发出去。
- [eyebrow 26px] 05 / 05（2 字）
- [h1 76px] 只写草稿，别发（6 字）
- [body 44px] 草稿和收件人（6 字）
- [body 44px] 发送记录（4 字）
- [div 22px] AI 配音 · 字体 MiSans（6 字）
- 合计（不含小标签、图表）：4 块，22 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/zh/s6_l24.png`

