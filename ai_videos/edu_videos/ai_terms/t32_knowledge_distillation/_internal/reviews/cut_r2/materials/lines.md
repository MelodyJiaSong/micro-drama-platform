# 讲稿（中英对照）

### s0 冷开场（冷开场）
| 句号 | 中文 | English |
|---|---|---|
| l01 | 一个大模型，判断很准，可每次用起来都很贵。 | Big models can predict well,; but they're expensive to run. |
| l02 | 另一个小模型，轻便，更适合跑在手机上，可懂得少。 | A smaller model can fit on a phone,; but it may not know as much. |
| l03 | 能不能不缩小大模型，而是让它把会的东西教给小模型？ | What if, instead of shrinking the big model,; we let it teach the small one? |
| l04 | 可以，这个办法叫知识蒸馏，英文 distillation。 | We can.; It's called knowledge distillation. |
| l05 | 关键就在老师怎么给答案。 | The trick is in; how the teacher gives its answers. |

### s1 大老师，小学生（章节 problem）
| 句号 | 中文 | English |
|---|---|---|
| l06 | 先说清楚：训练好的大模型叫老师，另一个要训练的小模型叫学生。 | The big model has already been trained and acts as the teacher.; We train a smaller model, called the student. |
| l07 | 老师先给这些图做判断。学生学会以后，就能自己工作，不用再请老师参与。 | The teacher provides answers.; After training, the student works alone. |
| l08 | 所以，蒸馏不是把老师直接削掉一块，也不是把文件压一压。 | Distillation isn't removing parts of the big model; or shrinking its file. |
| l09 | 它要训练学生，让学生的判断接近老师。 | We train the student; to make judgments like its teacher. |
| l10 | 为什么还需要老师？只看标准答案，学生得到的信息通常更少。合适的软答案能补充其他选项之间的关系。 | Why bother? A hard label alone; usually offers less training information. A useful soft answer; adds relationships among the other options. |
| l11 | 看个手写数字。 | Let's look at one handwritten digit. |

### s2 答案之外的信息（章节 analogy）
| 句号 | 中文 | English |
|---|---|---|
| l12 | 假设这张图的正确答案是二。 | Suppose the correct answer; for this image is two. |
| l13 | 普通标签只会告诉学生：是二，其他都不是。 | An ordinary label just says,; "It's a two," and nothing else. |
| l14 | 可老师可能说：我觉得最可能是二，但一的可能性几乎一样大。三和七也有一点可能。 | But the teacher might say,; "I think it's most likely a two,; though a one is almost as likely. A three or a seven is very unlikely." |
| l15 | 这就是软答案：不只告诉你最可能是谁，还会告诉你其他选项各有多大把握。 | A soft answer gives a confidence score; for every possibility, instead of just naming a winner. |
| l16 | 它还多说了一层：对这张图，老师觉得二和一很难区分。 | A soft answer adds detail; about this particular image:; here, the teacher finds a two and a one hard to tell apart. |
| l17 | 学生不只学选二，还学其他选项各有多大可能。不过，这只是老师对这一张图的判断，并不是说所有的二都像一。 | The student learns how the scores compare,; rather than simply learning to choose two. That doesn't mean every two looks like a one. |
| l18 | 这些判断不一定对。师生只是比方，模型不会像人一样教和学。 | These judgments can be wrong.; "Teacher" and "student" are just metaphors—; the models don't teach or understand like people. |

### s3 动手做一次蒸馏（章节 experiment）
| 句号 | 中文 | English |
|---|---|---|
| l19 | 接下来，我们实际做一次蒸馏。 | Now let's run an actual; distillation experiment. |
| l20 | 这里有一千七百九十七张手写数字图，每张八乘八像素。 | We have 1,797 handwritten digits,; each just 8 × 8 pixels. |
| l21 | 一千零七十八张用来训练，三百六十张用来挑选设置。其余三百五十九张留到最后测试。 | We'll train on 1,078 digits; and use 360 to choose settings; The remaining 359 are reserved for the final test. |
| l22 | 参数可以简单理解成模型里用来计算的数字。老师有一万七千二百二十六个，学生只有一千二百一十个。学生的参数少了百分之九十三。 | Parameters are the numbers a model uses in its calculations; The teacher has 17,226; the student has only 1,210—ninety-three percent fewer. |
| l23 | 两个学生初始状态、结构和训练步数一样，训练时看的图也一样。 | Both students start from the same point; with the same structure, images, and number of training steps. |
| l24 | 一个只学标准答案，另一个还学老师的软答案。 | One gets hard labels.; The other gets hard labels and soft teacher answers. |
| l25 | 这里要调两个设置：一个是老师的软答案有多明显，另一个是两种答案各占多大比重。我们只用刚才那三百六十张图来挑，不拿测试题来调。 | We use validation images—never test images—to tune the soft answers; and decide how much they should count; compared with the correct labels. |
| l26 | 老师答对三百五十题。 | On the final test,; the teacher gets 350 answers right. |
| l27 | 只学标准答案的学生，答对三百四十六题。 | The label-only student gets 346. |
| l28 | 同时学标准答案和软答案的学生，答对三百四十八题。 | The student with soft answers gets 348. |
| l29 | 老师和两个学生的准确率，最多也就差一个百分点左右。 | All three accuracies are within; about one percentage point. |
| l30 | 只是多答对两题，还不能说蒸馏一定更好。 | That's only two extra correct answers,; so it doesn't prove that distillation always helps. |
| l31 | 但学生参数少百分之九十三，成绩仍接近老师。 | Yet with ninety-three percent; fewer parameters, the student nearly matches the teacher. |

