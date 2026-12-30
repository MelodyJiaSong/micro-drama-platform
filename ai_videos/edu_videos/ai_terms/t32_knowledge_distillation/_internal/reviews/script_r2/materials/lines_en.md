# Script (English)

### s0 Cold open（冷开场）
| 句号 | English |
|---|---|
| l01 | Big models can predict well, but they're expensive to run. |
| l02 | Small models can fit on phones, but they don't know as much. |
| l03 | What if, instead of shrinking the big model, we let it teach the small one? |
| l04 | We can. It's called knowledge distillation. |
| l05 | The trick is in how the teacher gives its answers. |

### s1 Big teacher, small student（章节 problem）
| 句号 | English |
|---|---|
| l06 | The big model is already trained: that's the teacher. The smaller one we're training is the student. |
| l07 | The teacher provides answers for these images. After training, the student works on its own. |
| l08 | So distillation isn't cutting away parts of the big model or simply making the teacher's file smaller. |
| l09 | We retrain the student to make judgments like its teacher. |
| l10 | Why bother? A hard label—just the correct answer—gives the student little else to learn from. |
| l11 | Let's look at one handwritten digit. |

### s2 Beyond the answer（章节 analogy）
| 句号 | English |
|---|---|
| l12 | Suppose the correct answer for this image is two. |
| l13 | An ordinary label says only: it's a two, and nothing else. |
| l14 | But the teacher might say, "I think it's a two, but a one is almost as likely. A three or a seven is just barely possible." |
| l15 | A soft answer gives a confidence score for every possibility, instead of just naming a winner. |
| l16 | It adds something about this image: the teacher finds two and one hard to tell apart here. |
| l17 | The student learns relative scores, not just "choose two." That doesn't mean every two looks like a one. |
| l18 | These judgments can be wrong. "Teacher" and "student" are only comparisons. The models don't teach or understand like people. |

### s3 A real experiment（章节 experiment）
| 句号 | English |
|---|---|
| l19 | Now let's run an actual distillation experiment. |
| l20 | We have 1,797 handwritten digits, each just 8 × 8 pixels. |
| l21 | We'll train on 1,078 digits and use 360 to choose settings. The remaining 359 are reserved for the final test. |
| l22 | The teacher has 17,226 parameters, while the student has just 1,210. That's ninety-three percent fewer. |
| l23 | Both students have the same initial state and architecture, see the same images, and train for the same number of steps. |
| l24 | One gets hard labels. The other gets hard labels and soft teacher answers. |
| l25 | On validation images, never test images, we tune the soft answers and their weight against the correct labels. |
| l26 | On the final test, the teacher gets 350 answers right. |
| l27 | The label-only student gets 346. |
| l28 | The student with soft answers gets 348. |
| l29 | The three accuracy scores are only about one percentage point apart at most. |
| l30 | That's only two extra correct answers, so it doesn't prove that distillation always helps. |
| l31 | Yet with ninety-three percent fewer parameters, the student nearly matches the teacher. |

### s4 Why it works（章节 lens）
| 句号 | English |
|---|---|
| l32 | So why do soft answers help? A label points to the right answer, while the teacher also shows which other answers are similar. |
| l33 | Some methods spread out the confidence scores. This setting is called temperature, but it has nothing to do with heat. |
| l34 | Turn the temperature up, and the less likely answers become easier to distinguish. After training, it returns to the normal setting. |
| l35 | Usually, students learn from both correct labels and soft answers. |
| l36 | But students can inherit their teacher's mistakes. |
| l37 | A weak teacher, tiny student, or poor settings can make distillation fail, or even do worse than labels alone. |

### s5 Distillation in practice（章节 real）
| 句号 | English |
|---|---|
| l38 | The digits show the mechanism. DistilBERT shows the application. |
| l39 | In 2019, DistilBERT learned from BERT's answers during its initial training. |
| l40 | The authors reported that it used forty percent fewer parameters and generated predictions sixty percent faster. |
| l41 | On GLUE, a set of language-understanding tests, it achieved ninety-seven percent of BERT's overall score. |
| l42 | That ninety-seven percent is an overall score, not the accuracy on every task. |
| l43 | Quantization lowers numeric precision. Distillation trains a smaller model. They can work together. |
| l44 | Running the student saves compute. Training the teacher still isn't free. |

### s6 Outro（包装卡 outro）
| 句号 | English |
|---|---|
| l45 | Distillation doesn't copy the big model. It trains a small one to make similar judgments. |
| l46 | The teacher shares its confidence in every option, not just the winner. |
| l47 | You still need to judge the teacher and the student's capacity. |
| l48 | Next time, we'll explore mixture of experts and common sparse versions that use a few experts per input. |
