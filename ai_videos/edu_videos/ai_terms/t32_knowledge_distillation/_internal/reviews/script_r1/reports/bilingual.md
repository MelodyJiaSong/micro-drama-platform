# 双语编辑审查报告（语义一致）

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l07 | zh | 必改 | 中文说“老师给学习材料”，英文明确说“老师给出可供学习的答案”。前者会把教师提供的数据、材料与教师输出的答案混在一起，弱化了本片解释软答案的核心机制。 | 老师给出可供学习的答案，学生学完独立工作，不用再带老师。 |
| l23 | en | 必改 | 中文控制了“开始时的状态、模型结构和训练步数”，英文只保留初始状态、训练步数与图片，漏掉“模型结构相同”这一实验控制条件。 | Both students have the same initial state and architecture, and see the same images for the same number of training steps. |
| l29 | 双语 | 建议 | 英文明确给出“只差约一个百分点”，中文仅说“很接近”，两版量化信息不一致；且英文的 Their 紧接两个学生，中文则容易被理解为三个模型整体接近。 | 中文：三个模型的准确率最多只差约一个百分点。<br>English: The three models' accuracies differ by at most about one percentage point. |
| l33 | en | 建议 | 中文用“有些方法”限定温度并非所有蒸馏方法都必然使用，英文直接介绍这个旋钮，保留语气略弱。 | Some methods also use a setting called temperature to spread those confidence scores out more evenly. |
| l37 | en | 必改 | 中文明确说蒸馏可能“没效果，甚至比只学标准答案还差”，英文只笼统说 Things can still go wrong，漏掉无提升和更差两种后果，限制条件说明显著变轻。 | Distillation may have no effect, or even perform worse than learning from hard labels alone, if the teacher is weak, the student is too small, or the settings are poorly chosen. |

## 必查项核查证据

- 已按句逐一核对 l01–l48 的语义，而非逐字对照；除表列问题外，未见影响理解的意思走样或漏点。两版采用自然表达及补充上下文的处理予以保留，例如 l26 英文点明 final test，与前文一致。
- 已核对事实、数字、出处与限定语：l14 的 56%/44% 及余量，l20–l22 的 1,797、8×8、1,078/360/359、17,226/1,210/93%，l26–l30 的 350/346/348、两题及不作普遍保证，l39–l42 的 2019、DistilBERT/BERT、40%/60%/97% 与 GLUE 总分限定均一致；l18 对教师主观判断的限定也一致。
- 两版均能支持 learning.json 的目标：g1 由 l06、l14–l15 支撑；g2 由 l13–l18、l32 支撑；g3 的目的由 l01–l04、l44 支撑，现实案例由 l38–l42 支撑，限制由 l30、l36–l37、l44、l47 支撑。英文即使另有 l36 与 l44 两项限制，仍应补齐 l37 的具体失效后果。

## 最重要的 3 条

1. **l37 英文**补回“可能没效果，甚至更差”，避免弱化蒸馏的风险与限制。
2. **l23 英文**补回“模型结构相同”，保证实验控制条件与中文一致。
3. **l07 中文**把“学习材料”改为“可供学习的答案”，避免混淆教师输出与训练材料。

## 做得好的、别改掉的

1. l14–l18 用同一组数字讲清软答案、类别相似性及教师置信度并非客观事实概率，两版信息完整且自然。
2. l26–l31 保留真实实验的小幅差距和“不能据此说蒸馏永远更好”的克制结论，没有用个例夸大效果。
3. l39–l44 清楚区分 GLUE 整体成绩与单任务准确率，并区分蒸馏和量化、说明教师训练成本仍在。
