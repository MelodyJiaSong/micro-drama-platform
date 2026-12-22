# 好老师独立审稿报告（script 第 1 轮）

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l07 | zh | 必改 | “老师给学习材料”会把老师误说成训练数据的提供者；后文 l20–l24 实际是给定同一批图片，老师额外提供软答案。中英文此处也不一致。 | 改为：“老师对这些图给出答案，学生学完后独立工作，不用再带老师。”英文原句可保留。 |
| l16–l17 | 双语 | 必改 | 单张图上 2 与 1 的分数接近，只能说明老师对这张图的判断，不能由此推出一般的“2 和 1 长得很像”，更不能让学生记住“以后遇到像 1 的 2”这一固定规律。原句把样本级不确定性说成了类别级视觉相似性。 | 中文替换为：“它还多说了一层：对这张图，老师觉得二和一很难区分。学生学的是这张图上各个选项的相对把握，而不只是‘选二’；不能反过来记成‘所有二都像一’。”<br>English: “It adds something about this image: the teacher finds two and one hard to tell apart here. The student learns the relative scores across the options, not just ‘choose two’—not a rule that every two looks like a one.” |
| s1–s4（在 l18 后补） | 双语 | 必改 | “老师—学生”类比只做了角色命名，没有完整显式对应，也没说类比在哪里失效；观众可能把模型当成真会讲课、真正理解内容的人。l36 的“老师也会错”只覆盖一个边界，不够。 | 在 l18 后增写：“这个‘师生’比方只对应一件事：老师产出整排判断，学生根据它训练；老师并没有人的教学意图，学生也不是像人一样听懂。”<br>Add: “The teacher–student comparison is only about producing and learning from answer scores. The model has no intention to teach, and the student does not understand like a person.” |
| l33–l34 | 双语 | 建议 | “温度”先报名字再讲作用，不符合先画面后名字；这个名字也可能被直感理解成真实热量。 | 中文替换为：“有些方法会把整排概率调得更平，让第二名、第三名更容易被看见；这个设置叫‘温度’，不是真的加热。训练结束后，学生按正常设置工作。”<br>English: “Some methods spread out the whole row of confidence scores, making the runner-up answers easier to see. This setting is called ‘temperature’—it has nothing to do with heat. After training, the student uses the normal setting.” |
| l37 | en | 建议 | 中文明确说出“没效果，甚至 worse than 标签训练”，英文只有含糊的 “Things can still go wrong”，英语观众对第二项限制得到的支撑较弱。 | Replace with: “With a weak teacher, a student that’s too small, or poorly chosen settings, distillation may fail to help—or even do worse than training with labels alone.” |
| s5、l41 | 双语 | 建议 | 现实案例段连续出现 DistilBERT、BERT、GLUE，随后又引入“量化”，超过一段一个新术语，普通观众要同时追踪多个名字。案例名和老师名可保留，测试名不是理解目标所必需。 | l41 中文改为：“在那组语言理解测试里，它的整体成绩相当于 BERT 的百分之九十七。”英文改为：“On a suite of language-understanding tests, it retained ninety-seven percent of BERT’s overall performance.”并将 l43–l44 另起“别和量化混淆”小段，与案例段分开。 |
| l43 | 双语 | 必改 | “量化改数字怎么存”把量化缩窄成存储格式变化，可能制造新误解；量化更核心的是降低数值精度，也会影响计算，而非只改变文件怎么存。 | 中文替换为：“量化把数字改用更低精度表示，蒸馏则换一个小模型重新训练；两者不是一回事，还能一起用。”<br>English: “Quantization represents numbers with lower precision; distillation trains a smaller model. They’re different, and you can use both together.” |
| 全片（在 l42 后补） | 双语 | 建议 | 有手写数字实验与 DistilBERT 两个不同例子，但只是先后出现，没有显式比较。s3 的两个学生是同一例子的对照条件，不能替代“两个不同例子并比较”。 | 在 l42 后增写：“把两个例子放在一起看：手写数字实验控制其他条件，帮我们看软答案带来的差别；DistilBERT 展示真实语言模型怎样用蒸馏变小、变快。一个看机制，一个看应用，但都不代表蒸馏在任何任务上都有效。”<br>Add: “Compare the two examples: the digit experiment controls the other conditions so we can examine the difference with soft answers, while DistilBERT shows distillation making a real language model smaller and faster. One illuminates the mechanism, the other an application; neither proves that distillation helps on every task.” |

