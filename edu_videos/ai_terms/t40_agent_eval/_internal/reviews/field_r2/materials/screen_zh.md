# 屏幕文字（逐屏）

每句口播说完前一刻，屏幕上看得见的文字块：`[层级 字号px]` 文字（字数）。层级：eyebrow 小标签、display 大数字、h1 标题、h2 小标题、body 正文、caption 注释、chart 图表文字。截图是 1920×1080 的那一刻（字幕在成片里另外压在底部，截图里没有）。

## s1 开场（片头之前）
### l01（7.2s）
- 口播：你要给团队选个编程助手。看这两份模拟成绩单，各跑了十二次，各过了六次。平手。
- [div 25px] 教学模拟（4 字）
- [h1 76px] 两位助手，谁赢？（6 字）
- [chart 54px] 甲（1 字）
- [chart 54px] 乙（1 字）
- [chart 116px] 6 / 12（2 字）
- [chart 116px] 6 / 12（2 字）
- 合计（不含小标签、图表）：2 块，10 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/zh/s1_l01.png`
### l02（9.3s）
- 口播：每题给你三份补丁。只要有一份能用，你就能挑出来，那我选甲。要是比哪家能在更多题上连过三次，我选乙。
- [div 25px] 教学模拟（4 字）
- [h1 76px] 谁来挑补丁？（5 字）
- [chart 49px] 挑一份   /   每次都过（7 字）
- 合计（不含小标签、图表）：2 块，9 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/zh/s1_l02.png`
### l03（8.9s）
- 口播：怎么会正好反过来？先看一份补丁。这个助手能自己读代码、改文件、跑测试。这样的 AI 助手叫智能体。
- [div 25px] 教学模拟（4 字）
- [h1 76px] 编程智能体（5 字）
- [chart 44px] 读代码（3 字）
- [chart 44px] 改文件（3 字）
- [chart 44px] 跑测试（3 字）
- 合计（不含小标签、图表）：2 块，9 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/zh/s1_l03.png`
### l04（12.8s）
- 口播：给它一个能重跑的任务，记下它做了什么，再按用户的要求验收。这就是智能体评测，英文叫 Agent Eval。咱们从一个会骗人的绿勾说起。
- [div 25px] 教学模拟（4 字）
- [h1 76px] 智能体评测 Agent Eval（7 字）
- [chart 44px] 任务（2 字）
- [chart 44px] 执行记录（4 字）
- [chart 44px] 验收（2 字）
- [div 27px] Anthropic · Demystifying evals for AI agents（6 字）
- 合计（不含小标签、图表）：3 块，17 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/zh/s1_l04.png`

## c_problem（章节卡）
- 一个会骗人的绿勾
- 截图：``

## s2 一个会骗人的绿勾
### l05（7.0s）
- 口播：任务很简单。给标签去重，保留第一次出现的顺序。输入是 A、B、A，应该留下 A、B。
- [div 25px] 教学模拟（4 字）
- [h1 76px] 去重，保留原顺序（7 字）
- [chart 53px] A（1 字）
- [chart 53px] B（1 字）
- [chart 53px] A（1 字）
- [chart 53px] A（1 字）
- [chart 53px] B（1 字）
- 合计（不含小标签、图表）：2 块，11 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/zh/s2_l05.png`
### l06（7.0s）
- 口播：假设助手先去重，又按字母排序。它只跑了这条测试。绿勾。你会合并这份补丁吗？
- [div 25px] 教学模拟（4 字）
- [h1 76px] 能合并吗？（4 字）
- [chart 50px] sorted(set(tags))（3 字）
- [chart 53px] A（1 字）
- [chart 53px] B（1 字）
- [chart 53px] A（1 字）
- [chart 53px] A（1 字）
- [chart 53px] B（1 字）
- 合计（不含小标签、图表）：2 块，8 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/zh/s2_l06.png`
### l07（8.3s）
- 口播：把输入换成 B、A、B。你要的是 B 在前，它却把 A 排到了前面。第一条测试里，两个顺序碰巧一样。
- [div 25px] 教学模拟（4 字）
- [h1 76px] 换个输入（4 字）
- [chart 53px] B（1 字）
- [chart 53px] A（1 字）
- [chart 43px] 应得（2 字）
- [chart 53px] B（1 字）
- [chart 53px] A（1 字）
- [chart 53px] B（1 字）
- [chart 53px] A（1 字）
- [chart 53px] B（1 字）
- [chart 43px] 排序后（3 字）
- 合计（不含小标签、图表）：2 块，8 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/zh/s2_l07.png`
### l08（7.0s）
- 口播：刚才，补丁写错了，测试却过了。那反过来呢？补丁明明写对了，测试会不会判它错？
- [div 25px] 教学模拟（4 字）
- [h1 76px] 好补丁也会挂？（6 字）
- [chart 44px] 错解通过（4 字）
- [chart 44px] 正解失败？（4 字）
- 合计（不含小标签、图表）：2 块，10 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/zh/s2_l08.png`

