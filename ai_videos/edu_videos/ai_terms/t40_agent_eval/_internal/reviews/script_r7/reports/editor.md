---
worker_id: edit303
stage: 2
role: validator
status: complete
level: script
work_unit_id: editor
blockers: ["l24 把至少一次说成恰好一次"]
confidence: high
---

# 第 7 轮讲稿精炼审查

审查对象为熟悉接口与测试、未必了解 AI 的开发者。仅用本轮 materials/lines.md 与 learning.json。结论为需修订。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l01 | 双语 | 记录 | 必需。选助手、各过六次，当场给出平手。 | 保留。 |
| l02 | 双语 | 建议 | 必需。选择反转是开场问题。英文前两句累计 55 词，第二种用法稍晚落地。 | 能从三份补丁里挑出能用的，我选甲。同一道题连跑三次都得过，我选乙。 / If I can reliably pick a good patch out of three, I’ll take A. Need three straight passes? I’ll take B. |
| l03 | 双语 | 建议 | 必需。反问和智能体定义都要留。「先看一份补丁」可删，l04 末尾已经引入样例。 | 怎么会反过来？这个助手能自己读代码、改文件、跑测试。这样的 AI 助手叫智能体。 / Why does the ranking flip? Our assistant can read code, edit files and run tests on its own. That makes it an AI agent. |
| l04 | 双语 | 记录 | 必需。先说任务、记录、验收，再命名。三个动作可各留一拍。 | 保留。 |
| l05 | 双语 | 记录 | 必需。顺序要求给后面的错例定标准。「任务很简单」可删，不影响题意。 | 给标签去重，保留第一次出现的顺序。输入是 A、B、A，应该留下 A、B。 / Remove duplicate tags. Keep them in the order they first appeared. For A, B, A, we want A, B. |
| l06 | 双语 | 记录 | 必需。绿勾后问能否合并，让开发者先作判断。 | 保留。 |
| l07 | 双语 | 记录 | 必需。反例直接揭开两种顺序刚巧相同的原因。 | 保留。 |
| l08 | 双语 | 记录 | 有帮助。用错解放行引出正确解被拒，转场带着新问题。 | 保留。 |
| l09 | 双语 | 记录 | 有帮助。给出真实问题的出处和要求。 | 保留。 |
| l10 | 双语 | 记录 | 必需。先交代未约定函数名，再解释导入失败。 | 保留。 |
| l11 | 双语 | 建议 | 必需。由画图突然回到标签，建议直接说出回到哪一题。 | 回到标签去重。我先拿两份补丁试试打分程序。换种写法也能保留顺序，应该过。偷偷排序的那份，得拦住。 / Back to the tags. I’d try two patches on the grader first. A different fix that preserves the order should pass. The one that sorts the tags should fail. |
| l12 | 双语 | 记录 | 必需。模拟补丁与实际运行测试的区别要留。末句呼应开场。 | 保留。 |
| l13 | 双语 | 记录 | 必需。先讲四行三次，再逐行读结果，适合分句出字幕。 | 保留。 |
| l14 | 双语 | 记录 | 必需。与 l13 数字相近，但增加可靠筛选这一使用条件和判决。 | 保留。 |
| l15 | 双语 | 记录 | 必需。相同记录改按全对统计，兑现反转。 | 保留。 |
| l16 | 双语 | 建议 | 必需。相邻两段刚演完两种算法，概括可以短说，单试与上线限制另起字幕。「论文里常说」可删，不影响计算。 | 一种看三次里至少对一次，另一种看三次全对。只能试一次呢？这批记录里，两边都只过了一半。四道模拟题，可不够决定谁能上线。 / At least once or all three times. What if users get just one try? Both passed half the time in these runs. Four simulated tasks can’t tell us which agent to ship. |
| l17 | 双语 | 记录 | 必需。明确谁写补丁，并讲清重置代码的理由。 | 保留。 |
| l18 | 双语 | 记录 | 必需。用读、改、测三个熟悉的动作解释轨迹。 | 保留。 |
| l19 | 双语 | 记录 | 有帮助。重访排序补丁用来定位改动，和前面讲漏测用途不同。 | 保留。 |
| l20 | 双语 | 记录 | 必需。提出只改一项指令的对照实验，保留未经测试的不确定性。 | 保留。 |
| l21 | 双语 | 记录 | 必需。失败记录、脱敏、预期与实际结果各有用途。 | 保留。 |
| l22 | 双语 | 记录 | 必需。每句一个动作，给下一句配对任务做准备。 | 保留。 |
| l23 | 双语 | 建议 | 必需。配对示例之后，回归与留题是两个新动作，中文末句宜拆。 | 用户要求排序，就排。只要求去重、保留原顺序，就别排。每次改动都重跑这两题。再留几道新题，等上线前再测。 / If the user asks for sorted tags, sort them. If they ask you to preserve the original order, don’t sort. Run both tests on every change. Save a few new tasks for a final check before launch. |
| l24 | 双语 | 必改 | 片尾追问必需。「剩下那两次」暗示每题恰好只对一次。甲四题共对六次，又无全对题，其中两题各对两次。 | 下次有人说，三次里至少能做对一次。先问他，谁来替用户挑出能用的那份？ / Next time you hear, “It gets the task right at least once in three tries,” ask, “Who picks a good answer for the user?” |

开头按中文每秒 4 字、英文每分钟 145 词粗估。原稿 l01 与 l02 合计约 76 字、55 词，反差在 20 秒内开始，英文说完约 23 秒。到 l04 首句的白话定义约 143 字、102 词，约 36 秒、42 秒。英文停顿余量偏小，建议用 l02、l03 短版。仅据文字估算，实际秒数需在配音后核对。未见整条可删的台词或连续空转段落。

## 最重要的 3 条

1. l24 保留筛选追问，取消固定淘汰两份的暗示。
2. l02、l03 给英文开场和白话定义留停顿。
3. l11 直接点出从画图返回标签题。

## 做得好的、别改掉的

- l06 让工程师在看到反例前先决定是否合并。
- l11 让正确解和错解一起检验打分程序。
- l12、l17 明示模拟演示与实际评测边界。
