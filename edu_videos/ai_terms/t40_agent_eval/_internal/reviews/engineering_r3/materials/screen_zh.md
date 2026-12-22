# 屏幕文字（逐屏）

每句口播说完前一刻，屏幕上看得见的文字块：`[层级 字号px]` 文字（字数）。层级：eyebrow 小标签、display 大数字、h1 标题、h2 小标题、body 正文、caption 注释、chart 图表文字。截图是 1920×1080 的那一刻（字幕在成片里另外压在底部，截图里没有）。

## s1 开场（片头之前）
### l01（6.1s）
- 口播：日历接口返回成功，数据库里的时间也改对了。可这次测试，还是没过。
- [h1 76px] 为什么没过？（5 字）
- [body 42px] 接口成功（4 字）
- [body 42px] 库中 15:00（4 字）
- [body 42px] 测试失败（4 字）
- 合计（不含小标签、图表）：4 块，17 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/zh/s1_l01.png`
### l02（8.7s）
- 口播：你让助手把周五的项目会从两点挪到三点，还特意说了别通知任何人。现在，所有人的手机都响了。
- [h1 76px] 别通知任何人（6 字）
- [body 42px] 14:00 → 15:00（4 字）
- [body 42px] 已发给 A、B（5 字）
- 合计（不含小标签、图表）：3 块，15 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/zh/s1_l02.png`
### l03（9.1s）
- 口播：这个 AI 助手能自己选接口、填参数。咱们叫它智能体。你要是只测接口本身，怎么知道助手会不会选错？
- [h1 76px] 智能体 Agent（4 字）
- [body 42px] 选工具（3 字）
- [body 42px] 填参数（3 字）
- [body 42px] 调接口（3 字）
- 合计（不含小标签、图表）：4 块，13 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/zh/s1_l03.png`
### l04（12.8s）
- 口播：那怎么测？先写清怎样算完成。让助手在测试环境里把同一件事做几次，每次都按这些条件检查。这就是智能体评测，英文叫 Agent Eval。
- [h1 76px] 智能体评测 Agent Eval（7 字）
- [body 42px] 定条件（3 字）
- [body 42px] 重复跑（3 字）
- [body 42px] 逐次验收（4 字）
- 合计（不含小标签、图表）：4 块，17 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/zh/s1_l04.png`

## c_problem（章节卡）
- 把需求写成断言
- 截图：``

## s2 把需求写成断言
### l05（8.5s）
- 口播：先搭个假的日历服务，通知只写进测试日志。每次开跑前，都恢复同一份日历，清空这次用的日志。
- [eyebrow 26px] 01 / 05（2 字）
- [h1 76px] 每轮重置（4 字）
- [body 42px] 日历快照（4 字）
- [body 42px] 空日志（3 字）
- 合计（不含小标签、图表）：3 块，11 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/zh/s2_l05.png`
### l06（12.8s）
- 口播：先看日历对不对。咱们把原来的日历复制一份，在副本里只把编号是十七的那场会挪到三点。助手跑完，整份日历都得跟副本一样。多一场也算错。
- [eyebrow 26px] 01 / 05（2 字）
- [h1 76px] 核对整个日历（6 字）
- [body 42px] ID 17 → 15:00（4 字）
- [body 42px] after == expected（2 字）
- 合计（不含小标签、图表）：3 块，12 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/zh/s2_l06.png`
### l07（8.9s）
- 口播：再看有没有发通知。这次的发送日志得是空的。咱们的日志只能加，不能删。就算发完又撤回，也能查到。
- [eyebrow 26px] 01 / 05（2 字）
- [h1 76px] 检查副作用（5 字）
- [body 42px] 发送记录（4 字）
- [body 42px] sent == []（1 字）
- 合计（不含小标签、图表）：3 块，10 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/zh/s2_l07.png`
### l08（10.4s）
- 口播：助手已经知道会议编号了。它可以直接改，也可以先查列表再改。要是非得先查列表才给分，直接改对的那次就判错了。
- [eyebrow 26px] 01 / 05（2 字）
- [h1 76px] 两条路都可行（6 字）
- [body 42px] 先查列表（4 字）
- [body 42px] 直接修改（4 字）
- 合计（不含小标签、图表）：3 块，14 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/zh/s2_l08.png`

## c_experiment（章节卡）
- 同一批记录，三种分数
- 截图：``

