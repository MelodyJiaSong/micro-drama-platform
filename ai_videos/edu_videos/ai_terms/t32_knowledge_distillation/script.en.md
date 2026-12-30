# t32 Knowledge Distillation — English narration

Final production script, with display-only phrase boundaries for subtitles. Spoken text is unchanged by `{display|spoken}` markup.

## s0 Cold open [冷开场]
- l01: {Big models can predict well,; but they're expensive to run.|Big models can predict well, but they're expensive to run.}
- l02: {A smaller model can fit on a phone,; but it may not know as much.|A smaller model can fit on a phone, but it may not know as much.}
- l03: {What if, instead of shrinking the big model,; we let it teach the small one?|What if, instead of shrinking the big model, we let it teach the small one?}
- l04: {We can. It's called knowledge distillation.|We can. It's called knowledge distillation.}
- l05: {The trick is in; how the teacher gives its answers.|The trick is in how the teacher gives its answers.}

## s1 Big teacher, small student [章:problem]
- l06: {The big model has already been trained and acts as the teacher.; We train a smaller model, called the student.|The big model has already been trained and acts as the teacher. We train a smaller model, called the student.}
- l07: {The teacher provides answers.; After training, the student works alone.|The teacher provides answers. After training, the student works alone.}
- l08: {Distillation isn't removing parts of the big model; or shrinking its file.|Distillation isn't removing parts of the big model or shrinking its file.}
- l09: {We train the student; to make judgments like its teacher.|We train the student to make judgments like its teacher.}
- l10: {Why bother? A hard label alone usually offers less training information. A useful soft answer adds relationships among the other options.|Why bother? A hard label alone usually offers less training information. A useful soft answer adds relationships among the other options.}
- l11: Let's look at one handwritten digit.

## s2 Beyond the answer [章:analogy]
- l12: {Suppose the correct answer; for this image is two.|Suppose the correct answer for this image is two.}
- l13: {An ordinary label just says,; "It's a two," and nothing else.|An ordinary label just says, "It's a two," and nothing else.}
- l14: {But the teacher might say,; "I think it's most likely a two,; though a one is almost as likely. A three or a seven is very unlikely."|But the teacher might say, "I think it's most likely a two, though a one is almost as likely. A three or a seven is very unlikely."}
- l15: {A soft answer gives a confidence score; for every possibility, instead of just naming a winner.|A soft answer gives a confidence score for every possibility, instead of just naming a winner.}
- l16: {A soft answer adds detail about this particular image: here, the teacher finds a two and a one hard to tell apart.|A soft answer adds detail about this particular image: here, the teacher finds a two and a one hard to tell apart.}
- l17: {The student learns how the scores compare,; rather than simply learning to choose two. That doesn't mean every two looks like a one.|The student learns how the scores compare, rather than simply learning to choose two. That doesn't mean every two looks like a one.}
- l18: {These judgments can be wrong.; "Teacher" and "student" are just metaphors—; the models don't teach or understand like people.|These judgments can be wrong. "Teacher" and "student" are just metaphors—the models don't teach or understand like people.}

