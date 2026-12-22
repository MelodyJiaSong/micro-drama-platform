# 屏幕文字（逐屏）

每句口播说完前一刻，屏幕上看得见的文字块：`[层级 字号px]` 文字（字数）。层级：eyebrow 小标签、display 大数字、h1 标题、h2 小标题、body 正文、caption 注释、chart 图表文字。截图是 1920×1080 的那一刻（字幕在成片里另外压在底部，截图里没有）。

## s1 开场（片头之前）
### l01（11.7s）
- 口播：明明只有两个人登录，报表上却写着三个人。负责审代码的 AI 留了句评论，逻辑正确，建议把表名写得更清楚。这样的评审，你给几分？
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 谁来评审 AI？（5 字）
- [chart 48px] 实际（2 字）
- [chart 48px] 报表（2 字）
- [chart 44px] AI 评论（3 字）
- [chart 124px] 2（1 字）
- [chart 124px] 3（1 字）
- [chart 51px] 逻辑正确（4 字）
- 合计（不含小标签、图表）：1 块，5 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/zh/s1_l01.png`
### l02（13.3s）
- 口播：假设你在开发这款代码助手。每改一次提示词，你都想知道，上次没讲清楚的错误，这回有多少讲明白了？要靠同事来评，每改一次，就得重读几百条评论。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 改完提示词呢？（6 字）
- [chart 42px] 同事（2 字）
- [chart 42px] 这一次（3 字）
- [chart 51px] 几百条评论（5 字）
- [chart 51px] 讲清楚了吗？（5 字）
- 合计（不含小标签、图表）：1 块，6 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/zh/s1_l02.png`
### l03（10.9s）
- 口播：你也可以让另一个大语言模型，按你给的标准，逐条评价这些评论。这就叫大模型当裁判，英文叫 LLM as a Judge。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 大模型当裁判（6 字）
- [chart 48px] 代码助手（4 字）
- [chart 48px] 评论（2 字）
- [chart 48px] 裁判（2 字）
- [div 28px] Zheng et al. · MT-Bench · §3（6 字）
- 合计（不含小标签、图表）：2 块，12 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/zh/s1_l03.png`

## c_problem（章节卡）
- 工程师看了什么？
- 截图：``

## s2 人看了什么？
### l04（7.0s）
- 口播：可同事会先打开需求单。裁判要是只看到那条评论，能知道报表该统计什么吗？
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 缺了什么？（4 字）
- [chart 42px] 同事（2 字）
- [chart 42px] 裁判（2 字）
- [chart 51px] 先看需求单（5 字）
- [chart 51px] 只看到评论（5 字）
- 合计（不含小标签、图表）：1 块，4 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/zh/s2_l04.png`
### l05（8.3s）
- 口播：咱们跟着同事查一遍。需求写的是，今天有多少人登录过？同一个人登录好几次，也只算一个人。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 今天有多少人登录？（8 字）
- [chart 75px] 只算一次（4 字）
- [chart 54px] 同一人（3 字）
- 合计（不含小标签、图表）：1 块，8 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/zh/s2_l05.png`
### l06（9.6s）
- 口播：今天的登录表里，一行代表一次登录。小林早上来了一次，下午又来了一次。小周只来了一次。三行记录，两个人。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 三次登录，几个人？（7 字）
- [chart 55px] 小林（2 字）
- [chart 55px] 小林（2 字）
- [chart 55px] 小周（2 字）
- [chart 43px] 09:00（2 字）
- [chart 43px] 14:00（2 字）
- [chart 43px] 16:00（2 字）
- [chart 50px] 同一人（3 字）
- [chart 50px] 另一人（3 字）
- 合计（不含小标签、图表）：1 块，7 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/zh/s2_l06.png`

## c_experiment（章节卡）
- 到底在测什么？
- 截图：``

