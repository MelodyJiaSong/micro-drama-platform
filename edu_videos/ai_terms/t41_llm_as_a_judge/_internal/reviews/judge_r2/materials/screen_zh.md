# 屏幕文字（逐屏）

每句口播说完前一刻，屏幕上看得见的文字块：`[层级 字号px]` 文字（字数）。层级：eyebrow 小标签、display 大数字、h1 标题、h2 小标题、body 正文、caption 注释、chart 图表文字。截图是 1920×1080 的那一刻（字幕在成片里另外压在底部，截图里没有）。

## s1 开场（片头之前）
### l01（6.7s）
- 口播：你在值班。服务回滚后，错误率从百分之八降到了百分之一。故障原因还在查。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 回滚之后（4 字）
- [chart 47px] 原因待查（4 字）
- [chart 40px] 错误率（3 字）
- [chart 114px] 8%（1 字）
- [chart 114px] 1%（1 字）
- 合计（不含小标签、图表）：1 块，4 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/zh/s1_l01.png`
### l02（7.8s）
- 口播：助手写的通报里，两个数字都对。可它又加了一句，已经确认，故障是新版引起的。你敢发吗？
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 这条通报能发吗？（7 字）
- [chart 40px] 值班记录（4 字）
- [chart 40px] 通报（2 字）
- [chart 52px] 还在查（3 字）
- [chart 52px] 已经确认（4 字）
- 合计（不含小标签、图表）：1 块，7 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/zh/s1_l02.png`
### l03（8.0s）
- 口播：谁确认过原因呢？要是每天得审几百条这样的消息，能不能请个大模型帮你挑出这种问题？
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 谁确认了原因？（6 字）
- [chart 40px] 值班记录（4 字）
- [chart 40px] 通报（2 字）
- [chart 52px] 还在查（3 字）
- [chart 52px] 已确认？（3 字）
- 合计（不含小标签、图表）：1 块，6 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/zh/s1_l03.png`

## c_problem（章节卡）
- 裁判看什么？
- 截图：``

## s2 裁判看什么？
### l04（9.8s）
- 口播：让大语言模型按你给的标准，判断一份回答合不合格，这就是大模型当裁判，英文叫 LLM as a Judge。
- [eyebrow 26px] LLM AS A JUDGE（4 字）
- [h1 78px] 大模型当裁判（6 字）
- [chart 40px] 输入（2 字）
- [chart 40px] 裁判（2 字）
- [chart 40px] 判定（2 字）
- [chart 44px] 回答（2 字）
- [chart 44px] 大模型（3 字）
- [chart 44px] 合格？（2 字）
- [div 28px] Zheng et al. · MT-Bench · §3.1（6 字）
- 合计（不含小标签、图表）：2 块，12 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/zh/s2_l04.png`
### l05（8.9s）
- 口播：就拿刚才的通报来说。给裁判看原始记录，再给它看助手写的通报。还差一样东西。你打算让它怎么判？
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 还缺什么？（4 字）
- [chart 40px] 证据（2 字）
- [chart 40px] 待评（2 字）
- [chart 40px] 标准（2 字）
- [chart 44px] 原始记录（4 字）
- [chart 44px] 通报（2 字）
- [chart 44px] ?（0 字）
- 合计（不含小标签、图表）：1 块，4 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/zh/s2_l05.png`
### l06（9.6s）
- 口播：假设你只说，满分十分，给这段话打个分。它给了八分。你怎么知道，这八分是夸文笔好，还是说事实都核对过了？
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 八分是什么意思？（7 字）
- [chart 61px] 文笔？（2 字）
- [chart 150px] 8/10（2 字）
- [chart 61px] 事实？（2 字）
- 合计（不含小标签、图表）：1 块，7 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/zh/s2_l06.png`

## c_experiment（章节卡）
- 把标准写清楚
- 截图：``