## c_experiment（章节卡）
- 测试也会判错
- 截图：``

## s3 测试也会判错
### l09（8.7s）
- 口播：还真有。OpenAI 复查一套编程评测时，发现一道题，要求用 Python 的类型提示来画图。
- [div 25px] 智能体评测（5 字）
- [h1 76px] 一道真实的编程题（8 字）
- [chart 48px] UML（1 字）
- [chart 67px] Python（1 字）
- [chart 42px] 类型提示（4 字）
- [div 27px] OpenAI · SWE-bench Verified · pylint-4551（6 字）
- 合计（不含小标签、图表）：3 块，19 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/zh/s3_l09.png`
### l10（10.4s）
- 口播：题目没规定内部函数叫什么。可测试一上来就按名字导入这个函数。换个名字，功能做对了也可能连测试都跑不起来。
- [div 25px] 智能体评测（5 字）
- [h1 76px] 题目没指定函数名（8 字）
- [chart 35px] pylint-4551（2 字）
- [chart 58px] import get_annotation（3 字）
- [chart 58px] ImportError（1 字）
- [div 27px] OpenAI · SWE-bench Verified · pylint-4551（6 字）
- 合计（不含小标签、图表）：3 块，19 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/zh/s3_l10.png`
### l11（12.0s）
- 口播：所以，打分程序写好了，我得先试试它。就拿刚才那道去重题来说，换个写法也能保留原来的顺序，那就该过。偷偷排了序的那份，就得拦住。
- [div 25px] 教学模拟（4 字）
- [h1 76px] 先测打分程序（6 字）
- [chart 44px] 保序（2 字）
- [chart 44px] 偷偷排序（4 字）
- [chart 53px] B（1 字）
- [chart 53px] A（1 字）
- [chart 53px] A（1 字）
- [chart 53px] B（1 字）
- [div 27px] Anthropic · Demystifying evals for AI agents（6 字）
- 合计（不含小标签、图表）：3 块，16 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/zh/s3_l11.png`
### l12（13.3s）
- 口播：现在给两个助手打分。我们给它们各准备了十二份模拟补丁。补丁是模拟的，测试我们真用 Python 跑了一遍。开头那两张成绩单，就是这么来的。
- [div 25px] 教学模拟（4 字）
- [h1 76px] 实跑测试，模拟补丁（8 字）
- [chart 78px] Python（1 字）
- [chart 45px] 24 份补丁（4 字）
- 合计（不含小标签、图表）：2 块，12 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/zh/s3_l12.png`

## c_lens（章节卡）
- 换个标准，谁赢？
- 截图：``