## s3 错在哪儿？
### l07（10.9s）
- 口播：代码里这句 SQL 用的是 count 星号。它数的是行。咱们跑一下，结果是三。把它改成按用户编号去重再数，结果就是二。
- [eyebrow 26px] SQL 实测（3 字）
- [h1 78px] 跑一下 SQL（4 字）
- [chart 90px] 3（1 字）
- [chart 58px] COUNT(*)（1 字）
- [chart 90px] 2（1 字）
- [chart 58px] COUNT(DISTINCT user_id)（4 字）
- [div 28px] SQLite · Built-in Aggregate Functions（5 字）
- 合计（不含小标签、图表）：2 块，9 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/zh/s3_l07.png`
### l08（10.0s）
- 口播：你可能会问，写个单元测试，断言结果等于二，不就完了吗？对，要验证这段查询在这组数据上算得对不对，这就够了。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 单元测试（4 字）
- [chart 69px] assert result == 2（3 字）
- [chart 55px] 实际   3（3 字）
- 合计（不含小标签、图表）：1 块，4 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/zh/s3_l08.png`
### l09（9.3s）
- 口播：可咱们在开发代码助手。咱们想测的是，助手写的这条评论，有没有把人数为什么算多了，给开发者讲明白？
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 评论讲清楚了吗？（7 字）
- [chart 42px] 被评对象（4 字）
- [chart 42px] 能否解释（4 字）
- [chart 51px] 助手的评论（5 字）
- [chart 51px] 人数偏高（4 字）
- 合计（不含小标签、图表）：1 块，7 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/zh/s3_l09.png`
### l10（12.6s）
- 口播：假设只问裁判，这条评论写得怎么样，满分十分。它可能因为改表名的建议很具体，给了八分。可助手连逻辑都说成是对的，根本没发现这个错误。
- [eyebrow 26px] 示意判定（4 字）
- [h1 78px] 八分够吗？（4 字）
- [chart 139px] 8/10（2 字）
- [chart 55px] 表名建议具体（6 字）
- [chart 55px] 漏了错误（4 字）
- 合计（不含小标签、图表）：1 块，4 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/zh/s3_l10.png`

## c_lens（章节卡）
- 怎样才算通过？
- 截图：``

## s4 怎样教模型判？
### l11（9.1s）
- 口播：把同事刚才看的材料也交给裁判。需求、原来的 SQL、三行数据、实际跑出来的结果，还有助手写的评论。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 裁判看什么？（5 字）
- [chart 47px] 需求（2 字）
- [chart 47px] SQL（1 字）
- [chart 47px] 数据（2 字）
- [chart 47px] 结果（2 字）
- [chart 47px] 评论（2 字）
- 合计（不含小标签、图表）：1 块，5 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/zh/s4_l11.png`
### l12（10.7s）
- 口播：材料齐了，还得说清楚怎样才算通过。这套评分标准，英文叫 Rubric。咱们只查这条评论有没有解释清楚这个错误。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 评分标准 Rubric（5 字）
- [chart 42px] 评论（2 字）
- [chart 42px] 判据（2 字）
- [chart 51px] 解释清楚？（4 字）
- [chart 51px] 怎样算通过？（5 字）
- [div 28px] Hamel Husain · Using LLM-as-a-Judge（7 字）
- 合计（不含小标签、图表）：2 块，12 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/zh/s4_l12.png`
### l13（10.4s）
- 口播：怎么才算解释清楚？得说到同一个人登录多次，会被重复计算，还得指出这会让人数偏高。少了哪一点，这一项都不通过。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 两点都要说清（6 字）
- [chart 42px] 原因（2 字）
- [chart 42px] 影响（2 字）
- [chart 51px] 同一人重复计数（7 字）
- [chart 51px] 人数偏高（4 字）
- 合计（不含小标签、图表）：1 块，6 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/zh/s4_l13.png`
### l14（13.3s）
- 口播：拿开头那条评论试试。咱们希望裁判给出判定，再引用原话说明理由。比如，不通过。助手说，逻辑正确。它没指出小林被算了两次，也没说人数多算了一个。
- [eyebrow 26px] 示意判定（4 字）
- [h1 78px] 判定和原话（5 字）
- [chart 59px] “逻辑正确”（4 字）
- [chart 65px] 不通过（3 字）
- 合计（不含小标签、图表）：1 块，5 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/zh/s4_l14.png`

