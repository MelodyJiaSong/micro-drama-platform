---
worker_id: teach303
stage: 2
role: validator
status: complete
work_unit_id: t40_agent_eval_papers
blockers: []
confidence: high
level: teacher
---

# 好老师复核 · 最终版

通过，无必改。双语台词 l01–l24，papers/lines.md 指纹 B03723F5F17C。按懂测试、未必熟悉 AI 的工程师审读。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l22–l23 | 双语 | 建议 | 原来的错误是多排了一次，反过来的要求还能查漏排。用同一输入可把两面讲透。 | 同样给 B、A、B。要求去重保序，就得返回 B、A。改成去重再按字母排，就得返回 A、B。 / Try B, A, B twice. Keep the first occurrence of each tag in order and you should get B, A. Ask for unique tags in alphabetical order and you should get A, B. |

## 最重要的 3 条

1. l01–l04、l12–l17 成绩单留。新 l02、l14 说清选出好补丁的条件。l15–l16 从按题转为按次，l17 点明模拟不支持上线推论。g3、q1、q2 有依据。
2. l05–l11 两个反例留。l08 明说错解也能过，再追问合法解能否被错判。l11 现已回到去重题，正反对照自然衔接。g2、q3 有依据。
3. l17–l23 模拟轨迹和相反请求留。g1 的可重跑环境、失败记录和验收条件分别见 l17、l21–l22、l05–l07 及 l23。q4 邮箱属于迁移题。

## 做得好的、别改掉的

- l03、l04、l18 从动作到术语，叫法稳定。未核实际出字时序。
- l19–l20 标明假设并邀请验证，避免把一次观察当原因。
- l24 既允许多次过关，又追问由谁筛选。没有额外类比负担，真人学习效果尚未测。