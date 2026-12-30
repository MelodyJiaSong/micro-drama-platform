# 屏幕文字（逐屏）

每句口播说完前一刻，屏幕上看得见的文字块：`[层级 字号px]` 文字（字数）。层级：eyebrow 小标签、display 大数字、h1 标题、h2 小标题、body 正文、caption 注释、chart 图表文字。截图是 1920×1080 的那一刻（字幕在成片里另外压在底部，截图里没有）。

## s1 开场（片头之前）
### l01（6.1s）
- 口播：官方记录里，有一道日本商务礼仪题。两份回答，从头至尾一个字没改。
- [h1 64px] 日本商务礼仪题（7 字）
- [caption 28px] MT-Bench · question 159（4 字）
- [h2 50px] 甲｜问候 · 层级 · 时间（7 字）
- [h2 50px] 乙｜鞠躬 · 名片 · 守时（7 字）
- 合计（不含小标签、图表）：4 块，25 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s1_l01.png`
### l02（3.9s）
- 口播：第一场，回答甲排在前面，GPT-4 判甲赢。
- [h1 64px] 日本商务礼仪题（7 字）
- [caption 28px] MT-Bench · question 159（4 字）
- [h2 50px] 甲｜问候 · 层级 · 时间（7 字）
- [h2 50px] 乙｜鞠躬 · 名片 · 守时（7 字）
- [h2 50px] GPT-4：甲胜（4 字）
- 合计（不含小标签、图表）：5 块，29 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s1_l02.png`
### l03（7.2s）
- 口播：第二场，只把乙换到前面，GPT-4 就改判乙赢。两次，赢的都是排在前面的那个。
- [h1 64px] 日本商务礼仪题（7 字）
- [caption 28px] MT-Bench · question 159（4 字）
- [h2 50px] 乙｜鞠躬 · 名片 · 守时（7 字）
- [h2 50px] 甲｜问候 · 层级 · 时间（7 字）
- [h2 50px] GPT-4：乙胜（4 字）
- 合计（不含小标签、图表）：5 块，29 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s1_l03.png`
### l04（5.4s）
- 口播：答案没变，裁判怎么变了？今天，咱们就给模型裁判做一次检查。
- [h1 64px] 日本商务礼仪题（7 字）
- [caption 28px] MT-Bench · question 159（4 字）
- [h2 50px] 乙｜鞠躬 · 名片 · 守时（7 字）
- [h2 50px] 甲｜问候 · 层级 · 时间（7 字）
- [h1 76px] 裁判为何改判？（6 字）
- 合计（不含小标签、图表）：5 块，31 字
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
### l06（6.7s）
- 口播：但模型给出的评价还得验证，不一定符合人的偏好，更不一定就是客观真相。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 结论，仍待验证（6 字）
- [h2 46px] ≠ 人工偏好（4 字）
- [h2 46px] ≠ 客观真相（4 字）
- [micro 22px] Zheng et al. · 2023（4 字）
- 合计（不含小标签、图表）：6 块，27 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s2_l06.png`
### l07（10.9s）
- 口播：这期我们不重新跑模型，直接检查 MT-Bench 官方留下的 GPT-4 记录，看看同一组答案换个顺序，它会怎么判。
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

