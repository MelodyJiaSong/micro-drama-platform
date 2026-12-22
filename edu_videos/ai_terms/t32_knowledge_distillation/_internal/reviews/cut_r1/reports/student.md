# AI 学生独立成片审查

仅依据任务书允许的中英画面帧、字幕与 `quiz.md`，分别按「高中生」和「文科背景上班族」复盘；没有用既有专业知识替代片中证据。

## 一、只看画面帧与字幕答题

| 观众身份 | 语言 | q1 答案及片中证据 | q2 答案及片中证据 |
|---|---|---|---|
| 高中生 | zh | **B：这张图里，老师觉得 2 和 1 难分。** l16（SRT 32–33，82.569–87.183 秒）直接说“对这张图，老师觉得二和一很难区分”；l17（SRT 34–35，87.533–91.527 秒）进一步说学生还学其他选项各有多大可能。 | **C：学生可能连老师的错误一起学。** l36（SRT 73，196.696–199.459 秒）原句直接给出这一结论。 |
| 高中生 | en | **B: For this image, the teacher finds 2 and 1 hard to distinguish.** l16（SRT 34–36，78.967–84.695 秒）明确限定 “this image” 并说 2 和 1 “hard to tell apart here”；l17（SRT 37–38，85.045–89.398 秒）补充学生学 “relative scores”，不只是选 2。 | **C: Students can inherit teacher errors.** l36（SRT 91–93，201.541–206.408 秒），尤其 204.137–206.408 秒直接说 “it can inherit the teacher's mistakes”。 |
| 文科背景上班族 | zh | **B。** 不依赖术语也能从 l16（82.569–87.183 秒）的“这张图”“二和一很难区分”找到答案；l17（87.533–91.527 秒）说明额外学的是各选项的可能性。 | **C。** l36（196.696–199.459 秒）与选项含义一致；l37（199.864–204.089 秒）还说明老师太差可能让蒸馏更差。 |
| 文科背景上班族 | en | **B。** l16（78.967–84.695 秒）的 “this image” 和 “hard to tell apart here” 足以定位答案；l17（85.045–89.398 秒）说明额外信号是相对分数。 | **C。** l36（201.541–206.408 秒）直接给出 “inherit the teacher's mistakes”。 |

**筛题有效性说明：**两种身份、两种语言都能从片中找到 q1、q2 的答案，核心内容有明确教学证据；但 **q1 的题干已经说出“2 和 1 难区分”，正确项又只是重复这句话**，所以 q1 答对不能有效区分“看懂了软答案”与“只会找重复文字”，应改题。q2 的考点和干扰项清楚，没有发现答案歧义。

## 二、讲回来

知识蒸馏是先让已经训练好的大模型当“老师”，再用它的判断训练较小的“学生”，让学生以后独立工作，而不是把老师直接剪小。标准答案只说“这张图是 2”；软答案还给出老师对 2、1、3、7 等选项各自的把握，所以学生能额外学到“这张图里 2 和 1 很接近”这类信息。老师也可能判断错，学生也可能接不住，因此蒸馏不保证一定更好。

## 三、看不懂或跟不上的地方

- **高中生：**概念主线和两道题都能跟上；实验段的“挑设置 / validation images”（l21–l25）需要停下来推断含义。英文 l22 的 “parameters” 没有解释，只能看懂数字一大一小，不知道参数本身是什么。
- **文科背景上班族：**同样能复述核心概念；主要卡点是验证图、调设置和参数这几个实验术语，而不是软答案本身。DistilBERT 段数字较多，但 l42–l44 对 97%、量化和成本的限定能帮助避免误读。
- 除下列条目外，没有发现会让两种观众无法回答核心测验的画面与字幕矛盾。

