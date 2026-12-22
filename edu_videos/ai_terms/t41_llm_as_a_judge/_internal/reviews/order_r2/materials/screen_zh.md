# 屏幕文字（逐屏）

每句口播说完前一刻，屏幕上看得见的文字块：`[层级 字号px]` 文字（字数）。层级：eyebrow 小标签、display 大数字、h1 标题、h2 小标题、body 正文、caption 注释、chart 图表文字。截图是 1920×1080 的那一刻（字幕在成片里另外压在底部，截图里没有）。

## s1 开场（片头之前）
### l01（10.7s）
- 口播：假设你带着一个客服团队。每天有一万条客服回复要检查。交给老员工，他知道哪些话不能随便承诺，可他一天看得完吗？
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 一天一万条，谁来审？（8 字）
- [chart 54px] 老员工（3 字）
- 合计（不含小标签、图表）：1 块，8 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/zh/s1_l01.png`
### l02（14.8s）
- 口播：用大语言模型，就可以写个程序，把回复分批交给它审。这样能省下人力，当然，调用模型也要花钱。让模型评价回答，就叫大模型当裁判，英文叫 LLM as a Judge。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 大模型当裁判（6 字）
- [chart 54px] 分批审核（4 字）
- [div 28px] Zheng et al. · MT-Bench · §3（6 字）
- 合计（不含小标签、图表）：2 块，12 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/zh/s1_l02.png`
### l03（10.2s）
- 口播：可老员工审一条回复，会点开订单，查查事情到底办到了哪一步。你写的程序要是只把回复发给模型，它上哪儿查去？
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 谁能查订单？（5 字）
- [chart 117px] ?（0 字）
- [chart 43px] 老员工（3 字）
- [chart 43px] 模型（2 字）
- 合计（不含小标签、图表）：1 块，5 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/zh/s1_l03.png`

## c_problem（章节卡）
- 跟着老员工审一条
- 截图：``

## s2 老员工凭什么判？
### l04（10.7s）
- 口播：还有，老员工在店里干了好几年，知道哪些承诺得格外小心。你只跟模型说一句，帮我把把关，它怎么知道你最在意哪一点？
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 把经验教给模型（7 字）
- [chart 42px] 老员工（3 字）
- [chart 42px] 模型（2 字）
- [chart 51px] 熟悉店规（4 字）
- [chart 51px] 在意什么？（4 字）
- [div 28px] Hamel Husain · Using LLM-as-a-Judge（7 字）
- 合计（不含小标签、图表）：2 块，14 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/zh/s2_l04.png`
### l05（11.3s）
- 口播：要把这份工作交给模型，我会先请老员工带我审一条。看他查了什么，听他说说为什么这么判。把这两件事记下来，才好教给模型。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 一起审一条（5 字）
- [chart 42px] 查了什么（4 字）
- [chart 42px] 为何拦下（4 字）
- [chart 51px] 给材料（3 字）
- [chart 51px] 写标准（3 字）
- 合计（不含小标签、图表）：1 块，5 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/zh/s2_l05.png`
### l06（8.3s）
- 口播：先看老员工手里这笔订单。顾客说，帮我取消订单。客服准备这样回，您好，您的订单已经取消了。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 顾客要取消订单（7 字）
- [chart 48px] 帮我取消订单（6 字）
- [chart 48px] 您的订单已经取消了（9 字）
- 合计（不含小标签、图表）：1 块，7 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/zh/s2_l06.png`

## c_experiment（章节卡）
- 高分就能发吗？
- 截图：``

## s3 这句话错在哪儿？
### l07（10.4s）
- 口播：给模型的提示词，你可能会这么写。请给这条客服回复打个分，满分十分。假设模型给了九分，理由是态度礼貌，回答直接。
- [eyebrow 26px] 示意判定（4 字）
- [h1 78px] 这样打分够吗？（6 字）
- [chart 143px] 9/10（2 字）
- [chart 62px] 态度礼貌（4 字）
- [chart 62px] 回答直接（4 字）
- 合计（不含小标签、图表）：1 块，6 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/zh/s3_l07.png`
### l08（9.8s）
- 口播：老员工却说，这句不能发。他调出了客服写下这句回复时的订单记录。上面写着，取消申请已提交，等待商家确认。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 查订单记录（5 字）
- [chart 48px] 写回复时（4 字）
- [chart 50px] 申请已提交（5 字）
- [chart 50px] 等待确认（4 字）
- [chart 50px] 已取消（3 字）
- 合计（不含小标签、图表）：1 块，5 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/zh/s3_l08.png`
### l09（9.6s）
- 口播：提交的是申请。这家店规定，商家点了确认，订单才算取消。顾客一听订单已经取消，可能就去别家又下了一单。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 申请和结果差一步（8 字）
- [chart 48px] 商家确认（4 字）
- [chart 50px] 申请已提交（5 字）
- [chart 50px] 等待确认（4 字）
- [chart 50px] 已取消（3 字）
- 合计（不含小标签、图表）：1 块，8 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/zh/s3_l09.png`
### l10（8.5s）
- 口播：所以，九分能说明这句话可以发吗？换个人来打分也一样，光看回复，谁知道订单到底取消了没有？
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 缺了什么证据？（6 字）
- [chart 48px] 订单状态（4 字）
- [chart 90px] ?（0 字）
- [chart 46px] 回复（2 字）
- 合计（不含小标签、图表）：1 块，6 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/zh/s3_l10.png`

## c_lens（章节卡）
- 把判断写成标准
- 截图：``