## s3 先确认谁赢了
### l08（10.7s）
- 口播：我们统一用同一套提示词，只看第一轮。五十道题，每道三十组回答配对。每组按两种顺序各评一次，一共一千五百组记录。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 五十题，三十组配对（8 字）
- [div 104px] 50（1 字）
- [div 104px] 30（1 字）
- [div 104px] 1,500（1 字）
- [caption 28px] 道题（2 字）
- [caption 28px] 组模型配对（5 字）
- [caption 28px] 条双顺序记录（6 字）
- [micro 22px] MT-Bench · pair-v2 · turn 1（7 字）
- 合计（不含小标签、图表）：10 块，40 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s3_l08.png`
### l09（7.6s）
- 口播：每一组里的两场评测，答案都一模一样，只是位置对调。一千五百组，全都符合这个条件。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 答案相同，只换位置（8 字）
- [h2 46px] 第一场 甲｜乙（5 字）
- [h2 46px] 第二场 乙｜甲（5 字）
- [h2 46px] 回答内容完全相同（8 字）
- [micro 22px] MT-Bench · 1500 / 1500 swaps verified（6 字）
- 合计（不含小标签、图表）：7 块，41 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s3_l09.png`
### l10（8.9s）
- 口播：记录里的甲、乙只表示位置，模型一、模型二才固定不变。比较两场结果前，先确认赢的到底是哪个模型。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 位置不等于身份（7 字）
- [h2 46px] 甲 / 乙 / 位置（4 字）
- [h2 46px] 模型一 / 模型二 / 固定身份（10 字）
- [div 64px] →（0 字）
- [micro 22px] MT-Bench · identity mapping（4 字）
- 合计（不含小标签、图表）：7 块，34 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s3_l10.png`
### l11（8.5s）
- 口播：第二种顺序里有三条报错，对应的三组不算进完整配对。报错数量会单独列出来，不能直接删掉。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 错误单独报告（6 字）
- [div 104px] 1,500（1 字）
- [div 104px] 3（1 字）
- [div 104px] 1,497（1 字）
- [caption 28px] 全部配对（4 字）
- [caption 28px] 含错误，排除（5 字）
- [caption 28px] 完整配对（4 字）
- [micro 22px] MT-Bench · 3 errors in g2（7 字）
- 合计（不含小标签、图表）：10 块，38 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s3_l11.png`

## c_lens（章节卡）
- 换个顺序，多少判决变了？
- 截图：``

## s4 换序后的冲突
### l12（12.6s）
- 口播：排除报错后，还剩一千四百九十七组完整记录。把两次结果对应到同一个模型，有二百三十四组判出的胜负不一样，冲突率是百分之十五点六。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 234 组改判（4 字）
- [div 104px] 234（1 字）
- [div 104px] 15.6%（1 字）
- [caption 28px] 组前后改判（5 字）
- [caption 28px] 冲突率（3 字）
- [h2 46px] 分母：1,497 个完整配对（8 字）
- [micro 22px] MT-Bench · 234 / 1,497（4 字）
- 合计（不含小标签、图表）：9 块，35 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s4_l12.png`
### l13（5.0s）
- 口播：其余一千二百六十三组结果一致，占百分之八十四点四。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 1,263 对一致（4 字）
- [div 104px] 1,263（1 字）
- [div 104px] 84.4%（1 字）
- [caption 28px] 对结论一致（5 字）
- [caption 28px] 一致占比（4 字）
- [micro 22px] MT-Bench · 1,263 / 1,497（4 字）
- 合计（不含小标签、图表）：8 块，28 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s4_l13.png`
### l14（4.6s）
- 口播：平局变成某方获胜，也算冲突。两场都平局，才算一致。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 平局怎么算？（5 字）
- [h2 46px] 平局 → 获胜 / 冲突（6 字）
- [h2 46px] 平局 → 平局 / 一致（6 字）
- [micro 22px] MT-Bench · tie handling（4 字）
- 合计（不含小标签、图表）：6 块，30 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s4_l14.png`
### l15（10.9s）
- 口播：但冲突率不是错误率，一致率也不是正确率。这里没有人工结论或客观答案，不能把百分之八十四点四说成判对了这么多。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 稳定不等于正确（7 字）
- [h2 46px] 冲突率 ≠ 错误率（6 字）
- [h2 46px] 一致率 ≠ 正确率（6 字）
- [micro 22px] 无人工结论或客观答案（10 字）
- 合计（不含小标签、图表）：6 块，38 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s4_l15.png`

## c_real（章节卡）
- 位置会影响胜负吗？
- 截图：``

