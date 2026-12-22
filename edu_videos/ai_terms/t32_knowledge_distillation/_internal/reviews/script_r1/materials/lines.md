# 讲稿（中英对照）

### s0 冷开场（冷开场）
| 句号 | 中文 | English |
|---|---|---|
| l01 | 一个大模型，判断很准，可每次用起来都很贵。 | Big models can predict well, but they're expensive to run. |
| l02 | 另一个小模型，轻便，更适合跑在手机上，可懂得少。 | Small models can fit on phones, but they don't know as much. |
| l03 | 能不能不缩小大模型，而是让它把会的东西教给小模型？ | What if, instead of shrinking the big model, we let it teach the small one? |
| l04 | 可以，这个办法叫知识蒸馏，英文 knowledge distillation。 | We can. It's called knowledge distillation. |
| l05 | 关键就在老师怎么给答案。 | The trick is in how the teacher gives its answers. |

### s1 大老师，小学生（章节 problem）
| 句号 | 中文 | English |
|---|---|---|
| l06 | 先说清楚：训练好的大模型叫老师，要重新训练的小模型叫学生。 | The big model is already trained: that's the teacher. The smaller one we're training is the student. |
| l07 | 老师给学习材料，学生学完独立工作，不用再带老师。 | The teacher gives answers to learn from. After training, the student works alone. |
| l08 | 所以蒸馏不是切掉老师的参数，也不是把文件压一压。 | So distillation isn't chopping off weights or squeezing the teacher's file. |
| l09 | 它要重新训练学生，让学生的判断接近老师。 | We retrain the student to judge like its teacher. |
| l10 | 为什么还需要老师？只看标准答案，学生得到的信息太少。 | Why bother? A hard label offers little to learn from. |
| l11 | 这一点，用一个手写数字的例子就能看清。 | One handwritten digit makes that easy to see. |

### s2 答案之外的信息（章节 analogy）
| 句号 | 中文 | English |
|---|---|---|
| l12 | 假设这张图的正确答案是二。 | Suppose the correct answer for this image is two. |
| l13 | 普通标签只会告诉学生：是二，其他都不是。 | An ordinary label says only: it's a two, and nothing else. |
| l14 | 可老师可能说：我大概有五成六的把握是二，四成四的把握是一，剩下一点点给三和七。 | But the teacher might say two gets roughly fifty-six percent, one gets forty-four, and three and seven share the tiny remainder. |
| l15 | 这就是软答案：不只告诉你最可能是谁，还会告诉你其他选项各有多大把握。 | A soft answer gives a confidence score for every possibility, instead of just naming a winner. |
| l16 | 它还多说了一层：在老师眼里，这个二和一长得很像。 | It says this two looks much like a one. |
| l17 | 以后碰到长得像一的二，学生就多了一条判断的线索。 | That gives the student an extra clue the next time it sees a two that's hard to tell apart from a one. |
| l18 | 注意，这些百分比是老师自己的判断，不是说这张图只有五成六真的是二。 | These percentages are the teacher's judgment, not how much the image is really a two. |

### s3 真跑一次蒸馏（章节 experiment）
| 句号 | 中文 | English |
|---|---|---|
| l19 | 光听比方不够，我们真跑一次。 | Let's go beyond the analogy and run a real experiment. |
| l20 | 数据里有一千七百九十七张手写数字图片，每张都是八乘八个像素。 | We have 1,797 handwritten digits, each just 8 × 8 pixels. |
| l21 | 其中一千零七十八张用来训练，三百六十张用来挑设置，剩下三百五十九张留到最后考试。 | We'll train on 1,078 digits, use 360 to choose settings, and keep 359 for the final test. |
| l22 | 老师有一万七千二百二十六个参数，学生只有一千二百一十个，少了百分之九十三。 | The teacher has 17,226 parameters, while the student has just 1,210. That's ninety-three percent fewer. |
| l23 | 两个学生开始时的状态、模型结构和训练步数都一样，看的图也一样。 | Both students start identically and see the same images for the same training steps. |
| l24 | 一个只学标准答案，另一个同时学标准答案和老师的软答案。 | One gets hard labels. The other gets hard labels and soft teacher answers. |
| l25 | 这里要挑两个设置：老师把其他选项说得多明显，两种答案各占多少。只用前面那三百六十张图挑，不拿测试题调。 | We use validation images to choose softness and the balance between targets, never test images. |
| l26 | 老师答对三百五十题。 | On the final test, the teacher gets 350 answers right. |
| l27 | 只看标准答案，答对三百四十六题。 | The label-only student gets 346. |
| l28 | 加上软答案，答对三百四十八题。 | The student with soft answers gets 348. |
| l29 | 准确率很接近。 | Their accuracies differ by only about one percentage point. |
| l30 | 只多两题，不能据此说蒸馏永远更好。 | That's only two extra correct answers, so it doesn't prove that distillation always helps. |
| l31 | 但少百分之九十三的参数，成绩仍接近老师。 | Yet with ninety-three percent fewer parameters, the student nearly matches the teacher. |

