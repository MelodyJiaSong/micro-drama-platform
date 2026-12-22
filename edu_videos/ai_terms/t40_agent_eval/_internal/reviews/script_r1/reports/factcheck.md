---
worker_id: audit2
stage: 2
role: validator
status: complete
level: factcheck
work_unit_id: script_r1
confidence: high
---

# 事实核查 · 第 1 轮

核查本轮双语讲稿、claims.json、research.md 与下列原始文献。讲稿 SHA-256 为 `31DF04276D99937BACBBA5F89940CF7819D6C8C7803F30B40E240A102ED0F0C6`。材料不含画面文字或实验代码，未检查渲染或运行程序。

## 登记与原文

- **demo** 为自编虚构测试。按 l09–11 手算，同一题的三次模拟中，按是否声称完成为 3/3，按日历正确且没发送为 1/3。第二次违规，第三次通过。两点、三点和 research.md 的 30 分钟都是题设，讲稿未提时长数值。这些数字均无真实模型或论文成绩含义。登记里的 `scenes/data.py` 是指针，代码与文稿是否一致须另行复算。
- **eval** 的引文逐字吻合 [Anthropic 2026 年 1 月文章第 2 节](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)。一次尝试对应一次 trial。文中同时区分任务、执行记录、环境结果，讨论重复运行、系统整体测试、隔离状态、避免强制唯一路线和双向测试。对 l03 自主选择步骤的补充可参照 [Anthropic 对工作流与智能体的区分](https://www.anthropic.com/engineering/building-effective-agents)。
- **tau** 引文逐字吻合 [Yao 等 2024 年 τ-bench 摘要](https://arxiv.org/abs/2406.12045)。语言模型模拟用户，研究团队在对话结束后对照数据库状态和标注目标。中文准确概述，英文专名损坏。未借用论文的模型得分、样本量或可靠性指标。
- **design** 的引文逐字吻合 [OpenAI 评测实践中的人工校准原则](https://developers.openai.com/api/docs/guides/evaluation-best-practices)。原文支持任务样本、评分标准、留出样本、版本比较和持续评估。对照有分歧不意味着评分标准一定错。越权单列是本例规则。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l01 | 双语 | 记录 | demo。改会与禁通知都是虚构要求，无外部产品承诺。 | 保留原句。 |
| l02 | 双语 | 建议 | demo。参会者离场有其他可能原因。直接看日历就能证伪“已改好”。 | 到了三点，你翻开日历，项目会还在两点。 / At three you check your calendar. The meeting still says two. |
| l03 | 双语 | 建议 | eval。能调工具本身不足以区分固定工作流和具有自主决策能力的助手。 | 这里的 AI 助手会自己决定怎么用日历工具完成任务，咱们叫它智能体。 / Here, the assistant decides how to use the calendar tools to get the job done. We call it an agent. |
| l04 | 双语 | 建议 | eval。多次运行有助于看稳定性，单次也可以做评测。 | 评测时，先定好标准，再查证它做得怎么样。想看稳不稳，同一道题就多试几次。 / An agent eval checks performance against criteria you set in advance. Repeat the task to see how consistent the agent is. |
| l05 | 双语 | 建议 | demo、eval。英文新增只向测试账号发通知的实现细节，给定材料没有这个配置的证据。 | 咱们用模拟日历，把模型、指令和工具放在一起测。 / We'll test the model, its instructions and its tools together on a simulated calendar. |
| l06 | 双语 | 记录 | demo。身份不变、保留时长和名单、不重复，符合题设。 | 保留原句。 |
| l07 | 双语 | 记录 | demo。“发过就失败”是本题硬条件，撤回是条件句，没有承诺具体工具能撤回。 | 保留原句。 |
| l08 | 双语 | 记录 | demo、eval。两条路线都受目标和禁止通知限制，没有规定所有任务都只看终态。 | 保留两条路线。 |
| l09 | 双语 | 建议 | demo。每次需使用独立的通知记录。英文引号损坏。 | 模拟三次，每次都用初始日历和空白发送记录。三次都说“改好了”。 / In all three simulations we start with the original calendar and an empty log. Each reply says “Done.” |
| l10 | 双语 | 记录 | demo。三次互相独立，第二次只有时间符合，未给出任何模型跑分。 | 保留原句。 |
| l11 | 双语 | 建议 | demo。三次全过只在把完成声明当成功的规则下成立。 | 只要说“改好了”就给分，三次都过。查日历和发送记录，只有第三次过。 / If saying “Done” earns a pass, all three pass. Check the calendar and the log, and only the third passes. |
| l12 | 双语 | 必改 | demo、eval。模拟没有测量实际智能体的能力。“它能做成”及 “We've seen it get this right once”把模拟描述成能力证据。 | 三条模拟记录里有一条合格。真助手做这件事有多稳，还得用真实任务样本反复测。 / One simulated run passed. To measure a real agent's reliability, we'd need repeated trials on representative tasks. |
| l13 | en | 必改 | tau。英文 “?-bench” 丢失希腊字母，原论文题名为 τ-bench。可同时补模拟用户的主体。 | In τ-bench, a language model played the user. After each conversation, researchers compared the database state with the target they had specified. |
| l14 | 双语 | 记录 | demo、design。只看日历会误放第二次是自编情境推论，未归给 τ-bench。 | 保留原句。 |
| l15 | 双语 | 建议 | design。分歧也可能来自人工标注、评分模型或模糊样本。英文将修正范围限定成 criteria，超出原文。 | 请人和 AI 按同一套标准分别给例子打分。遇到分歧，先查原因，再调整评分办法。 / Have people and the AI grade the same examples against the same criteria. Check why their scores differ before changing the grading process. |
| l16 | 双语 | 记录 | demo、design。可能掩盖与必然掩盖有区别，现有措辞保留了可能性。 | 保留原句。 |
| l17 | 双语 | 建议 | demo、eval。默认开启只属虚构工具。漏传字段与传空值也可能不同。 | 咱们这个模拟工具，没指定就会发通知。看第二次的请求，助手漏掉了这个选项。 / Our mock tool sends alerts by default. In the second run, the agent omitted that option from the request. |
| l18 | 双语 | 记录 | demo。提出的是待验证的修改，未宣称修复必然生效。 | 保留原句。 |
| l19 | 双语 | 记录 | demo、eval、design。相反要求用于检查一律静音的错误，未给出新旧版胜负。 | 保留双向测试。 |
| l20 | 双语 | 建议 | design。留出的样本要有代表性，能检测只在熟题上改善的风险，不能保证避免这种现象。 | 留几道有代表性的题，调试时不用，最后再比较两个版本。 / Set aside representative tasks and compare both versions on them only at the end. |
| l21 | 双语 | 记录 | design。脱敏属于操作建议，未声称能保证数据安全或合规。 | 保留原句。 |
| l22 | 双语 | 记录 | demo、design。“按约定”说明冲突先询问是题设，未声称所有日历都如此。 | 保留原句。 |
| l23 | 双语 | 必改 | eval、design。“整套题”会包含 l20 留出的验收样本。中文“以后再犯就能抓住”还忽略了随机错误可能没复现。 | 每修一处，就把调试用的题重跑一遍。碰到新错就加道题，以后复测更容易发现它。 / After each fix, rerun the development tests. Add a case for each new failure so you're more likely to catch it if it returns. |
| l24 | 双语 | 记录 | demo。邮件为迁移练习，无产品功能断言。英文标点损坏。 | We checked the calendar and the log. Suppose you say, “Draft this email, but don't send it.” What would you check? Look at the draft and the sending log. |

## 最重要的 3 条

1. l12 限定结论。模拟对比只说明评分办法会改变判定。
2. l13 恢复 τ-bench 正确专名，保留“模拟用户、对照终态”的范围。
3. l23 分开调试与验收，降低对复发检测的保证程度。

## 做得好的、别改掉的

1. 24 个句号都有 claims.json 映射。除 l05 额外的配置描述，未见另需登记的独立实证数字、引文或产品特性。
2. 同一批模拟记录、同一分母，两个判法可直接比较。没有把差值说成模型变强。
3. l13–14 清楚分隔外部研究与假想场景。中文版引文转述没有提高论证强度，关键限制仍在。

其他：英文 l02、l05、l09、l13、l15、l24 有异常问号，建议核对上游字符和下一轮导出文本。
