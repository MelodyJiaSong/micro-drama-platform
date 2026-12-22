# 屏幕文字（逐屏）

每句口播说完前一刻，屏幕上看得见的文字块：`[层级 字号px]` 文字（字数）。层级：eyebrow 小标签、display 大数字、h1 标题、h2 小标题、body 正文、caption 注释、chart 图表文字。截图是 1920×1080 的那一刻（字幕在成片里另外压在底部，截图里没有）。

## s1 开场（片头之前）
### l01（10.7s）
- 口播：假设你带着一个客服团队。每天有一万条客服回复要检查。交给老员工，他知道哪些话不能随便承诺，可他一天看得完吗？
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 一天一万条，谁来审？（8 字）
- [chart 54px] 老员工（3 字）
- 合计（不含小标签、图表）：1 块，8 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/zh/s1_l01.png`
### l02（15.4s）
- 口播：换成大语言模型，你可以写个程序，分批把回复交给它审。这样能省下不少人力，不过调用模型也有成本。让模型评价回答，就叫大模型当裁判，英文叫 LLM as a Judge。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 大模型当裁判（6 字）
- [chart 54px] 分批审核（4 字）
- [div 28px] Zheng et al. · MT-Bench · §3（6 字）
- 合计（不含小标签、图表）：2 块，12 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/zh/s1_l02.png`
### l03（10.2s）
- 口播：可老员工审一条回复，会点开订单，查查事情到底办到了哪一步。你写的程序要是只把回复发给模型，它上哪儿查去？
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 双方都看到了什么？（8 字）
- [chart 117px] ?（0 字）
- [chart 43px] 老员工（3 字）
- [chart 43px] 模型（2 字）
- 合计（不含小标签、图表）：1 块，8 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/zh/s1_l03.png`

## c_problem（章节卡）
- 跟着老员工审一条
- 截图：``

## s2 老员工凭什么判？
### l04（10.7s）
- 口播：所以，先跟着老员工审一条。看他查了什么，你就知道该给模型哪些材料。听他为什么拦下来，你就知道评分标准该怎么写。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 把经验教给模型（7 字）
- [chart 42px] 查了什么（4 字）
- [chart 42px] 为何拦下（4 字）
- [chart 51px] 给材料（3 字）
- [chart 51px] 写标准（3 字）
- [div 28px] Hamel Husain · Using LLM-as-a-Judge（7 字）
- 合计（不含小标签、图表）：2 块，14 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/zh/s2_l04.png`
### l05（11.3s）
- 口播：还有件事，批量审核的时候尤其要小心。要是模型误解了一条规则，同一种错，它可能一连犯上百次。所以还得拿别的例子考考它。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 一个误解，反复犯错（8 字）
- [chart 54px] 重复误判（4 字）
- 合计（不含小标签、图表）：1 块，8 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/zh/s2_l05.png`
### l06（8.3s）
- 口播：先看老员工手里这笔订单。顾客说，帮我取消订单。客服准备这样回，您好，您的订单已经取消了。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 顾客要取消订单（7 字）
- [chart 48px] 帮我取消订单（6 字）
- [chart 48px] 您的订单已经取消了（9 字）
- 合计（不含小标签、图表）：1 块，7 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/zh/s2_l06.png`

## c_experiment（章节卡）
- 九分漏掉了什么？
- 截图：``

## s3 这句话错在哪儿？
### l07（10.0s）
- 口播：先看一种很容易写出来的提示词。请评价这条客服回复，满分十分。假设模型给了九分，理由是，态度礼貌，回答直接。
- [eyebrow 26px] 示意判定（4 字）
- [h1 78px] 这样打分够吗？（6 字）
- [chart 143px] 9/10（2 字）
- [chart 62px] 态度礼貌（4 字）
- [chart 62px] 回答直接（4 字）
- 合计（不含小标签、图表）：1 块，6 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/zh/s3_l07.png`
### l08（9.8s）
- 口播：老员工却说，这句不能发。他调出了客服写下这句回复时的订单记录。上面写着，取消申请已提交，等待商家确认。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 查回复时的订单（7 字）
- [chart 48px] 当时（2 字）
- [chart 50px] 申请已提交（5 字）
- [chart 50px] 等待确认（4 字）
- [chart 50px] 已取消（3 字）
- 合计（不含小标签、图表）：1 块，7 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/zh/s3_l08.png`
### l09（9.6s）
- 口播：提交的是申请。这家店规定，商家点了确认，订单才算取消。顾客一听订单已经取消，可能就去别家又下了一单。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 申请和结果差一步（8 字）
- [chart 48px] 等商家点确认（6 字）
- [chart 50px] 申请已提交（5 字）
- [chart 50px] 等待确认（4 字）
- [chart 50px] 已取消（3 字）
- 合计（不含小标签、图表）：1 块，8 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/zh/s3_l09.png`
### l10（9.1s）
- 口播：现在你能看出，九分漏掉了什么。就算把打分换成人，光看那句回复，他也没法知道订单到底取消了没有。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 缺了什么证据？（6 字）
- [chart 48px] 订单状态（4 字）
- [chart 90px] ?（0 字）
- [chart 46px] 回复（2 字）
- 合计（不含小标签、图表）：1 块，6 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/zh/s3_l10.png`

