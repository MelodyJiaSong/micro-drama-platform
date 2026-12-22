# 台词审汇总：order_r1

处理状态：待处理 0 · 已改 55 · 不改 0 · 驳回 0（`python tools/edu_review.py fix` 登记；下一轮审稿人按「处理」列逐条复核）

## 各项结论（最终分：双审时裁决过的维度用裁决分，其余取两人较低分；单审即 a 位评分）

| 项 | 最终分 | 未处理的必改 | 结论 |
|---|---|---|---|
| voice_zh | V1=1 V2=1 V3=1 V4=2 V5=2 V6=3 | 0 | 不通过 |
| voice_en | V1=1 V2=1 V3=1 V4=2 V5=2 V6=3 | 0 | 不通过 |
| screen_zh | P1=1 P2=1 P3=1 P4=1 P5=3 P6=3 | 0 | 不通过 |
| screen_en | P1=3 P2=1 P3=1 P4=1 P5=3 P6=3 | 0 | 不通过 |

## 问题（来源 a；旧双审时 b、judge = 裁决补充）

| 编号 | 项 | 位置 | 维度 | 级别 | 来源 | 原文 | 问题 | 建议改写 | 裁决人意见 | 处理 |
|---|---|---|---|---|---|---|---|---|---|---|
| I1 | screen_en | c_experiment | P3 | 必改 | a | What did the nine miss? | No score has appeared yet. “The nine” sounds like a group of people. | Is a high score enough? |  | 已改：改章节标题、先给前提，按章实际句号修正后半段时钟，重新抓图。区分代码判定与标准答案，压缩标签。 |
| I2 | screen_en | c_problem | P4 | 必改 | a | Watch a human review | “Review” reads as a verb waiting for an object. The noun reading sounds clinical. | How reviewers decide |  | 已改：改章节标题、先给前提，按章实际句号修正后半段时钟，重新抓图。区分代码判定与标准答案，压缩标签。 |
| I3 | screen_en | c_lens | P3 | 建议 | a | Write the rubric | First-time viewers have heard “criteria” in l04. “Rubric” only gets explained in l12. | Set the criteria |  | 已改：改章节标题、先给前提，按章实际句号修正后半段时钟，重新抓图。区分代码判定与标准答案，压缩标签。 |
| I4 | screen_en | l01 | P4 | 必改 | a | Who can review 10,000? | The cold open withholds the unit. The icons alone could be orders, tickets or replies. | 10,000 replies a day |  | 已改：改章节标题、先给前提，按章实际句号修正后半段时钟，重新抓图。区分代码判定与标准答案，压缩标签。 |
| I5 | screen_en | l04 | P4 | 建议 | a | What to check / Why flag it | An infinitive and an unpunctuated question compete in matching boxes. | What did they check? / Why flag it? |  | 已改：改章节标题、先给前提，按章实际句号修正后半段时钟，重新抓图。区分代码判定与标准答案，压缩标签。 |
| I6 | screen_en | l06 | P2 | 建议 | a | Please cancel my order. / Order already canceled | The customer gets a direct quote and the agent gets a summary that adds “already.” Use parallel excerpts, since exact wording matters later. | “cancel my order” / “has been canceled” |  | 已改：改章节标题、先给前提，按章实际句号修正后半段时钟，重新抓图。区分代码判定与标准答案，压缩标签。 |
| I7 | screen_en | l11 | P2 | 建议 | a | Give both reviewers context | The immediate task is supplying the model with what the person already knows. | Context for the model |  | 已改：改章节标题、先给前提，按章实际句号修正后半段时钟，重新抓图。区分代码判定与标准答案，压缩标签。 |
| I8 | screen_en | l13 | P4 | 建议 | a | Still pending / Claims cancellation | The first box describes a state, the second describes an assertion. “Claims cancellation” is stiff and does not clearly imply completion. | “Requested, awaiting confirmation” / “Already canceled” |  | 已改：改章节标题、先给前提，按章实际句号修正后半段时钟，重新抓图。区分代码判定与标准答案，压缩标签。 |
| I9 | screen_en | l14 | P2 | 必改 | a | What counts as a pass? | The rubric persists during the verdict walkthrough. Viewers need to see which words came from which text. | Verdict / Record “Waiting” / Draft “has been canceled” / Fail |  | 已改：改章节标题、先给前提，按章实际句号修正后半段时钟，重新抓图。区分代码判定与标准答案，压缩标签。 |
| I10 | screen_en | l15 | P2 | 必改 | a | Verdict / Waiting for confirmation / Order canceled / Fail | The prior example first appears here. The transition to a literal substring check needs a visible rule. | The keyword test / Contains “cancel” → Block |  | 已改：改章节标题、先给前提，按章实际句号修正后半段时钟，重新抓图。区分代码判定与标准答案，压缩标签。 |
| I11 | screen_en | l16 | P2 | 必改 | a | Order canceled / Fail | This draft says confirmation is pending. The old verdict makes the code’s false alarm look correct. | A false alarm / Cancellation pending / Code blocks / Should pass |  | 已改：改章节标题、先给前提，按章实际句号修正后半段时钟，重新抓图。区分代码判定与标准答案，压缩标签。 |
| I12 | screen_en | l17 | P2 | 必改 | a | Order canceled / Fail | The test relies on the absence of “cancel.” The displayed draft still contains it and omits the code’s miss. | A missed promise / Already voided / Code allows / Should fail |  | 已改：改章节标题、先给前提，按章实际句号修正后半段时钟，重新抓图。区分代码判定与标准答案，压缩标签。 |
| I13 | screen_en | l18 | P2 | 必改 | a | Already voided / Keyword ✓ / Expected ✕ | The old example crosses into chapter 05. “Keyword ✓” also looks like a match when the substring was absent. | Test on fresh examples / Unused replies / Same records / Independent reviews |  | 已改：改章节标题、先给前提，按章实际句号修正后半段时钟，重新抓图。区分代码判定与标准答案，压缩标签。 |
| I14 | screen_en | l19 | P2 | 必改 | a | Already voided / Keyword / Expected | The example gives no visual distinction between the two errors being counted. | Resolve disagreements first / Missed promises / Good replies blocked |  | 已改：改章节标题、先给前提，按章实际句号修正后半段时钟，重新抓图。区分代码判定与标准答案，压缩标签。 |
| I15 | screen_en | l20 | P2 | 必改 | a | A promise without “cancel” | The closing example remains on screen instead of the two review paths for 10,000 replies. | Reviewing 10,000 replies / Flagged → Human review / Passed → Spot checks |  | 已改：改章节标题、先给前提，按章实际句号修正后半段时钟，重新抓图。区分代码判定与标准答案，压缩标签。 |
| I16 | screen_zh | c_experiment | P3 | 必改 | a | 九分漏掉了什么？ | 前一屏只展示客户和客服的话，分数未出场，指代抢在例子之前。 | 高分就能发吗？ |  | 已改：改章节标题、先给前提，按章实际句号修正后半段时钟，重新抓图。区分代码判定与标准答案，压缩标签。 |
| I17 | screen_zh | c_fix | P4 | 必改 | a | 怎么验收裁判？ | 「验收」一般搭配工程或交付物，拿来问裁判读着生硬。 | 裁判靠谱吗？ |  | 已改：改章节标题、先给前提，按章实际句号修正后半段时钟，重新抓图。区分代码判定与标准答案，压缩标签。 |
| I18 | screen_zh | l03 | P4 | 必改 | a | 双方都看到了什么？ | 开场问法像在找双方共有的信息，图里一个能查订单，另一个只有问号。 | 谁能查订单？ |  | 已改：改章节标题、先给前提，按章实际句号修正后半段时钟，重新抓图。区分代码判定与标准答案，压缩标签。 |
| I19 | screen_zh | l08 | P4 | 建议 | a | 查回复时的订单／当时 | 「查回复时」有两种断法，「当时」又没有说明具体时间点。 | 查订单记录／写回复时 |  | 已改：改章节标题、先给前提，按章实际句号修正后半段时钟，重新抓图。区分代码判定与标准答案，压缩标签。 |
| I20 | screen_zh | l09 | P1 | 必改 | a | 等商家点确认 | 整图 18 字，超 2 字。箭头已落在「等待确认」。 | 商家确认 |  | 已改：改章节标题、先给前提，按章实际句号修正后半段时钟，重新抓图。区分代码判定与标准答案，压缩标签。 |
| I21 | screen_zh | l11 | P4 | 建议 | a | 当时记录 | 单独读难辨是哪份记录。 | 订单记录 |  | 已改：改章节标题、先给前提，按章实际句号修正后半段时钟，重新抓图。区分代码判定与标准答案，压缩标签。 |
| I22 | screen_zh | l12 | P4 | 建议 | a | 评分标准 Rubric | 口播有必要教英文名，双语并排可标清两者是同一概念。 | 评分标准（Rubric） |  | 已改：改章节标题、先给前提，按章实际句号修正后半段时钟，重新抓图。区分代码判定与标准答案，压缩标签。 |
| I23 | screen_zh | l13 | P2 | 建议 | a | 说明还在等 | 只提等待，略掉「申请已提交」，不能完整表示通过标准。 | 已提交，待确认 |  | 已改：改章节标题、先给前提，按章实际句号修正后半段时钟，重新抓图。区分代码判定与标准答案，压缩标签。 |
| I24 | screen_zh | l14 | P2 | 必改 | a | 怎样才算过？ | 仍停在两项规则。此时要对照原话，判定却到下一章才出现。 | 判定依据／记录「等待商家确认」／回复「已经取消了」／不通过 |  | 已改：改章节标题、先给前提，按章实际句号修正后半段时钟，重新抓图。区分代码判定与标准答案，压缩标签。 |
| I25 | screen_zh | l15 | P2 | 必改 | a | 判定结果 Verdict | 开始讲代码也能拦住旧例，图没指明新比较对象，且多出未讲解的英文。 | 只查关键词／含「取消」→ 拦截 |  | 已改：改章节标题、先给前提，按章实际句号修正后半段时钟，重新抓图。区分代码判定与标准答案，压缩标签。 |
| I26 | screen_zh | l16 | P2 | 必改 | a | 已经取消了／不通过 | 第一句明确还在等待，屏幕却继续把旧例判错，容易误认关键词拦截就是正确答案。 | 含「取消」也能过／取消申请待确认／代码拦截 · 应通过 |  | 已改：改章节标题、先给前提，按章实际句号修正后半段时钟，重新抓图。区分代码判定与标准答案，压缩标签。 |
| I27 | screen_zh | l17 | P2 | 必改 | a | 已经取消了／不通过 | 正在测试不含「取消」的同义说法，屏幕偏偏还有该词，缺代码放行的结果。 | 换个说法呢？／已经撤掉了／代码放行 · 应拦截 |  | 已改：改章节标题、先给前提，按章实际句号修正后半段时钟，重新抓图。区分代码判定与标准答案，压缩标签。 |
| I28 | screen_zh | l18 | P2 | 必改 | a | 已经撤掉了／关键词／应判 | 新章要验证裁判，未交代留样、独立判断，绿勾还可能被看成找到了关键词。 | 用新样本测试／留出未用回复／同一记录 · 各自判 |  | 已改：改章节标题、先给前提，按章实际句号修正后半段时钟，重新抓图。区分代码判定与标准答案，压缩标签。 |
| I29 | screen_zh | l19 | P2 | 必改 | a | 已经撤掉了／关键词／应判 | 还在看关键词结果，看不到分歧处理和要统计的两种错误。 | 先核实，再统计／漏放了多少／误拦了多少 |  | 已改：改章节标题、先给前提，按章实际句号修正后半段时钟，重新抓图。区分代码判定与标准答案，压缩标签。 |
| I30 | screen_zh | l20 | P2 | 必改 | a | 没说取消，也承诺了 | 收尾已回到一万条回复，图仍是第二道考题。 | 一万条怎么审？／可疑的交人复核／放行的也要抽查 |  | 已改：改章节标题、先给前提，按章实际句号修正后半段时钟，重新抓图。区分代码判定与标准答案，压缩标签。 |
| I31 | voice_en | l02 | V1 | 必改 | a | Using a language model to evaluate answers is called LLM as a judge. | The gerund followed by a passive definition breaks the direct address of the opening. | When you ask a large language model to grade an answer, you’re using it as a judge. That’s what people mean by “LLM as a judge.” |  | 已改：重排开场、引文指明来源、调整批量风险位置与盲测、以人机分工收尾。 |
| I32 | voice_en | l03 | V5 | 必改 | a | But watch your rep review a reply. | The repeated r sounds in “rep review a reply” make the opening a tongue twister. | But how does your best rep decide whether a reply is accurate? |  | 已改：重排开场、引文指明来源、调整批量风险位置与盲测、以人机分工收尾。 |
| I33 | voice_en | l04 | V1、V2 | 必改 | a | What the rep looks up tells us … Why they flag a reply tells us … | Two abstract explanations in a row stall the promised demonstration. | What does the rep look up? We’ll need to show the model that too. And why would they stop a reply from going out? That’ll help us decide what the model should flag. |  | 已改：重排开场、引文指明来源、调整批量风险位置与盲测、以人机分工收尾。 |
| I34 | voice_en | chapter before l04 | V1 | 必改 | a | Watch a human review | “Review” sounds like a verb waiting for an object. | How would you check this reply? |  | 已改：重排开场、引文指明来源、调整批量风险位置与盲测、以人机分工收尾。 |
| I35 | voice_en | l05 | V2 | 必改 | a | There’s a catch with batch reviews. | I’m waiting for the case l04 just promised. Move this warning to the test at l15 and fold the test preview into the question. | There’s a risk when you do this in batches. If the model gets a rule wrong, it might make that mistake hundreds of times. So is getting this one right enough? |  | 已改：重排开场、引文指明来源、调整批量风险位置与盲测、以人机分工收尾。 |
| I36 | voice_en | chapter before l07 | V2 | 必改 | a | What did the nine miss? | No score has been mentioned. “The nine” could be nine people. | Nine out of ten for a wrong answer? |  | 已改：重排开场、引文指明来源、调整批量风险位置与盲测、以人机分工收尾。 |
| I37 | voice_en | l08 | V1 | 建议 | a | The experienced rep stops that message. They pull up the order record as it stood when the reply was written. | “Stops that message” is stiff and “as it stood” sounds like a report. | Our rep says, “Hang on. Don’t send that.” They check what the order record said when the team wrote the reply. |  | 已改：重排开场、引文指明来源、调整批量风险位置与盲测、以人机分工收尾。 |
| I38 | voice_en | l10 | V1 | 必改 | a | That’s what the nine missed. | Giving the score the job of spotting mistakes sounds forced as the example wraps up. | That’s what the model missed when it gave that reply a nine. |  | 已改：重排开场、引文指明来源、调整批量风险位置与盲测、以人机分工收尾。 |
| I39 | voice_en | l11 | V2、V3 | 必改 | a | Let’s rebuild our request. | “Request” still means cancellation to my ear. “Rebuild” sounds odd for editing a prompt. | Let’s try a better prompt. |  | 已改：重排开场、引文指明来源、调整批量风险位置与盲测、以人机分工收尾。 |
| I40 | voice_en | l14 | V3 | 必改 | a | quotes from both texts | I heard four inputs. Which two should the model quote? | Ask the model to give us a pass or fail and quote the draft and the order record to show us why. |  | 已改：重排开场、引文指明来源、调整批量风险位置与盲测、以人机分工收尾。 |
| I41 | voice_en | l14 | V4 | 建议 | a | Here’s what we’d expect. | Optional lead-in. A pause can do the same job. | For example, “Fail.” |  | 已改：重排开场、引文指明来源、调整批量风险位置与盲测、以人机分工收尾。 |
| I42 | voice_en | l17 | V1 | 建议 | a | But “voided” still promises the job is done. | It’s odd to make the word itself promise something. | But if I tell you I’ve voided your order, you’ll think it’s already done. |  | 已改：重排开场、引文指明来源、调整批量风险位置与盲测、以人机分工收尾。 |
| I43 | voice_en | l18 | V2、V3 | 必改 | a | Testing on familiar examples … Save some replies you never used to tune the prompt or rubric. | Familiar to whom? The opening of this section needs to connect the two test replies to the risk of adjusting the prompt around them. | If we tweaked the prompt to get those two right, testing on them again could fool us. Set some replies aside before you start changing the prompt or the rubric. |  | 已改：重排开场、引文指明来源、调整批量风险位置与盲测、以人机分工收尾。 |
| I44 | voice_en | l19 | V3 | 必改 | a | Once you’ve settled the labels | “Labels” suddenly replaces the familiar pass or fail decision. | Once you agree on which replies should pass, count the false promises the model missed and the good replies it blocked. |  | 已改：重排开场、引文指明来源、调整批量风险位置与盲测、以人机分工收尾。 |
| I45 | voice_en | l20 | V3 | 必改 | a | Even one missed promise about a canceled order is worth investigating. | A missed promise sounds like a commitment someone broke. The order may still be active. The closing line needs to name the mistake. | If a customer gets told their order was canceled while it’s still pending, I’d want to know how the model missed it. |  | 已改：重排开场、引文指明来源、调整批量风险位置与盲测、以人机分工收尾。 |
| I46 | voice_zh | l04 | V1 | 必改 | a | 听他为什么拦下来 | 听什么话、拦什么东西都悬着，尤其在开章处。 | 再听听他为什么不让发，就知道评分标准该怎么写了。 |  | 已改：先查什么、为何拦截直接过渡到实例，假设评分和预期答案分开，分批误判移到结尾，留题改短句。 |
| I47 | voice_zh | l05 | V2 | 必改 | a | 还有件事，批量审核的时候尤其要小心。 | 刚答应跟着老员工看例子，就插进另一件事。挪到 l15 开头，再接代码例子。 | 这么多条一起审，模型要是把一条规矩理解错了，同样的错可能犯上百遍。判对这一条就够了吗？ |  | 已改：先查什么、为何拦截直接过渡到实例，假设评分和预期答案分开，分批误判移到结尾，留题改短句。 |
| I48 | voice_zh | l07 | V1、V2 | 必改 | a | 先看一种很容易写出来的提示词。 | 又一次“先看”，长定语也拖慢了进入打分例子的速度。 | 给模型的提示词，你可能会这么写。 |  | 已改：先查什么、为何拦截直接过渡到实例，假设评分和预期答案分开，分批误判移到结尾，留题改短句。 |
| I49 | voice_zh | l08 | V5 | 建议 | a | 他调出了客服写下这句回复时的订单记录。 | 多层限定都压在“订单记录”前面。 | 他查了查，客服回这句话的时候，订单到哪一步了？ |  | 已改：先查什么、为何拦截直接过渡到实例，假设评分和预期答案分开，分批误判移到结尾，留题改短句。 |
| I50 | voice_zh | l08 | 上面写着，取消申请已提交，等待商家确认。 | 记录 | a | 自然 |  | l09 |  | 已改：先查什么、为何拦截直接过渡到实例，假设评分和预期答案分开，分批误判移到结尾，留题改短句。 |
| I51 | voice_zh | l10 | V1 | 必改 | a | 就算把打分换成人 | 耳朵先听成把打分这个动作换掉，得回想谁给谁打分。 | 换个人来打分也一样，光看回复，谁知道订单到底取消了没有？ |  | 已改：先查什么、为何拦截直接过渡到实例，假设评分和预期答案分开，分批误判移到结尾，留题改短句。 |
| I52 | voice_zh | l14 | V1、V4 | 建议 | a | 再让模型引原话，给出判定。比如，咱们希望看到这样的结果。 | “引原话，给出判定”像指令，第二句重复预告，可删。 | 再让模型说说过不过，把依据的那两句原话也贴出来。比如，它可以这么说。 |  | 已改：先查什么、为何拦截直接过渡到实例，假设评分和预期答案分开，分批误判移到结尾，留题改短句。 |
| I53 | voice_zh | l14 | 记录写着等待商家确认，客服却说已经取消了。 | 记录 | a | 自然 |  | l14 |  | 已改：先查什么、为何拦截直接过渡到实例，假设评分和预期答案分开，分批误判移到结尾，留题改短句。 |
| I54 | voice_zh | l18 | V3、V5 | 必改 | a | 另留一批没用来改提示词和评分标准的回复，让同事和模型看同样的记录，分开判。 | 转到考试时，一个长定语后紧跟两种角色的分工。 | 专门留一批回复，改提示词、定评分标准时都别碰。考试时，同事和模型看同样的记录，各判各的。 |  | 已改：先查什么、为何拦截直接过渡到实例，假设评分和预期答案分开，分批误判移到结尾，留题改短句。 |
| I55 | voice_zh | l19 | 缺了记录，就先去查。 | 记录 | a | 自然 |  | l19 |  | 已改：先查什么、为何拦截直接过渡到实例，假设评分和预期答案分开，分批误判移到结尾，留题改短句。 |
