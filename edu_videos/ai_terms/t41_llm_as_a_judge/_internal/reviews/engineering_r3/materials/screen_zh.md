# 屏幕文字（逐屏）

每句口播说完前一刻，屏幕上看得见的文字块：`[层级 字号px]` 文字（字数）。层级：eyebrow 小标签、display 大数字、h1 标题、h2 小标题、body 正文、caption 注释、chart 图表文字。截图是 1920×1080 的那一刻（字幕在成片里另外压在底部，截图里没有）。

## s1 开场（片头之前）
### l01（7.4s）
- 口播：LLM as a Judge，就是让大语言模型当裁判，按你定的标准评价一条回答。
- [eyebrow 28px] 定义（2 字）
- [eyebrow 28px] LLM as a Judge（4 字）
- [h1 77px] 大模型当裁判（6 字）
- [chart 49px] 回答（2 字）
- [chart 77px] 判定（2 字）
- [chart 52px] 大模型（3 字）
- [chart 46px] ＋ 评分标准（4 字）
- [div 28px] Zheng et al. / MT-Bench §3（6 字）
- 合计（不含小标签、图表）：2 块，12 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/zh/s1_l01.png`
### l02（10.0s）
- 口播：代码助手写了条评论，“按用户编号去重就行。”改法对，就算把问题讲清楚了吗？咱们再调一次模型，让它评这条评论。
- [eyebrow 28px] 定义（2 字）
- [eyebrow 28px] 代码评审（4 字）
- [h1 77px] 改对了，讲清了吗？（7 字）
- [chart 55px] “按用户编号去重就行。”（9 字）
- [chart 49px] 助手（2 字）
- [chart 49px] 模型裁判（4 字）
- 合计（不含小标签、图表）：1 块，7 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/zh/s1_l02.png`

## s2 人和模型怎么判？
### l03（9.6s）
- 口播：只问“这条评论能过吗”，两个工程师可能就有分歧。一个说，“改法对，能过。”另一个说，“连错在哪儿都没讲，怎么能过？”
- [eyebrow 28px] 人工与模型（5 字）
- [eyebrow 28px] 代码评审（4 字）
- [h1 77px] 两个人，两种标准（7 字）
- [chart 40px] 工程师甲（4 字）
- [chart 40px] 工程师乙（4 字）
- [chart 54px] 改法正确（4 字）
- [chart 54px] 缺少解释（4 字）
- 合计（不含小标签、图表）：1 块，7 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/zh/s2_l03.png`
### l04（14.6s）
- 口播：同事能翻需求单，也能追问，可几百条评论挨个看，太费时间。模型能批量评。不过咱们这个裁判没接工具，没传的需求，它看不到。标准要是含糊，它可能反复犯同一个错。
- [eyebrow 28px] 人工与模型（5 字）
- [eyebrow 28px] 代码评审（4 字）
- [h1 77px] 人和模型怎么判？（7 字）
- [chart 40px] 工程师（3 字）
- [chart 40px] 本例裁判（4 字）
- [chart 49px] 查需求，追问（5 字）
- [chart 49px] 只看输入（4 字）
- 合计（不含小标签、图表）：1 块，7 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/zh/s2_l04.png`

## c_experiment（章节卡）
- 准备样本和依据
- 截图：``

