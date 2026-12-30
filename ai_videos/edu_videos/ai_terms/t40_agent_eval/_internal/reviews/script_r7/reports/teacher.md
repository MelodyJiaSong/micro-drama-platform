---
worker_id: teach303
stage: 2
role: validator
status: complete
level: teacher
work_unit_id: t40_agent_eval_script_r7
blockers: ["l24 把至少一份说成只有一份"]
confidence: high
---

# 好老师审稿 · 第七轮

按熟悉接口和测试、未必接触过 AI 的工程师审读。结论为修改后使用。最有价值的学习动作是把同一张表读三遍，每遍先说用户能做什么，再决定数题还是数次。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l01 | 双语 | 建议 | “成绩单”把补丁映射成答卷、通过次数映射成得分。模拟身份到 l12 才揭晓，容易让人先记成两款产品的对比。 | 你得给团队选个编程助手。先看两张模拟成绩单，每边十二次，都过了六次。 / You’re picking a coding assistant. Here are two mock scorecards. Both show six passes in twelve attempts. |
| l03 | 双语 | 建议 | 列出三种工具还欠一句说明谁决定下一步。后面 l04 紧跟评测定义，前句宜用熟悉的调试动作。 | 测试一报错，它会自己去查代码，决定改哪儿，再跑一次。这就是个编程智能体。 / When a test fails, this assistant can inspect the code, decide what to change and try again. That’s a coding agent. |
| l11 | 双语 | 建议 | 从 Pylint 回到标签略快。把两种判错先并排说清，有助于工程师把办法迁移到自己的测试。 | 一个漏了顺序，一个多管了函数名。回到去重题，我用两份补丁试试这套测试。换种写法也能保序的得过，擅自排序的得拦住。 / One test missed a requirement. The other invented one. Back to our tags. Can our grader accept a different valid fix and reject the one that sorts? |
| l13 | 双语 | 建议 | 画面行列的计分单位应在口播也能听清。每个候选又要过三条检查，很容易跟三次尝试混起来。 | 每行一道题，三格是三份补丁。每份得过完这道题的所有测试，才打一个勾。甲每行都有勾，乙有两行空着。 / Each row is one task. Each box is one patch. It gets a check only if it passes every test for that task. A has a check in every row. B has two empty rows. |
| l16 | 双语 | 建议 | 从按题计回按次计，补一句换分母的原因。 | 三次里至少过一次，或三次全过，刚才都是按题算。用户只能试一次呢？那就按次看，这批记录两边都是十二次过六次。四道模拟题还不够决定谁上线。 / So far we’ve counted tasks. If a user gets one shot, count individual attempts. Both passed six out of twelve here. Four mock tasks can’t settle a release decision. |
| l19 | 双语 | 建议 | 从实际评测方法切回假想轨迹，要指出哪些步骤是设想。 | 回到那份模拟补丁。假设助手只试了 A、B、A，过了。咱们再试 B、A、B，就没过。你会先改哪儿？ / Back to the mock patch. Suppose the agent tried only A, B, A. That passed. Our B, A, B check failed. What would you change first? |
| l22–l23 | 双语 | 建议 | 当前故障就是多做了排序，相反需求能查出的是漏排。把两种请求都写成可照抄的断言，避免把“不能排”理解为禁止内部算法。 | 拿同一串 B、A、B 出两道题。去重保序，应该得到 B、A。去重后按字母排，应该得到 A、B。每次改完都跑这两题，另留几道新题到上线前再测。 / Start with B, A, B both times. Remove repeats and preserve order? Expect B, A. Remove repeats and sort? Expect A, B. Run both on every change. Keep a few fresh tasks for the final check before release. |
| l24 | 双语 | 必改 | “剩下那两次”暗示每题恰好只有一份能用。甲第一、二题各有两份过关，直接与 q1 的目标冲突。“总能”还暗示对将来有保证。 | 下次听到“这批题，每题三份里至少有一份过关”，就问一句，谁替用户挑出能用的那份？ / “Every task had at least one passing patch out of three.” Great. Who picks a working one for the user? |

## 最重要的 3 条

1. 保留结尾的追问，去掉固定淘汰两份的前提。
2. 每格一份补丁，先按题数，再按次算。用同一组 B、A、B 示范如何把用户要求落成断言。
3. 区分预设实现、实际运行的测试和假想中的智能体动作。

## 做得好的、别改掉的

1. l05–l08 留。绿勾只表示该用例通过。只换输入顺序即可推翻“绿了就合并”，听众能自己心算。
2. l09–l10 留。题面没要求函数名，测试却导入它。与前例形成漏查和多查的比较，驳倒“测试失败一定是助手错”。工程师无需额外生活类比。
3. l14–l15 留。可靠筛选和反复执行两种用途改变排名，l20 又让观众把修改当成待验证的假设。

## 其余核对

- 成绩单类比改后留。分数相同会遮住失败分布，l13–l16 展开行列并限制上线推论。排序补丁、真实导入失败、两种相反请求都是工程实例，均可直接落回验收条件。无跨领域类比或泛化成学习理论的断言。
- g1 由 l05、l07、l17、l21–l23 分别支持需求、期望输出、干净起点和错误归类。g2 由 l11 的两种对照支持。g3 由 l02、l13–l16、l24 支持。q1–q3 可在正文找到依据，q4 邮箱属于迁移题，需自行把独立检查延伸到发送记录。真人学习效果尚未测。
- l03、l04 和 l18 先举动作再命名。s1 连续两句引入智能体和评测，可分拍。l23 的“回归测试”对该受众常见，替换稿改写成动作。未见实际画面，术语出现时序仅按文字判断。
- l01–l04 的选择悬念由 l12 回收，l17 切换到实测。l20 没有承诺改指令必然有效。l21 从失败记录入手是可执行的起点。未发现其余必须换掉的例子。