## c_lens（章节卡）
- 把判断写成标准
- 截图：``

## s4 怎么把判断教给模型？
### l11（11.7s）
- 口播：咱们重新写这个请求。把顾客的话、客服的回复，还有写回复时的订单记录，一起交给模型。老员工知道这家店的规矩，咱们也得写进去。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 把材料补齐（5 字）
- [chart 47px] 顾客请求（4 字）
- [chart 47px] 回复草稿（4 字）
- [chart 47px] 当时记录（4 字）
- [chart 47px] 店规（2 字）
- 合计（不含小标签、图表）：1 块，5 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/zh/s4_l11.png`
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
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/zh/s4_l12.png`
### l13（11.1s）
- 口播：这次只查一件事。订单还在等确认，客服却说已经取消了，就判不通过。要是明确说申请已提交，还得等商家确认，这一项就通过。
- [eyebrow 26px] 教学示例（4 字）
- [h1 78px] 怎样才算过？（5 字）
- [chart 42px] 说明还在等（5 字）
- [chart 42px] 声称已取消（5 字）
- [chart 51px] 通过（2 字）
- [chart 51px] 不通过（3 字）
- 合计（不含小标签、图表）：1 块，5 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/zh/s4_l13.png`
### l14（13.7s）
- 口播：再让模型引原话，给出判定。比如，咱们希望看到这样的结果。这条不通过。记录写着等待商家确认，客服却说已经取消了。你一对照，就知道它判得有没有道理。
- 屏幕同上一句
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/zh/s4_l14.png`

## c_real（章节卡）
- 会不会是蒙对的？
- 截图：``

## s5 它真的看懂了吗？
### l15（9.1s）
- 口播：就算模型这回判对了，够吗？我写了行代码，回复里只要出现取消两个字，就拦下来。刚才那条，它也能拦住。
- [eyebrow 26px] 示意判定（4 字）
- [h1 78px] 判定结果 Verdict（5 字）
- [chart 56px] 等待商家确认（6 字）
- [chart 54px] 已经取消了（5 字）
- [chart 65px] 不通过（3 字）
- 合计（不含小标签、图表）：1 块，5 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/zh/s5_l15.png`
### l16（13.5s）
- 口播：咱们把订单记录原样留着，换两句回复考考模型。第一句，您的取消申请已提交，还在等商家确认。这句应该通过。可那行代码一看到取消两个字，就给拦了。
- 屏幕同上一句
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/zh/s5_l16.png`
### l17（12.6s）
- 口播：第二句，这单已经帮您撤掉了。没写取消两个字，代码放过去了。可撤掉了，不也是说事情办成了吗？模型得拦住这句，放过上一句，才算过了这道题。
- 屏幕同上一句
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/zh/s5_l17.png`

## c_fix（章节卡）
- 怎么验收裁判？
- 截图：``

## s6 什么时候能交给它？
### l18（12.8s）
- 口播：这两句要是用来调过提示词，再拿它们考试，就容易高估模型。另留一批没用来改提示词和评分标准的回复，让同事和模型看同样的记录，分开判。
- [eyebrow 26px] 代码实测 · 模型预期（8 字）
- [h1 78px] 没说取消，也承诺了（8 字）
- [chart 59px] 已经撤掉了（5 字）
- [chart 48px] 关键词（3 字）
- [chart 48px] 应判（2 字）
- 合计（不含小标签、图表）：1 块，8 字
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/zh/s6_l18.png`
### l19（12.6s）
- 口播：同事之间有分歧，先对着店规和记录核实。缺了记录，就先去查。等大家有了结论，再看模型放过了多少条乱承诺的回复，又拦错了多少条好回复。
- 屏幕同上一句
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/zh/s6_l19.png`
### l20（13.3s）
- 口播：回到那一万条回复。我会先让模型挑出可疑的，交给人复核。它放过的，也得抽查。要是订单还在等确认，客服却说已经取消了，这样的错，模型还会漏掉吗？
- 屏幕同上一句
- 截图：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/zh/s6_l20.png`