## s3 准备样本和依据
### l05（11.5s）
- 口播：咱们分四步来。第一步，得弄清这段代码本来该算什么。需求单上问的是，“今天有多少人登录过？”少了这句话，统计登录次数也说得通。
- [eyebrow 28px] 01 / 准备样本和依据（8 字）
- [eyebrow 28px] 代码评审（4 字）
- [h1 77px] 登录人数，还是次数？（8 字）
- [chart 59px] 今天有多少人登录？（8 字）
- [chart 60px] 登录人数（4 字）
- [chart 60px] 登录次数（4 字）
- 合计（不含小标签、图表）：1 块，8 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/zh/s3_l05.png`
### l06（12.6s）
- 口播：这张表只存今天的登录记录，每人有个唯一的用户编号。小林登录两次，小周一次。原查询统计行数，跑出来是三。按用户编号去重再数，结果是二。
- [eyebrow 28px] 01 / 准备样本和依据（8 字）
- [eyebrow 28px] SQL 实测（3 字）
- [h1 77px] 三次登录，两个人（7 字）
- [chart 48px] 小林（2 字）
- [chart 48px] 小周（2 字）
- [chart 73px] 3（1 字）
- [chart 53px] COUNT(*)（1 字）
- [chart 73px] 2（1 字）
- [chart 53px] COUNT(DISTINCT user_id)（4 字）
- [div 28px] SQLite / Built-in Aggregate Functions（5 字）
- 合计（不含小标签、图表）：2 块，12 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/zh/s3_l06.png`
### l07（10.2s）
- 口播：查询结果是不是二，写个断言就能测。咱们要评的是“按用户编号去重就行”这条评论。它解释了为什么多算一个人吗？
- [eyebrow 28px] 01 / 准备样本和依据（8 字）
- [eyebrow 28px] 代码评审（4 字）
- [h1 77px] 究竟在测什么？（6 字）
- [chart 40px] 断言（2 字）
- [chart 40px] 评论（2 字）
- [chart 54px] result == 2（2 字）
- [chart 54px] 为何多算一人？（6 字）
- 合计（不含小标签、图表）：1 块，6 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/zh/s3_l07.png`
### l08（12.6s）
- 口播：找些真实的代码和评论，分成两批。同一张需求单下的都放在一起。一批请工程师各自试评，看看分歧在哪儿。另一批留着验收，调提示词时别用。
- [eyebrow 28px] 01 / 准备样本和依据（8 字）
- [eyebrow 28px] 代码评审（4 字）
- [h1 77px] 按需求单分组（6 字）
- [chart 40px] 调试（2 字）
- [chart 40px] 验收（2 字）
- [chart 49px] 工程师试评（5 字）
- [chart 49px] 留出需求单（5 字）
- [div 28px] Hamel Husain / Using LLM-as-a-Judge（7 字）
- 合计（不含小标签、图表）：2 块，13 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/zh/s3_l08.png`

## c_lens（章节卡）
- 写清评分标准
- 截图：``

