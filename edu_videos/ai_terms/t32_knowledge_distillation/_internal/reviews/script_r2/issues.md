# 审稿汇总：script_r2

必改 4 · 存疑 0 · 建议 7 · 记录 9；「多人」= 两个以上角色指到同一句。处理结论写在最后一列（改 / 不改＋理由）。

| 句号 | 语言 | 级别 | 角色 | 多人 | 问题 | 建议改法 | 处理 |
|---|---|---|---|---|---|---|---|
| s0 | 双语 | 记录 | factcheck |  | **定义、机制与类比边界已查。** `kd_definition` 覆盖 l01–l09，独立部署与重新训练学生的说法没有把蒸馏混同于剪枝或压缩；`soft_example` 覆盖 l12–l18。l16–l17 把相似性限制在“这张图”，l18 明说判断会错、师生只是比方，未把模型置信度说成客观事实概率。 | 保留这些边界说明。 | 见 resolutions.md |
| l02 | en | 建议 | factcheck |  | 中文用“另一个小模型”明确是说明性设定；英文泛指“Small models … don't know as much”，容易把本例的动机说成全称规律。小模型并非在任何数据、任务或比较对象下都必然懂得更少，加一个 may 更符合材料的说明性口径。 | A smaller model can fit on a phone, but it may not know as much. | 见 resolutions.md |
| s3 | 双语 | 记录 | factcheck |  | **实验数字与口径已查。** 1078＋360＋359＝1797；图片为 8×8。17226 与 1210 相比减少约 92.98%，说 93% 正确。350/359、346/359、348/359 分别约为 97.5%、96.4%、96.9%，最大差约 1.11 个百分点，“约一个百分点”成立；蒸馏学生恰比基线多对 2 题，l30 没有外推成普遍优越。除 l25 中文“前三百六十张”外，其余协议描述与研究记录一致。 | 保留数字和谨慎结论，仅修 l25。 | 见 resolutions.md |
| s4 | 双语 | 记录 | factcheck |  | **温度与限制已查。** 所引原文支持师生训练时使用同一温度、推理时恢复标准 softmax；高温让分布更平滑，l34 的训练后恢复与 l35 的联合正确标签均符合研究记录。l36–l37 使用“可能 / can”，没有保证提升，也没有把相关性写成因果。除 l33 英文措辞可更精确外，未见事实越界。 | 保留“有些方法”“可能”等限定。 | 见 resolutions.md |
| s5 | 双语 | 建议 | teacher | ★ | R1 指出的术语堆叠仍在：同一段连续出现 DistilBERT、BERT、GLUE，随后又引入量化。l42 虽澄清了 97% 的含义，却没有降低名字数量；观众还没消化案例，就要转入另一技术。 | l41 改为——zh：**在这组语言理解测试里，它的整体成绩相当于 BERT 的百分之九十七。**<br>en：**On a suite of language-understanding tests, it achieved ninety-seven percent of BERT's overall score.**<br>删去 GLUE 名称，并把 l43–l44 独立成“别和量化混淆”小段。 | 见 resolutions.md |
| s5 | 双语 | 记录 | factcheck | ★ | **DistilBERT、量化与成本已查。** 论文原话是大小减少 40%、保留 97% 语言理解能力、速度快 60%；研究记录进一步明确 40% 指参数，97% 是 GLUE 九任务开发集、五随机种子中位数的宏平均相对表现。l41–l42 说整体成绩且排除“每项任务都 97%”，口径正确；l39 未把“学答案”说成唯一损失。l43–l44 对量化、可组合性及老师训练成本的说明没有夸大。 | 保留 97% 的整体口径和成本边界。 | 见 resolutions.md |
| l06 | zh | 建议 | teacher |  | “要重新训练的小模型”容易让人以为学生必须先训练过、再二次训练；蒸馏所必需的是训练学生，不要求先有一版已训练学生。英文此处没有这个问题。 | **先说清楚：训练好的大模型叫老师，另一个要训练的小模型叫学生。** | 见 resolutions.md |
| l07 | 双语 | 记录 | factcheck |  | **R：已解决。** 中文已由“老师给学习材料”改为“老师对这些图给出答案”，英文也明确是 provides answers；不再暗示训练集由老师提供。 | 保留现句。 | 见 resolutions.md |
| l09 | 双语 | 建议 | teacher |  | “重新训练 / retrain”继续强化学生必须先训练一次的暗示，也与 l23 从相同初始状态开始的对照实验不够协调。 | zh：**它要训练学生，让学生的判断接近老师。**<br>en：**We train the student to make judgments like its teacher.** | 见 resolutions.md |
| l10 | 双语 | 记录 | factcheck |  | **R：已解决。** 现已登记为 `soft_information`，并附上 Hinton 原文“高熵软目标比硬标签在每个训练样本上提供更多信息”。现句只说硬标签除正确答案外提供的其他信息少，没有宣称一切软目标都必然高熵。 | 保留现句及登记。 | 见 resolutions.md |
| l14 | 双语 | 必改 | bilingual | ★ | 英文明确说“一”的可能性几乎与“二”相同，中文只说“一也很可能”，两者的相对把握轻重不一。英文更能支撑 l16 的“很难区分”，中文弱化了这一核心学习信号。 | zh：可老师可能说：“我觉得最可能是二，但一的可能性几乎一样大。三和七也有一点可能。”<br>en：But the teacher might say, “I think it's most likely a two, but a one is almost as likely. A three or a seven is just barely possible.” | 见 resolutions.md |
| l14 | 双语 | 记录 | factcheck | ★ | **R：已解决。** 原先把不同温度的数据混用且概率合计 102.9%；现在本例统一为温度 2 的 55.7%、44.2%、0.1%、0.0%（末项为四舍五入，原概率大于零），合计 100.0%，温度 4 的数值已分开。口播的“最可能是二、一也接近、三和七很小”与该分布一致。 | 保留现句；后续不要把温度 4 的 2.1%、0.9% 再混入此例。 | 见 resolutions.md |
| l25 | zh | 必改 | factcheck |  | “只用前三百六十张图挑”通常会被理解成“只用数据集里的前 360 张图”，但研究记录明确是随机种子 42 的固定分层划分，360 张是验证子集，不是顺序上的前 360 张。英文的 validation images 正确，中文会造成实验协议误解。 | 两个设置：其他选项说得多明显，两种答案各占多少。只用刚才那三百六十张图挑设置，不拿测试题调。 | 见 resolutions.md |
| l32 | 双语 | 必改 | teacher |  | l16–l17 已把“二和一难分”严格限定在这张图上，这里却又概括成老师告诉学生“哪些答案很像 / which other answers are similar”。单张图上的相对置信度不等于类别普遍相似，等于在后段重新制造 R1 已修正的误解。 | zh：**为什么软答案会有帮助？因为标准答案只说哪个对，老师还会告诉学生：对这张图，其他哪些答案也有可能。**<br>en：**So why do soft answers help? A label points to the right answer, while the teacher also shows which other answers are plausible for this image.** | 见 resolutions.md |
| l33 | en | 建议 | factcheck |  | 中文“把各项概率调得更接近”方向准确；英文“spread out the confidence scores”单独用时也可能被听成把分数拉得更分散。高温实际是让分布更平滑、各类概率更接近，宜把 more evenly 明说。 | Some methods make the confidence scores more even. This setting is called temperature, but it has nothing to do with heat. | 见 resolutions.md |
| l34 | en | 必改 | teacher |  | “less likely answers become easier to distinguish”容易被理解为不同选项的分数差异变大；升温实际是让分布更平、低概率选项分到更多概率，而不是让各项更容易区分。中文“更容易被看见”没有这层反向暗示。 | **Turn the temperature up, and more probability goes to the less likely answers. After training, the student uses the normal setting.** | 见 resolutions.md |
| l36 | 双语 | 建议 | bilingual |  | 中文先澄清“学生不是复制老师的本领”，再说可能继承错误；英文只保留后者，漏掉“不是复制本领”这一层机制边界。虽然英文在别处排除了复制模型，逐句信息仍不完全对应。 | zh：但学生不是复制老师的本领，老师看错的地方，它也可能跟着学错。<br>en：But the student isn't copying the teacher's abilities, and it can inherit the teacher's mistakes. | 见 resolutions.md |
| l45 | 双语 | 建议 | bilingual |  | 片尾总结中，中文排除的是“把大模型直接变小”，英文排除的是“复制大模型”；两者都正确，但回扣的不是同一个误解，核心定义的语言版本不完全一致。 | zh：所以，知识蒸馏不是把大模型直接变小，而是让小模型跟着老师学判断。<br>en：Distillation doesn't directly shrink the big model. It trains a smaller one to make similar judgments. | 见 resolutions.md |
| l48 | 双语 | 记录 | factcheck |  | **R：已解决。** 中英文都加入“常见的稀疏方案 / common sparse versions”，不再把每次只激活少数专家误写成所有 MoE 的必要条件。上一轮 factcheck 没有“不采纳”记录需要复核。 | 保留现句。 | 见 resolutions.md |
| 全片 | 双语 | 记录 | factcheck |  | **夸大、翻译与漏登记检查。** 除上表 l02、l25、l33 外，未发现中文比英文或原文说得更满的事实性问题；l29 的 percentage point、l40 的 faster、l42 的 overall score 均传达正确。所有事实性句群均能在 `claims.json` 找到对应登记，l05、l11、l19 等仅为承接或过渡，不构成漏登记的新事实。 | 无需新增 claim；按上表做三处局部修改即可。 | 见 resolutions.md |
