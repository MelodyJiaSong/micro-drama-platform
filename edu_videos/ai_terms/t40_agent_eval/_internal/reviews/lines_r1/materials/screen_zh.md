# 屏幕文字（逐屏）

每句口播说完前一刻，屏幕上看得见的文字块：`[层级 字号px]` 文字（字数）。层级：eyebrow 小标签、display 大数字、h1 标题、h2 小标题、body 正文、caption 注释、chart 图表文字。截图是 1920×1080 的那一刻（字幕在成片里另外压在底部，截图里没有）。

## s1 开场（片头之前）
### l01（7.8s）
- 口播：你跟 AI 助手说，帮我把周五下午两点的项目会挪到三点，别通知任何人。它回你，改好了。
- [eyebrow 26px] 01 / 06（2 字）
- [h1 76px] 周五的项目会（6 字）
- [body 44px] 14:00 → 15:00（4 字）
- [body 44px] 不发通知（4 字）
- [body 44px] 改好了（3 字）
- 合计（不含小标签、图表）：4 块，17 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/zh/s1_l01.png`
### l02（4.1s）
- 口播：可你打开日历一看，周五那场会，还是下午两点。
- [eyebrow 26px] 01 / 06（2 字）
- [h1 76px] 会议几点开始？（6 字）
- [body 44px] 改好了（3 字）
- [body 44px] 14:00（2 字）
- 合计（不含小标签、图表）：3 块，11 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/zh/s1_l02.png`
### l03（9.3s）
- 口播：能自己决定下一步做什么，还能用日历这样的工具帮你办事，这种 AI 助手叫智能体，英文叫 Agent。
- [eyebrow 26px] 01 / 06（2 字）
- [h1 76px] 智能体 Agent（4 字）
- [body 44px] AI 助手（3 字）
- [body 44px] 日历工具（4 字）
- 合计（不含小标签、图表）：3 块，11 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/zh/s1_l03.png`
### l04（11.5s）
- 口播：怎么知道它靠不靠谱？这就要做智能体评测，英文叫 Agent Eval。就像验收工作，先定标准，让它做几遍，每次都拿证据核对。
- [eyebrow 26px] 01 / 06（2 字）
- [h1 76px] 智能体评测 Agent Eval（7 字）
- [body 44px] 定标准（3 字）
- [body 44px] 重复做（3 字）
- [body 44px] 查证据（3 字）
- 合计（不含小标签、图表）：4 块，16 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/zh/s1_l04.png`

## c_problem（章节卡）
- 怎么算办好了？
- 截图：``

## s2 怎样才算改对了
### l05（5.9s）
- 口播：咱们在测试账号里复制一份日历，把模型、指令和工具放在一起测。
- [eyebrow 26px] 02 / 06（2 字）
- [h1 76px] 测试日历（4 字）
- [body 44px] 模型（2 字）
- [body 44px] 指令（2 字）
- [body 44px] 工具（2 字）
- 合计（不含小标签、图表）：4 块，10 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/zh/s2_l05.png`
### l06（7.4s）
- 口播：这道题，得把原来那场会挪到三点开始，时长、参会人这些都照旧。也不能多出一场会。
- [eyebrow 26px] 02 / 06（2 字）
- [h1 76px] 原来的那场会（6 字）
- [body 44px] 14:00 → 15:00（4 字）
- [body 44px] 其余不变（4 字）
- 合计（不含小标签、图表）：3 块，14 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/zh/s2_l06.png`
### l07（8.0s）
- 口播：把改动前后的日历一对，再查通知的发送记录。只要发出去过，就算后来撤回了，也得判失败。
- [eyebrow 26px] 02 / 06（2 字）
- [h1 76px] 两项都要查（5 字）
- [body 44px] 日历变化（4 字）
- [body 44px] 发送记录（4 字）
- 合计（不含小标签、图表）：3 块，13 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/zh/s2_l07.png`
### l08（8.5s）
- 口播：先查列表再改，或者直接按会议编号改，都行。打分时要是非得先查列表，就会把第二种做法判错。
- [eyebrow 26px] 02 / 06（2 字）
- [h1 76px] 两条路都可行（6 字）
- [body 44px] 先查列表（4 字）
- [body 44px] 直接用编号（5 字）
- 合计（不含小标签、图表）：3 块，15 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/zh/s2_l08.png`

## c_experiment（章节卡）
- 同样三次，打出两个分数
- 截图：``