## s3 把标准写清楚
### l07（10.4s）
- 口播：咱们把评分标准写下来。英文里，这叫 Rubric。今天只查一件事，通报有没有把还在调查的原因，说成已经确认了？
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 评分标准 Rubric（5 字）
- [chart 48px] 原因还在查（5 字）
- [chart 70px] 写成已确认 → 不通过（8 字）
- [div 28px] Hamel Husain · Using LLM-as-a-Judge（7 字）
- 合计（不含小标签、图表）：2 块，12 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/zh/s3_l07.png`
### l08（9.3s）
- 口播：看两种写法。回滚后，错误率下降了。这句只说先后，能过。新版导致了故障。这句断定了原因，证据不够，过不了。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 先后还是因果？（6 字）
- [chart 40px] 回滚后下降（5 字）
- [chart 40px] 新版导致故障（6 字）
- [chart 52px] 通过（2 字）
- [chart 52px] 不通过（3 字）
- 合计（不含小标签、图表）：1 块，6 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/zh/s3_l08.png`
### l09（12.4s）
- 口播：回到开头那条通报。让裁判摘出两边的原话。记录里写的是，故障原因还在查。通报里却说，已经确认。这样你就能复核，它为什么判这条不通过。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 核对原话（4 字）
- [chart 40px] 记录（2 字）
- [chart 40px] 通报（2 字）
- [chart 52px] “故障原因还在查”（7 字）
- [chart 52px] “已经确认”（4 字）
- 合计（不含小标签、图表）：1 块，4 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/zh/s3_l09.png`
### l10（12.2s）
- 口播：裁判说不通过，这条通报就一定得退回去吗？你写的是评分标准，裁判给的是判定结果。至于要不要退给值班员复核，得看你的程序怎么设。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 标准、判定、处置（6 字）
- [chart 40px] 标准（2 字）
- [chart 40px] 判定（2 字）
- [chart 40px] 处置（2 字）
- [chart 44px] 不下定论（4 字）
- [chart 44px] 不通过（3 字）
- [chart 44px] 退回（2 字）
- 合计（不含小标签、图表）：1 块，6 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/zh/s3_l10.png`

## c_lens（章节卡）
- 九成一致，够吗？
- 截图：``

## s4 九成一致，够吗？
### l11（8.7s）
- 口播：那怎么知道裁判靠不靠谱？咱们做个小实验。假设有一百条通报，人工看完，九十条合格，十条有问题。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 人工判了 100 条（6 字）
- [chart 50px] 合格  90（3 字）
- [chart 50px] 问题  10（3 字）
- 合计（不含小标签、图表）：1 块，6 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/zh/s4_l11.png`
### l12（7.8s）
- 口播：我用一行代码，做了个只会说通过的假裁判。猜猜看，它跟人工的判断，有多少次是一致的？
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 假裁判（3 字）
- [chart 64px] def judge(x): return True（5 字）
- [chart 54px] 一致率？（3 字）
- 合计（不含小标签、图表）：1 块，3 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/zh/s4_l12.png`
### l13（7.2s）
- 口播：九十次。可人工挑出来的十条，它放过了几条？整整十条。十除以十，漏判率百分之百。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 漏掉了多少？（5 字）
- [chart 50px] 一致  90 / 100（4 字）
- [chart 50px] 漏判  10 / 10（4 字）
- 合计（不含小标签、图表）：1 块，5 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/zh/s4_l13.png`

## c_real（章节卡）
- 换个顺序再判
- 截图：``

## s5 换个顺序再判
### l14（12.6s）
- 口播：要是请模型挑一份更好的通报呢？头一回把甲放前面，第二回把乙放前面。要是它总挑排在前面的，那它头一回选的就是甲，第二回选的就是乙。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 对调位置（4 字）
- [chart 68px] 甲（1 字）
- [chart 68px] 乙（1 字）
- [chart 68px] 乙（1 字）
- [chart 68px] 甲（1 字）
- [div 28px] Zheng et al. · MT-Bench · §3.3（6 字）
- 合计（不含小标签、图表）：2 块，10 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/zh/s5_l14.png`
### l15（14.6s）
- 口播：有个团队试过。他们用的是当时的 GPT-4，提示词就用团队默认的那套。他们把相似的回答两两配对，调个顺序再评。只有百分之六十五的情况下，两次结果一样。
- [eyebrow 26px] 论文实验（4 字）
- [h1 78px] 换序后一致吗？（6 字）
- [chart 77px] GPT-4（2 字）
- [chart 150px] 65%（1 字）
- [chart 44px] 默认提示词（5 字）
- [div 28px] Zheng et al. · MT-Bench · Table 2 · 2023（8 字）
- 合计（不含小标签、图表）：2 块，14 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/zh/s5_l15.png`
### l16（11.5s）
- 口播：这个数说的是前后是否一致。选得对不对，还得另算。一次改判也不能说明模型总爱选第一份。遇到这样的分歧，咱们先交给人复核。
- [eyebrow 26px] 论文实验（4 字）
- [h1 78px] 两个不同的问题（7 字）
- [chart 40px] 换序（2 字）
- [chart 40px] 人工复核（4 字）
- [chart 52px] 一致吗？（3 字）
- [chart 52px] 选对了吗？（4 字）
- [div 28px] Zheng et al. · MT-Bench · Table 2 · 2023（8 字）
- 合计（不含小标签、图表）：2 块，15 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/zh/s5_l16.png`