## 必查项核验（含没有问题的项目）

1. **例子与类比逐点映射及处置**
   - **师生类比：改。** 大模型→老师、小模型→学生、输出整排判断→给答案、小模型重新训练→学习，能够对应核心流程；失效点是模型没有人的教学意图或人的理解方式，原稿未点破，见 s1–s4 行。
   - **手写数字软答案：改。** 硬标签“是 2”→唯一答案；56%/44% 等→各选项的学习信号；剩余类别的小分数→非获胜选项也携带信息。l18 正确限定为老师判断而非客观事实概率；但 l16–l17 把单图判断外推成一般相似性，需按上行修改，不建议删例。
   - **两个学生的手写数字实验：留。** 相同初始状态、结构、步数与图片（l23），唯一教学差别是是否加入软答案（l24）；验证集挑设置、测试集只作最终考试（l21、l25），结果只用两题差异作有限结论（l30）。这是清楚的条件对照，不是另一个独立例子。
   - **DistilBERT 现实案例：留。** BERT→老师、DistilBERT→学生；参数与速度对应部署收益，97% 对应性能保留，l42 又明确它不是每个任务的准确率，映射清楚。问题是未与数字例比较，而非案例本身牵强。
   - **量化对照：改。** “重新训练小模型”与“降低数值精度”的对比有价值，但原句把后者误缩成存储问题，见 l43 行。无需换新例。
2. **类比回指与失效边界：**软答案能回指到硬标签之外的学习信号（l15、l32）；师生类比的失效边界缺失，已列必改。未发现“学习即压缩”之类过度引申。
3. **两个不同例子并比较：**例子确实有两个，但比较缺失，已列建议；不能把 s3 的两个学生算作两个不同例子。
4. **认知提升与为什么：**不是只背定义。l10–l18、l32 建立“不要只问谁赢，还要看整排选项的相对把握”这一心智模型；l36–l37 又提供“老师是否可靠、学生容量是否够”的判断方法。为什么软答案多一层信号已有具体支撑。
5. **误解：**至少四个误解被点名并驳斥：不是剪参数或压文件（l08–l09）、置信度不是客观事实概率（l18）、不保证永远更好（l30）、可能继承老师错误（l36）。可能新制造的误解主要是 l07、l16–l17、l43，均已列。
6. **启发：**l47 的“老师教得对不对、学生接不接得住”能让观众继续用两个维度判断新案例，且与 l36–l37 呼应；无需再强加感悟式结尾。
7. **术语与学习目标：**知识蒸馏先有问题情境再命名（l03–l04），软答案先有数字再命名（l12–l15），顺序好；温度顺序及 s5 名称密度已列。实际画面是否先于名字，单凭文稿无法核验，成片需另核。
8. **learning.json 支撑：**g1 由 l06、l15 清楚支撑；g2 由 l13–l17、l32 支撑，但相似性表述须按本报告修正；g3 的目的由 l01–l04、l31、l44 支撑，现实案例由 l38–l42 支撑，两个限制由 l36–l37 及 l44 支撑。quiz 的两个正确考点分别对应 l16–l18 与 l36，explain_back 也有 l45–l47 的总结支撑。

## 最重要的 3 条

1. **l16–l17：**把一张图的软答案外推成“2 和 1 一般很像”，会把软目标的核心信号教歪。
2. **s1–s4：**师生类比没有明确失效边界，容易把模型输出拟人化成真正讲课与理解。
3. **l07：**中文“老师给学习材料”误指老师提供训练数据，并与后文及英文不一致。

## 做得好的、别改掉的

1. **l12–l18 的具体数字与 l18 的纠偏：**让“软答案多什么”真正可见，同时明确置信度不是事实概率。
2. **l20–l30 的实验克制：**控制条件、验证/测试分工和“两题不能证明永远更好”都应完整保留。
3. **l36–l37、l42、l47 的边界意识：**既说老师错误和学生容量，又限定 97% 的含义，结尾留下可复用的判断视角。