## s3 A real experiment [章:experiment]
- l19: {Now let's run an actual distillation experiment.|Now let's run an actual distillation experiment.}
- l20: We have {1,797|one thousand seven hundred ninety-seven} handwritten digits{,;|,} each just {8 × 8|eight by eight} pixels.
- l21: We'll train on {1,078|one thousand seventy-eight} digits{;|} and use {360|three hundred sixty} to choose settings{;|.} The remaining {359|three hundred fifty-nine} are reserved for the final test.
- l22: Parameters are the numbers a model uses in its calculations{;|.} The teacher has {17,226|seventeen thousand two hundred twenty-six}{;|;} the student has only {1,210|one thousand two hundred ten}—ninety-three percent fewer.
- l23: {Both students start from the same point; with the same structure, images, and number of training steps.|Both students start from the same point with the same structure, images, and number of training steps.}
- l24: {One gets hard labels.; The other gets hard labels and soft teacher answers.|One gets hard labels. The other gets hard labels and soft teacher answers.}
- l25: {We use validation images—never test images—to tune the soft answers; and decide how much they should count; compared with the correct labels.|We use validation images—never test images—to tune the soft answers and decide how much they should count compared with the correct labels.}
- l26: {On the final test,;|On the final test,} the teacher gets {350|three hundred fifty} answers right.
- l27: The label-only student gets {346|three hundred forty-six}.
- l28: The student with soft answers gets {348|three hundred forty-eight}.
- l29: {All three accuracies are within; about one percentage point.|All three accuracies are within about one percentage point.}
- l30: {That's only two extra correct answers,; so it doesn't prove that distillation always helps.|That's only two extra correct answers, so it doesn't prove that distillation always helps.}
- l31: {Yet with ninety-three percent fewer parameters, the student nearly matches the teacher.|Yet with ninety-three percent fewer parameters, the student nearly matches the teacher.}

## s4 Why it works [章:lens]
- l32: {How might soft answers help the student?; A label points to the right answer,; while the teacher shows which other answers are plausible for this image.|How might soft answers help the student? A label points to the right answer, while the teacher shows which other answers are plausible for this image.}
- l33: {Some methods use a setting called temperature; to make confidence scores more even. Despite the name,; it has nothing to do with heat.|Some methods use a setting called temperature to make confidence scores more even. Despite the name, it has nothing to do with heat.}
- l34: {A higher temperature makes the scores less extreme,; so the top option doesn't stand out as much.; After training, the student is normally used; with temperature set back to one.|A higher temperature makes the scores less extreme, so the top option doesn't stand out as much. After training, the student is normally used with temperature set back to one.}
- l35: {Usually, students learn; from both correct labels and soft answers.|Usually, students learn from both correct labels and soft answers.}
- l36: {The student can inherit; the teacher's mistakes.|The student can inherit the teacher's mistakes.}
- l37: {A weak teacher, tiny student,; or poor settings; can keep distillation from helping.|A weak teacher, tiny student, or poor settings can keep distillation from helping.}

## s5 Distillation in practice [章:real]
- l38: {The digits showed us how this works.; Now let's see it in practice with DistilBERT.|The digits showed us how this works. Now let's see it in practice with DistilBERT.}
- l39: In {2019|twenty nineteen}, DistilBERT learned{;|} from BERT's answers during its own initial training.
- l40: {The authors reported that it used; forty percent fewer parameters; and generated predictions sixty percent faster.|The authors reported that it used forty percent fewer parameters and generated predictions sixty percent faster.}
- l41: {On nine GLUE language-understanding tests,; it achieved ninety-seven percent; of BERT's overall score.|On nine GLUE language-understanding tests, it achieved ninety-seven percent of BERT's overall score.}
- l42: {That compares macro-averaged; development-set scores,; not accuracy on every task.|That compares macro-averaged development-set scores, not accuracy on every task.}
- l43: {Quantization represents a model's numbers with less precision.; Distillation trains a smaller model.; They can work together.|Quantization represents a model's numbers with less precision. Distillation trains a smaller model. They can work together.}
- l44: {Running the student saves computing power.; Training the teacher still isn't free.|Running the student saves computing power. Training the teacher still isn't free.}

## s6 Outro
- l45: {Distillation doesn't directly shrink the big model.; It trains a smaller one to make similar judgments.|Distillation doesn't directly shrink the big model. It trains a smaller one to make similar judgments.}
- l46: {In this experiment,; the student learns both the correct label; and the teacher's confidence across the options.|In this experiment, the student learns both the correct label and the teacher's confidence across the options.}
- l47: {Check how good the teacher is; and whether the student is big enough.|Check how good the teacher is and whether the student is big enough.}
- l48: {Next time, we'll look at; mixture-of-experts models.|Next time, we'll look at mixture-of-experts models.}
