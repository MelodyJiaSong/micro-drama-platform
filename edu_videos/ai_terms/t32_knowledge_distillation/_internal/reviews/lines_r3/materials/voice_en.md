# Narration (in playback order)

Each line: id (spoken duration / pause after): exactly what the narrator says. [On screen: …] lists the most prominent on-screen text when the line ends, only so you can tell whether words like 'this' or 'on the left' point at something; the visuals are reviewed separately. Title and chapter cards are silent; they only mark scene changes.

## Cold open (before the title card)
- l01（3.8s / pause 0.4s）：Big models can predict well, but they're expensive to run.  [On screen: 「Capable · costly to run」]
- l02（4.6s / pause 0.3s）：Small models can fit on phones, but they don't know as much.  [On screen: 「Capable · costly to run」, 「Light · less capable」]
- l03（5.8s / pause 0.3s）：What if, instead of shrinking the big model, we let it teach the small one?  [On screen: 「Can big models teach sma」, 「Capable · costly to run」]
- l04（2.3s / pause 0.4s）：We can. It's called knowledge distillation.  [On screen: 「Knowledge distillation」]
- l05（3.8s）：The trick is in how the teacher gives its answers.  [On screen: 「The teacher's answers」]

> [On screen: title card (series + episode title)]

> [On screen: chapter card “Big teacher, small student”]

## Big teacher, small student
- l06（6.5s / pause 0.4s）：The big model is already trained: that's the teacher. The smaller one we're training is the student.  [On screen: 「Teacher」, 「Student」]
- l07（5.8s / pause 0.4s）：The teacher provides answers for these images. After training, the student works on its own.  [On screen: 「Student」, 「After training」]
- l08（6.5s / pause 0.3s）：So distillation isn't cutting away parts of the big model or simply making the teacher's file smaller.  [On screen: 「Student」, 「Not pruning or compressi」]
- l09（3.8s / pause 0.4s）：We retrain the student to make judgments like its teacher.  [On screen: 「Student」, 「Not pruning or compressi」]
- l10（5.8s / pause 0.4s）：Why bother? A hard label—just the correct answer—gives the student little else to learn from.  [On screen: 「Student」, 「Hard labels lack detail」]
- l11（2.3s）：Let's look at one handwritten digit.

> [On screen: chapter card “Beyond the answer”]

## Beyond the answer
- l12（3.5s / pause 0.3s）：Suppose the correct answer for this image is two.  [On screen: 「Only the correct class」, 「Real test image · label 」]
- l13（4.2s / pause 0.4s）：An ordinary label says only: it's a two, and nothing else.  [On screen: 「Answer: 2」, 「Only the correct class」]
- l14（10.0s / pause 0.3s）：But the teacher might say, "I think it's a two, but a one is almost as likely. A three or a seven is just barely possible."  [On screen: 「A distribution of possib」, 「Real test image · label 」, a chart]
- l15（6.2s / pause 0.4s）：A soft answer gives a confidence score for every possibility, instead of just naming a winner.  [On screen: 「A distribution of possib」, 「Real test image · label 」, a chart]
- l16（5.8s / pause 0.4s）：It adds something about this image: the teacher finds two and one hard to tell apart here.  [On screen: 「A distribution of possib」, 「This image: 2 or 1?」, a chart]
- l17（6.9s / pause 0.4s）：The student learns relative scores, not just "choose two." That doesn't mean every two looks like a one.  [On screen: 「A distribution of possib」, 「Relative scores」, a chart]
- l18（7.3s）：These judgments can be wrong. "Teacher" and "student" are only comparisons. The models don't teach or understand like people.  [On screen: 「Confidence ≠ ground trut」, 「Real test image · label 」]

> [On screen: chapter card “A real experiment”]

## A real experiment
- l19（2.7s / pause 0.4s）：Now let's run an actual distillation experiment.
- l20（4.2s / pause 0.4s）：We have one thousand seven hundred ninety-seven handwritten digits, each just eight by eight pixels.  [On screen: 「1,797」, 「1,078」]
- l21（7.7s / pause 0.4s）：We'll train on one thousand seventy-eight digits and use three hundred sixty to choose settings. The remaining three hundred fifty-nine are reserved for the final test.  [On screen: 「1,797」, 「1,078」]
- l22（5.8s / pause 0.4s）：The teacher has seventeen thousand two hundred twenty-six parameters, while the student has just one thousand two hundred ten. That's ninety-three percent fewer.  [On screen: 「17,226」, 「1,210」]
- l23（8.1s / pause 0.4s）：Both students have the same initial state and architecture, see the same images, and train for the same number of steps.  [On screen: 「Hard labels only」, 「Hard + soft targets」]
- l24（5.0s / pause 0.4s）：One gets hard labels. The other gets hard labels and soft teacher answers.  [On screen: 「Hard labels only」, 「Hard + soft targets」]
- l25（6.9s / pause 0.4s）：On validation images, never test images, we tune the soft answers and their weight against the correct labels.  [On screen: 「Hard labels only」, 「Hard + soft targets」]
- l26（3.8s / pause 2.4s）：On the final test, the teacher gets three hundred fifty answers right.  [On screen: 「350」, 「Teacher」]
- l27（2.3s / pause 0.3s）：The label-only student gets three hundred forty-six.  [On screen: 「350」, 「346」]
- l28（2.7s / pause 0.4s）：The student with soft answers gets three hundred forty-eight.  [On screen: 「350」, 「346」]
- l29（5.0s / pause 0.3s）：The three accuracy scores are only about one percentage point apart at most.  [On screen: 「350」, 「346」]
- l30（5.4s / pause 0.4s）：That's only two extra correct answers, so it doesn't prove that distillation always helps.  [On screen: 「350」, 「346」]
- l31（4.6s）：Yet with ninety-three percent fewer parameters, the student nearly matches the teacher.  [On screen: 「350」, 「346」]

> [On screen: chapter card “Why it works”]

## Why it works
- l32（8.8s / pause 0.3s）：So why do soft answers help? A label points to the right answer, while the teacher also shows which other answers are similar.  [On screen: 「Which answers look alike」, a chart]
- l33（7.7s / pause 0.4s）：Some methods spread out the confidence scores. This setting is called temperature, but it has nothing to do with heat.  [On screen: 「T = 2」, 「Which answers look alike」, a chart]
- l34（8.1s / pause 0.4s）：Turn the temperature up, and the less likely answers become easier to distinguish. After training, it returns to the normal setting.  [On screen: 「T = 4」, 「Which answers look alike」, a chart]
- l35（3.8s / pause 0.4s）：Usually, students learn from both correct labels and soft answers.  [On screen: 「Hard labels + soft answe」, 「Learn from both signals」]
- l36（2.7s / pause 0.3s）：But students can inherit their teacher's mistakes.  [On screen: 「Teacher errors → student」]
- l37（7.3s）：A weak teacher, tiny student, or poor settings can make distillation fail, or even do worse than labels alone.  [On screen: 「Distillation is not magi」, 「Tiny student · weak teac」]

> [On screen: chapter card “Distillation in practice”]

## Distillation in practice
- l38（3.5s / pause 0.3s）：The digits show the mechanism. DistilBERT shows the application.  [On screen: 「DistilBERT」, 「BERT teacher → smaller s」]
- l39（4.2s / pause 0.4s）：In twenty nineteen, DistilBERT learned from BERT's answers during its initial training.  [On screen: 「DistilBERT」, 「BERT teacher → smaller s」]
- l40（6.2s / pause 0.3s）：The authors reported that it used forty percent fewer parameters and generated predictions sixty percent faster.  [On screen: 「DistilBERT」, 「−40%」]
- l41（6.2s / pause 0.4s）：On GLUE, a set of language-understanding tests, it achieved ninety-seven percent of BERT's overall score.  [On screen: 「DistilBERT」, 「−40%」]
- l42（5.0s / pause 0.4s）：That ninety-seven percent is an overall score, not the accuracy on every task.  [On screen: 「97% ≠ accuracy on every 」, 「Overall GLUE performance」]
- l43（5.0s / pause 0.4s）：Quantization lowers numeric precision. Distillation trains a smaller model. They can work together.  [On screen: 「Distillation ≠ quantizat」, 「Distillation」]
- l44（4.2s）：Running the student saves compute. Training the teacher still isn't free.  [On screen: 「Every future inference」, 「Upfront teacher cost」]

## Outro (on screen: end card)
- l45（5.8s / pause 0.4s）：Distillation doesn't copy the big model. It trains a small one to make similar judgments.
- l46（4.6s / pause 0.3s）：The teacher shares its confidence in every option, not just the winner.
- l47（4.2s / pause 0.4s）：You still need to judge the teacher and the student's capacity.
- l48（6.9s）：Next time, we'll explore mixture of experts and common sparse versions that use a few experts per input.