### s4 蒸馏怎么起作用（章节 lens）
| 句号 | 中文 | English |
|---|---|---|
| l32 | 为什么软答案会有帮助？因为标准答案只说哪个对，老师还会告诉学生哪些答案很像。 | So why do soft answers help? A label points to the right answer, while the teacher also shows which other answers are similar. |
| l33 | 有些方法还会用一个叫温度的旋钮，把整排概率调得更平。 | There's a setting called temperature that can spread those confidence scores out more evenly. |
| l34 | 温度越高，第二名、第三名越容易被看见。训练完，学生再回到正常温度工作。 | Turn the temperature up, and the less likely answers become easier to see. Once training is over, the student goes back to normal temperature. |
| l35 | 通常也不会丢掉标准答案，而是把它和老师的软答案放在一起学。 | Usually, students learn from both correct labels and soft answers. |
| l36 | 但学生不是复制老师的本领，老师看错的地方，它也可能跟着学错。 | But students can inherit their teacher's mistakes. |
| l37 | 学生太小、老师太差，或者设置不合适，都可能让蒸馏没效果，甚至比只学标准答案还差。 | Things can still go wrong if the teacher is weak, the student is too small, or the settings are poorly chosen. |

### s5 现实里的蒸馏（章节 real）
| 句号 | 中文 | English |
|---|---|---|
| l38 | 这套想法已经用在实际的模型里，DistilBERT 就是个经典例子。 | DistilBERT is a classic real-world example. |
| l39 | 二零一九年的论文里，它以 BERT 为老师。在打基础的预训练阶段，学老师的结果，还学老师内部怎么表示内容。 | In 2019, it learned from BERT's answers and how BERT represented information during initial training. |
| l40 | 论文里说，它的参数少了百分之四十，运行速度快了百分之六十。 | The authors reported that it used forty percent fewer parameters and generated predictions sixty percent faster. |
| l41 | 在那组叫 GLUE 的语言理解测试里，它的整体成绩相当于 BERT 的百分之九十七。 | On GLUE, a test of language understanding, it kept ninety-seven percent of BERT's overall performance. |
| l42 | 这里的九十七不是所有任务的准确率，只是这组测试的整体对比。 | That ninety-seven percent is an overall score, not the accuracy on every task. |
| l43 | 蒸馏也不是量化：量化改数字怎么存，蒸馏换小模型重新学，还能一起用。 | Quantization changes how numbers are stored, while distillation trains a smaller model—and you can use both together. |
| l44 | 省的是以后用小模型的成本，训练老师的成本不会消失。 | You save computing power every time the small model runs, but training the teacher still isn't free. |

### s6 片尾（包装卡 outro）
| 句号 | 中文 | English |
|---|---|---|
| l45 | 所以，知识蒸馏不是把大模型复制小，而是让小模型学会老师的判断。 | Distillation doesn't copy the big model. It trains a small one to learn its judgments. |
| l46 | 记住：老师教的不只是选谁，还有对其他选项有多少把握。 | The teacher doesn't just name a winner. It also shows how plausible the other answers are. |
| l47 | 不过，老师教得对不对，学生接不接得住，都得另看。 | You still need to ask whether the teacher is good enough, and whether the student is big enough to learn from it. |
| l48 | 下一期聊混合专家：一大群专家，每次只请几个上场。 | Next time, we'll look at mixture of experts, where a model calls on just a few specialists at a time. |
