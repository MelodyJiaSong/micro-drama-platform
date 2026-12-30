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
| l07 | 老师对这些图给出答案，学生学完独立工作，使用时不用再让老师参与。 | The teacher provides answers for these images. After training, the student works on its own. |
| l08 | 所以蒸馏不是切掉老师的参数，也不是把文件压一压。 | So distillation isn't cutting away parts of the big model or simply making the teacher's file smaller. |
| l09 | 它要重新训练学生，让学生的判断接近老师。 | We retrain the student to make judgments like its teacher. |
| l10 | 为什么还需要老师？只看标准答案，学生得到的信息太少。 | Why bother? A hard label—just the correct answer—gives the student little else to learn from. |
| l11 | 看个手写数字。 | Let's look at one handwritten digit. |

### s2 答案之外的信息（章节 analogy）
| 句号 | 中文 | English |
|---|---|---|
| l12 | 假设这张图的正确答案是二。 | Suppose the correct answer for this image is two. |
| l13 | 普通标签只会告诉学生：是二，其他都不是。 | An ordinary label says only: it's a two, and nothing else. |
| l14 | 可老师可能说：我觉得最可能是二，也很可能是一，三和七也有一点可能。 | But the teacher might say, "I think it's a two, but a one is almost as likely. A three or a seven is just barely possible." |
| l15 | 这就是软答案：不只告诉你最可能是谁，还会告诉你其他选项各有多大把握。 | A soft answer gives a confidence score for every possibility, instead of just naming a winner. |
| l16 | 它还多说了一层：对这张图，老师觉得二和一很难区分。 | It adds something about this image: the teacher finds two and one hard to tell apart here. |
| l17 | 学生学的是各选项的相对把握，不只是选二，也不代表所有二都像一。 | The student learns relative scores, not just "choose two." That doesn't mean every two looks like a one. |
| l18 | 这些判断不一定对。师生只是比方，模型不会像人一样教和学。 | These judgments can be wrong. "Teacher" and "student" are only comparisons. The models don't teach or understand like people. |

### s3 真跑一次蒸馏（章节 experiment）
| 句号 | 中文 | English |
|---|---|---|
| l19 | 接着，真跑一次蒸馏。 | Now let's run an actual distillation experiment. |
| l20 | 数据里有一千七百九十七张手写数字图片，每张都是八乘八个像素。 | We have 1,797 handwritten digits, each just 8 × 8 pixels. |
| l21 | 其中一千零七十八张用来训练，三百六十张用来挑设置。剩下三百五十九张，留到最后考试。 | We'll train on 1,078 digits and use 360 to choose settings. The remaining 359 are reserved for the final test. |
| l22 | 老师有一万七千二百二十六个参数，学生只有一千二百一十个，少了百分之九十三。 | The teacher has 17,226 parameters, while the student has just 1,210. That's ninety-three percent fewer. |
| l23 | 两个学生开始时的状态、模型结构和训练步数都一样，看的图也一样。 | Both students have the same initial state and architecture, see the same images, and train for the same number of steps. |
| l24 | 一个只学标准答案，另一个同时学标准答案和老师的软答案。 | One gets hard labels. The other gets hard labels and soft teacher answers. |
| l25 | 两个设置：其他选项说得多明显，两种答案各占多少。只用前三百六十张图挑，不拿测试题调。 | On validation images, never test images, we tune the soft answers and their weight against the correct labels. |
| l26 | 老师答对三百五十题。 | On the final test, the teacher gets 350 answers right. |
| l27 | 只学标准答案的学生，答对三百四十六题。 | The label-only student gets 346. |
| l28 | 同时学标准答案和软答案的学生，答对三百四十八题。 | The student with soft answers gets 348. |
| l29 | 三者准确率，最多只差约一个百分点。 | The three accuracy scores are only about one percentage point apart at most. |
| l30 | 只多两题，不能据此说蒸馏永远更好。 | That's only two extra correct answers, so it doesn't prove that distillation always helps. |
| l31 | 但学生少了百分之九十三的参数，成绩仍然接近老师。 | Yet with ninety-three percent fewer parameters, the student nearly matches the teacher. |

### s4 蒸馏怎么起作用（章节 lens）
| 句号 | 中文 | English |
|---|---|---|
| l32 | 为什么软答案会有帮助？因为标准答案只说哪个对，老师还会告诉学生哪些答案很像。 | So why do soft answers help? A label points to the right answer, while the teacher also shows which other answers are similar. |
| l33 | 有些方法会把各项概率调得更接近，这个设置叫温度，不是真的加热。 | Some methods spread out the confidence scores. This setting is called temperature, but it has nothing to do with heat. |
| l34 | 温度越高，第二名、第三名越容易被看见。训练完，再把温度调回正常值，让学生开始工作。 | Turn the temperature up, and the less likely answers become easier to distinguish. After training, it returns to the normal setting. |
| l35 | 通常也不会丢掉标准答案，而是把它和老师的软答案放在一起学。 | Usually, students learn from both correct labels and soft answers. |
| l36 | 但学生不是复制老师的本领，老师看错的地方，它也可能跟着学错。 | But students can inherit their teacher's mistakes. |
| l37 | 学生太小、老师太差，或者设置不合适，都可能让蒸馏没效果，甚至比只学标准答案还差。 | A weak teacher, tiny student, or poor settings can make distillation fail, or even do worse than labels alone. |

### s5 现实里的蒸馏（章节 real）
| 句号 | 中文 | English |
|---|---|---|
| l38 | 小实验看机制，DistilBERT 看应用。 | The digits show the mechanism. DistilBERT shows the application. |
| l39 | 二零一九年的论文里，DistilBERT 以 BERT 为老师，在打基础的预训练阶段学老师的答案。 | In 2019, DistilBERT learned from BERT's answers during its initial training. |
| l40 | 论文里说，它的参数少了百分之四十，运行速度快了百分之六十。 | The authors reported that it used forty percent fewer parameters and generated predictions sixty percent faster. |
| l41 | 在那组叫 GLUE 的语言理解测试里，它的整体成绩相当于 BERT 的百分之九十七。 | On GLUE, a set of language-understanding tests, it achieved ninety-seven percent of BERT's overall score. |
| l42 | 这个百分之九十七，是整组测试跟 BERT 的对比，不是每项任务都保留百分之九十七。 | That ninety-seven percent is an overall score, not the accuracy on every task. |
| l43 | 量化用更低精度表示数字，蒸馏换小模型重新训练，两者还能一起用。 | Quantization lowers numeric precision. Distillation trains a smaller model. They can work together. |
| l44 | 省的是以后用小模型的成本，训练老师的成本不会消失。 | Running the student saves compute. Training the teacher still isn't free. |

### s6 片尾（包装卡 outro）
| 句号 | 中文 | English |
|---|---|---|
| l45 | 所以，知识蒸馏不是把大模型直接变小，而是让小模型跟着老师学判断。 | Distillation doesn't copy the big model. It trains a small one to make similar judgments. |
| l46 | 记住：学生学整排判断。 | The teacher shares its confidence in every option, not just the winner. |
| l47 | 老师靠不靠谱，学生接不接得住，都要具体看。 | You still need to judge the teacher and the student's capacity. |
| l48 | 下一期聊混合专家：在常见的稀疏方案里，每个输入只请几个专家上场。 | Next time, we'll explore mixture of experts and common sparse versions that use a few experts per input. |
