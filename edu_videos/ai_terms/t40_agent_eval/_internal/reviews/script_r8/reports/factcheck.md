---
worker_id: teach303
stage: 2
role: validator
status: complete
work_unit_id: t40_agent_eval_script_r8
blockers: []
confidence: high
level: factcheck
---

# 事实复核 · 第八轮

通过，无必改。逐句核对双语讲稿 AFDA1CF3941B。实验代码、研究稿、七条来源登记均与上轮核验后的版本相同。复用同次审稿中已打开的六篇原文，重新执行 experiment()。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l18 | 双语 | 建议 | 目前只列动作。加上工具返回和最终答复，更能说明轨迹如何帮助诊断。 | 把每步操作、工具返回的结果和助手最后的答复按顺序记下来，就是执行轨迹。 / A trace records the run in order, including tool calls, their results and the agent’s final reply. |

## 最重要的 3 条

1. sim、pass　l01、l06、l12、l19 已区分预写补丁、实际测试和假设动作。甲逐题过 2、2、1、1 次，乙过 3、3、0、0 次。l13–l16 各组等概率抽取一个记录，均为 6/12。按题至少一次为 4/4 对 2/4，全过为 0/4 对 2/4。与 [τ-bench 第 3 节](https://arxiv.org/html/2406.12045v1)的两种计分规则相符。l24 允许多份过关，已解决。
2. system、pylint　l03–l04、l17–l20 与 [Anthropic](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)的任务、隔离与轨迹说明相容。l09–l10 的 [Pylint 4551](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/) 确实按题面未规定的名字导入函数，译意准确。
3. errors、control、holdout　l21–l23 分别对应[失败归类](https://hamel.dev/blog/posts/evals-faq/why-is-error-analysis-so-important-in-llm-evals-and-how-is-it-performed.html)、[相邻需求对照](https://developers.openai.com/blog/eval-skills)及[持续评测与留出集](https://developers.openai.com/api/docs/guides/evaluation-best-practices)。holdout 摘录准确。发布前启用留出题为本片建议。

## 做得好的、别改掉的

- l14 给出筛选前提，l16 的随机抽取限定在已记录的十二次内，l17 排除上线外推。
- l20 把新指令留作待测假设，未作因果承诺。无遗漏的外部事实或数据。
- 仅核对讲稿与实验表意，未检查渲染画面。