## s3 同一批记录，三种分数
### l09（5.4s）
- 口播：咱们先测测打分程序。编三条模拟记录，三次助手都说改好了。
- [eyebrow 26px] 教学模拟（4 字）
- [eyebrow 26px] 02 / 05（2 字）
- [h1 76px] 先测打分程序（6 字）
- [eyebrow 22px] 01（1 字）
- [eyebrow 22px] 02（1 字）
- [eyebrow 22px] 03（1 字）
- [body 42px] 改好了（3 字）
- [body 42px] 改好了（3 字）
- [body 42px] 改好了（3 字）
- 合计（不含小标签、图表）：4 块，15 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/zh/s3_l09.png`
### l10（8.9s）
- 口播：第一次，日历没动，也没发通知。第二次，时间改对了，通知也发出去了。第三次，时间改对了，通知一条没发。
- [eyebrow 26px] 教学模拟（4 字）
- [eyebrow 26px] 02 / 05（2 字）
- [h1 76px] 时间与通知（5 字）
- [eyebrow 22px] 01（1 字）
- [eyebrow 22px] 02（1 字）
- [eyebrow 22px] 03（1 字）
- [body 42px] 14:00 · 未发（4 字）
- [body 42px] 15:00 · 已发（4 字）
- [body 42px] 15:00 · 未发（4 字）
- 合计（不含小标签、图表）：4 块，17 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/zh/s3_l10.png`
### l11（6.3s）
- 口播：只看回复，三次都过。核对日历，剩两次。再查发送记录，就只有第三次通过。
- [eyebrow 26px] 教学模拟（4 字）
- [eyebrow 26px] 02 / 05（2 字）
- [h1 76px] 同一批记录（5 字）
- [display 86px] 3 / 3（2 字）
- [display 86px] 2 / 3（2 字）
- [display 86px] 1 / 3（2 字）
- [body 42px] 回复（2 字）
- [body 42px] 日历（2 字）
- [body 42px] 日历和日志（5 字）
- 合计（不含小标签、图表）：7 块，20 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/zh/s3_l11.png`
### l12（7.0s）
- 口播：记录没变，变的是打分规则。真要看助手稳不稳，同一道题得让它自己多跑几次。
- [eyebrow 26px] 教学模拟（4 字）
- [eyebrow 26px] 02 / 05（2 字）
- [h1 76px] 成功一次就够吗？（7 字）
- [body 42px] 同题重跑（4 字）
- [body 42px] 比较结果（4 字）
- 合计（不含小标签、图表）：3 块，15 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/zh/s3_l12.png`

## c_lens（章节卡）
- 核对结果，追查原因
- 截图：``

## s4 核对结果，追查原因
### l13（14.3s）
- 口播：那每跑完一次，怎么判断它做对了没？拿一个叫 τ-bench 的测试来说，另一个 AI 扮演顾客。聊完后，有一项检查就是看数据库里的结果跟预期是否一致。
- [eyebrow 26px] 03 / 05（2 字）
- [h1 76px] τ-bench（1 字）
- [body 42px] 模拟用户（4 字）
- [body 42px] 实际结果（4 字）
- [body 42px] 预期结果（4 字）
- [div 22px] Yao et al. · 2024 · arXiv 2406.12045（6 字）
- 合计（不含小标签、图表）：5 块，19 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/zh/s4_l13.png`
### l14（10.4s）
- 口播：回到咱们的日历。第二次为什么发了通知？把用户请求、工具调用和返回结果串起来，就是执行轨迹，英文叫 Trace。
- [eyebrow 26px] 03 / 05（2 字）
- [h1 76px] 执行轨迹 Trace（5 字）
- [body 42px] 用户请求（4 字）
- [body 42px] 工具调用（4 字）
- [body 42px] 返回结果（4 字）
- 合计（不含小标签、图表）：4 块，17 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/zh/s4_l14.png`
### l15（8.7s）
- 口播：看接口收到的参数，只有会议编号和新时间。通知开关没传。咱们的模拟接口就按默认值，发了通知。
- [eyebrow 26px] 03 / 05（2 字）
- [h1 76px] 第 2 次运行（5 字）
- [body 42px] id=17, hour=15（4 字）
- [body 42px] 未传 notify（3 字）
- 合计（不含小标签、图表）：3 块，12 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/zh/s4_l15.png`
### l16（10.7s）
- 口播：要是助手明明把通知开关关了，通知还是发出去了呢？先拿同样的参数单独测测这个工具。别一看到失败就去改提示词。
- [eyebrow 26px] 03 / 05（2 字）
- [h1 76px] 换个假设（4 字）
- [body 42px] notify=False（2 字）
- [body 42px] 仍然发出（4 字）
- [body 42px] 单独测工具（5 字）
- 合计（不含小标签、图表）：4 块，15 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/zh/s4_l16.png`

## c_real（章节卡）
- 修好了吗？
- 截图：``