### s4 蒸馏怎么起作用（章节 lens）
| 句号 | 中文 | English |
|---|---|---|
| l32 | 软答案可能从哪方面帮助学生？标准答案只说哪个对，老师还说这张图里其他哪些答案也有可能。 | How might soft answers help the student?; A label points to the right answer,; while the teacher shows which other answers are plausible for this image. |
| l33 | 有些方法把各项概率调得更接近，这个设置叫温度，不是真的加热。 | Some methods use a setting called temperature; to make confidence scores more even. Despite the name,; it has nothing to do with heat. |
| l34 | 温度越高，最高选项和其他选项的概率差距越小，分布更平滑。训练完，再调回正常值。 | A higher temperature narrows the probability gap; between the top option and the others,; making the distribution smoother. After training,; the student returns to the normal setting. |
| l35 | 通常，标准答案和软答案会一起用。 | Usually, students learn; from both correct labels and soft answers. |
| l36 | 学生可能连老师的错误一起学。 | The student isn't copying the teacher's abilities,; and it can inherit the teacher's mistakes. |
| l37 | 学生太小、老师太差，或者设置不合适，都可能让蒸馏没效果，甚至比只学标准答案还差。 | A weak teacher, tiny student,; or poor settings can make distillation fail,; or even do worse than labels alone. |

### s5 现实里的蒸馏（章节 real）
| 句号 | 中文 | English |
|---|---|---|
| l38 | 刚才的小实验讲了原理。再看看一个真实模型，DistilBERT。 | The digits showed us how this works.; Now let's see it in practice with DistilBERT. |
| l39 | 二零一九年，DistilBERT 在打基础的预训练时，学老师 BERT 的答案。 | In 2019, DistilBERT learned; from BERT's answers during its own initial training. |
| l40 | 论文里说，它的参数少了百分之四十，运行速度快了百分之六十。 | The authors reported that it used; forty percent fewer parameters; and generated predictions sixty percent faster. |
| l41 | 整体成绩相当于 BERT 的百分之九十七。 | On a suite of language-understanding tests,; it achieved ninety-seven percent; of BERT's overall score. |
| l42 | 这个百分之九十七，是整组测试的成绩跟 BERT 比出来的，不是说每项任务都能达到九成七。 | That ninety-seven percent is an overall score,; not the accuracy on every task. |
| l43 | 量化是用更低精度表示数字，蒸馏则是换个小模型重新训练，两者还可以一起用。 | Quantization represents a model's numbers with less precision.; Distillation trains a smaller model.; They can work together. |
| l44 | 省的是以后用小模型的成本，训练老师的成本不会消失。 | Running the student saves computing power.; Training the teacher still isn't free. |

### s6 片尾（包装卡 outro）
| 句号 | 中文 | English |
|---|---|---|
| l45 | 所以，知识蒸馏不是把大模型直接变小，而是让小模型跟着老师学判断。 | Distillation doesn't directly shrink the big model.; It trains a smaller one to make similar judgments. |
| l46 | 记住：这次实验里，学生不只学标准答案，还学老师对各个选项的判断。 | In this experiment,; the student learns both the correct label; and the teacher's confidence across the options. |
| l47 | 老师靠不靠谱，学生接不接得住，都要具体看。 | Check how good the teacher is; and whether the student is big enough. |
| l48 | 下一期聊混合专家：常见做法是每个输入只请几个专家来处理。 | Next time, we'll look at mixture-of-experts models; that often use just a few experts per input. |