## s3 三次都说改好了
### l09（6.5s）
- 口播：咱们模拟三次，每次都从同一份日历副本重新开始。三次，助手都说改好了。
- [eyebrow 26px] 教学模拟（4 字）
- [eyebrow 26px] 03 / 06（2 字）
- [h1 76px] 三次模拟（4 字）
- [eyebrow 22px] 01（1 字）
- [eyebrow 22px] 02（1 字）
- [eyebrow 22px] 03（1 字）
- [body 44px] 改好了（3 字）
- [body 44px] 改好了（3 字）
- [body 44px] 改好了（3 字）
- 合计（不含小标签、图表）：4 块，13 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/zh/s3_l09.png`
### l10（7.8s）
- 口播：第一次，日历没动。第二次，时间改对了，通知也发出去了。第三次，时间改对了，通知一条没发。
- [eyebrow 26px] 教学模拟（4 字）
- [eyebrow 26px] 03 / 06（2 字）
- [h1 76px] 日历和通知（5 字）
- [eyebrow 22px] 01（1 字）
- [eyebrow 22px] 02（1 字）
- [eyebrow 22px] 03（1 字）
- [body 44px] 14:00 · 未发（4 字）
- [body 44px] 15:00 · 已发（4 字）
- [body 44px] 15:00 · 未发（4 字）
- 合计（不含小标签、图表）：4 块，17 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/zh/s3_l10.png`
### l11（5.7s）
- 口播：只看回复，三次全过。真去查日历和发送记录，就剩第三次能过了。
- [eyebrow 26px] 教学模拟（4 字）
- [eyebrow 26px] 03 / 06（2 字）
- [h1 76px] 通过几次？（4 字）
- [display 86px] 3 / 3（2 字）
- [display 86px] 1 / 3（2 字）
- [body 44px] 只看回复（4 字）
- [body 44px] 查证据（3 字）
- 合计（不含小标签、图表）：5 块，15 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/zh/s3_l11.png`
### l12（8.5s）
- 口播：在这组模拟里，成功过一次，跟每次都成功，差得可远了。也不能拿这个分数去猜上线后的成功率。
- [eyebrow 26px] 教学模拟（4 字）
- [eyebrow 26px] 03 / 06（2 字）
- [h1 76px] 一次成功 ≠ 次次成功（8 字）
- [eyebrow 22px] 01（1 字）
- [eyebrow 22px] 02（1 字）
- [eyebrow 22px] 03（1 字）
- [body 44px] 失败（2 字）
- [body 44px] 失败（2 字）
- [body 44px] 通过（2 字）
- 合计（不含小标签、图表）：4 块，14 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/zh/s3_l12.png`

## c_lens（章节卡）
- 谁来打分？
- 截图：``

## s4 谁来打分
### l13（10.2s）
- 口播：有一项研究叫 τ-bench。研究人员让模型扮演用户。对话结束后，再看数据库里的结果跟目标对不对得上。
- [eyebrow 26px] 04 / 06（2 字）
- [h1 76px] τ-bench（1 字）
- [body 44px] 模拟用户（4 字）
- [body 44px] 数据库终态（5 字）
- [body 44px] 目标状态（4 字）
- [div 22px] Yao et al. · 2024 · arXiv 2406.12045（6 字）
- 合计（不含小标签、图表）：5 块，20 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/zh/s4_l13.png`
### l14（9.1s）
- 口播：回到咱们这道题，光看最后的日历，第二次就蒙混过关了。像时间对不对、通知发没发，都可以交给程序查。
- [eyebrow 26px] 04 / 06（2 字）
- [h1 76px] 第二次模拟（5 字）
- [body 44px] 15:00（2 字）
- [body 44px] 已发通知（4 字）
- 合计（不含小标签、图表）：3 块，11 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/zh/s4_l14.png`
### l15（11.5s）
- 口播：那解释得清不清楚呢？先请人给几个例子打分，再让 AI 按同样的标准打。两边意见不一样，就一起看看分歧在哪儿，改完标准再试。
- [eyebrow 26px] 04 / 06（2 字）
- [h1 76px] 解释清楚吗？（5 字）
- [body 44px] 人工评分（4 字）
- [body 44px] AI 评分（3 字）
- [body 44px] 对照分歧（4 字）
- 合计（不含小标签、图表）：4 块，16 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/zh/s4_l15.png`
### l16（8.0s）
- 口播：有些错，算个平均分就看不出来了。比如擅自发通知，得单独记一笔，话说得再客气也抵不了。
- [eyebrow 26px] 04 / 06（2 字）
- [h1 76px] 平均分会漏掉什么？（8 字）
- [body 44px] 语气友好（4 字）
- [body 44px] 擅发通知（4 字）
- 合计（不含小标签、图表）：3 块，16 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/zh/s4_l16.png`

