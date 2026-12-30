---
worker_id: edit305
stage: script_r2
role: validator
level: editor
work_unit_id: t41_llm_as_a_judge
status: complete
blockers: []
confidence: high
---

# 讲稿精炼审查 · 第二轮

面向有技术背景、未必熟悉 AI 的观众。按讲稿行号逐条核查，行内有独立删改价值的句子单列说明。未发现精炼维度的必改项。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l01 | 双语 | 记录 | 必需。一万条、懂业务的老员工和时间压力构成具体问题。 | 保留。 |
| l02 | 双语 | 建议 | 必需。技术观众熟悉批处理，先说模型干什么，名称放后面，定义更容易听清。 | 你可以写个程序，分批把回复交给大语言模型。让模型来评判回答好不好，就叫大模型当裁判，英文叫 LLM as a Judge。／Your program can send those replies to a large language model in batches. When you ask the model to judge how good an answer is, you’re using an LLM as a judge. |
| l03 | 双语 | 记录 | 必需。老员工能查订单，程序默认只送回复的情境解释了两边可能看见不同材料。 | 保留“要是只把回复发给模型”这一条件。 |
| l04 | 双语 | 建议 | 有帮助。后两句可删，分别预告 l11、l12，又与 l20 的提问重复，此时还不知道具体回复。 | 跟着老员工看一条。他会查什么？／Let’s watch the rep review one reply. What do they check? |
| l05 | 双语 | 建议 | 有帮助。“还有一步”可删。两位审核员的分歧要留，挪到 l18 独立判断之后、l19 对答案之前更容易明白用途。 | 两位老员工也可能意见不一。遇到分歧，先核对记录和标准，商量好这条该怎么判。／Even experienced reviewers can disagree. When they do, have them check the record and the rubric together and agree on a verdict. |
| l06 | 双语 | 建议 | 必需。首句可删，l04 已引入一条回复。移走 l05 后英文也无需预告 three steps。 | 顾客说，“帮我取消订单。”客服回，“您好，您的订单已经取消了。”／The customer asks, “Please cancel my order.” Support replies, “Hi, your order has been canceled.” |
| l07 | 双语 | 记录 | 必需。先给出打分请求，再给假设的结果，九分与礼貌直接都有后文用途。 | 保留假设语气。 |
| l08 | 双语 | 记录 | 必需。老员工的反对和记录原文让高分翻转。 | “这句不能发”后停顿，再读当时的记录。 |
| l09 | 双语 | 建议 | 有帮助。店规必需，重复“提交的是申请”可删，接上记录直接说后果。 | 这家店得等商家确认，订单才算取消。顾客一听已经取消，可能就去别家又下了一单。／At this store, the order stays active until the seller confirms. A customer who thinks it’s canceled might place another order elsewhere. |
| l10 | 双语 | 建议 | 必需。第一句可删，九分漏了什么刚演示完。第二句用人做对照，推进了 l03 的疑问。 | 就算让老员工来审，光看回复，他也不知道订单到底取消了没有。／Even the experienced rep couldn’t tell from the reply alone whether the order was canceled. |
| l11 | 双语 | 建议 | 必需。开头“重新写这个请求”可删。区分本单证据与老员工熟悉的店规，便于过渡到标准。 | 把顾客的请求、客服的回复和当时的订单记录一起交给模型。老员工还知道这家店的规矩，咱们也得写进去。／Give the model the customer’s request, the reply, and the order record from that moment. The rep also knows the store’s policy. Let’s spell that out too. |
| l12 | 双语 | 建议 | 必需。若接上条，直接问判断标准，避免连续两次“写清楚”。 | 回复很礼貌，可它承诺的事办到了吗？咱们得定清楚，什么情况过，什么情况不过。这就是评分标准，英文叫 rubric。／The reply sounds polite, but is its promise backed by the record? We need a rule for what passes and what fails. That’s our rubric. |
| l13 | 双语 | 记录 | 必需。正反两个条件都要留，各自成句，便于跟着判断。 | 保留，字幕按两种结果分开。 |
| l14 | 双语 | 记录 | 必需。再次引用 l08 的记录有新用途，观众能独立复核。 | 保留两处短引文。 |
| l15 | 双语 | 记录 | 必需。用熟悉的字符串匹配说明单题答对也可能靠碰巧。 | 保留。 |
| l16 | 双语 | 记录 | 必需。含关键词却合规，展示误拦。 | 保留明确的通过判断。 |
| l17 | 双语 | 建议 | 必需。同义改写展示漏放。尾句用具体承诺点题，可省去泛泛的“你看”。 | 还在等确认，客服却说，“这单已经帮您撤掉了。”没写“取消”，代码就放行了。可客服还是承诺订单已经取消了。／The seller hasn’t confirmed, but support says, “We’ve already voided your order.” The code lets it through. It misses the same promise in different words. |
| l18 | 双语 | 建议 | 必需。留新题与独立判断是两个动作，拆开并交代重复用题的风险，可直接回答 q4。 | 拿写标准时用过的题再考，容易高估模型。另留一批新回复。让懂业务的同事和模型看同样的记录，各自判，先别对答案。／Reusing the examples that shaped your rubric can make the model look better than it is. Set aside fresh replies. Give your reviewers and the model the same records and have them grade independently. |
| l19 | 双语 | 建议 | 必需。缺记录的情况应单独交代，避免观众也把它计入漏放或误拦。 | 缺了订单记录，先交给人核实。其余的，对照人工复核的结果，数两件事。乱承诺的，模型放过几条？没问题的，它拦错几条？／If a record is missing, have someone check it first. For the rest, compare the model’s decisions with the reviewed human verdicts. How many false promises slipped through? How many good replies got blocked? |
| l20 | 双语 | 记录 | 有帮助。两问呼应 l04，最后回到“申请”和“办成”的具体差别，适合作为复述提示。 | 若已压缩 l04，片尾保留。 |

开场按中文每秒约 4 个汉字、英文每分钟约 140 词粗估。l01 有 49 个汉字、30 个英文词，约 12 至 13 秒提出问题。到 l02 末累计 95 个汉字及英文术语、62 个英文词，约 27 至 30 秒已用“让模型来评价回答”解释用途，随后才报名称。两项均有余量，实际停顿和字幕断行待音轨核实。

## 最重要的 3 条

1. 压缩 l04，后移 l05，让第一条客服回复紧接问题出现。
2. l18 先说为什么留新题，再说如何独立判。
3. l19 把缺记录送人核实单列，随后再数两类错误。

## 做得好的、别改掉的

1. 开场把批量工作和审核员的业务经验放在同一处。
2. 九分与待确认记录形成具体反差。
3. l16、l17 一次误拦、一次漏放，正好为验证铺路。