## s4 写清评分标准
### l09（15.0s）
- 口播：有了样本，第二步得定清楚，什么样的评论才算过。我们让模型评“按用户编号去重就行”这句话。只看改法，模型让它过了。要看它有没有解释人数为什么偏高，这句话就没过。
- [eyebrow 28px] 02 / 写清评分标准（7 字）
- [eyebrow 28px] 模型实判（4 字）
- [h1 77px] “按用户编号去重就行。”（9 字）
- [chart 48px] 改法正确吗？（5 字）
- [chart 48px] 解释了原因吗？（6 字）
- [chart 64px] 通过（2 字）
- [chart 64px] 不通过（3 字）
- [div 28px] 本期中文评审记录 / 同一批次（12 字）
- 合计（不含小标签、图表）：2 块，21 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/zh/s4_l09.png`
### l10（14.8s）
- 口播：只问“有没有帮助”，改法对可能就够了。咱们把“讲清楚”拆成两点。同一个人登录多次，被重复计算了。这会让人数偏高。两点都讲才算过。这套评分标准，英文叫 Rubric。
- [eyebrow 28px] 02 / 写清评分标准（7 字）
- [eyebrow 28px] 代码评审（4 字）
- [h1 77px] 评分标准 Rubric（5 字）
- [chart 40px] 原因（2 字）
- [chart 40px] 影响（2 字）
- [chart 45px] 同一人算多次（6 字）
- [chart 45px] 人数偏高（4 字）
- 合计（不含小标签、图表）：1 块，5 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/zh/s4_l10.png`
### l11（10.0s）
- 口播：比如，“小林登录两次，被算成了两个人，人数多算了一个。”没提怎么改，可原因和影响都说清楚了。模型这次就判通过。
- [eyebrow 28px] 02 / 写清评分标准（7 字）
- [eyebrow 28px] 模型实判（4 字）
- [h1 77px] 这条为什么能过？（7 字）
- [chart 55px] 小林被算了两次（7 字）
- [chart 58px] 通过（2 字）
- [chart 55px] 多算一人（4 字）
- [div 28px] 本期中文评审记录（8 字）
- 合计（不含小标签、图表）：2 块，15 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/zh/s4_l11.png`

## c_real（章节卡）
- 调用模型，检查结果
- 截图：``

## s5 调用模型，检查结果
### l12（13.7s）
- 口播：第三步，咱们把开头那条评论发给模型，看它怎么判。需求、原查询、数据和测试结果是背景。评分标准单独写。评论另放一个字段，告诉模型，只评这里面这段话。
- [eyebrow 28px] 03 / 调用模型，检查结果（9 字）
- [eyebrow 28px] 代码评审（4 字）
- [h1 77px] 裁判收到什么？（6 字）
- [chart 50px] 背景材料（4 字）
- [chart 59px] 裁判（2 字）
- [chart 50px] 评分标准（4 字）
- [chart 50px] 评论（2 字）
- 合计（不含小标签、图表）：1 块，6 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/zh/s5_l12.png`
### l13（12.6s）
- 口播：让模型用 JSON 返回判定、引文和理由。开头这条，模型判了不通过。它引的是“按用户编号去重就行”，说这句话只给了改法，没解释为什么多算。
- [eyebrow 28px] 03 / 调用模型，检查结果（9 字）
- [eyebrow 28px] 模型实判（4 字）
- [h1 77px] 判定 · FAIL（3 字）
- [chart 52px] 按用户编号去重就行。（9 字）
- [chart 44px] quote（1 字）
- [chart 52px] 缺少解释（4 字）
- [chart 44px] reason（1 字）
- [div 28px] 本期中文评审记录 / 理由为简述（13 字）
- 合计（不含小标签、图表）：2 块，16 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/zh/s5_l13.png`
### l14（13.3s）
- 口播：程序先查格式。裁判只能判通过、不通过，或者弃判。前两种都得引用评论原话。比如“测试返回三，预期二”，这话出自测试，评论里找不到，裁判的输出就无效。
- [eyebrow 28px] 03 / 调用模型，检查结果（9 字）
- [eyebrow 28px] 代码评审（4 字）
- [h1 77px] 这句话出自哪里？（7 字）
- [chart 62px] “测试返回 3，预期 2”（8 字）
- [chart 67px] 无效（2 字）
- [chart 55px] 测试（2 字）
- [chart 52px] 评论未提（4 字）
- 合计（不含小标签、图表）：1 块，7 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/zh/s5_l14.png`
### l15（13.5s）
- 口播：没传需求，没法判断，就让裁判弃判，说明缺什么。引文字段可以填 null。弃判和无效输出分开记，都交给人复核。材料齐全，评论没讲清楚，那就判不通过。
- [eyebrow 28px] 03 / 调用模型，检查结果（9 字）
- [eyebrow 28px] 代码评审（4 字）
- [h1 77px] 三种情况怎么处理？（8 字）
- [chart 40px] 缺依据（3 字）
- [chart 40px] 引文错（3 字）
- [chart 40px] 没解释（3 字）
- [chart 54px] 弃判（2 字）
- [chart 54px] 无效（2 字）
- [chart 54px] 不通过（3 字）
- 合计（不含小标签、图表）：1 块，8 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/zh/s5_l15.png`

## c_fix（章节卡）
- 验收裁判
- 截图：``

## s6 验收裁判
### l16（18.0s）
- 口播：第四步，得试试裁判判得准不准。引文对了，也可能判错。请工程师各自看留好的评论。重复计数、人数偏高，这两点都讲清楚了吗？有分歧就一起核对原文。模型看同样的材料，先不告诉它人怎么判。判完逐条比。
- [eyebrow 28px] 04 / 验收裁判（5 字）
- [eyebrow 28px] 代码评审（4 字）
- [h1 77px] 人和模型各自判（7 字）
- [chart 48px] 工程师（3 字）
- [chart 56px] 验收题（3 字）
- [chart 55px] 逐条对照（4 字）
- [chart 48px] 模型（2 字）
- [div 28px] OpenAI / Evaluation best practices（4 字）
- 合计（不含小标签、图表）：2 块，11 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/zh/s6_l16.png`
### l17（14.3s）
- 口播：人工判不合格的，模型放过了几成？合格的，又错拦了几成？假设一百条里，九十条合格，十条不合格。程序一律放行，一致率有九成。可那十条全漏了，误放率是百分之百。
- [eyebrow 28px] 04 / 验收裁判（5 字）
- [eyebrow 28px] 模拟数据（4 字）
- [h1 77px] 一致率 90%，可靠吗？（7 字）
- [chart 79px] 10 / 10（2 字）
- [chart 43px] 误放（2 字）
- [chart 79px] 0 / 90（2 字）
- [chart 43px] 误拦（2 字）
- [div 28px] 本期模拟数据 / 程序一律放行（12 字）
- 合计（不含小标签、图表）：2 块，19 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/zh/s6_l17.png`
### l18（10.4s）
- 口播：还得看，所有评论里，有几成被明确判了通过或不通过。要是全都弃判，倒是一条也没放错，没拦错，可人工一条也没少看。
- [eyebrow 28px] 04 / 验收裁判（5 字）
- [eyebrow 28px] 模拟数据（4 字）
- [h1 77px] 全部弃判呢？（5 字）
- [chart 79px] 0 / 100（2 字）
- [chart 43px] 有效判定（4 字）
- [chart 79px] 100 / 100（2 字）
- [chart 43px] 人工复核（4 字）
- [div 28px] 本期模拟数据 / 程序一律弃判（12 字）
- 合计（不含小标签、图表）：2 块，17 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/zh/s6_l18.png`
### l19（13.9s）
- 口播：要是裁判放过了只给改法的评论，就往提示词里加两个例子。开头那条没讲原因，不通过。另一条拿小林举例，原因和影响都说清了，通过。改完，换一批新题验收。
- [eyebrow 28px] 04 / 验收裁判（5 字）
- [eyebrow 28px] 代码评审（4 字）
- [h1 77px] 补上正反例，换新题（8 字）
- [chart 40px] 只给改法（4 字）
- [chart 40px] 原因 + 影响（4 字）
- [chart 54px] 不通过（3 字）
- [chart 54px] 通过（2 字）
- 合计（不含小标签、图表）：1 块，8 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/zh/s6_l19.png`
### l20（14.3s）
- 口播：误放率、误拦率和人工复核量都能接受了，就固定裁判的模型版本和提示词。升级助手时，让新旧两版审同一批代码，裁判逐条评。两版判定不同的，咱们抽几组复查。
- [eyebrow 28px] 04 / 验收裁判（5 字）
- [eyebrow 28px] 代码评审（4 字）
- [h1 77px] 升级助手，固定裁判（8 字）
- [chart 40px] 新旧版（3 字）
- [chart 40px] 裁判（2 字）
- [chart 40px] 差异（2 字）
- [chart 49px] 同批代码（4 字）
- [chart 49px] 逐条评（3 字）
- [chart 49px] 抽查（2 字）
- 合计（不含小标签、图表）：1 块，8 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/zh/s6_l20.png`
### l21（13.3s）
- 口播：“按用户编号去重就行。”改法对，原因没讲。什么叫讲清楚，人先定。模型能不能分清哪条只给了改法，哪条讲清了原因和影响？先拿样本验过，再让它批量评。
- [eyebrow 28px] 04 / 验收裁判（5 字）
- [eyebrow 28px] 代码评审（4 字）
- [h1 77px] 先验收，再批量评（7 字）
- [chart 55px] “按用户编号去重就行。”（9 字）
- [chart 57px] 改法对（3 字）
- [chart 57px] 缺少解释（4 字）
- [div 28px] AI 配音 / 字体 MiSans（6 字）
- 合计（不含小标签、图表）：2 块，13 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/zh/s6_l21.png`

