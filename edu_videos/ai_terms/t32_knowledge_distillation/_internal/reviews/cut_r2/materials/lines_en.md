# Script (English)

### s0 Cold open（冷开场）
| 句号 | English |
|---|---|
| l01 | Big models can predict well,; but they're expensive to run. |
| l02 | A smaller model can fit on a phone,; but it may not know as much. |
| l03 | What if, instead of shrinking the big model,; we let it teach the small one? |
| l04 | We can.; It's called knowledge distillation. |
| l05 | The trick is in; how the teacher gives its answers. |

### s1 Big teacher, small student（章节 problem）
| 句号 | English |
|---|---|
| l06 | The big model has already been trained and acts as the teacher.; We train a smaller model, called the student. |
| l07 | The teacher provides answers.; After training, the student works alone. |
| l08 | Distillation isn't removing parts of the big model; or shrinking its file. |
| l09 | We train the student; to make judgments like its teacher. |
| l10 | Why bother? A hard label alone; usually offers less training information. A useful soft answer; adds relationships among the other options. |
| l11 | Let's look at one handwritten digit. |

### s2 Beyond the answer（章节 analogy）
| 句号 | English |
|---|---|
| l12 | Suppose the correct answer; for this image is two. |
| l13 | An ordinary label just says,; "It's a two," and nothing else. |
| l14 | But the teacher might say,; "I think it's most likely a two,; though a one is almost as likely. A three or a seven is very unlikely." |
| l15 | A soft answer gives a confidence score; for every possibility, instead of just naming a winner. |
| l16 | A soft answer adds detail; about this particular image:; here, the teacher finds a two and a one hard to tell apart. |
| l17 | The student learns how the scores compare,; rather than simply learning to choose two. That doesn't mean every two looks like a one. |
| l18 | These judgments can be wrong.; "Teacher" and "student" are just metaphors—; the models don't teach or understand like people. |

### s3 A real experiment（章节 experiment）
| 句号 | English |
|---|---|
| l19 | Now let's run an actual; distillation experiment. |
| l20 | We have 1,797 handwritten digits,; each just 8 × 8 pixels. |
| l21 | We'll train on 1,078 digits; and use 360 to choose settings; The remaining 359 are reserved for the final test. |
| l22 | Parameters are the numbers a model uses in its calculations; The teacher has 17,226; the student has only 1,210—ninety-three percent fewer. |
| l23 | Both students start from the same point; with the same structure, images, and number of training steps. |
| l24 | One gets hard labels.; The other gets hard labels and soft teacher answers. |
| l25 | We use validation images—never test images—to tune the soft answers; and decide how much they should count; compared with the correct labels. |
| l26 | On the final test,; the teacher gets 350 answers right. |
| l27 | The label-only student gets 346. |
| l28 | The student with soft answers gets 348. |
| l29 | All three accuracies are within; about one percentage point. |
| l30 | That's only two extra correct answers,; so it doesn't prove that distillation always helps. |
| l31 | Yet with ninety-three percent; fewer parameters, the student nearly matches the teacher. |

### s4 Why it works（章节 lens）
| 句号 | English |
|---|---|
| l32 | How might soft answers help the student?; A label points to the right answer,; while the teacher shows which other answers are plausible for this image. |
| l33 | Some methods use a setting called temperature; to make confidence scores more even. Despite the name,; it has nothing to do with heat. |
| l34 | A higher temperature narrows the probability gap; between the top option and the others,; making the distribution smoother. After training,; the student returns to the normal setting. |
| l35 | Usually, students learn; from both correct labels and soft answers. |
| l36 | The student isn't copying the teacher's abilities,; and it can inherit the teacher's mistakes. |
| l37 | A weak teacher, tiny student,; or poor settings can make distillation fail,; or even do worse than labels alone. |

### s5 Distillation in practice（章节 real）
| 句号 | English |
|---|---|
| l38 | The digits showed us how this works.; Now let's see it in practice with DistilBERT. |
| l39 | In 2019, DistilBERT learned; from BERT's answers during its own initial training. |
| l40 | The authors reported that it used; forty percent fewer parameters; and generated predictions sixty percent faster. |
| l41 | On a suite of language-understanding tests,; it achieved ninety-seven percent; of BERT's overall score. |
| l42 | That ninety-seven percent is an overall score,; not the accuracy on every task. |
| l43 | Quantization represents a model's numbers with less precision.; Distillation trains a smaller model.; They can work together. |
| l44 | Running the student saves computing power.; Training the teacher still isn't free. |

### s6 Outro（包装卡 outro）
| 句号 | English |
|---|---|
| l45 | Distillation doesn't directly shrink the big model.; It trains a smaller one to make similar judgments. |
| l46 | In this experiment,; the student learns both the correct label; and the teacher's confidence across the options. |
| l47 | Check how good the teacher is; and whether the student is big enough. |
| l48 | Next time, we'll look at mixture-of-experts models; that often use just a few experts per input. |