## s4 怎么把判断教给模型？
### l11（11.5s）
- 口播：咱们把提示词改一改。把顾客的请求、客服的回复，还有写回复时的订单记录，一起交给模型。别忘了，老员工知道的店规，也得写进去。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 把材料补齐（5 字）
- [chart 47px] 顾客请求（4 字）
- [chart 47px] 回复草稿（4 字）
- [chart 47px] 订单记录（4 字）
- [chart 47px] 店规（2 字）
- 合计（不含小标签、图表）：1 块，5 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/zh/s4_l11.png`
### l12（11.3s）
- 口播：可是，看同样的材料，有人看重礼貌，有人更在意承诺。咱们得把这次究竟要查什么写清楚。这就是评分标准，英文叫 Rubric。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 评分标准 Rubric（5 字）
- [chart 42px] 态度（2 字）
- [chart 42px] 承诺（2 字）
- [chart 51px] 礼貌吗？（3 字）
- [chart 51px] 符合记录吗？（5 字）
- [div 28px] Hamel Husain · Using LLM-as-a-Judge（7 字）
- 合计（不含小标签、图表）：2 块，12 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/zh/s4_l12.png`
### l13（11.1s）
- 口播：这次只查一件事。订单还在等确认，客服却说已经取消了，就判不通过。要是明确说申请已提交，还得等商家确认，这一项就通过。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 怎样才算过？（5 字）
- [chart 42px] 已提交，待确认（6 字）
- [chart 42px] 声称已取消（5 字）
- [chart 51px] 通过（2 字）
- [chart 51px] 不通过（3 字）
- 合计（不含小标签、图表）：1 块，5 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/zh/s4_l13.png`
### l14（13.3s）
- 口播：请模型说说过不过，把订单记录和回复里的原话也摘出来。比如，它可以这么说。不通过。记录写着等待商家确认，回复却说已经取消了。你一看就能核对。
- [eyebrow 26px] 示意判定（4 字）
- [h1 78px] 判定结果 Verdict（5 字）
- [chart 56px] 记录 · 等待确认（6 字）
- [chart 54px] 回复 · 已取消（5 字）
- [chart 65px] 不通过（3 字）
- 合计（不含小标签、图表）：1 块，5 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/zh/s4_l14.png`

## c_real（章节卡）
- 会不会是蒙对的？
- 截图：``

## s5 它真的看懂了吗？
### l15（10.4s）
- 口播：就算这回判对了，能放心让它审一万条吗？我写了行代码，只要回复里有取消两个字，就一律拦下。刚才那条，它也能拦住。
- [eyebrow 26px] 代码实测 · 模型预期（8 字）
- [h1 78px] 只查关键词（5 字）
- [chart 64px] 含“取消”（3 字）
- [chart 72px] 一律拦下（4 字）
- 合计（不含小标签、图表）：1 块，5 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/zh/s5_l15.png`
### l16（13.5s）
- 口播：咱们把订单记录原样留着，换两句回复考考模型。第一句，您的取消申请已提交，还在等商家确认。这句应该通过。可那行代码一看到取消两个字，就给拦了。
- [eyebrow 26px] 代码实测 · 模型预期（8 字）
- [h1 78px] 含“取消”也能过（6 字）
- [chart 59px] 取消申请待确认（7 字）
- [chart 48px] 代码（2 字）
- [chart 48px] 应判（2 字）
- 合计（不含小标签、图表）：1 块，6 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/zh/s5_l16.png`
### l17（12.6s）
- 口播：第二句，这单已经帮您撤掉了。没写取消两个字，代码放过去了。可撤掉了，不也是说事情办成了吗？模型得拦住这句，放过上一句，才算过了这道题。
- [eyebrow 26px] 代码实测 · 模型预期（8 字）
- [h1 78px] 换个说法呢？（5 字）
- [chart 59px] 已经撤掉了（5 字）
- [chart 48px] 代码（2 字）
- [chart 48px] 应判（2 字）
- 合计（不含小标签、图表）：1 块，5 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/zh/s5_l17.png`

## c_fix（章节卡）
- 裁判靠谱吗？
- 截图：``

## s6 什么时候能交给它？
### l18（14.3s）
- 口播：要是咱们拿这两句调过提示词，再拿原题考，就容易高估模型。怎么考才公平？专门留一批回复，定标准、改提示词时都别碰。让同事和模型拿到一样的材料，各判各的。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 同一记录，分开判（7 字）
- [chart 48px] 人工（2 字）
- [chart 48px] 模型（2 字）
- [chart 42px] 新样本（3 字）
- [div 28px] OpenAI · Evaluation best practices（4 字）
- 合计（不含小标签、图表）：2 块，11 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/zh/s6_l18.png`
### l19（12.6s）
- 口播：同事之间有分歧，先对着店规和记录核实。缺了记录，就先去查。等大家有了结论，再看模型放过了多少条乱承诺的回复，又拦错了多少条好回复。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 先核实，再统计（6 字）
- [chart 42px] 乱承诺（3 字）
- [chart 42px] 没问题（3 字）
- [chart 51px] 漏放几条？（4 字）
- [chart 51px] 误拦几条？（4 字）
- [div 28px] OpenAI · Evaluation best practices（4 字）
- 合计（不含小标签、图表）：2 块，10 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/zh/s6_l19.png`
### l20（12.8s）
- 口播：回到那一万条回复。我会先让模型挑出可疑的，交给人复核。它放过的，也得抽查。万一它把申请取消当成已经取消，同一种错，就可能一连犯上百次。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 一万条怎么审？（6 字）
- [chart 42px] 模型拦下（4 字）
- [chart 42px] 模型放过（4 字）
- [chart 51px] 人工复核（4 字）
- [chart 51px] 抽查（2 字）
- [div 28px] AI 配音 / MiSans（4 字）
- 合计（不含小标签、图表）：2 块，10 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/zh/s6_l20.png`

