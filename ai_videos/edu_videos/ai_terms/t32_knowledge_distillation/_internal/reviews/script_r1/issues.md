# 审稿汇总：script_r1

必改 12 · 存疑 0 · 建议 40 · 记录 109；「多人」= 两个以上角色指到同一句。处理结论写在最后一列（改 / 不改＋理由）。

| 句号 | 语言 | 级别 | 角色 | 多人 | 问题 | 建议改法 | 处理 |
|---|---|---|---|---|---|---|---|
| s1 | 双语 | 必改 | teacher |  | “老师—学生”类比只做了角色命名，没有完整显式对应，也没说类比在哪里失效；观众可能把模型当成真会讲课、真正理解内容的人。l36 的“老师也会错”只覆盖一个边界，不够。 | 在 l18 后增写：“这个‘师生’比方只对应一件事：老师产出整排判断，学生根据它训练；老师并没有人的教学意图，学生也不是像人一样听懂。”<br>Add: “The teacher–student comparison is only about producing and learning from answer scores. The model has no intention to teach, and the student does not understand like a person.” | 见 resolutions.md |
| l01 | 双语 | 记录 | editor | ★ | 必需；首句即给出“判断准但使用贵”的具体反差，无铺垫问题。 | 保留原文。 | 见 resolutions.md |
| l01 | zh | 记录 | native_zh | ★ | 自然；“可每次用起来”是顺口的口语转折，长短合适。 | 保留原句。 | 见 resolutions.md |
| l01 | en | 记录 | native_en | ★ | 自然、简洁，对比清楚，一口气容易说完。 | 无需改写。 | 见 resolutions.md |
| l02 | zh | 建议 | native_zh | ★ | 有点怪；“轻便”常用来形容实物，“可懂得少”又省得过多，像逐字压缩出来的讲解词。 | 另一个小模型更轻巧，能在手机上运行，可懂得没那么多。 | 见 resolutions.md |
| l02 | 双语 | 记录 | editor | ★ | 必需；与 l01 形成大小模型的对照，信息短而清楚。 | 保留原文。 | 见 resolutions.md |
| l02 | en | 记录 | native_en | ★ | 自然；「fit on phones」和「know as much」都是容易听懂的生活化表达。 | 无需改写。 | 见 resolutions.md |
| l03 | 双语 | 记录 | editor | ★ | 必需；直接提出核心问题，并同时给出通俗做法。 | 保留原文。 | 见 resolutions.md |
| l03 | zh | 记录 | native_zh | ★ | 自然；问句直接，两个“模型”之间的关系清楚，一口气能念完。 | 保留原句。 | 见 resolutions.md |
| l03 | en | 记录 | native_en | ★ | 自然；设问顺畅，「instead of shrinking」与上一句衔接明确。 | 无需改写。 | 见 resolutions.md |
| l04 | 双语 | 记录 | editor | ★ | 必需；紧接 l03 命名概念，开头定义完整，不是目录。 | 保留原文。 | 见 resolutions.md |
| l04 | zh | 记录 | native_zh | ★ | 自然；先回答再点术语，符合日常讲解顺序。 | 保留原句。 | 见 resolutions.md |
| l04 | en | 记录 | native_en | ★ | 自然，短句有节奏，术语出现的位置合适。 | 无需改写。 | 见 resolutions.md |
| s5 | 双语 | 建议 | teacher |  | 现实案例段连续出现 DistilBERT、BERT、GLUE，随后又引入“量化”，超过一段一个新术语，普通观众要同时追踪多个名字。案例名和老师名可保留，测试名不是理解目标所必需。 | l41 中文改为：“在那组语言理解测试里，它的整体成绩相当于 BERT 的百分之九十七。”英文改为：“On a suite of language-understanding tests, it retained ninety-seven percent of BERT’s overall performance.”并将 l43–l44 另起“别和量化混淆”小段，与案例段分开。 | 见 resolutions.md |
| l05 | 双语 | 记录 | editor | ★ | 有帮助；把观众注意力引向“老师怎么给答案”，为软答案蓄势。 | 保留原文。 | 见 resolutions.md |
| l05 | zh | 记录 | native_zh | ★ | 自然；短句收束有停顿感，“老师”承接清楚。 | 保留原句。 | 见 resolutions.md |
| l05 | en | 记录 | native_en | ★ | 自然；「how the teacher gives its answers」能明确引出下文。 | 无需改写。 | 见 resolutions.md |
| l06 | 双语 | 记录 | editor | ★ | 必需；老师、学生两个角色定义成对出现，结构对称，不属于难懂的概念堆叠。 | 保留原文。 | 见 resolutions.md |
| l06 | zh | 记录 | native_zh | ★ | 自然；定义虽密，但两个分句对仗，听起来不费力。 | 保留原句。 | 见 resolutions.md |
| l06 | en | 记录 | native_en | ★ | 自然；冒号后的解释适合口播，「the smaller one we're training」指代清楚。 | 无需改写。 | 见 resolutions.md |
| l07 | zh | 必改 | teacher | ★ | “老师给学习材料”会把老师误说成训练数据的提供者；后文 l20–l24 实际是给定同一批图片，老师额外提供软答案。中英文此处也不一致。 | 改为：“老师对这些图给出答案，学生学完后独立工作，不用再带老师。”英文原句可保留。 | 见 resolutions.md |
| l07 | zh | 必改 | bilingual | ★ | 中文说“老师给学习材料”，英文明确说“老师给出可供学习的答案”。前者会把教师提供的数据、材料与教师输出的答案混在一起，弱化了本片解释软答案的核心机制。 | 老师给出可供学习的答案，学生学完独立工作，不用再带老师。 | 见 resolutions.md |
| l07 | 双语 | 建议 | factcheck | ★ | 中文“老师给学习材料”容易让新观众误以为训练数据由老师生成或提供；英文明确是 answers，两种语言的信息不一致。知识蒸馏中关键是老师提供软目标等监督信号，而不是负责供给训练集。 | 中文“老师给出答案示范，学生学完后独立工作，不用再带老师。”英文“The teacher provides answers to learn from. Once trained, the student works on its own.” | 见 resolutions.md |
| l07 | zh | 建议 | native_zh | ★ | 有点怪；“不用再带老师”容易让人先想到随身带着老师，不是母语者最顺的技术讲解说法。 | 老师提供学习材料，学生学完后就能独立工作，不必再让老师参与。 | 见 resolutions.md |
| l07 | en | 建议 | native_en | ★ | 略生硬：「The teacher gives answers to learn from」像省略过的讲义句，没有明说谁来 learn；连续两句也稍电报式。 | The teacher provides answers for the student to learn from. After training, the student works on its own. | 见 resolutions.md |
| l07 | 双语 | 记录 | editor | ★ | 必需；交代训练后学生独立工作，服务“降低以后使用成本”的目标。 | 保留原文。 | 见 resolutions.md |
| l08 | en | 建议 | native_en | ★ | 略生硬：「chopping off weights」有画面感，但普通观众未必知道 weights 是模型的什么部分；「squeezing the teacher's file」也略带直译感。 | So distillation isn't about cutting away parts of the big model or simply making the teacher's file smaller. | 见 resolutions.md |
| l08 | 双语 | 记录 | editor | ★ | 有帮助；排除删参数、压文件的误解，与 learning.json 的误解清单一致。 | 保留原文。 | 见 resolutions.md |
| l08 | zh | 记录 | native_zh | ★ | 自然；两个“不是”节奏整齐，“压一压”也有口语感。 | 保留原句。 | 见 resolutions.md |
| l09 | en | 建议 | native_en | ★ | 基本自然，但「judge like its teacher」不如「make judgments like」地道，原句稍像逐字翻译。 | We retrain the student to make judgments like its teacher. | 见 resolutions.md |
| l09 | 双语 | 记录 | editor | ★ | 必需；虽再说“重新训练”，但新增目标是“判断接近老师”，不与 l06 同义重复。 | 保留原文。 | 见 resolutions.md |
| l09 | zh | 记录 | native_zh | ★ | 自然；主语、对象都清楚，句子长度适合配音。 | 保留原句。 | 见 resolutions.md |
| l10 | 双语 | 建议 | factcheck | ★ | “硬标签提供的信息比软答案少”是实质性机制事实，原论文与 DistilBERT 第 2 节能支持，但 l10 没有登记进任何 claim；目前 `kd_definition` 到 l09 为止，`soft_example` 从 l12 才开始，形成登记空档。 | 口播可保留；将 l10 加入软目标机制对应的 claim，并引用“软目标比 one-hot 标签提供更丰富训练信号”的原文依据。若同时想让中文口径更精确，可改为“只看标准答案，学生拿到的信息比看老师的软答案少。”英文可改为“A hard label gives the student less information than the teacher's soft answer.” | 见 resolutions.md |
| l10 | 双语 | 记录 | editor | ★ | 必需；明确只看标准答案的信息不足，自然引出下一段。 | 保留原文。 | 见 resolutions.md |
| l10 | zh | 记录 | native_zh | ★ | 自然；先问再答，口语推进顺畅。 | 保留原句。 | 见 resolutions.md |
| l10 | en | 记录 | native_en | ★ | 自然；设问和短句节奏好。「hard label」虽是术语，但紧接实例解释。 | 无需改写。 | 见 resolutions.md |
| l11 | 双语 | 建议 | editor | ★ | 可删；“这一点，用例子就能看清”是通用过渡，l10 后直接进入 l12 的“假设这张图”同样顺畅，删去不影响理解。 | 中英整句删除。 | 见 resolutions.md |
| l11 | zh | 建议 | native_zh | ★ | 有点怪；“这一点，用……就能看清”是书面倒装，“一个手写数字的例子”也略绕。 | 用手写数字举个例子，大家就明白了。 | 见 resolutions.md |
| l11 | en | 记录 | native_en | ★ | 自然；「that」明确承接前一句，实例过渡顺畅。 | 无需改写。 | 见 resolutions.md |
| l12 | 双语 | 记录 | editor | ★ | 必需；建立手写数字例子的已知答案。 | 保留原文。 | 见 resolutions.md |
| l12 | zh | 记录 | native_zh | ★ | 自然；简短直接，“这张图”有明确示例对象。 | 保留原句。 | 见 resolutions.md |
| l12 | en | 记录 | native_en | ★ | 自然；「this image」有明确的名词指向，不是悬空指代。 | 无需改写。 | 见 resolutions.md |
| l13 | 双语 | 记录 | editor | ★ | 必需；用一句大白话说明普通标签只给唯一答案。 | 保留原文。 | 见 resolutions.md |
| l13 | zh | 记录 | native_zh | ★ | 自然；“是二，其他都不是”像直接转述，容易听懂。 | 保留原句。 | 见 resolutions.md |
| l13 | en | 记录 | native_en | ★ | 自然；冒号可直接处理成口播停顿，句意清楚。 | 无需改写。 | 见 resolutions.md |
| l14 | 双语 | 必改 | factcheck | ★ | 示例所依据的分布在数学上不成立。`claims.json` 与 `research.md` 都写 2=55.7%、1=44.2%、3=2.1%、7=0.9%，合计 102.9%；这不是保留一位小数所能解释的误差。口播的“五成六＋四成四＋剩余一点点”也与登记的四项数值无法同时成立。 | 先重新导出该样本的 softmax 并修正登记数据。若保留后三项 44.2%、2.1%、0.9%，则 2 应为 52.8%，可直接改为：中文“可老师可能说：我大概有五成三的把握是二，四成四的把握是一，剩下约百分之三给三和七。”英文“But the teacher might give two about fifty-three percent, one forty-four percent, and three and seven the remaining three percent.” | 见 resolutions.md |
| l14 | 双语 | 建议 | editor | ★ | 必需；但一句话连续报出二、一、三、七及三组比例，配音和字幕偏拥挤，宜在“四成四”后断开。 | zh：可老师可能说：我有五成六的把握选二，四成四的把握选一。剩下的一点点，分给三和七。\nen：But the teacher might give two roughly fifty-six percent and one forty-four. Three and seven share the tiny remainder. | 见 resolutions.md |
| l14 | zh | 建议 | native_zh | ★ | 很怪；“有……把握是二”搭配生硬，三组数字挤在一句里，“剩下一点点给三和七”也像把概率当东西分，配音不易一口气说清。 | 可老师可能会说：我觉得它有百分之五十六的可能是二，百分之四十四的可能是一。剩下的一点点可能，是三或者七。 | 见 resolutions.md |
| l14 | en | 建议 | native_en | ★ | 明显生硬：连续三个「gets」像报账，多个数字挤在一口气里；「three and seven share the tiny remainder」抽象且听感不自然。 | But the teacher might say there's roughly a fifty-six percent chance it's a two, a forty-four percent chance it's a one, and only a very small chance it's a three or a seven. | 见 resolutions.md |
| l15 | 双语 | 记录 | editor | ★ | 必需；在数字例子后立即定义软答案，时机恰当。 | 保留原文。 | 见 resolutions.md |
| l15 | zh | 记录 | native_zh | ★ | 自然；“不只……还会……”递进清楚，“最可能是谁”是易懂的拟人说法。 | 保留原句。 | 见 resolutions.md |
| l15 | en | 记录 | native_en | ★ | 自然；「naming a winner」易懂，和前面的数字示例衔接好。 | 无需改写。 | 见 resolutions.md |
| l16 | 双语 | 必改 | teacher | ★ | 单张图上 2 与 1 的分数接近，只能说明老师对这张图的判断，不能由此推出一般的“2 和 1 长得很像”，更不能让学生记住“以后遇到像 1 的 2”这一固定规律。原句把样本级不确定性说成了类别级视觉相似性。 | 中文替换为：“它还多说了一层：对这张图，老师觉得二和一很难区分。学生学的是这张图上各个选项的相对把握，而不只是‘选二’；不能反过来记成‘所有二都像一’。”<br>English: “It adds something about this image: the teacher finds two and one hard to tell apart here. The student learns the relative scores across the options, not just ‘choose two’—not a rule that every two looks like a one.” | 见 resolutions.md |
| l16 | 双语 | 记录 | editor | ★ | 必需；把百分比进一步解释成“二和一很像”，是本例的核心学习信号。 | 保留原文。 | 见 resolutions.md |
| l16 | zh | 记录 | native_zh | ★ | 自然；短句，拟人表达贴合前面的例子。 | 保留原句。 | 见 resolutions.md |
| l16 | en | 记录 | native_en | ★ | 自然、简短；「It」承接 soft answer，听觉上明确。 | 无需改写。 | 见 resolutions.md |
| l17 | en | 建议 | native_en | ★ | 略绕口：句末连续出现「a two that's hard to tell apart from a one」，two / that's / that / one 使口播节奏拖沓。 | That extra clue can help the student the next time it sees a two that looks like a one. | 见 resolutions.md |
| l17 | 双语 | 记录 | editor | ★ | 有帮助；说明这层相似信息以后怎样帮助学生，不停留在抽象定义。 | 保留原文。 | 见 resolutions.md |
| l17 | zh | 记录 | native_zh | ★ | 自然；“长得像一的二”略有回环，但正是例子所需，放慢半拍即可顺口念出。 | 保留原句。 | 见 resolutions.md |
| l18 | zh | 必改 | native_zh | ★ | 很怪；“这张图只有五成六真的是二”不是自然口语，也没有把“老师的把握”和“图片本身”的区别说清楚，核心提醒容易被听糊涂。 | 注意，这些百分比只是老师自己的判断，不是说这张图只有五成六的可能“真的是二”。 | 见 resolutions.md |
| l18 | en | 建议 | native_en | ★ | 略生硬：「how much the image is really a two」不是自然的英语量度表达，只听音频时要多想一下才能明白。 | These percentages reflect the teacher's judgment; they don't mean the image is literally part two and part something else. | 见 resolutions.md |
| l18 | 双语 | 记录 | editor | ★ | 必需；防止把老师的置信度误当成客观事实概率，且表达通俗。 | 保留原文。 | 见 resolutions.md |
| l19 | 双语 | 记录 | editor | ★ | 有帮助；能标示从例子转入实验。不过前文是具体数字例子，称“比方 / analogy”略泛。 | zh：看完例子，我们真跑一次蒸馏。\nen：Now let's run an actual distillation experiment. | 见 resolutions.md |
| l19 | zh | 记录 | native_zh | ★ | 自然；“光听比方不够”有口语感，转入实验很顺。 | 保留原句。 | 见 resolutions.md |
| l19 | en | 记录 | native_en | ★ | 自然，转场直接；「analogy」略有讲课感，但前文确实是在类比。 | 无需改写。 | 见 resolutions.md |
| l20 | 双语 | 记录 | editor | ★ | 有帮助；数据总量和图片尺寸为实验提供必要背景，两个事实都短，不必再拆。 | 保留原文。 | 见 resolutions.md |
| l20 | zh | 记录 | native_zh | ★ | 自然；数字虽多，但信息分两层，按顿号稍停即可一口气念完。 | 保留原句。 | 见 resolutions.md |
| l20 | en | 记录 | native_en | ★ | 自然；数字可读作「one thousand seven hundred and ninety-seven」和「eight by eight pixels」，没有听觉歧义。 | 无需改写。 | 见 resolutions.md |
| l21 | 双语 | 建议 | editor | ★ | 有帮助；但一句连续列出三种用途和三组数字，口头接收负担较大，拆成两句更稳。 | zh：其中一千零七十八张用来训练，三百六十张用来挑设置。剩下三百五十九张留到最后考试。\nen：We'll use 1,078 digits for training and 360 to choose settings. The remaining 359 are kept for the final test. | 见 resolutions.md |
| l21 | zh | 记录 | native_zh | ★ | 自然；三项数量排列整齐，“留到最后考试”易懂，有讲解感但不生硬。 | 保留原句。 | 见 resolutions.md |
| l21 | en | 记录 | native_en | ★ | 自然且信息排列平衡；数字较多，但三个并列分句给 narrator 留了清楚的停顿点。 | 无需改写。 | 见 resolutions.md |
| l22 | 双语 | 记录 | editor | ★ | 必需；参数量对照直接支撑“小很多”的实验结论。英文已拆成两句，中文也便于口播。 | 保留原文。 | 见 resolutions.md |
| l22 | zh | 记录 | native_zh | ★ | 自然；老师和学生的数字对比明确，句尾收束利落。 | 保留原句。 | 见 resolutions.md |
| l22 | en | 记录 | native_en | ★ | 自然；第二句中的「That」明确指参数量之差，「ninety-three percent fewer」承接无误。 | 无需改写。 | 见 resolutions.md |
| l23 | en | 必改 | bilingual | ★ | 中文控制了“开始时的状态、模型结构和训练步数”，英文只保留初始状态、训练步数与图片，漏掉“模型结构相同”这一实验控制条件。 | Both students have the same initial state and architecture, and see the same images for the same number of training steps. | 见 resolutions.md |
| l23 | en | 建议 | native_en | ★ | 明显像直译：「start identically」不常用于描述两个模型的训练起点；「for the same training steps」少了 number of，听感不完整。 | Both students start from the same point and see the same images for the same number of training steps. | 见 resolutions.md |
| l23 | 双语 | 记录 | editor | ★ | 必需；说明对照实验控制了初始状态、结构、步数和图片，避免把差异乱归因。 | 保留原文。 | 见 resolutions.md |
| l23 | zh | 记录 | native_zh | ★ | 自然；并列项稍多，但都是常用词，最后一个“也一样”能自然收住。 | 保留原句。 | 见 resolutions.md |
| l24 | 双语 | 记录 | editor | ★ | 必需；清楚区分两个学生唯一的学习信号差别，英文短句尤其适合配音。 | 保留原文。 | 见 resolutions.md |
| l24 | zh | 记录 | native_zh | ★ | 自然；“一个……另一个……”对照清楚，没有指代问题。 | 保留原句。 | 见 resolutions.md |
| l24 | en | 记录 | native_en | ★ | 自然；重复的 hard labels 有助于听觉理解，对照明确。 | 无需改写。 | 见 resolutions.md |
| l25 | en | 必改 | native_en | ★ | 普通观众很可能听不懂「choose softness」和「the balance between targets」；句尾「never test images」是电报式省略，快听时还可能误连成 use test images。 | We use validation images—not test images—to tune the soft answers and decide how much weight to give them compared with the correct labels. We never use test images for those choices. | 见 resolutions.md |
| l25 | 双语 | 建议 | editor | ★ | 必需；调参和测试集隔离都要保留，但英文把两个设置、验证集、测试集禁调压进一句，概念密度偏高；中文也可再说得口语化。 | zh：这里要调两个设置：老师把其他选项说得多明显，两种答案在学习时各占多少。只用前面那三百六十张图来调，不动最后的测试题。\nen：We tune two things on the validation images: how soft the teacher's answers are, and how much weight to give each kind of answer. We never use the test images for tuning. | 见 resolutions.md |
| l25 | zh | 建议 | native_zh | ★ | 有点怪；两个设置的内部结构不平行，“只用……挑”“不拿测试题调”连续省宾语，像书面实验说明，口头听着发紧。 | 这里要调两个设置：一个是老师要把其他选项说得多明显，另一个是两种答案各占多大比重。只用前面那三百六十张图来调，不用最后的测试题。 | 见 resolutions.md |
| l26 | 双语 | 记录 | editor | ★ | 必需；老师成绩是后续比较基准，短句节奏好。 | 保留原文。 | 见 resolutions.md |
| l26 | zh | 记录 | native_zh | ★ | 自然；主语明确，短句适合作为实验结果的第一拍。 | 保留原句。 | 见 resolutions.md |
| l26 | en | 记录 | native_en | ★ | 自然、直白；「answers right」与前文测试语境一致。 | 无需改写。 | 见 resolutions.md |
| l27 | zh | 建议 | native_zh | ★ | 有点怪；紧接“老师答对”之后省略主语，“只看标准答案”会短暂悬着，不知是老师还是学生。 | 只学标准答案的学生，答对了三百四十六题。 | 见 resolutions.md |
| l27 | 双语 | 记录 | editor | ★ | 必需；给出只看标准答案的对照成绩。 | 保留原文。 | 见 resolutions.md |
| l27 | en | 记录 | native_en | ★ | 自然；承前省略 answers right 不会造成听觉歧义。 | 无需改写。 | 见 resolutions.md |
| l28 | zh | 建议 | native_zh | ★ | 有点怪；同样省略主语，“加上软答案”像口头实验记录，单独配音时不够完整。 | 同时学标准答案和软答案的学生，答对了三百四十八题。 | 见 resolutions.md |
| l28 | 双语 | 记录 | editor | ★ | 必需；给出加入软答案后的成绩，与 l27 对照紧凑。 | 保留原文。 | 见 resolutions.md |
| l28 | en | 记录 | native_en | ★ | 自然，与前两句形成清楚的排比。 | 无需改写。 | 见 resolutions.md |
| l29 | 双语 | 建议 | bilingual | ★ | 英文明确给出“只差约一个百分点”，中文仅说“很接近”，两版量化信息不一致；且英文的 Their 紧接两个学生，中文则容易被理解为三个模型整体接近。 | 中文：三个模型的准确率最多只差约一个百分点。<br>English: The three models' accuracies differ by at most about one percentage point. | 见 resolutions.md |
| l29 | 双语 | 记录 | editor | ★ | 有帮助；把连续三个数字收束成“接近”的判断，避免观众只记分数。 | 保留原文。 | 见 resolutions.md |
| l29 | zh | 记录 | native_zh | ★ | 自然；短句停顿恰当，承接三组结果。 | 保留原句。 | 见 resolutions.md |
| l29 | en | 记录 | native_en | ★ | 自然；「percentage point」用在这里恰当，听众容易理解。 | 无需改写。 | 见 resolutions.md |
| l30 | 双语 | 记录 | editor | ★ | 必需；主动限制两题提升的结论强度，不宣称蒸馏必然更好。 | 保留原文。 | 见 resolutions.md |
| l30 | zh | 记录 | native_zh | ★ | 自然；“只多两题”承接清楚，谨慎结论说得直接。 | 保留原句。 | 见 resolutions.md |
| l30 | en | 记录 | native_en | ★ | 自然且口语化；因果和保留态度都表达清楚，长句容易换气。 | 无需改写。 | 见 resolutions.md |
| l31 | zh | 建议 | native_zh | ★ | 有点怪；句首“但少……”缺主语，像摘掉了主语的实验总结，口播时略生硬。 | 但学生少了百分之九十三的参数，成绩仍然接近老师。 | 见 resolutions.md |
| l31 | 双语 | 记录 | editor | ★ | 必需；把实验落回“参数少很多、成绩接近老师”的核心目的。 | 保留原文。 | 见 resolutions.md |
| l31 | en | 记录 | native_en | ★ | 自然；比较对象可由上一段实验语境明确恢复。 | 无需改写。 | 见 resolutions.md |
| l32 | 双语 | 记录 | editor | ★ | 有帮助；虽回扣 l13、l16，但中间隔着完整实验，并非相邻段落同义重复，且能重新接通机制解释。 | 保留原文。 | 见 resolutions.md |
| l32 | zh | 记录 | native_zh | ★ | 自然；先问再答，“只说……还会……”对比顺畅，长度可控。 | 保留原句。 | 见 resolutions.md |
| l32 | en | 记录 | native_en | ★ | 自然；while 对照清楚，「points to / shows」搭配顺畅。 | 无需改写。 | 见 resolutions.md |
| l33 | 双语 | 建议 | teacher | ★ | “温度”先报名字再讲作用，不符合先画面后名字；这个名字也可能被直感理解成真实热量。 | 中文替换为：“有些方法会把整排概率调得更平，让第二名、第三名更容易被看见；这个设置叫‘温度’，不是真的加热。训练结束后，学生按正常设置工作。”<br>English: “Some methods spread out the whole row of confidence scores, making the runner-up answers easier to see. This setting is called ‘temperature’—it has nothing to do with heat. After training, the student uses the normal setting.” | 见 resolutions.md |
| l33 | zh | 建议 | native_zh | ★ | 有点怪；“整排概率”偏书面和界面化，“调得更平”对普通观众也不如“更接近”直观。 | 有些方法还会用一个叫“温度”的旋钮，把各项概率调得更接近。 | 见 resolutions.md |
| l33 | en | 建议 | bilingual | ★ | 中文用“有些方法”限定温度并非所有蒸馏方法都必然使用，英文直接介绍这个旋钮，保留语气略弱。 | Some methods also use a setting called temperature to spread those confidence scores out more evenly. | 见 resolutions.md |
| l33 | 双语 | 记录 | editor | ★ | 有帮助；只引入“温度”一个新术语，并用“旋钮”“调平”迅速解释。 | 保留原文。 | 见 resolutions.md |
| l33 | en | 记录 | native_en | ★ | 自然；先给 setting 的类别，再给术语 temperature，普通观众能跟上。 | 无需改写。 | 见 resolutions.md |
| l34 | zh | 建议 | native_zh | ★ | 有点怪；前一句的比喻自然，但“学生再回到正常温度工作”把学生和温度直接搭配，听起来像学生自己被调温。 | 温度越高，第二名、第三名越容易被看见。训练完，再把温度调回正常值，让学生开始工作。 | 见 resolutions.md |
| l34 | en | 建议 | native_en | ★ | 略生硬：「answers become easier to see」把抽象分数说成视觉可见，听感略像中文「显现出来」；两句的 temperature 重复也稍机械。 | Turn the temperature up, and the scores for the less likely answers become easier to distinguish. Once training is over, the student goes back to the normal setting. | 见 resolutions.md |
| l34 | 双语 | 记录 | editor | ★ | 必需（若保留温度解释）；已经拆成两句，先讲训练时作用，再讲训练后恢复，口播顺。 | 保留原文。 | 见 resolutions.md |
| l35 | 双语 | 记录 | editor | ★ | 有帮助；不是简单重复 l24，而是由本实验推广到“通常”的联合训练做法。 | 保留原文。 | 见 resolutions.md |
| l35 | zh | 记录 | native_zh | ★ | 自然；“不会丢掉……放在一起学”口语顺畅，省略的学生主语可由上下文直接补上。 | 保留原句。 | 见 resolutions.md |
| l35 | en | 记录 | native_en | ★ | 自然、简短，correct labels 与 soft answers 的对照清楚。 | 无需改写。 | 见 resolutions.md |
| l36 | 双语 | 记录 | editor | ★ | 必需；说明学生可能继承老师错误，是重要限制。 | 保留原文。 | 见 resolutions.md |
| l36 | zh | 记录 | native_zh | ★ | 自然；两个短分句把限制说得清楚，“跟着学错”很口语。 | 保留原句。 | 见 resolutions.md |
| l36 | en | 记录 | native_en | ★ | 自然、地道；inherit mistakes 是清楚的拟人表达。 | 无需改写。 | 见 resolutions.md |
| l37 | en | 必改 | bilingual | ★ | 中文明确说蒸馏可能“没效果，甚至比只学标准答案还差”，英文只笼统说 Things can still go wrong，漏掉无提升和更差两种后果，限制条件说明显著变轻。 | Distillation may have no effect, or even perform worse than learning from hard labels alone, if the teacher is weak, the student is too small, or the settings are poorly chosen. | 见 resolutions.md |
| l37 | en | 建议 | teacher | ★ | 中文明确说出“没效果，甚至 worse than 标签训练”，英文只有含糊的 “Things can still go wrong”，英语观众对第二项限制得到的支撑较弱。 | Replace with: “With a weak teacher, a student that’s too small, or poorly chosen settings, distillation may fail to help—or even do worse than training with labels alone.” | 见 resolutions.md |
| l37 | 双语 | 记录 | editor | ★ | 必需；补足学生规模、老师质量和设置三项失败条件，列举清楚，无需再拆。 | 保留原文。 | 见 resolutions.md |
| l37 | zh | 记录 | native_zh | ★ | 自然；三种原因排列顺口，后半句比较关系明确。 | 保留原句。 | 见 resolutions.md |
| l37 | en | 记录 | native_en | ★ | 自然；三项并列长度均衡，口播没有绕口问题。 | 无需改写。 | 见 resolutions.md |
| l38 | 双语 | 记录 | editor | ★ | 必需；一句进入 DistilBERT 现实案例，没有空洞过渡。 | 保留原文。 | 见 resolutions.md |
| l38 | zh | 记录 | native_zh | ★ | 自然；“这套想法”承接前文，例子出现及时，句子不拗口。 | 保留原句。 | 见 resolutions.md |
| l38 | en | 记录 | native_en | ★ | 自然、简洁；专有名词本身不妨碍理解，下一句马上解释。 | 无需改写。 | 见 resolutions.md |
| l39 | en | 必改 | native_en | ★ | 句尾「during initial training」的所指不清：像 DistilBERT 的初始训练，也像 BERT 的初始训练；「learned from ... and how ...」的结构也略像中式直译。 | In 2019, DistilBERT learned not only from BERT's answers, but also from the way BERT represented information while BERT was being trained. | 见 resolutions.md |
| l39 | 双语 | 建议 | editor | ★ | 有帮助；但中文一句同时装入年份、老师、预训练、输出结果、内部表示，英文也包含多个新信息，宜拆句并让“学两类东西”单独成句。 | zh：二零一九年的论文里，DistilBERT 以 BERT 为老师，在打基础的预训练阶段学习。它既学老师的结果，也学老师内部怎么表示内容。\nen：In a 2019 paper, DistilBERT learned from BERT during initial training. It learned both from BERT's answers and from how BERT represented information. | 见 resolutions.md |
| l39 | zh | 建议 | native_zh | ★ | 有点怪；第二句省略主语后开头较散，“学老师的结果”像直译，“怎么表示内容”也偏讲解腔。 | 在二零一九年的论文里，它以 BERT 为老师。预训练打基础时，它不仅学老师输出的结果，还学老师在内部怎样表示这些内容。 | 见 resolutions.md |
| l40 | 双语 | 记录 | editor | ★ | 必需；给出参数与速度两项现实收益，数字对照简洁。 | 保留原文。 | 见 resolutions.md |
| l40 | zh | 记录 | native_zh | ★ | 自然；两项指标并列，数字表达符合中文口播习惯。 | 保留原句。 | 见 resolutions.md |
| l40 | en | 记录 | native_en | ★ | 自然；两个数字对比易于口播，「generated predictions」搭配成立。 | 无需改写。 | 见 resolutions.md |
| l41 | en | 建议 | native_en | ★ | 基本可懂，但「kept ... performance」有保留旧物的直译感，不如描述测试得分的说法自然。 | On GLUE, a set of language-understanding tests, it achieved ninety-seven percent of BERT's overall score. | 见 resolutions.md |
| l41 | 双语 | 记录 | editor | ★ | 必需；给出能力保留程度，与 l40 共同构成案例证据。 | 保留原文。 | 见 resolutions.md |
| l41 | zh | 记录 | native_zh | ★ | 自然；测试名称、比较对象和比例都清楚，长句有自然停顿点。 | 保留原句。 | 见 resolutions.md |
| l42 | zh | 建议 | native_zh | ★ | 有点怪；“这里的九十七”省略“百分比”后像书面注释，“只是……整体对比”也缺一个明确落点。 | 这里的百分之九十七不是所有任务的准确率，只是这组测试里整体成绩的对比。 | 见 resolutions.md |
| l42 | 双语 | 记录 | editor | ★ | 必需；限定“百分之九十七”的含义，防止误解成每项任务准确率。 | 保留原文。 | 见 resolutions.md |
| l42 | en | 记录 | native_en | ★ | 自然，且及时澄清 overall score 与单项 accuracy 的区别；「That ninety-seven percent」指代明确。 | 无需改写。 | 见 resolutions.md |
| l43 | 双语 | 必改 | teacher | ★ | “量化改数字怎么存”把量化缩窄成存储格式变化，可能制造新误解；量化更核心的是降低数值精度，也会影响计算，而非只改变文件怎么存。 | 中文替换为：“量化把数字改用更低精度表示，蒸馏则换一个小模型重新训练；两者不是一回事，还能一起用。”<br>English: “Quantization represents numbers with lower precision; distillation trains a smaller model. They’re different, and you can use both together.” | 见 resolutions.md |
| l43 | 双语 | 记录 | editor | ★ | 有帮助；与 l08 不是无效重复，这里新增量化到底改什么，以及两者能一起用。 | 保留原文。 | 见 resolutions.md |
| l43 | zh | 记录 | native_zh | ★ | 自然；用“改数字怎么存”和“换小模型重新学”作对照，简明且口语化。 | 保留原句。 | 见 resolutions.md |
| l43 | en | 记录 | native_en | ★ | 自然；破折号适合口播停顿，两个方法的区别与兼容性一句说清。 | 无需改写。 | 见 resolutions.md |
| l44 | 双语 | 记录 | editor | ★ | 必需；区分推理成本与训练老师成本，避免只讲收益。 | 保留原文。 | 见 resolutions.md |
| l44 | zh | 记录 | native_zh | ★ | 自然；“省的是……”开头直接，后半句补充成本边界，节奏稳。 | 保留原句。 | 见 resolutions.md |
| l44 | en | 记录 | native_en | ★ | 自然、地道；「isn't free」收尾简洁，没有讲课腔。 | 无需改写。 | 见 resolutions.md |
| l45 | zh | 建议 | native_zh | ★ | 很怪；“复制小”不是自然的动补搭配，像为了短而硬压缩出来的句子，片尾核心总结不宜这么说。 | 所以，知识蒸馏不是把大模型直接变小，而是让小模型学会老师的判断。 | 见 resolutions.md |
| l45 | en | 建议 | native_en | ★ | 基本自然，但「learn its judgments」搭配稍僵；英语里更自然的是学会作出类似判断。 | Distillation doesn't copy the big model. It trains a small one to make similar judgments. | 见 resolutions.md |
| l45 | 双语 | 记录 | editor | ★ | 必需；是开头定义在片尾的一句话有意呼应，属于任务规则允许的回扣。 | 保留原文。 | 见 resolutions.md |
| l46 | 双语 | 建议 | editor | ★ | 可删；核心意思已在 l15–l17 和 l32 完整讲过。l45 已完成片尾呼应，再总结一次软答案会拖长收束；删去不影响理解。 | 中英整句删除，保留 l45 作为总结句。 | 见 resolutions.md |
| l46 | zh | 记录 | native_zh | ★ | 自然；“不只是……还有……”收束清楚，容易听懂也好记。 | 保留原句。 | 见 resolutions.md |
| l46 | en | 记录 | native_en | ★ | 自然；「name a winner」与前文呼应，plausible 在此处是常见、易懂的用词。 | 无需改写。 | 见 resolutions.md |
| l47 | 双语 | 建议 | editor | ★ | 可删；老师质量与学生承接能力刚在 l36–l37 讲过，此处是同义再收束，删去不影响理解，也能避免连续三句总结。 | 中英整句删除；若节目要求保留限制提醒，可用 l45 后接此句，并同时删除 l46，但不要三句全留。 | 见 resolutions.md |
| l47 | zh | 建议 | native_zh | ★ | 有点怪；“接不接得住”很口语，但“都得另看”搭配不完整，前后语体不齐。 | 不过，老师教得对不对，学生能不能接得住，都得看具体情况。 | 见 resolutions.md |
| l47 | en | 记录 | native_en | ★ | 自然；两个 whether 并列平衡，it 清楚指 teacher。 | 无需改写。 | 见 resolutions.md |
| l48 | 双语 | 必改 | factcheck | ★ | 把“每次只请几个专家”写成所有混合专家模型的定义，排除了 dense／soft MoE 中多个乃至全部专家共同加权参与的形式；这是稀疏 MoE 的常见特征，不是全部 MoE 的必备特征。`claims.json` 虽列入 l48，却仅以 analogy 和“内容预告”说明，不能消除这项技术事实的过度概括。 | 中文“下一期聊混合专家：在常见的稀疏方案里，每个输入只请几个专家上场。”英文“Next time, we'll look at mixture of experts. In common sparse versions, only a few experts handle each input.” | 见 resolutions.md |
| l48 | en | 建议 | native_en | ★ | 小瑕疵：作为下期预告基本自然，但术语在普通英语里写成带连字符的复合修饰语并补上 models，听起来更完整。 | Next time, we'll look at mixture-of-experts models, which call on just a few specialists at a time. | 见 resolutions.md |
| l48 | 双语 | 记录 | editor | ★ | 可删；这是下期预告，删除不影响本期知识蒸馏的任何理解目标。若需要系列追看引导则可保留，本身简短具体。 | 可整句删除；需要预告时保留原文。 | 见 resolutions.md |
| l48 | zh | 记录 | native_zh | ★ | 自然；“只请几个上场”是顺口的拟人说法，能给下期留下画面感。 | 保留原句。 | 见 resolutions.md |
| 全片 | 双语 | 建议 | teacher |  | 有手写数字实验与 DistilBERT 两个不同例子，但只是先后出现，没有显式比较。s3 的两个学生是同一例子的对照条件，不能替代“两个不同例子并比较”。 | 在 l42 后增写：“把两个例子放在一起看：手写数字实验控制其他条件，帮我们看软答案带来的差别；DistilBERT 展示真实语言模型怎样用蒸馏变小、变快。一个看机制，一个看应用，但都不代表蒸馏在任何任务上都有效。”<br>Add: “Compare the two examples: the digit experiment controls the other conditions so we can examine the difference with soft answers, while DistilBERT shows distillation making a real language model smaller and faster. One illuminates the mechanism, the other an application; neither proves that distillation helps on every task.” | 见 resolutions.md |