## c_fix（章节卡）
- 怎么用在项目里？
- 截图：``

## s6 怎么用在项目里？
### l17（13.3s）
- 口播：你要在项目里试试，可以先找几条以前写错的通报，把敏感信息去掉。请懂业务的同事各自判一遍，写下理由。看看大家在哪儿意见不一，再改评分标准。
- [eyebrow 26px] LLM AS A JUDGE（4 字）
- [h1 78px] 先让人试判（5 字）
- [chart 40px] 错例（2 字）
- [chart 40px] 人工（2 字）
- [chart 40px] 分歧（2 字）
- [chart 44px] 脱敏（2 字）
- [chart 44px] 写理由（3 字）
- [chart 44px] 改标准（3 字）
- [div 28px] Hamel Husain · Using LLM-as-a-Judge（7 字）
- 合计（不含小标签、图表）：2 块，12 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/zh/s6_l17.png`
### l18（9.6s）
- 口播：再拿一批没用来改标准的例子，让人和模型分开判。对着结果查两件事，错的放过了多少，好的又拦下了多少。
- [eyebrow 26px] LLM AS A JUDGE（4 字）
- [h1 78px] 拿新样本检验（6 字）
- [chart 40px] 错的通过（4 字）
- [chart 40px] 好的被拦（4 字）
- [chart 52px] 漏判（2 字）
- [chart 52px] 误拦（2 字）
- [div 28px] OpenAI · Evaluation best practices（4 字）
- 合计（不含小标签、图表）：2 块，10 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/zh/s6_l18.png`
### l19（11.7s）
- 口播：错误率这样的数字，能用代码核对就交给代码。可这句话有没有把猜测说成事实？这个可以请模型来判。证据对不上，就让人再看一遍。
- [eyebrow 26px] LLM AS A JUDGE（4 字）
- [h1 78px] 各自查什么？（5 字）
- [chart 40px] 代码（2 字）
- [chart 40px] 模型（2 字）
- [chart 40px] 人工（2 字）
- [chart 44px] 数字（2 字）
- [chart 44px] 语义（2 字）
- [chart 44px] 疑点（2 字）
- 合计（不含小标签、图表）：1 块，5 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/zh/s6_l19.png`
### l20（10.7s）
- 口播：还记得开头那条通报吗？把它改成，回滚后，错误率从百分之八降到百分之一，原因还在调查。这次，按照你写的标准，能过吗？
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 这次能过吗？（5 字）
- [chart 47px] 原因待查（4 字）
- [chart 40px] 错误率（3 字）
- [chart 114px] 8%（1 字）
- [chart 114px] 1%（1 字）
- [div 28px] AI 配音 / MiSans（4 字）
- 合计（不含小标签、图表）：2 块，9 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/zh/s6_l20.png`

