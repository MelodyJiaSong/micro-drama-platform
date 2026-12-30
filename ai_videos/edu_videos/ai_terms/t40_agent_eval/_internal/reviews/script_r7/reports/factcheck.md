---
worker_id: teach303
stage: 2
role: validator
status: complete
level: factcheck
work_unit_id: t40_agent_eval_script_r7
blockers: ["l19 假设的轨迹需标明", "l24 至少一次并非恰好一次"]
confidence: high
---

# 事实核查 · 第七轮

复跑了 scenes/data.py 的 experiment()，逐项核对 claims.json 七条记录及六篇外部原文。成绩表算术正确。需修改两处口播。初审时 holdout.quote 词序与原文不符，冻结前已核对修正稿，当前摘录准确。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l01、l06 | 双语 | 建议 | 先写成两位助手实跑，至 l12 才披露预设补丁。 | 先看两张模拟成绩单。每边十二次，都过了六次。假设助手先去重再排序，只试了这一个例子，过了。 / Here are two mock scorecards. Six passes in twelve attempts each. Suppose the agent removes duplicates, sorts the tags and tries just that example. It passes. |
| l03 | 双语 | 建议 | 有工具权限还不足以说明自主决策。 | 它能根据测试结果，自己决定接下来查哪个文件、改哪行代码。这样的助手就是编程智能体。 / It can use the test results to decide where to look and what to change next. That’s a coding agent. |
| l16 | 双语 | 建议 | 本期按预设记录计数，论文给出重复随机试验上的概率。中文“论文里常说”可以更具体，避免暗示本期估出了线上概率。 | τ-bench 论文比较了这两种指标。咱们这里只数这批记录。用户只能试一次呢？按次算，两边都是十二次过六次。光凭四道模拟题还选不出谁该上线。 / The τ-bench paper compares these two measures. We’re just counting what happened here. For one-shot use, look at individual attempts. Both passed six out of twelve. Four mock tasks can’t tell us which to ship. |
| l18 | 双语 | 建议 | 文件、修改和测试只是轨迹的部分内容，还应覆盖工具返回和助手输出。 | 它读了什么、改了什么、测试返回了什么，连同最后的答复，按顺序记下来，就是这次的执行轨迹。 / A trace records the run in order, including tool calls, their results and the agent’s final reply. |
| l19 | 双语 | 必改 | 接在真实运行和轨迹定义之后，容易听成实测回放。代码只执行了预写函数，无助手调用记录或单独存放的验收测试。 | 回到那份模拟的排序补丁。假设助手只跑了第一个样例，过了。咱们再测 B、A、B，就没过。你会先改哪儿？ / Back to the simulated patch. Suppose the agent tried only the first example. It passed. Our B, A, B check failed. What would you change first? |
| l20、l23 | en | 记录 | 初稿 claims.json 的 holdout.quote 词序与网页现文不符，复核时已解决。 | quote 已改为 “run evals on every change”。note 写“同页 Summarizing transcripts 第 3 步使用留出集。将未见题保留至发布前是本片的实施建议。” |
| l23 | 双语 | 建议 | 保序约束的是输出，没限定内部算法。两题共用一个输入更易判分。 | 都给 B、A、B。要求去重保序，就验 B、A。要求去重再按字母排，就验 A、B。 / Use B, A, B for both. Expect B, A if order matters and A, B if the user wants unique tags in alphabetical order. |
| l24 | 双语 | 必改 | “剩下那两次”把至少一次说成恰好一次，“总能”把观察说成保证。甲有两题各过两次。 | 下次听到“这批题，每题三份里至少有一份过关”，就问一句，谁替用户挑出能用的那份？ / “Every task had at least one passing patch out of three.” Great. Who picks a working one for the user? |

## 最重要的 3 条

1. l19 需把假设的助手动作与实际执行的断言分开。
2. l24 需允许同一题有多份可用补丁。
3. 保留已修正的 holdout 摘录及发布前验收的建议属性。

## 做得好的、别改掉的

1. l09–l10 具体到题面没有规定的函数名，“可能”准确，没有把个案外推到整个基准。
2. l14 明说筛选可靠的前提，l16 明说四道模拟题不足以支持上线决策。
3. l20 是可验证的假设，未声称找到失败原因或证明改指令必定有效。

## 七条记录逐项核验

- **sim**　每边四题，每题三份候选，每份三条断言全过才记一次。复跑得到甲 101、011、010、100，乙 111、111、000、000。都过 6/12。按题算至少一次为 4/4 对 2/4，全过为 0/4 对 2/4。排序实现对 ABA 得 AB，对 BAB 仍得 AB，第二条期待 BA，因此整份失败。scan 与 stable 都通过。24 个候选位置共 72 个用例检查，包含重复实现，无模型采样。l20 的改指令、l23 的相反要求均为建议，未在演示中实测。
- **system**　[Anthropic 的术语与隔离说明](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)支持任务、运行、评分、轨迹、终态及干净环境，摘录准确。l17 消除上次遗留是合理示例。l11 两份对照为本片设计，l19 的动作无法从预写实现推知。
- **pylint**　[OpenAI 的 Pylint 4551 原例](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/)确为用 Python 类型提示生成 UML，测试直接导入 get_annotation，题面未规定该名，示例在收集测试时导入失败。摘录准确。中英口播概述忠实，“画图”可具体为“生成类图”。
- **pass**　[τ-bench 第 3 节与图 4](https://arxiv.org/html/2406.12045v1)比较同题独立同分布试验中至少一次和全部成功的概率，按任务平均。摘录对应后者。本期每题 n=k=3，按行 any 与 all 与这两个计分式相合，未测真实概率。每题次数相同，按次汇总与每题通过比例的算术平均一致。文章无本片甲乙成绩。
- **errors**　[Husain 与 Shankar](https://hamel.dev/blog/posts/evals-faq/why-is-error-analysis-so-important-in-llm-evals-and-how-is-it-performed.html)建议先看有代表性的轨迹，写开放笔记，再归类计数，摘录准确。l21 几条失败是自编起步建议，不能据此估计频率。脱敏也是本片建议。
- **control**　[Kundel 与 Chua 第 4 步](https://developers.openai.com/blog/eval-skills)的反例检查本不该触发的脚手架技能，摘录准确。l22–l23 排序是迁移示例。l11 检验评分器的合法解和错解与检查助手是否误触发是两个层次。
- **holdout**　[OpenAI 评测实践](https://developers.openai.com/api/docs/guides/evaluation-best-practices)的流程第 5 步和摘要示例第 3 步分别支持持续评测和留出集。原文没有规定必须到发布日才用。l20 的对照是作者建议。

七条记录合起来覆盖 l01–l24。未发现另需登记的外部数字或直接引语。l19 应标作假设，避免引入无证据的执行事实。研究稿中各项口径与复跑一致。授权材料未含成片或独立画面稿，仅核对了讲稿和数据中可见的文字、数字，未核实渲染后的画面。

核对范围按第七轮 lines.md（SHA-256 前 12 位 FD21C645FA36）确定。claims.json 由 B711C054FF21 更新至 0CD5C7BB49E8，已重新通读并核验。