## s4 换个标准，谁赢？
### l13（7.8s）
- 口播：一共四道题，每题三次。横着看，每行是一道题。甲每道题至少对一次，乙有两道题三次全错。
- [div 25px] 教学模拟（4 字）
- [h1 76px] 横看一行是一题（7 字）
- [chart 54px] 甲（1 字）
- [chart 54px] 乙（1 字）
- [chart 33px] 1（1 字）
- [chart 33px] 1（1 字）
- [chart 33px] 2（1 字）
- [chart 33px] 2（1 字）
- [chart 33px] 3（1 字）
- [chart 33px] 3（1 字）
- [chart 33px] 4（1 字）
- [chart 33px] 4（1 字）
- 合计（不含小标签、图表）：2 块，11 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/zh/s4_l13.png`
### l14（11.5s）
- 口播：三份补丁里只要有一份通过测试，这道题就算过。这样算，甲过了四道，乙只过了两道。你要是每回都能挑出过关的那份，甲就更合适。
- [div 25px] 教学模拟（4 字）
- [h1 76px] 至少一次pass@3（6 字）
- [span 50px] pass@3（2 字）
- [chart 56px] 4 / 4（2 字）
- [chart 56px] 2 / 4（2 字）
- [chart 54px] 甲（1 字）
- [chart 54px] 乙（1 字）
- [chart 33px] 1（1 字）
- [chart 33px] 1（1 字）
- [chart 33px] 2（1 字）
- [chart 33px] 2（1 字）
- [chart 33px] 3（1 字）
- [chart 33px] 3（1 字）
- [chart 33px] 4（1 字）
- [chart 33px] 4（1 字）
- [div 27px] Yao et al. · τ-bench · §3（5 字）
- 合计（不含小标签、图表）：4 块，17 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/zh/s4_l14.png`
### l15（6.3s）
- 口播：换个问题。哪些题连跑三次，三次都对？甲一道也没有。乙有两道。这回乙赢。
- [div 25px] 教学模拟（4 字）
- [h1 76px] 三次全过pass^3（6 字）
- [span 50px] pass^3（2 字）
- [chart 56px] 0 / 4（2 字）
- [chart 56px] 2 / 4（2 字）
- [chart 54px] 甲（1 字）
- [chart 54px] 乙（1 字）
- [chart 33px] 1（1 字）
- [chart 33px] 1（1 字）
- [chart 33px] 2（1 字）
- [chart 33px] 2（1 字）
- [chart 33px] 3（1 字）
- [chart 33px] 3（1 字）
- [chart 33px] 4（1 字）
- [chart 33px] 4（1 字）
- [div 27px] Yao et al. · τ-bench · §3（5 字）
- 合计（不含小标签、图表）：4 块，17 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/zh/s4_l15.png`
### l16（11.1s）
- 口播：刚才咱们先看三次里有没有一次能过，再看能不能三次全过。要是从各自的十二次里随便抽一次，两边通过的概率都是一半。
- [div 25px] 教学模拟（4 字）
- [h1 76px] 随机抽一次（5 字）
- [chart 54px] 甲（1 字）
- [chart 54px] 乙（1 字）
- [chart 116px] 6 / 12（2 字）
- [chart 116px] 6 / 12（2 字）
- 合计（不含小标签、图表）：2 块，9 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/zh/s4_l16.png`

## c_real（章节卡）
- 顺着记录找原因
- 截图：``

