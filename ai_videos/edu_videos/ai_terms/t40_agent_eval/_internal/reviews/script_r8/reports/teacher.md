---
worker_id: teach303
stage: 2
role: validator
status: complete
work_unit_id: t40_agent_eval_script_r8
blockers: []
confidence: high
level: teacher
---

# 好老师复核 · 第八轮

通过，无必改。按熟悉接口与测试的工程师审读两版 24 句。讲稿指纹 AFDA1CF3941B。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l11 | 双语 | 建议 | 两种误判的比较可更直白。 | 一份测试漏了顺序，另一份多管了函数名。回到标签题，咱们拿两份补丁试试打分程序。 / One test missed a requirement. The other invented one. Let’s try two patches on our tag grader. |
| l22–l23 | 双语 | 建议 | 相反请求可能查出多做或漏做。沿用同一输入，能让验收规则更具体。 | 再加一道相反的，看它该排时排不排。都给 B、A、B。去重保序要 B、A，去重再按字母排要 A、B。 / Try the opposite request too. Give both tasks B, A, B. You want B, A to preserve order and A, B to sort after deduplication. |

## 最重要的 3 条

1. l01–l04、l12–l17 成绩单留。模拟身份前置，每格对应一次尝试。总数相同掩盖按题分布，按题、按次及上线推断的边界均讲清。g3 与 q1、q2 有支撑。
2. l05–l11 绿勾和导入失败均留。一个放过错解，一个拦住合法解，l08 显式反问衔接。l11 用两种补丁检验评分器，支撑 g2 和 q3。
3. l17–l23 轨迹与相反请求留。l19 已明确假设，l20 未承诺改指令必然有效。结合 l05、l07 的输入输出可完成 g1，从错误归类到重置环境、独立验收。q4 是跨场景迁移题。

## 做得好的、别改掉的

- l03、l04、l18 先讲动作再给名字，术语一致。实际出字时序未审。
- l24 已保留“至少一份”，反问能让听众继续考虑谁来识别可用补丁。
- 代码实例直接比较，不需另加类比。未发现其他新误解，真人学习效果尚未测。