## c_real（章节卡）
- 换句评论试试
- 截图：``

## s5 换句话试试
### l15（11.1s）
- 口播：可只判对这一条还不够。我写了行代码，评论里只要提到去重，就算通过。开头那条没提去重，它也判对了。怎么拆穿这个小把戏？
- [eyebrow 26px] 关键词实测 · 预期判定（9 字）
- [h1 78px] 搜关键词就够了？（7 字）
- [chart 58px] 逻辑正确（4 字）
- [chart 48px] 关键词（3 字）
- [chart 48px] 应判（2 字）
- 合计（不含小标签、图表）：1 块，7 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/zh/s5_l15.png`
### l16（11.1s）
- 口播：同一段 SQL，换条评论。第一条，登录记录不用去重，人数算得没问题。代码看到去重两个字，就放过去了。你看，它把意思读反了。
- [eyebrow 26px] 关键词实测 · 预期判定（9 字）
- [h1 78px] 提到了，意思却反了（8 字）
- [chart 58px] 不用去重（4 字）
- [chart 48px] 关键词（3 字）
- [chart 48px] 应判（2 字）
- 合计（不含小标签、图表）：1 块，8 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/zh/s5_l16.png`
### l17（11.7s）
- 口播：第二条，小林登录两次，你就把他算成了两个人，人数多算了一个。这回没说去重，代码给拦了。可它把问题讲明白了，裁判应该让它通过。
- [eyebrow 26px] 关键词实测 · 预期判定（9 字）
- [h1 78px] 没提，也讲清了（6 字）
- [chart 58px] 一人算了两次，人数偏高（10 字）
- [chart 48px] 关键词（3 字）
- [chart 48px] 应判（2 字）
- 合计（不含小标签、图表）：1 块，6 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/zh/s5_l17.png`

## c_fix（章节卡）
- 裁判能信吗？
- 截图：``

## s6 裁判能信吗？
### l18（9.8s）
- 口播：要是你已经拿这几条调过裁判，再用原题验收，成绩可能虚高。所以，动手改之前，先留一批没见过的代码和评论。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 留一批新题（5 字）
- [chart 42px] 调裁判（3 字）
- [chart 42px] 验收（2 字）
- [chart 51px] 用过的题（4 字）
- [chart 51px] 留出的题（4 字）
- [div 28px] OpenAI · Evaluation best practices（4 字）
- 合计（不含小标签、图表）：2 块，9 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/zh/s6_l18.png`
### l19（15.2s）
- 口播：让工程师和模型看同样的材料，各自判。工程师之间有分歧，就对照需求和测试结果讨论。拿大家达成一致的结论做对照，看模型放过了多少条坏评论，误拦了多少条好评论。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 跟工程师对照（6 字）
- [chart 42px] 坏评论（3 字）
- [chart 42px] 好评论（3 字）
- [chart 51px] 被放过（3 字）
- [chart 51px] 被误拦（3 字）
- [div 28px] OpenAI · Evaluation best practices（4 字）
- 合计（不含小标签、图表）：2 块，10 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/zh/s6_l19.png`
### l20（15.2s）
- 口播：误判率能接受了，再让新旧两个版本的助手审同一批代码。单元测试查的是，三行记录算出了几个人。用同一个裁判评两版评论，看的就是，谁把多算一个人的原因讲清楚了。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 比较新旧版本（6 字）
- [chart 42px] 单元测试（4 字）
- [chart 42px] 同一个裁判（5 字）
- [chart 51px] 算出几个人？（5 字）
- [chart 51px] 谁解释清楚了？（6 字）
- [div 28px] AI 配音 / MiSans（4 字）
- 合计（不含小标签、图表）：2 块，10 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/zh/s6_l20.png`

