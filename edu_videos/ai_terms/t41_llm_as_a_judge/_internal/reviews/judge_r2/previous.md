# 台词审汇总：judge_r1

处理状态：待处理 0 · 已改 20 · 不改 0 · 驳回 0（`python tools/edu_review.py fix` 登记；下一轮审稿人按「处理」列逐条复核）

## 各项结论（最终分：双审时裁决过的维度用裁决分，其余取两人较低分；单审即 a 位评分）

| 项 | 最终分 | 未处理的必改 | 结论 |
|---|---|---|---|
| voice_zh | V1=1 V2=1 V3=2 V4=2 V5=2 V6=3 | 0 | 不通过 |
| voice_en | V1=1 V2=1 V3=1 V4=2 V5=2 V6=3 | 0 | 不通过 |
| screen_zh | P1=1 P2=2 P3=3 P4=2 P5=3 P6=3 | 0 | 不通过 |
| screen_en | P1=3 P2=1 P3=3 P4=2 P5=3 P6=3 | 0 | 不通过 |

## 问题（来源 a；旧双审时 b、judge = 裁决补充）

| 编号 | 项 | 位置 | 维度 | 级别 | 来源 | 原文 | 问题 | 建议改写 | 裁决人意见 | 处理 |
|---|---|---|---|---|---|---|---|---|---|---|
| I1 | screen_en | l03 | P2 | 必改 | a | Who confirmed the cause? | The cold open repeats the narration verbatim and gives viewers almost the same two cards as l02. Point them toward the gap in the evidence. | Where’s the evidence? |  | 已改：开场改提问，限定断言范围，缩短处置标签。图上按语言显示甲乙，调整标签。 |
| I2 | screen_en | l10 | P2 | 必改 | a | No certainty | Under “Rule” this can read as a ban on any definite statement, even the verified error rates. The problem is asserting a cause without evidence. | No unsupported claims |  | 已改：开场改提问，限定断言范围，缩短处置标签。图上按语言显示甲乙，调整标签。 |
| I3 | screen_en | l13 | P4 | 建议 | a | Agree / Missed | The labels switch from present to past tense for two results of the same run. | Agreed / Missed |  | 已改：开场改提问，限定断言范围，缩短处置标签。图上按语言显示甲乙，调整标签。 |
| I4 | screen_en | l17 | P4 | 建议 | a | Disputes | The reviewers may simply disagree. “Disputes” implies a conflict. | Disagreements |  | 已改：开场改提问，限定断言范围，缩短处置标签。图上按语言显示甲乙，调整标签。 |
| I5 | screen_en | l18 | P4 | 建议 | a | Check on fresh examples | “Check on” makes the examples sound like the subject of an inspection. The judge is being tested. | Test on new examples |  | 已改：开场改提问，限定断言范围，缩短处置标签。图上按语言显示甲乙，调整标签。 |
| I6 | screen_zh | l05 | P4 | 建议 | a | 判据 | 这里第一次问怎么判，直接用后文的叫法更易懂。 | 标准 |  | 已改：开场改提问，限定断言范围，缩短处置标签。图上按语言显示甲乙，调整标签。 |
| I7 | screen_zh | l10 | P1、P4 | 必改 | a | 标准／判定／处置；不得断言／不通过／人工复核 | 三组各 6、5、6 字，同构合为 17 字的一块。标准只针对原因仍在查时提前定论。 | 标准／判定／处置分别配「不下定论」「不通过」「退回」 |  | 已改：开场改提问，限定断言范围，缩短处置标签。图上按语言显示甲乙，调整标签。 |
| I8 | screen_zh | l14 | P2 | 建议 | a | A、B → B、A | 口播说“先放甲，再放乙”，观众还要把字母与甲乙对应。 | 左列甲、乙，右列乙、甲 |  | 已改：开场改提问，限定断言范围，缩短处置标签。图上按语言显示甲乙，调整标签。 |
| I9 | screen_zh | l16 | P2 | 建议 | a | 独立复核 | 口播只说交给人，没有说明是否独立。 | 人工复核 |  | 已改：开场改提问，限定断言范围，缩短处置标签。图上按语言显示甲乙，调整标签。 |
| I10 | voice_en | l07 | V3、V2 | 必改 | a | Does the draft present a cause that’s still under investigation as confirmed? | The chapter’s central test lands on two words after a long interruption. I had to replay the sentence mentally. | Let’s write down how we’ll grade the draft. That’s our rubric. We’ll check one thing. The team’s still looking into the cause. Does the draft say they’ve already confirmed it? |  | 已改：拆短规则，按应用场景反问，由使用者引出流程。 |
| I11 | voice_en | l08 | V1 | 建议 | a | That describes the sequence of events. … That claims a cause without enough evidence. | “Claims a cause” is a strained way to say someone is blaming the release. | Compare two drafts. “The error rate fell after the rollback.” That just tells us what happened when. It passes. “The new release caused the incident.” That blames the release before we have the evidence. It fails. |  | 已改：拆短规则，按应用场景反问，由使用者引出流程。 |
| I12 | voice_en | l10 | V1、V2 | 必改 | a | Keep three things separate. The rule we wrote is the rubric. Fail is the verdict on this draft. | This bridge to the next decision sounds like reciting three flashcards. “Fail” can sound like another command for a beat. | So who sends the draft back? You wrote the rubric, and the judge used it to give this draft a “fail.” Your code decides whether to send it back to the on-call engineer for review. |  | 已改：拆短规则，按应用场景反问，由使用者引出流程。 |
| I13 | voice_en | l13 | V3、V4 | 建议 | a | But how many of the ten updates the reviewer flagged got through? All ten. Ten out of ten. | The listener encounters two verbs in a row, then hears the answer twice. | Ninety times. Now take the ten updates the reviewer flagged. How many slipped through? All ten. So the judge missed a hundred percent of the bad updates. |  | 已改：拆短规则，按应用场景反问，由使用者引出流程。 |
| I14 | voice_en | l17 | V2、V3、V5 | 必改 | a | Start with a few real failures. Remove sensitive details. | The shift from an experiment to my own project is silent. In an incident story, “failures” suggests service outages. Four instructions in a row feel read out. | Want to try this on your own project? Find a few updates your assistant got wrong and strip out any sensitive details. Ask teammates who know the system to grade each one and explain their choices. Where they disagree, see if you can make the rubric clearer. |  | 已改：拆短规则，按应用场景反问，由使用者引出流程。 |
| I15 | voice_en | l19 | V3 | 建议 | a | If the evidence doesn’t line up, send it to a person. | The nearest referent for “it” is the evidence. I’d name what goes to the reviewer. | Use code to check numbers like the error rate when you can. Ask the model whether the draft presents a guess as a fact. If the evidence doesn’t line up, have someone review the draft. |  | 已改：拆短规则，按应用场景反问，由使用者引出流程。 |
| I16 | voice_zh | l10 | V1、V2 | 必改 | a | 分清三件事。刚才写的规则是评分标准。 | 刚核对完原话，突然开始背定义。这是从判定转到程序处置的串场。 | 裁判说不通过，这条通报就一定得退回去吗？你写的评分标准管它怎么判。判完以后退不退给值班员复核，得看你的程序怎么设。 |  | 已改：明确判定和处置的区别。换序按身份解释，落到值班场景，重写过渡。 |
| I17 | voice_zh | l14 | V3 | 建议 | a | 如果两次都选第一份，它先选了甲，后来却选了乙。 | 第一次听「第一份」容易理解为最初那一份，直到「乙」才回过味来。 | 要是请模型挑一份更好的通报呢？头一回把甲放前面，第二回把乙放前面。要是它总挑排在前面的，那它头一回选的就是甲，第二回选的就是乙。 |  | 已改：明确判定和处置的区别。换序按身份解释，落到值班场景，重写过渡。 |
| I18 | voice_zh | l15 | V4、V5 | 建议 | a | 有个团队拿很多对相似的回答做了换序实验。用当时的 GPT-4，配上研究团队的默认提示词 | 团队提了两次，结果压到句尾。 | 有个团队试过。他们用的是当时的 GPT-4，提示词就用团队默认的那套。他们把相似的回答两两配对，调个顺序再评，只有百分之六十五的回答对，两次结果一样。 |  | 已改：明确判定和处置的区别。换序按身份解释，落到值班场景，重写过渡。 |
| I19 | voice_zh | l17 | V2 | 必改 | a | 回到你的项目。先找几条真实的错例 | 第一次提到项目就让我「回到」项目，还得自己把「错例」翻成具体的通报。 | 你要在项目里试试，可以先找几条以前写错的通报，把敏感信息去掉。请懂业务的同事各自判一遍，写下理由。看看大家在哪儿意见不一，再改评分标准。 |  | 已改：明确判定和处置的区别。换序按身份解释，落到值班场景，重写过渡。 |
| I20 | voice_zh | l19 | V1 | 必改 | a | 像一句话有没有把猜测说成事实，再请模型来判断。 | 「像」后面塞了个问句，听到「再请」才发现后面没有要举的例子。 | 错误率这样的数字，能用代码核对就交给代码。可这句话有没有把猜测说成事实？这个可以请模型来判。证据对不上，就让人再看一遍。 |  | 已改：明确判定和处置的区别。换序按身份解释，落到值班场景，重写过渡。 |
