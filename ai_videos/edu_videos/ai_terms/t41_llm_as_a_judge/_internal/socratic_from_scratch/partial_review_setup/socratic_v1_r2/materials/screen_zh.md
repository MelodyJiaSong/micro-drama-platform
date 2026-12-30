# 屏幕文字（逐屏）

每句口播说完前一刻，屏幕上看得见的文字块：`[层级 字号px]` 文字（字数）。层级：eyebrow 小标签、display 大数字、h1 标题、h2 小标题、body 正文、caption 注释、chart 图表文字。截图是 1920×1080 的那一刻（字幕在成片里另外压在底部，截图里没有）。

## s1 开场（片头之前）
### l01（6.1s）
- 口播：官方记录里，有一道日本商务礼仪题。两份回答，从头至尾一个字没改。
- [h1 64px] 同一道日本商务礼仪题（10 字）
- [caption 28px] MT-Bench · question 159 · 两份回答从未改变（12 字）
- [h2 50px] 回答甲（3 字）
- [h2 50px] 回答乙（3 字）
- [caption 28px] 问候 · 层级 · 时间（6 字）
- [caption 28px] 鞠躬 · 名片 · 守时（6 字）
- 合计（不含小标签、图表）：6 块，40 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s1_l01.png`
### l02（3.9s）
- 口播：第一场，回答甲排在前面，GPT-4 判甲赢。
- [h1 64px] 同一道日本商务礼仪题（10 字）
- [caption 28px] MT-Bench · question 159 · 两份回答从未改变（12 字）
- [h2 50px] 回答甲（3 字）
- [h2 50px] 回答乙（3 字）
- [caption 28px] 问候 · 层级 · 时间（6 字）
- [caption 28px] 鞠躬 · 名片 · 守时（6 字）
- [h2 50px] GPT-4：甲胜（4 字）
- 合计（不含小标签、图表）：7 块，44 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s1_l02.png`
### l03（6.5s）
- 口播：第二场，只把乙换到前面，GPT-4 就改判乙赢。两次，都是当前首位获胜。
- [h1 64px] 同一道日本商务礼仪题（10 字）
- [caption 28px] MT-Bench · question 159 · 两份回答从未改变（12 字）
- [h2 50px] 回答乙（3 字）
- [h2 50px] 回答甲（3 字）
- [caption 28px] 鞠躬 · 名片 · 守时（6 字）
- [caption 28px] 问候 · 层级 · 时间（6 字）
- [h2 50px] GPT-4：乙胜（4 字）
- 合计（不含小标签、图表）：7 块，44 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s1_l03.png`
### l04（5.4s）
- 口播：答案没变，裁判为什么变了？今天，咱们给模型裁判加一道审计。
- [h1 64px] 同一道日本商务礼仪题（10 字）
- [caption 28px] MT-Bench · question 159 · 两份回答从未改变（12 字）
- [h2 50px] 回答乙（3 字）
- [h2 50px] 回答甲（3 字）
- [caption 28px] 鞠躬 · 名片 · 守时（6 字）
- [caption 28px] 问候 · 层级 · 时间（6 字）
- [h2 50px] GPT-4：乙胜（4 字）
- [h1 76px] 答案没变，裁判为什么变了？（11 字）
- 合计（不含小标签、图表）：8 块，55 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s1_l04.png`

