---
worker_id: teach303
stage: 2
role: validator
status: complete
work_unit_id: t40_agent_eval_papers
blockers: []
confidence: high
level: factcheck
---

# 事实核查 · 最终版

通过，无必改。核对双语 l01–l24，papers/lines.md 指纹 B03723F5F17C。claims.json、research.md 和实验代码与已核版本一致。沿用本次审稿已查的六篇原文，重新执行 experiment()。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l16 | 双语 | 记录 | “随便抽”按均匀随机理解成立。若强调计分单位，可直说分子和分母。 | 从每边的十二次里随机抽一次，过关的机会都一样，十二分之六。 / Pick an attempt at random from either set. Six out of twelve passed in each. |

## 最重要的 3 条

1. sim、pass　l02、l12–l16、l24 修订保持原口径。甲逐题通过 2、2、1、1 次，乙为 3、3、0、0 次。均为 6/12。按题计至少一次为 4/4 与 2/4，全部成功为 0/4 与 2/4。与 [τ-bench 第 3 节](https://arxiv.org/html/2406.12045v1)对应。抽取已有记录得到一半，未宣称线上成功率。
2. system、pylint　l03–l04、l17–l20 与 [Anthropic](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)的隔离、运行记录和验收原则一致。l09–l10 忠实概述 [OpenAI 的 Pylint 4551](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/)，测试导入题目未指定的函数名。
3. errors、control、holdout　l21–l23 对应[错误归类](https://hamel.dev/blog/posts/evals-faq/why-is-error-analysis-so-important-in-llm-evals-and-how-is-it-performed.html)、[反向对照](https://developers.openai.com/blog/eval-skills)和[持续评估及留出集](https://developers.openai.com/api/docs/guides/evaluation-best-practices)。排序和发布前验收是教学建议。无新增未登记的外部事实。

## 做得好的、别改掉的

- l06、l12、l19 分清假设动作、模拟补丁与实际运行的 Python 检查。
- l20 承认效果仍待验证，l24 没有把至少一次说成恰好一次。
- 复核范围为台词、实验及来源，未审渲染画面。