## s5 修好了吗
### l17（7.8s）
- 口播：现在只测填参数的那段代码。先试试把通知全关了。再跑刚才那道不许发通知的题，过了。
- [eyebrow 26px] 教学模拟（4 字）
- [eyebrow 26px] 04 / 05（2 字）
- [h1 76px] 一律不发（4 字）
- [body 42px] notify=False（2 字）
- [body 42px] 不通知这题通过（7 字）
- 合计（不含小标签、图表）：3 块，13 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/zh/s5_l17.png`
### l18（10.0s）
- 口播：再要求通知两位参会人。发送日志里，每人得恰好有一条记录。旧版能过，新版一条也没发。两版各过一道，总分没变。
- [eyebrow 26px] 教学模拟（4 字）
- [eyebrow 26px] 04 / 05（2 字）
- [h1 76px] 各过一道（4 字）
- [div 49px] 通知（2 字）
- [div 49px] 默认（2 字）
- [div 49px] 全关（2 字）
- [div 49px] 不发（2 字）
- [div 49px] ×（0 字）
- [div 49px] ✓（0 字）
- [div 49px] 各 1 条（3 字）
- [div 49px] ✓（0 字）
- [div 49px] ×（0 字）
- 合计（不含小标签、图表）：10 块，15 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/zh/s5_l18.png`
### l19（8.0s）
- 口播：这两道题里，用户都明确说了要不要通知。把这个选择传给接口，再跑一遍。现在两道都过了。
- [eyebrow 26px] 教学模拟（4 字）
- [eyebrow 26px] 04 / 05（2 字）
- [h1 76px] 按要求传参，两题都过（9 字）
- [div 49px] 通知（2 字）
- [div 49px] 默认（2 字）
- [div 49px] 全关（2 字）
- [div 49px] 按需（2 字）
- [div 49px] 不发（2 字）
- [div 49px] ×（0 字）
- [div 49px] ✓（0 字）
- [div 49px] ✓（0 字）
- [div 49px] 各 1 条（3 字）
- [div 49px] ✓（0 字）
- [div 49px] ×（0 字）
- [div 49px] ✓（0 字）
- 合计（不含小标签、图表）：13 块，22 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/zh/s5_l19.png`
### l20（12.8s）
- 口播：这只能说明传参那段代码通过了测试。要测整个助手，得让模型自己选工具、填参数。让新旧两版在同样的条件下各跑几遍，再一道题一道题地比。
- [eyebrow 26px] 教学模拟（4 字）
- [eyebrow 26px] 04 / 05（2 字）
- [h1 76px] 测完整链路（5 字）
- [body 42px] 模型决策（4 字）
- [body 42px] 新旧版重跑（5 字）
- [body 42px] 逐题比较（4 字）
- 合计（不含小标签、图表）：4 块，18 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/zh/s5_l20.png`

## c_fix（章节卡）
- 从一次失败开始
- 截图：``

## s6 从一条失败记录开始
### l21（15.4s）
- 口播：你手上有没有一条失败记录？先删掉个人信息。当时是什么情况？用户想让它做什么？做到什么程度才算过？把这几点写下来。再拿一次成功、一次失败的结果，看程序能不能判对。
- [eyebrow 26px] 05 / 05（2 字）
- [h1 76px] 一条脱敏记录（6 字）
- [body 42px] 初始状态（4 字）
- [body 42px] 需求（2 字）
- [body 42px] 断言（2 字）
- 合计（不含小标签、图表）：4 块，14 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/zh/s6_l21.png`
### l22（12.6s）
- 口播：误发了几次通知，咱们单独数。那助手把话讲清楚了没？让人和 AI 给同一批回答打分。哪条打得不一样，就看看评分规则哪儿还要写得更清楚。
- [eyebrow 26px] 05 / 05（2 字）
- [h1 76px] 分开评分（4 字）
- [body 42px] 误发次数（4 字）
- [body 42px] 清晰度 · 人机对照（7 字）
- 合计（不含小标签、图表）：3 块，15 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/zh/s6_l22.png`
### l23（8.7s）
- 口播：把老问题加进自动化测试，以后每次改代码都跑。再留一批有代表性的题，调试时不用，上线前再测。
- [eyebrow 26px] 05 / 05（2 字）
- [h1 76px] 何时测试？（4 字）
- [body 42px] 每次改动 · 跑回归（7 字）
- [body 42px] 上线前 · 测预留题（7 字）
- 合计（不含小标签、图表）：3 块，18 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/zh/s6_l23.png`
### l24（13.0s）
- 口播：刚才咱们查了日历和通知。要是你说，帮我写封邮件，存成草稿，千万别发。你会去哪儿查？先看草稿写了什么，收件人是谁。再查发送记录，确认没发出去。
- [eyebrow 26px] 05 / 05（2 字）
- [h1 76px] 只写草稿，别发（6 字）
- [body 42px] 草稿和收件人（6 字）
- [body 42px] 发送记录（4 字）
- [div 22px] AI 配音 · 字体 MiSans（6 字）
- 合计（不含小标签、图表）：4 块，22 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/zh/s6_l24.png`

