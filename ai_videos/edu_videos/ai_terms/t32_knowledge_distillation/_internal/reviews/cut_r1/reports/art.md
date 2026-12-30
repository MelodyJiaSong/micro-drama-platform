# 美术指导独立审查 · t32_knowledge_distillation · cut R1

审查依据：中英两套 `s0–s6` 关键帧、两份 final SRT、`design_system.md` 与 `tokens.json`。下表句号沿用 sheets 的 `l01–l48`；字幕建议中的 `／` 表示强制换行。连续动画只能依据相邻关键帧作有限判断，不能冒充看过逐帧成片。

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l34 | 双语 | 必改 | T = 4 的四项概率为 50.0%、44.5%、2.1%、0.9%，合计只有 **97.5%**；前两帧相同四项合计 100%，也没有说明还省略了其他数字，作为“各项概率”图会误导。 | 按真实模型输出补齐或重新归一化，不要直接凑数。若其余六类合计确为 2.5%，中文直接增加一行「其他　2.5%」，英文增加「Others　2.5%」；T = 1、T = 2 也用同一口径标示“其他”。 |
| l45 | 双语 | 必改 | 核心结论已经讲到“不是直接变小／而是让小模型跟老师学”，收口帧却只有眉题「知识蒸馏，就是／Knowledge distillation:」和大片空白，画面没有承载这句概念。 | 中文改为「不是直接缩小」＋「重新训练小模型」；英文改为「Not direct shrinking」＋「Train a smaller model」。两句在本句内出现，不留到后两句。 |
| l46 | 双语 | 必改 | 解说强调“学生不只学标准答案，还学各选项判断”，画面却只有「大模型当老师／Big models teach」，把软答案这一核心信息错后甚至漏掉。 | 中文改为「不只学标准答案」＋「也学各选项的把握」；英文改为「Beyond the label」＋「Learn every option’s score」。 |
| l47 | 双语 | 必改 | 解说收口是“老师靠不靠谱、学生接不接得住”，画面仍停在通用定义「大模型当老师，小模型学判断／Big models teach small models」，没有落到本句的限制条件。 | 中文改为「老师要可靠」＋「学生要接得住」；英文改为「Reliable teacher?」＋「Capable student?」。l48 再回到总结与下一期。 |
| l17 | 双语 | 必改 | 本句特别强调“只是这张图，不是所有二都像一”，但上一帧的「这张图」限定被替换成泛化的「各选项的相对把握／Relative scores」，单看收口帧容易把 2 与 1 的相似当成普遍规律。 | 保留范围限定，中文直接写「仅这张图：2 和 1 难分」；英文写「This image only: 2 or 1?」。「各选项的相对把握／Relative scores」可降为次级说明，不要替换掉范围限定。 |
| l41 | zh | 建议 | 中文字幕「它的整体成绩相当于 BERT 的百分之九十七」按字符计 22，超过规范每屏 20 字，也是全片中文唯一明显超档的一条。 | 直接替换为「整体成绩相当于 BERT 的九成七」。 |
| l03、l04、l10、l19、l33、l38、l39、l48 | en | 建议 | 现有 SRT 有 9 个单行 cue 超过英文 42 字符上限，依次为 43、43、49、48、45、45、47、50、44 字符；没有手动在意群处换行。 | 直接改为：l03「What if, instead of shrinking／the big model」；l04「We can. It’s called／knowledge distillation.」；l10「Why bother? A hard label—／just the correct answer」；l19「Now let’s run an actual／distillation experiment.」；l33「Some methods use a setting／called temperature」；l38「Now let’s see it in practice／with DistilBERT.」；l39「In 2019, DistilBERT learned／from BERT’s answers」；l48「Next time, we’ll look at／mixture-of-experts models」及「that often use just a few／experts per input.」。 |
| l15、l17、l31、l32、l34、l37、l40、l41 | en | 建议 | 多条英文字幕在意群内部切断：confidence／score、doesn’t／mean、ninety-three／percent、other／answers、can／make、forty／percent；l34 还把下一句的 After training 粘在上一句末尾，l41 同时有 suite／of 与 ninety-seven／percent 断裂。 | 在不改口播的前提下移动 cue 边界并替换为：l15「A soft answer gives／a confidence score」→「for every possibility」；l17「not just “choose two.”／That doesn’t mean」→「every two looks like a one.」；l31 合并原 74–75 为「Yet with ninety-three percent／fewer parameters」；l32「while the teacher shows／which other answers」→「are plausible for this image.」；l34「to the less likely answers.」→「After training,／the student uses the normal setting.」；l37「A weak teacher, tiny student」→「or poor settings」→「can make distillation fail」；l40「The authors reported that it used／forty percent」→「fewer parameters and generated」；l41 合并原 105–106 为「On a suite of／language-understanding tests」，再接「it achieved ninety-seven percent」→「of BERT’s overall score.」。 |
| l02、l20、l35、l36 | en | 建议 | 屏幕文字本身也有难看断行：less／capable、8 × 8／pixels、soft／answers、student／errors 都把同一个短语拆开；中文对应画面没有这一问题。 | l02 改为单行「Light · less capable」；l20 改为「Each image／8 × 8 pixels」；l35 改为「Hard labels／and soft answers」；l36 改为「Teacher errors →／student errors」。 |
| l41 | 双语 | 建议 | 新出现的绿色 97% 是当前重点，但 -40%、+60% 仍以高饱和琥珀色保持最强视觉权重，三个数字与琥珀标题同时争抢第一眼；讲完的指标没有按规范退后。 | 保留 97% 为唯一彩色结论，将 -40%、+60% 及其标签降为 `ink2/faint`；标题可保留品牌强调，但不要再提高亮度或字号。 |
| 全片 | 双语 | 记录 | 颜色与基础版式目检通过：浅舞台、墨字、暖琥珀强调一致；l20–21 训练用墨色、验证用紫、测试用琥珀，l28–31 绿色只突出蒸馏结果，l36 红色只表示错误传导。未见黑底多色、图表网格或无意义图例。 | 保留现有色彩语义；l41 的层级调整不要改变绿色“结论”的含义。 |
| 全片 | 双语 | 记录 | 字体层级、对齐、留白与安全区总体通过：标题／正文／说明层级稳定，网络、数字、条形图和指标卡均左对齐或居中于各自网格；14 张关键帧未见正文出框，来源与片尾署名也未侵入底部字幕带。字体文件与精确 px 值无法仅凭缩略 sheets 量化，未发现视觉上的异常档位。 | 保留现有网格、字重和底部留白；修字幕时不要顺便缩小屏幕正文。 |
| 全片 | 双语 | 记录 | 概念承载与标签检查通过：网络对比、手写数字、概率条、参数与成绩卡都服务当前讲解，没有装饰性配图；数字类别、数据拆分和模型名称均直接贴在对象旁，没有多余图例。 | 保留这种直接标注方式。 |
| 全片 | 双语 | 记录 | 动效**存疑**：相邻关键帧显示结果数字和指标大多逐项增加，未见闪光、抖动、旋转入场等廉价特效的静态迹象；但 sheets 无法核实缓动、0.7/0.45 秒时长、是否一次只动一样，以及元素是否都在对应开口帧出现。 | 用连续成片只复核运动与时序，重点核对 l45–47 的逐项出现时间；不要把当前关键帧检查当作动态项已通过。 |
| 全片 | 双语 | 记录 | 插图风格检查通过：全片没有使用陶土位图插图，类比均由统一矢量网络、数字与排版承担，符合“能用排版或数据图讲清的不用插图”，因此不存在 I1 风格混用、角色不一致或图片矩形边。 | 不必为符合 I1 而额外添加陶土装饰图。 |

## 最重要的 3 条

1. **l34：概率总和只有 97.5%**，必须按真实输出补齐“其他”或重新归一化。
2. **l45–47：结尾三句连续画面与解说错位**，核心定义、软答案、适用限制分别晚到或缺失，需按上面三组中英文字重做。
3. **l17：收口帧丢掉“仅这张图”的限定**，与口播防止过度推广的意图相冲突，必须恢复范围标签。

## 做得好的、别改掉的

1. **实验段的数据叙事很清楚**：350 → 346 → 348 → 准确率 →“+2 题不保证提升”逐项推进，绿色结论与灰色次要对象层级有效。
2. **硬标签、软答案、温度使用同一数字与条形结构**，变化可比，标签贴近对象，没有靠图例或装饰解释。
3. **整体浅色舞台、克制琥珀、充分留白和统一网格已经成立**；后续只修错位、概率口径与字幕断行，不要改成黑底、多色或增加特效。