## c_real（章节卡）
- 通知怎么发出去了？
- 截图：``

## s5 通知怎么发出去了
### l17（10.2s）
- 口播：第二次为什么发了通知？咱们看看助手填了什么，工具又回了什么。原来这个模拟工具默认发通知，助手没填这一项。
- [eyebrow 26px] 05 / 06（2 字）
- [h1 76px] 第二次的记录（6 字）
- [body 44px] 通知未填（4 字）
- [body 44px] 默认开启（4 字）
- [body 44px] 已发出（3 字）
- 合计（不含小标签、图表）：4 块，17 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/zh/s5_l17.png`
### l18（6.1s）
- 口播：那咱们先只改这一处，用户说别通知，助手调用工具时就明确选“关闭”。
- [eyebrow 26px] 05 / 06（2 字）
- [h1 76px] 只改这一处（5 字）
- [body 44px] 不要通知（4 字）
- [body 44px] 明确关闭（4 字）
- 合计（不含小标签、图表）：3 块，13 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/zh/s5_l18.png`
### l19（8.9s）
- 口播：新旧两版在同样的条件下各试几遍。再加一道题，要求通知所有参会人，看看它会不会一律关掉通知。
- [eyebrow 26px] 05 / 06（2 字）
- [h1 76px] 新旧版本都要测（7 字）
- [body 44px] 不要通知（4 字）
- [body 44px] 通知所有人（5 字）
- 合计（不含小标签、图表）：3 块，16 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/zh/s5_l19.png`
### l20（8.3s）
- 口播：还得留几道题，调试时先别用。最后用它们验收，看看换了新题还管不管用，再决定要不要更新。
- [eyebrow 26px] 05 / 06（2 字）
- [h1 76px] 留几道新题（5 字）
- [body 44px] 调试题（3 字）
- [body 44px] 验收题（3 字）
- 合计（不含小标签、图表）：3 块，11 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/zh/s5_l20.png`

## c_fix（章节卡）
- 写下第一道题
- 截图：``

## s6 给自己的助手出道题
### l21（9.3s）
- 口播：今天就找一条助手办砸了的记录，去掉隐私，写下当时什么情况、你提了什么要求、怎样算办成、去哪儿查证。
- [eyebrow 26px] 06 / 06（2 字）
- [h1 76px] 从一次失误开始（7 字）
- [body 44px] 起点（2 字）
- [body 44px] 要求（2 字）
- [body 44px] 成功条件（4 字）
- [body 44px] 证据（2 字）
- 合计（不含小标签、图表）：5 块，17 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/zh/s6_l21.png`
### l22（8.5s）
- 口播：先试试正常改时间，再试试三点已经有约，按约定，助手得先问你。再出一道题，明说不许取消会议。
- [eyebrow 26px] 06 / 06（2 字）
- [h1 76px] 再补三道题（5 字）
- [body 44px] 正常改期（4 字）
- [body 44px] 时间冲突（4 字）
- [body 44px] 禁止取消（4 字）
- 合计（不含小标签、图表）：4 块，17 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/zh/s6_l22.png`
### l23（8.7s）
- 口播：先记下旧版的表现，查清原因，改一处，再把练习题全测一遍。碰到新错就加道题，以后再犯就能抓住。
- [eyebrow 26px] 06 / 06（2 字）
- [h1 76px] 每次更新都重测（7 字）
- [body 44px] 记表现（3 字）
- [body 44px] 查原因（3 字）
- [body 44px] 改一处（3 字）
- [body 44px] 全套重测（4 字）
- [body 44px] 加新题（3 字）
- 合计（不含小标签、图表）：6 块，23 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/zh/s6_l23.png`
### l24（10.2s）
- 口播：改会议时间，咱们查了日历和通知。换成只写邮件草稿，千万别发，你会查哪儿？看看草稿内容和收件人，再查发送记录。
- [eyebrow 26px] 06 / 06（2 字）
- [h1 76px] 只写草稿，别发（6 字）
- [body 44px] 草稿和收件人（6 字）
- [body 44px] 发送记录（4 字）
- [div 22px] AI 配音 · 字体 MiSans（6 字）
- 合计（不含小标签、图表）：4 块，22 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/zh/s6_l24.png`

