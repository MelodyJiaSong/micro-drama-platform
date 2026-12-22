# 两个助手都拿了 50%，怎么选？

挑文章时看三点。有没有能具体到一行代码的反例，读完能否亲手重做，作者有没有交代证据边界。下列五篇各回答一个不同问题。

| 原文 | 最值得读的部分 | 本期怎样把它拍出来 |
|---|---|---|
| [OpenAI · Why we no longer evaluate SWE-bench Verified](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/) | “Too narrow and too wide tests” 里的 Pylint 4551。题面要求用类型提示生成 UML，测试却直接导入题面没有规定的内部函数 get_annotation。 | 先让观众误放一份有错的补丁，再用真实反例追问好补丁会不会被错杀。只讲这一题，不把有偏抽样比例推到整套基准。 |
| [Anthropic · Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) | “The structure of an evaluation” 和 “Going from zero to one”。把任务、运行、轨迹、终态和判分器拆开。记录执行过程以便诊断，检查环境结果并隔离每次尝试。 | 让观众看到助手运行的测试与独立验收测试可以给出不同结果。区分实际受测系统与只跑评分器的演示。 |
| [Yao 等 · τ-bench 原论文](https://arxiv.org/html/2406.12045v1) | §3 的 Pass^k metric 与图 4。pass@k 关心 k 次里至少一次成功，pass^k 关心 k 次全部成功。 | 对同一批固定记录切换两种判法，展示排名翻转。没有引用论文模型跑分，也没有把四题当成真实独立同分布采样。 |
| [Hamel Husain 与 Shreya Shankar · Why is error analysis so important?](https://hamel.dev/blog/posts/evals-faq/why-is-error-analysis-so-important-in-llm-evals-and-how-is-it-performed.html) | 第 1–3 步。先读具体交互，写出偏差，再归类和计数，最后决定哪些检查值得自动化。 | 对照日志中“跑过的样例”和“漏掉的场景”，教开发者写第一张失败记录。片中几条是起步示意，不代替系统抽样。 |
| [Kundel 与 Chua · Testing Agent Skills Systematically with Evals](https://developers.openai.com/blog/eval-skills) | 第 1 步和 Negative control。相近需求可能要求相反动作，需要专门测“不该触发”的一面。 | 把原文的项目脚手架反例换成排序应当发生和不该发生的两个任务。 |

## 实验能证明什么

[实验代码](scenes/data.py) 使用 Python 标准库，对四个任务的预设候选逐一执行三项检查。补丁是预写的函数实现，重复出现是有意设计的。测试次数、输出和汇总由代码产生。绿勾仅代表这组断言通过。未运行在线模型，也没有从运行结果倒推真实模型的能力。

| 预设组 | 去重保序 | 移除空白项 | 截取前两项 | 两两分组 | 总通过 | 至少一次 | 三次全过 |
|---|---|---|---|---|---|---|---|
| 甲 | 2 | 2 | 1 | 1 | 6/12 | 4/4 | 0/4 |
| 乙 | 3 | 3 | 0 | 0 | 6/12 | 2/4 | 2/4 |

每行任务有三次尝试。先按任务做 any 或 all，再对四题等权平均。这里 n = k = 3，只能解释这批记录。实际 pass@3 不能保证选择器识别出正确解。pass^3 高也可能掩盖某类任务一直失败。单次请求要看单次通过表现及其不确定性。真实上线判断还要考虑任务分布、验证成本、延迟和高代价错误。

## 从演示换到实测

1. 固定仓库提交、依赖、权限和预算。把验收测试保存在工作目录外，区分任务失败和环境故障。
2. 让实际部署的模型、指令和工具在干净副本中执行。每次保存任务标识、版本、工具调用、最终差异和独立测试结果。
3. 先让一份正确解和几份代表性的错解过评分器。只在行为要求必须时限制实现路径。主观质量可另写量表，用人工样例核对自动判分。
4. 分任务分析并复查失败轨迹。发现失败类型后再加回归题，调试题和验收题分开。同条件比较前后版本，保留不确定性。

