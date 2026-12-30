---
worker_id: edit305
stage: order
role: validator
level: editor
work_unit_id: t41_llm_as_a_judge
status: complete
blockers: []
confidence: high
---

# 讲稿精炼复核 · 结构调整稿

按 order/lines.md 与 learning.json 对照，面向有技术背景、未必有 AI 经验的观众。没有必改项。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l01 | 双语 | 记录 | 必需。一万条与一人形成具体反差。 | 保留。 |
| l02 | 双语 | 建议 | 必需。批量、成本、命名三层意思相邻，英文最后两句重复命名。 | 写个程序，就能把回复分批交给大语言模型审。这样能省人力，调用模型也要花钱。让模型评价回答，就叫大模型当裁判，英文叫 LLM as a Judge。／You can write a program to send replies to a large language model in batches. That can save staff time, though model calls cost money too. Using a model to grade answers is called LLM as a judge. |
| l03 | 双语 | 记录 | 必需。点开订单让技术观众能区分模型输入与后台数据。 | 保留“只把回复发给模型”的条件。 |
| l04 | 双语 | 建议 | 有帮助。经验年限可删，l01 已交代老员工懂承诺风险。保留不知道审核重点的反问。 | 老员工知道哪些承诺得小心。可你只说“帮我把把关”，模型怎么知道你最在意什么？／Your rep knows which promises to watch out for. If you just ask for a quality check, how will the model know what matters? |
| l05 | 双语 | 建议 | 有帮助。最后一句可删，l11 至 l14 会直接示范怎样教给模型。 | 先请老员工带咱们审一条。看他查什么，听他讲为什么这么判。／Let’s follow the rep through one review. What do they check? How do they decide? |
| l06 | 双语 | 记录 | 必需。拟稿明确，接得上 l08 拦下未发回复。 | 保留。 |
| l07 | 双语 | 记录 | 必需。提示词与分数各自成句，九分是假设。 | 保留。 |
| l08 | 双语 | 记录 | 必需。拦下回复、回看对应时点、读出记录三个短动作清楚。 | 保留。 |
| l09 | 双语 | 记录 | 有帮助。首句重读记录中的“申请”，紧接店规与可能后果，重复有用。 | 保留。 |
| l10 | 双语 | 记录 | 必需。人也看不出来，排除信息差带来的误解，已推进 l03 的设问。 | 保留。 |
| l11 | 双语 | 记录 | 必需。三份订单材料和店规分两句交代，列表便于复述。 | 保留。 |
| l12 | 双语 | 建议 | 必需。为衔接 l13，可直接把“查什么”落到通过条件。 | 同一条回复，有人看礼貌，有人看承诺。咱们得写清楚，什么情况过，什么情况不过。这就是评分标准，英文叫 rubric。／One reviewer might focus on tone, another on promises. We need to say what passes and what fails. That’s our rubric. |
| l13 | 双语 | 记录 | 必需。待确认状态下，正反各一句，节奏清楚。 | 保留。 |
| l14 | 双语 | 建议 | 必需。“比如，它可以这么说”只承担示例提示，宜缩短，继续保留假设语气。 | 让模型给出判定，摘出两边的原话。比如，“不通过。记录写着等待商家确认，回复却说已经取消了。”这样你就能核对。／Ask for a verdict and quotes from both texts. For example, “Fail. The record says ‘Waiting for the seller to confirm.’ The draft says ‘your order has been canceled.’” Now you can check the decision. |
| l15 | 双语 | 记录 | 必需。一万条回扣开头，关键词检查解释为什么答对一道还不够。 | 保留。 |
| l16 | 双语 | 记录 | 必需。固定记录、只换回复交代了实验条件，第一例应过却被代码拦住。 | 保留。 |
| l17 | 双语 | 记录 | 必需。第二例应拦却漏过，结尾要求两题均正确，有别于重复前句。 | 保留。 |
| l18 | 双语 | 建议 | 必需。中文“怎么考才公平”可删，后文动作直接回答，留题与独立判断各占一句。 | 拿调过提示词的原题再考，容易高估模型。另留一批回复，写标准、改提示词时都别用。让同事和模型看同样的材料，各自判。／Reusing examples from prompt tuning can make the model look better than it is. Set aside fresh replies before writing the rubric or prompt. Give reviewers and the model the same evidence and have them grade independently. |
| l19 | 双语 | 建议 | 必需。末尾把人工结论和两个错误数量塞进一句，宜拆成两个对称问题。 | 缺记录，先请人查。同事有分歧，就对着店规和记录核实。等大家有了结论，再看模型。乱承诺的，它放过多少条？没问题的，它拦错多少条？／Have someone check missing records first. If reviewers disagree, check the policy and records together. Once they agree, compare the model’s decisions. How many false promises slipped through? How many good replies got blocked? |
| l20 | 双语 | 记录 | 必需。复核可疑项、抽查通过项，具体说明何时让人介入。大批复制同一种错呼应开场。 | 保留。 |

l01 约 49 个汉字、英文 29 词。以每秒 4 个汉字和每分钟 140 英文词估算，两版约 12 至 13 秒提出问题。到 l02 末累计 106 个汉字加英文名称、英文 72 词，约 30 至 32 秒已用“让模型评价回答”或 “grade an answer” 解释用途。20 秒问题和 45 秒定义均有余量，仅按文字估计，未核实录音。

## 最重要的 3 条

1. l19 让两类错误各占一问，便于听众跟着数。
2. l04 至 l05 缩短经验铺垫，让具体订单早些出现。
3. l02 英文合并两句命名，并提前交代程序。

## 做得好的、别改掉的

1. l06 至 l08 的待发草稿和记录时间一致。
2. l14 给出了可复核的完整判定。
3. l18 至 l20 将留题、人工复核和上线抽查连成一条可操作的流程。