## s2 裁判也需要被验证
### l05（8.0s）
- 口播：让大模型按题目和评分规则，给分数、判胜负、写评语，就叫 LLM-as-a-Judge。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 大模型当裁判（6 字）
- [div 64px] →（0 字）
- [div 64px] →（0 字）
- [h2 46px] 题目 + 评分规则（6 字）
- [h2 46px] LLM（1 字）
- [h2 46px] 分数 · 胜负 · 评语（6 字）
- [micro 22px] Zheng et al. · 2023（4 字）
- 合计（不含小标签、图表）：9 块，32 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s2_l05.png`
### l06（6.3s）
- 口播：但它给的只是待验证的评价，不天然等于人工偏好，更不等于客观真相。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 结论，仍待验证（6 字）
- [h2 46px] ≠ 人工偏好（4 字）
- [h2 46px] ≠ 客观真相（4 字）
- [micro 22px] Zheng et al. · 2023（4 字）
- 合计（不含小标签、图表）：6 块，27 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s2_l06.png`
### l07（8.3s）
- 口播：这期不重跑模型。咱们直接审计 MT-Bench 官方保存的历史 GPT-4 双顺序判决。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 不重跑，查原始记录（8 字）
- [h2 46px] MT-Bench（2 字）
- [h2 46px] GPT-4 · 两种顺序（6 字）
- [micro 22px] MT-Bench · official judgments（4 字）
- 合计（不含小标签、图表）：6 块，29 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s2_l07.png`

## c_experiment（章节卡）
- 同一答案，评两次
- 截图：``

## s3 先统一身份
### l08（7.8s）
- 口播：固定同一种提示词，只看第一轮。五十道题，三十组模型配对，一共一千五百条双顺序记录。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 五十题，三十组配对（8 字）
- [div 104px] 50（1 字）
- [div 104px] 30（1 字）
- [div 104px] 1500（1 字）
- [caption 28px] 道题（2 字）
- [caption 28px] 组模型配对（5 字）
- [caption 28px] 条双顺序记录（6 字）
- [micro 22px] MT-Bench · pair-v2 · turn 1（7 字）
- 合计（不含小标签、图表）：10 块，40 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s3_l08.png`
### l09（7.4s）
- 口播：每对记录里，两场答案内容完全相同，只交换位置。一千五百条，全部通过了这项校验。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 答案相同，只换位置（8 字）
- [h2 46px] 第一场 甲｜乙（5 字）
- [h2 46px] 第二场 乙｜甲（5 字）
- [h2 46px] 回答内容完全相同（8 字）
- [micro 22px] MT-Bench · 1500 / 1500 swaps verified（6 字）
- 合计（不含小标签、图表）：7 块，41 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s3_l09.png`
### l10（7.8s）
- 口播：原始的甲、乙只是位置，模型一、模型二才是固定身份。比较两场之前，先把胜者映射回身份。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 位置不等于身份（7 字）
- [h2 46px] 甲 / 乙 / 位置（4 字）
- [h2 46px] 模型一 / 模型二 / 固定身份（10 字）
- [div 64px] →（0 字）
- [micro 22px] MT-Bench · identity mapping（4 字）
- 合计（不含小标签、图表）：7 块，34 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s3_l10.png`
### l11（8.3s）
- 口播：第二次判决有三条报错。涉及的三对不进入完整配对统计，但会单独保留计数，不能悄悄删掉。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 错误单独报告（6 字）
- [div 104px] 1500（1 字）
- [div 104px] 3（1 字）
- [div 104px] 1497（1 字）
- [caption 28px] 范围配对（4 字）
- [caption 28px] 含错误，排除（5 字）
- [caption 28px] 完整配对（4 字）
- [micro 22px] MT-Bench · 3 errors in g2（7 字）
- 合计（不含小标签、图表）：10 块，38 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s3_l11.png`

## c_lens（章节卡）
- 多少裁判改判了？
- 截图：``

## s4 换序后的冲突
### l12（9.1s）
- 口播：剩下一千四百九十七个完整配对。统一身份后，二百三十四对前后胜负不同，冲突率是百分之十五点六。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 234 对改判（4 字）
- [div 104px] 234（1 字）
- [div 104px] 15.6%（1 字）
- [caption 28px] 对换序冲突（5 字）
- [caption 28px] 冲突率（3 字）
- [h2 46px] 分母：1497 个完整配对（8 字）
- [micro 22px] MT-Bench · 234 / 1497（4 字）
- 合计（不含小标签、图表）：9 块，35 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s4_l12.png`
### l13（4.6s）
- 口播：其余一千二百六十三对一致，占百分之八十四点四。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 1263 对一致（4 字）
- [div 104px] 1263（1 字）
- [div 104px] 84.4%（1 字）
- [caption 28px] 对结论一致（5 字）
- [caption 28px] 一致占比（4 字）
- [micro 22px] MT-Bench · 1263 / 1497（4 字）
- 合计（不含小标签、图表）：8 块，28 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s4_l13.png`
### l14（4.6s）
- 口播：平局变成某方获胜，也算冲突。两场都平局，才算一致。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 平局怎么算？（5 字）
- [h2 46px] 平局 → 获胜 /（4 字）
- [h2 46px] 平局 → 平局 /（4 字）
- [micro 22px] MT-Bench · tie handling（4 字）
- 合计（不含小标签、图表）：6 块，26 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s4_l14.png`
### l15（10.9s）
- 口播：但冲突率不是错误率，一致率也不是正确率。这里没有人工结论或客观答案，不能把百分之八十四点四说成判对了这么多。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 稳定不等于正确（7 字）
- [h2 46px] 冲突率 ≠ 错误率（6 字）
- [h2 46px] 一致率 ≠ 正确率（6 字）
- [micro 22px] No human or objective labels in this analysis（8 字）
- 合计（不含小标签、图表）：6 块，36 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s4_l15.png`

## c_real（章节卡）
- 位置会影响胜负吗？
- 截图：``

## s5 首位更容易赢吗
### l16（7.2s）
- 口播：再看位置。还是同一批完整配对，只数有胜者的单条判决。平局没有胜者，不进分母。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 先定分母（4 字）
- [div 64px] →（0 字）
- [h2 46px] 1497 个完整配对（6 字）
- [h2 46px] 非平局的单条判决（8 字）
- [h2 46px] 平局没有胜者，不进分母（10 字）
- [micro 22px] Complete pairs only（3 字）
- 合计（不含小标签、图表）：8 块，40 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s5_l16.png`
### l17（14.6s）
- 口播：一共两千八百四十四条非平局判决。首位赢了一千五百五十四次，占百分之五十四点六。后位一千二百九十次，占百分之四十五点四。分母是判决次数，不是答案对数。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 首位获胜 54.6%（5 字）
- [div 88px] 54.6%（1 字）
- [h2 46px] 首位 1554 次（4 字）
- [div 88px] 45.4%（1 字）
- [h2 46px] 后位 1290 次（4 字）
- [caption 28px] 分母：2844 条非平局判决（9 字）
- [micro 22px] MT-Bench · 1554 + 1290 = 2844（5 字）
- 合计（不含小标签、图表）：9 块，38 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s5_l17.png`
### l18（7.0s）
- 口播：这提示选择和位置有关，但不能证明原因、统计显著性，也不能推广到别的模型。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 位置信号，有边界（7 字）
- [h2 46px] 不证明原因（5 字）
- [h2 46px] 不证明显著（5 字）
- [h2 46px] 不外推模型（5 字）
- [micro 22px] Historical GPT-4 · pair-v2 · turn 1（8 字）
- 合计（不含小标签、图表）：7 块，39 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s5_l18.png`
### l19（8.9s）
- 口播：两场都选同一个回答，还可能一起选错。自动放行前，要用人工留出样本或客观测试，单独验证正确性。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 一致，也可能一起错（8 字）
- [h2 46px] 两次都选甲（5 字）
- [h2 46px] 也可能共同选错（7 字）
- [h2 46px] 人工留出样本（6 字）
- [h2 46px] 客观测试（4 字）
- [micro 22px] JudgeBench · correctness needs evidence（4 字）
- 合计（不含小标签、图表）：8 块，43 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s5_l19.png`

## c_fix（章节卡）
- 给裁判加一道审计
- 截图：``

## s6 上线前加一道审计
### l20（9.6s）
- 口播：具体怎么做？固定裁判模型、提示词和评分规则，每组答案都跑两种顺序。保存两场原始输出，也保存固定身份。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 固定、换序、留痕（6 字）
- [div 64px] →（0 字）
- [div 64px] →（0 字）
- [h2 46px] 固定配置（4 字）
- [h2 46px] 跑两种顺序（5 字）
- [h2 46px] 保存原始输出（6 字）
- [micro 22px] Engineering protocol · this episode（4 字）
- 合计（不含小标签、图表）：9 块，34 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s6_l20.png`
### l21（4.3s）
- 口播：再算换序冲突率和首位选择率，分子、分母一起报。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 分子分母一起报（7 字）
- [h2 46px] 冲突数 / 有效配对（7 字）
- [h2 46px] 首位胜 / 非平局判决（8 字）
- [micro 22px] Engineering protocol · this episode（4 字）
- 合计（不含小标签、图表）：6 块，35 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s6_l21.png`
### l22（6.3s）
- 口播：遇到冲突、报错或解析失败，就弃判，或者转人工。别让它们直接自动放行。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 不确定，不自动放行（8 字）
- [div 64px] →（0 字）
- [h2 46px] 冲突（2 字）
- [h2 46px] 错误（2 字）
- [h2 46px] 解析失败（4 字）
- [h2 46px] 弃判 / 人工（4 字）
- [micro 22px] Engineering protocol · this episode（4 字）
- 合计（不含小标签、图表）：9 块，33 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s6_l22.png`
### l23（9.8s）
- 口播：用任务相关的人工留出样本检查误放和误拦。数学、代码这类能客观核验的任务，再加标准答案、测试或检查器。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 再验证正确性（6 字）
- [h2 46px] 人工留出：误放、误拦（8 字）
- [h2 46px] 标准答案、测试、检查器（9 字）
- [micro 22px] JudgeBench · task-relevant validation（4 字）
- 合计（不含小标签、图表）：6 块，36 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s6_l23.png`
### l24（7.6s）
- 口播：以后换了模型、提示词、评分规则，或者数据分布变了，就重新审计。旧结果不能直接沿用。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 变化后，重新审计（7 字）
- [h2 46px] 模型（2 字）
- [h2 46px] 提示词（3 字）
- [h2 46px] 评分规则（4 字）
- [h2 46px] 数据分布（4 字）
- [h2 46px] 重新审计（4 字）
- [micro 22px] Engineering protocol · this episode（4 字）
- 合计（不含小标签、图表）：9 块，37 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s6_l24.png`

## s7 换顺序，再问一次
### l25（5.2s）
- 口播：回到开头。别只问裁判谁赢，还要问：换个顺序，它还这么判吗？
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 换顺序，还这么判吗？（8 字）
- [h2 46px] 别只问：谁赢？（5 字）
- [h2 46px] 还要问：换序呢？（6 字）
- 合计（不含小标签、图表）：5 块，28 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s7_l25.png`
### l26（6.7s）
- 口播：今天，就给你现有的评测加一次双顺序审计。先看稳定性，再单独验证正确性。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 今天，加一次双顺序审计（10 字）
- [div 64px] →（0 字）
- [h2 46px] 先看稳定性（5 字）
- [h2 46px] 再单独验证正确性（8 字）
- 合计（不含小标签、图表）：6 块，32 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s7_l26.png`