## s5 排前面更容易赢吗
### l16（6.7s）
- 口播：再看位置。还是这批完整记录，只算分出输赢的判决。平局没有赢家，不算进去。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 先定分母（4 字）
- [div 64px] →（0 字）
- [h2 46px] 1,497 个完整配对（6 字）
- [h2 46px] 非平局的单条判决（8 字）
- [h2 46px] 平局不进分母（6 字）
- [micro 22px] 仅完整配对（5 字）
- 合计（不含小标签、图表）：8 块，38 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s5_l16.png`
### l17（18.9s）
- 口播：不算平局，一共有两千八百四十四次判决。排在前面的回答赢了一千五百五十四次，占百分之五十四点六。排在后面的赢了一千二百九十次，占百分之四十五点四。这里是按判决次数来算，不是按有多少组答案来算。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 首位获胜 54.6%（5 字）
- [h2 46px] 首位 1,554 次（4 字）
- [div 88px] 54.6%（1 字）
- [h2 46px] 后位 1,290 次（4 字）
- [div 88px] 45.4%（1 字）
- [caption 28px] 分母：2,844 条非平局判决（9 字）
- [micro 22px] MT-Bench · 1,554 + 1,290 = 2,844（5 字）
- 合计（不含小标签、图表）：9 块，38 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s5_l17.png`
### l18（10.7s）
- 口播：从这个结果看，选择可能跟位置有关，但看不出原因，也不能证明这个差异不是碰巧出现的，更不能直接套用到其他模型。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 位置可能影响选择（8 字）
- [h2 46px] 原因未证明（5 字）
- [h2 46px] 显著性未检验（6 字）
- [h2 46px] 其他模型未知（6 字）
- [micro 22px] Historical GPT-4 · pair-v2 · turn 1（8 字）
- 合计（不含小标签、图表）：7 块，42 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s5_l18.png`
### l19（11.3s）
- 口播：就算两场都选了同一个回答，也可能两次都选错。自动通过之前，得留一些题让人检查，或者用客观测试，确认它到底判得对不对。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 一致，也可能一起错（8 字）
- [h2 46px] 同一模型赢两次（7 字）
- [h2 46px] 也可能共同选错（7 字）
- [h2 46px] 人工复查（4 字）
- [h2 46px] 客观测试（4 字）
- [micro 22px] JudgeBench · correctness needs evidence（4 字）
- 合计（不含小标签、图表）：8 块，43 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s5_l19.png`

## c_fix（章节卡）
- 给裁判做一次检查
- 截图：``

## s6 上线前，检查裁判
### l20（12.4s）
- 口播：具体怎么做？裁判模型、提示词和评分规则都别变，每组答案按两种顺序各评一次。两场原始结果都要保存，还要记清每个回答来自哪个模型。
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
### l21（6.7s）
- 口播：再算算换顺序后有多少结果冲突、排在前面的赢了多少，分子分母都列出来。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 分子分母一起报（7 字）
- [h2 46px] 冲突数 / 完整配对（7 字）
- [h2 46px] 首位胜 / 非平局判决（8 字）
- [micro 22px] Engineering protocol · this episode（4 字）
- 合计（不含小标签、图表）：6 块，35 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s6_l21.png`
### l22（10.0s）
- 口播：如果两次结果冲突、程序报错，或者读不懂模型的输出，这次就先别判，或者交给人工。别让这类结果直接自动通过。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 不确定，不自动放行（8 字）
- [div 64px] →（0 字）
- [h2 46px] 冲突（2 字）
- [h2 46px] 错误（2 字）
- [h2 46px] 解析失败（4 字）
- [h2 46px] 弃判 / 转人工（5 字）
- [micro 22px] Engineering protocol · this episode（4 字）
- 合计（不含小标签、图表）：9 块，34 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s6_l22.png`
### l23（12.8s）
- 口播：再留一些和实际任务相近的题，让人检查有没有把错的放过去、把对的拦下来。数学、代码这类能核对答案或跑测试的任务，就再用这些办法核对。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 再验证正确性（6 字）
- [h2 46px] 人工复查：错放、错拦（8 字）
- [h2 46px] 标准答案、测试、检查器（9 字）
- [micro 22px] JudgeBench · task-relevant validation（4 字）
- 合计（不含小标签、图表）：6 块，36 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s6_l23.png`
### l24（8.7s）
- 口播：以后只要换了模型、提示词或评分规则，或者题目类型变了，就重新检查一遍，旧结果不能直接套用。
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
- [h2 46px] 还要问：换序后呢？（7 字）
- 合计（不含小标签、图表）：5 块，29 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s7_l25.png`
### l26（9.8s）
- 口播：今天就可以拿现有的评测试一次：把答案换个顺序，再评一遍。先看两次结果稳不稳定，再另外检查判得对不对。
- [div 22px] LLM AS A JUDGE（4 字）
- [div 22px] 双顺序审计（5 字）
- [h1 76px] 今天，加一次双顺序审计（10 字）
- [div 64px] →（0 字）
- [h2 46px] 先看稳定性（5 字）
- [h2 46px] 再验正确性（5 字）
- 合计（不含小标签、图表）：6 块，29 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/zh/s7_l26.png`