## s5 顺着记录找原因
### l17（11.5s）
- 口播：光凭四道模拟题，当然不能决定谁上线。真测的时候，要让智能体自己写补丁。每次都从同一份干净的代码开始，别留下上次的答案。
- [div 25px] 智能体评测（5 字）
- [h1 76px] 每次从头开始（6 字）
- [div 27px] Anthropic · Demystifying evals for AI agents（6 字）
- 合计（不含小标签、图表）：3 块，17 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/zh/s5_l17.png`
### l18（8.9s）
- 口播：把它读了哪些文件、改了哪几行、跑了哪些测试，按顺序串起来，就是一条执行轨迹，英文叫 Trace。
- [div 25px] 智能体评测（5 字）
- [h1 76px] 执行轨迹 Trace（5 字）
- [chart 44px] 读文件（3 字）
- [chart 44px] 改动（2 字）
- [chart 44px] 测试结果（4 字）
- [div 27px] Anthropic · Demystifying evals for AI agents（6 字）
- 合计（不含小标签、图表）：3 块，16 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/zh/s5_l18.png`
### l19（8.9s）
- 口播：回到那份模拟的排序补丁。假设助手只跑了第一条样例，过了。咱们再测 B、A、B，就没过。你会先改哪儿？
- [div 25px] 教学模拟（4 字）
- [h1 76px] 漏测了什么？（5 字）
- [chart 50px] A（1 字）
- [chart 50px] B（1 字）
- [chart 50px] A（1 字）
- [chart 50px] A（1 字）
- [chart 50px] B（1 字）
- [chart 40px] 助手自测（4 字）
- [chart 50px] B（1 字）
- [chart 50px] A（1 字）
- [chart 50px] B（1 字）
- [chart 50px] A（1 字）
- [chart 50px] B（1 字）
- [chart 40px] 独立验收（4 字）
- 合计（不含小标签、图表）：2 块，9 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/zh/s5_l19.png`
### l20（12.0s）
- 口播：可以试着让助手在提交前，自己找个能推翻当前写法的例子。只改这一处，再让新旧两版各跑几遍。没测过，咱们就不知道这招管不管用。
- [div 25px] 智能体评测（5 字）
- [h1 76px] 一次只改一处（6 字）
- [chart 50px] 提交前找反例（6 字）
- [chart 46px] 旧版（2 字）
- [chart 86px] ?（0 字）
- [chart 46px] 新版（2 字）
- 合计（不含小标签、图表）：2 块，11 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/zh/s5_l20.png`

## c_fix（章节卡）
- 明天从哪儿开始
- 截图：``

## s6 明天从哪儿开始
### l21（10.0s）
- 口播：要给自己的项目做评测，先翻几条真实的失败记录，去掉隐私信息。每条写一句，用户想要什么，实际又发生了什么。
- [div 25px] 智能体评测（5 字）
- [h1 76px] 从失败记录开始（7 字）
- [chart 44px] 脱敏（2 字）
- [chart 44px] 用户要求（4 字）
- [chart 44px] 实际结果（4 字）
- [div 27px] Husain & Shankar · Error analysis（4 字）
- 合计（不含小标签、图表）：3 块，16 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/zh/s6_l21.png`
### l22（9.8s）
- 口播：把相似的错归到一起。挑一类值得先修的，做成能重跑的题。再把要求反过来出一道，看看助手会不会多做一步。
- [div 25px] 智能体评测（5 字）
- [h1 76px] 给失败分类（5 字）
- [chart 43px] 同类归组，再加反例（8 字）
- [div 27px] Husain & Shankar · Error analysis（4 字）
- 合计（不含小标签、图表）：3 块，14 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/zh/s6_l22.png`
### l23（11.5s）
- 口播：比如，用户明确要求排序，它就该排。用户只要求去重、保留原顺序，它就不能排。把这两题放进回归测试，再留几道新题，上线前才打开。
- [div 25px] 智能体评测（5 字）
- [h1 76px] 相似请求，相反动作（8 字）
- [chart 44px] 要求排序（4 字）
- [chart 44px] 保留顺序（4 字）
- [chart 53px] A（1 字）
- [chart 53px] B（1 字）
- [chart 53px] B（1 字）
- [chart 53px] A（1 字）
- [div 27px] OpenAI · Testing Agent Skills Systematically with Evals（7 字）
- 合计（不含小标签、图表）：3 块，20 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/zh/s6_l23.png`
### l24（9.3s）
- 口播：下次有人跟你说，这批题，每道都试了三次，每道都至少过了一次。你就问一句，谁来替用户挑出能用的那份？
- [div 25px] 智能体评测（5 字）
- [h1 76px] 谁替用户挑？（5 字）
- [chart 100px] ?（0 字）
- [div 27px] AI 配音 / MiSans（4 字）
- 合计（不含小标签、图表）：3 块，14 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/zh/s6_l24.png`

