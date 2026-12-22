# 屏幕文字（逐屏）

每句口播说完前一刻，屏幕上看得见的文字块：`[层级 字号px]` 文字（字数）。层级：eyebrow 小标签、display 大数字、h1 标题、h2 小标题、body 正文、caption 注释、chart 图表文字。截图是 1920×1080 的那一刻（字幕在成片里另外压在底部，截图里没有）。

## s1 开场（片头之前）
### l01（7.2s）
- 口播：你要给团队选个编程助手。看这两份模拟成绩单，各跑了十二次，各过了六次。平手。
- 合计（不含小标签、图表）：0 块，0 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/zh/s1_l01.png`
### l02（8.5s）
- 口播：假如每题给你三份补丁，有能用的你就能挑出来，我选甲。要比谁能在更多题上连过三次，我选乙。
- 屏幕同上一句
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/zh/s1_l02.png`
### l03（8.9s）
- 口播：怎么会正好反过来？先看一份补丁。这个助手能自己读代码、改文件、跑测试。这样的 AI 助手叫智能体。
- 屏幕同上一句
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/zh/s1_l03.png`
### l04（12.8s）
- 口播：给它一个能重跑的任务，记下它做了什么，再按用户的要求验收。这就是智能体评测，英文叫 Agent Eval。咱们从一个会骗人的绿勾说起。
- 屏幕同上一句
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/zh/s1_l04.png`

## c_problem（章节卡）
- 一个会骗人的绿勾
- 截图：``

## s2 一个会骗人的绿勾
### l05（7.0s）
- 口播：任务很简单。给标签去重，保留第一次出现的顺序。输入是 A、B、A，应该留下 A、B。
- 合计（不含小标签、图表）：0 块，0 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/zh/s2_l05.png`
### l06（7.0s）
- 口播：假设助手先去重，又按字母排序。它只跑了这条测试。绿勾。你会合并这份补丁吗？
- 屏幕同上一句
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/zh/s2_l06.png`
### l07（8.3s）
- 口播：把输入换成 B、A、B。你要的是 B 在前，它却把 A 排到了前面。第一条测试里，两个顺序碰巧一样。
- 屏幕同上一句
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/zh/s2_l07.png`
### l08（6.1s）
- 口播：这次是错的也能过。那反过来，补丁明明写对了，测试却不让过，可能吗？
- 屏幕同上一句
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/zh/s2_l08.png`

## c_experiment（章节卡）
- 测试也会判错
- 截图：``

## s3 测试也会判错
### l09（8.7s）
- 口播：还真有。OpenAI 复查一套编程评测时，发现一道题，要求用 Python 的类型提示来画图。
- 合计（不含小标签、图表）：0 块，0 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/zh/s3_l09.png`
### l10（10.4s）
- 口播：题目没规定内部函数叫什么。可测试一上来就按名字导入这个函数。换个名字，功能做对了也可能连测试都跑不起来。
- 屏幕同上一句
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/zh/s3_l10.png`
### l11（10.7s）
- 口播：所以我写完打分程序，会先拿两份补丁试它。一份用另一种写法，顺序保留得好好的，应该过。那份偷偷排序的，应该被拦住。
- 屏幕同上一句
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/zh/s3_l11.png`
### l12（11.3s）
- 口播：现在给两个助手打分。咱们给它们各准备了十二份模拟补丁，用 Python 真的跑了测试。开头那两张成绩单，就是这么来的。
- 屏幕同上一句
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/zh/s3_l12.png`

## c_lens（章节卡）
- 同分，排名却反过来
- 截图：``

## s4 同分，排名却反过来
### l13（7.8s）
- 口播：一共四道题，每题三次。横着看，每行是一道题。甲每道题至少对一次，乙有两道题三次全错。
- 合计（不含小标签、图表）：0 块，0 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/zh/s4_l13.png`
### l14（9.3s）
- 口播：三份里，至少有一份通过测试，这道题就算过。甲有四道，乙只有两道。要是能可靠地挑出通过的补丁，甲占优。
- 屏幕同上一句
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/zh/s4_l14.png`
### l15（6.3s）
- 口播：换个问题。哪些题连跑三次，三次都对？甲一道也没有。乙有两道。这回乙赢。
- 屏幕同上一句
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/zh/s4_l15.png`
### l16（10.9s）
- 口播：一个问，三次里至少能不能过一次？另一个问，能不能次次都过？可要是从这十二次里随机抽一次，两边通过的概率都是一半。
- 屏幕同上一句
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/zh/s4_l16.png`

## c_real（章节卡）
- 顺着记录找原因
- 截图：``

## s5 顺着记录找原因
### l17（11.5s）
- 口播：光凭四道模拟题，当然不能决定谁上线。真测的时候，要让智能体自己写补丁。每次都从同一份干净的代码开始，别留下上次的答案。
- 合计（不含小标签、图表）：0 块，0 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/zh/s5_l17.png`
### l18（8.9s）
- 口播：把它读了哪些文件、改了哪几行、跑了哪些测试，按顺序串起来，就是一条执行轨迹，英文叫 Trace。
- 屏幕同上一句
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/zh/s5_l18.png`
### l19（8.9s）
- 口播：回到那份模拟的排序补丁。假设助手只跑了第一条样例，过了。咱们再测 B、A、B，就没过。你会先改哪儿？
- 屏幕同上一句
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/zh/s5_l19.png`
### l20（12.0s）
- 口播：可以试着让助手在提交前，自己找个能推翻当前写法的例子。只改这一处，再让新旧两版各跑几遍。没测过，咱们就不知道这招管不管用。
- 屏幕同上一句
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/zh/s5_l20.png`

## c_fix（章节卡）
- 明天从哪儿开始
- 截图：``

## s6 明天从哪儿开始
### l21（10.0s）
- 口播：要给自己的项目做评测，先翻几条真实的失败记录，去掉隐私信息。每条写一句，用户想要什么，实际又发生了什么。
- 合计（不含小标签、图表）：0 块，0 字
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/zh/s6_l21.png`
### l22（9.6s）
- 口播：把相似的错归到一起。挑一类值得先修的，做成能重跑的题。再加一道相反的，专门检查助手会不会多做一步。
- 屏幕同上一句
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/zh/s6_l22.png`
### l23（11.5s）
- 口播：比如，用户明确要求排序，它就该排。用户只要求去重、保留原顺序，它就不能排。把这两题放进回归测试，再留几道新题，上线前才打开。
- 屏幕同上一句
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/zh/s6_l23.png`
### l24（8.5s）
- 口播：下次有人说，这批题，每题三份补丁里至少有一份能过。你就问一句，谁来替用户挑出能用的那份？
- 屏幕同上一句
- 截图：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/zh/s6_l24.png`