## 四、逐句问题与修改建议

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l16–l17（quiz q1） | 双语 | 必改 | q1 题干已给出“2 和 1 难分”，正确项原样重复，属于泄题；即使没看懂“软答案多给了什么”也能选对，达不到筛题目的。 | 中文改为：**“一张图的标准答案只有‘2’。与只学这个标准答案相比，蒸馏学生还从老师的软答案里学到什么？”** 选项改为：A. 2 这个标签只有一半可信；B. 老师对这张图里 2、1、3、7 等选项分别有多大把握；C. 直接删掉老师的一半参数；D. 让测试题一定变得更简单。英文改为：**“A hard label only says ‘2.’ What does the student additionally learn from the teacher’s soft answer?”** A. The label is only half reliable; B. The teacher’s relative confidence in 2, 1, 3, 7, and the other options for this image; C. Half of the teacher’s parameters are deleted; D. The test is guaranteed to become easier. |
| l32 | 双语 | 必改 | l30 刚说只多答对两题、不能证明蒸馏一定更好，l32 却问“为什么软答案有帮助？ / why do soft answers help?”，把尚未由本实验确认的“有帮助”当成既定事实，前后逻辑有冲突。 | 中文：**“软答案可能从哪方面帮助学生？”** 英文：**“How might soft answers help the student?”** |
| l34 | 双语 | 建议 | “温度越高，其他选项分到的概率越多”容易被记成“每个非首选的概率都会一直增加”，表述过宽；画面实际展示的是这个例子里各项更接近、非首选合计增加。 | 中文：**“在这个例子里，温度调高后，各项概率更接近，第一名以外的选项合计分到更多概率。学生正式工作时，再用正常温度。”** 英文：**“In this example, a higher temperature makes the probabilities more even, so the non-winning options get more probability overall. After training, the student uses the normal setting.”** |
| l21–l25 | 双语 | 建议 | “挑设置”和 “validation images” 对非专业观众不够直白；到 l25 才补“不拿测试题调”，但仍需观众自己拼出训练、验证、测试的用途。 | 中文：**“一千零七十八张用来训练，三百六十张当验证图，专门挑设置，其余三百五十九张留到最后考试。只拿验证图来调软答案的平滑程度，以及标准答案和软答案各占多少；绝不拿最后考试图来调。”** 英文：**“We train on 1,078 digits, use 360 validation digits to choose settings, and keep the remaining 359 for the final test. On the validation images only, we tune how even the soft answers are and how much weight to give hard labels versus soft answers—never on the test images.”** |
| l22 | en | 建议 | 英文字幕直接使用 “parameters” 而没有释义，文科观众能看见 17,226 与 1,210，却不一定知道它们代表什么，增加实验段理解负担。 | **“Parameters are the numbers a model uses in its calculations. The teacher has 17,226; the student has only 1,210—ninety-three percent fewer.”** |
| l18 | en | 建议 | 画面 “Confidence ≠ ground truth” 突然引入未解释的 “ground truth”；字幕已经能说明“老师会错”，画面不必再添术语。 | 画面文字直接换成：**“The teacher can be wrong.”** |
| l04 | zh | 记录 | “英文 distillation”只给出了术语的一半，完整名称应是 “knowledge distillation”。 | **“可以，这个办法叫知识蒸馏，英文 knowledge distillation。”** |

## 最重要的 3 条

1. **改掉 q1 泄题**（l16–l17 对应测验）：题干与正确项重复，当前答对不能证明学会了软答案的额外信息。
2. **改掉 l32 的既定因果口吻**：将“为什么有帮助 / why do ... help”改为“可能怎样帮助 / how might ... help”，与“两题提升不能证明”保持一致。
3. **收紧 l34 的温度表述**：限定“在这个例子里”“非首选合计”，避免观众记成每个其他选项都必然单调增加。

## 做得好的、别改掉的

1. **l12–l18 的手写数字例子很具体**：唯一答案与一排概率对比清楚，还主动限定“只是这张图，不是所有二都像一”。
2. **l26–l31 的实验结果表达克制**：359 题计数、百分比和“只多两题不能证明”同时出现，没有把一次小实验夸成普遍结论。
3. **l42–l44 的防误读很有效**：明确 97% 是整组相对成绩、不是每项准确率，也分清蒸馏与量化，并保留老师训练成本。
