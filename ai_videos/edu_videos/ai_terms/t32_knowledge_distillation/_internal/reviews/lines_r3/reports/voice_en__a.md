## 评分表

- V1 1 证据：Several lines do not sound like spontaneous explanation: l18 calls “teacher” and “student” “only comparisons,” l25 uses “their weight against the correct labels,” and strict outro lines l47–l48 contain awkward, abstract phrasing.
- V2 1 证据：The cold open and most chapter changes flow well, but the strict transition at l38 (“The digits show the mechanism. DistilBERT shows the application.”) sounds like a written parallel slogan, and the strict outro at l48 becomes a noun-heavy preview rather than a natural handoff.
- V3 1 证据：On one hearing, l25 leaves “their weight against the correct labels” unclear, l33 makes “This setting” point back to a method rather than a setting, and l47 makes the listener unpack what it means to “judge the teacher and the student's capacity.”
- V4 3 证据：The lines earn their place: l42 prevents a likely misreading of the GLUE result, l44 preserves the training-cost caveat, and l45–l47 form a concise recap rather than repeating the whole lesson.
- V5 2 证据：The narrator is generally warm and sentence lengths vary, but l22 packs two long parameter counts and a percentage into 5.8 seconds, making it unusually rushed and difficult to deliver comfortably in one breath.
- V6 3 证据：Every line marked “a bit off” or “clearly off” below has a drop-in rewrite in the issue table, and the five most awkward lines are explicitly ranked.
- R 1 证据：I11/l10 resolved—the ordinary-label meaning is now explicit. I12/l14 resolved—the probability list is now a natural spoken judgment. I13/l21 resolved—the split is now two sentences. I14/l23 changed but introduced a new problem: “same initial state and architecture” is stiff and less clear than “start from the same point.” I15/l25 unresolved: “their weight against the correct labels” remains an abstract noun construction and does not clearly explain the balance. I16/l45 resolved exactly. There is no separate non-adoption argument to accept; the broad author note says these items were changed, but l23 and l25 still need work.

## 问题表

Five most awkward lines: **1) l48, 2) l47, 3) l25, 4) l18, 5) l38.**

| 位置 | 维度 | 级别 | 原文 | 问题 | 改写 |
|---|---|---|---|---|---|
| l48 / outro | V1, V2, V3 | 必改 | Next time, we'll explore mixture of experts and common sparse versions that use a few experts per input. | In a strict outro, “explore mixture of experts and common sparse versions” is a written-style noun pileup. “Mixture of experts” needs “models” to sound complete, and the preview asks a novice to process the method name, sparsity, and per-input routing in one construction. | Next time, we'll look at mixture-of-experts models, including the common kind that uses just a few experts for each input. |
| l47 / outro | V1, V3 | 必改 | You still need to judge the teacher and the student's capacity. | This strict-outro sentence has an awkward coordination: “judge the teacher” sounds like judging quality, while “judge … capacity” sounds like measuring size. The intended two checks should be stated plainly. | You still need to check how good the teacher is and whether the student is big enough for the job. |
| l25 / c_experiment | V1, V3 | 必改 | On validation images, never test images, we tune the soft answers and their weight against the correct labels. | “Their weight against the correct labels” is abstract and does not naturally say how the two learning signals are balanced. The clipped fronted aside also makes the sentence feel written rather than spoken. | We use validation images—never test images—to adjust the teacher's soft answers and decide how much they should count alongside the correct labels. |
| l18 / c_soft_answers | V1, V3 | 必改 | These judgments can be wrong. "Teacher" and "student" are only comparisons. The models don't teach or understand like people. | “Teacher” and “student” are names or metaphors, not comparisons; “only comparisons” is semantically odd enough to make a native listener stop. The three clipped sentences also sound corrective rather than conversational. | These judgments can be wrong. And “teacher” and “student” are just metaphors—the models don't teach or understand like people. |
| l38 / c_practice transition | V1, V2 | 必改 | The digits show the mechanism. DistilBERT shows the application. | This strict linking line uses a conspicuous mechanism/application parallelism, more like slide copy than one person carrying a thought into the next example. | The digits showed us how this works. Now let's see it in practice with DistilBERT. |
| l22 / c_experiment | V3, V5 | 建议 | The teacher has seventeen thousand two hundred twenty-six parameters, while the student has just one thousand two hundred ten. That's ninety-three percent fewer. | The wording is grammatical, but two long spoken counts and a percentage in 5.8 seconds are much denser than the surrounding delivery. A clean stop after the teacher's count would make the comparison easier to hear. | The teacher has seventeen thousand two hundred twenty-six parameters. The student has only one thousand two hundred ten—ninety-three percent fewer. |
| l23 / c_experiment | V1, V3 | 建议 | Both students have the same initial state and architecture, see the same images, and train for the same number of steps. | “Have the same initial state and architecture” is a stiff technical noun phrase. The previous stiffness has therefore been replaced rather than fully fixed, and “initial state” is less immediately clear to a novice than starting from the same point. | Both students start from the same point and have the same structure. They see the same images and train for the same number of steps. |
| l33 / c_why | V1, V3 | 建议 | Some methods spread out the confidence scores. This setting is called temperature, but it has nothing to do with heat. | “This setting” has no clean antecedent: the preceding sentence introduces methods, not a setting. Connecting temperature directly to what it does removes that small reference failure. | Some methods use a setting called temperature to spread out the confidence scores. Despite the name, it has nothing to do with heat. |
| l13 / c_soft_answers | V1 | 建议 | An ordinary label says only: it's a two, and nothing else. | “Says only” followed by a colon and then “and nothing else” is needlessly written-style; “just says” is the natural conversational formulation. | An ordinary label just says, “It's a two,” and nothing else. |
| l44 / c_practice | V1, V3 | 建议 | Running the student saves compute. Training the teacher still isn't free. | “Saves compute” is insider shorthand for a listener explicitly assumed to have no ML background. “Computing power” is equally concise but immediately understandable. | Running the student saves computing power. Training the teacher still isn't free. |

## 逐句复述

| 句号 | 原句 | 跟朋友会怎么说 | 判 |
|---|---|---|---|
| l01 | Big models can predict well, but they're expensive to run. | Big models make good predictions, but running them costs a lot. | natural |
| l02 | Small models can fit on phones, but they don't know as much. | Small models can run on phones, but they aren't as knowledgeable. | natural |
| l03 | What if, instead of shrinking the big model, we let it teach the small one? | Could the big model teach the small one instead of us shrinking it? | natural |
| l04 | We can. It's called knowledge distillation. | Yes—and that's called knowledge distillation. | natural |
| l05 | The trick is in how the teacher gives its answers. | What matters is how the teacher answers. | natural |
| l06 | The big model is already trained: that's the teacher. The smaller one we're training is the student. | The trained big model is the teacher; the smaller model we're training is the student. | natural |
| l07 | The teacher provides answers for these images. After training, the student works on its own. | The teacher answers these images during training; afterward, the student works alone. | natural |
| l08 | So distillation isn't cutting away parts of the big model or simply making the teacher's file smaller. | So we're not removing pieces of the big model or shrinking its file. | natural |
| l09 | We retrain the student to make judgments like its teacher. | We're training the student again so it makes teacher-like judgments. | natural |
| l10 | Why bother? A hard label—just the correct answer—gives the student little else to learn from. | Why do this? A label gives only the correct answer, with little extra to learn from. | natural |
| l11 | Let's look at one handwritten digit. | Here's one handwritten digit. | natural |
| l12 | Suppose the correct answer for this image is two. | Let's say this image is actually a two. | natural |
| l13 | An ordinary label says only: it's a two, and nothing else. | A normal label just tells us it's a two, with no other information. | a bit off |
| l14 | But the teacher might say, "I think it's a two, but a one is almost as likely. A three or a seven is just barely possible." | The teacher thinks it's probably a two, perhaps a one, and very unlikely a three or seven. | natural |
| l15 | A soft answer gives a confidence score for every possibility, instead of just naming a winner. | A soft answer scores every option rather than naming only the winner. | natural |
| l16 | It adds something about this image: the teacher finds two and one hard to tell apart here. | It also tells us the teacher has trouble distinguishing one from two in this particular image. | natural |
| l17 | The student learns relative scores, not just "choose two." That doesn't mean every two looks like a one. | The student learns how the options compare, not merely to choose two; this isn't true of every two. | natural |
| l18 | These judgments can be wrong. "Teacher" and "student" are only comparisons. The models don't teach or understand like people. | The teacher can be wrong, and the models aren't literally teachers or students. | clearly off |
| l19 | Now let's run an actual distillation experiment. | Let's try distillation in an experiment. | natural |
| l20 | We have one thousand seven hundred ninety-seven handwritten digits, each just eight by eight pixels. | There are 1,797 tiny handwritten-digit images, each eight pixels square. | natural |
| l21 | We'll train on one thousand seventy-eight digits and use three hundred sixty to choose settings. The remaining three hundred fifty-nine are reserved for the final test. | We'll use 1,078 for training, 360 for choosing settings, and the other 359 for testing. | natural |
| l22 | The teacher has seventeen thousand two hundred twenty-six parameters, while the student has just one thousand two hundred ten. That's ninety-three percent fewer. | The teacher is much larger—17,226 parameters versus 1,210, a 93% reduction. | a bit off |
| l23 | Both students have the same initial state and architecture, see the same images, and train for the same number of steps. | The two students begin identically, with the same design, images, and amount of training. | a bit off |
| l24 | One gets hard labels. The other gets hard labels and soft teacher answers. | One sees only labels; the other sees labels plus the teacher's soft answers. | natural |
| l25 | On validation images, never test images, we tune the soft answers and their weight against the correct labels. | Using validation, not test, images, we adjust the soft answers and their balance with the labels. | clearly off |
| l26 | On the final test, the teacher gets three hundred fifty answers right. | The teacher gets 350 final-test answers right. | natural |
| l27 | The label-only student gets three hundred forty-six. | The student trained only on labels gets 346. | natural |
| l28 | The student with soft answers gets three hundred forty-eight. | The student with soft answers gets 348. | natural |
| l29 | The three accuracy scores are only about one percentage point apart at most. | All three accuracies are within roughly a percentage point. | natural |
| l30 | That's only two extra correct answers, so it doesn't prove that distillation always helps. | Two extra correct answers aren't enough to show distillation always helps. | natural |
| l31 | Yet with ninety-three percent fewer parameters, the student nearly matches the teacher. | Still, the much smaller student almost equals the teacher. | natural |
| l32 | So why do soft answers help? A label points to the right answer, while the teacher also shows which other answers are similar. | Soft answers help by showing which wrong answers are similar, not just which answer is right. | natural |
| l33 | Some methods spread out the confidence scores. This setting is called temperature, but it has nothing to do with heat. | Temperature spreads out the scores, and it isn't about actual heat. | a bit off |
| l34 | Turn the temperature up, and the less likely answers become easier to distinguish. After training, it returns to the normal setting. | Raising temperature reveals the smaller possibilities; afterward, reset it. | natural |
| l35 | Usually, students learn from both correct labels and soft answers. | Usually, students use both labels and soft answers. | natural |
| l36 | But students can inherit their teacher's mistakes. | But the student can pick up the teacher's errors. | natural |
| l37 | A weak teacher, tiny student, or poor settings can make distillation fail, or even do worse than labels alone. | A bad teacher, too-small student, or bad settings can make it fail. | natural |
| l38 | The digits show the mechanism. DistilBERT shows the application. | The digits explain the idea; DistilBERT is a practical example. | a bit off |
| l39 | In twenty nineteen, DistilBERT learned from BERT's answers during its initial training. | DistilBERT was trained using BERT's answers in 2019. | natural |
| l40 | The authors reported that it used forty percent fewer parameters and generated predictions sixty percent faster. | Its authors said it had 40% fewer parameters and predicted 60% faster. | natural |
| l41 | On GLUE, a set of language-understanding tests, it achieved ninety-seven percent of BERT's overall score. | Across GLUE's language tests, it reached 97% of BERT's overall score. | natural |
| l42 | That ninety-seven percent is an overall score, not the accuracy on every task. | That 97% is an aggregate, not its accuracy on each task. | natural |
| l43 | Quantization lowers numeric precision. Distillation trains a smaller model. They can work together. | Quantization reduces precision; distillation makes a smaller model, and they can be combined. | natural |
| l44 | Running the student saves compute. Training the teacher still isn't free. | The student is cheaper to run, but the teacher still costs something to train. | a bit off |
| l45 | Distillation doesn't copy the big model. It trains a small one to make similar judgments. | Distillation makes a small model behave similarly; it doesn't duplicate the big model. | natural |
| l46 | The teacher shares its confidence in every option, not just the winner. | The teacher shares scores for all options, not only its top choice. | natural |
| l47 | You still need to judge the teacher and the student's capacity. | You still have to assess the teacher's quality and whether the student has enough capacity. | clearly off |
| l48 | Next time, we'll explore mixture of experts and common sparse versions that use a few experts per input. | Next, we'll cover models that use a few specialist components for each input. | clearly off |

## 整体观察

- Keep l01–l05: the cold open moves naturally from a tradeoff to a possibility and never reads like a table of contents.
- Keep l14: the quoted teacher judgment is conversational, understandable without spoken percentages, and a major improvement.
- Keep l26–l31: the result sequence is easy to compare and appropriately avoids claiming that two answers prove a general benefit.
- The silent chapter titles themselves are clean; the main flow failures are the spoken bridge at l38 and the technical phrasing of the outro at l47–l48.
- Overall, the explanation is accessible and well ordered, but the remaining strict-line problems and l25 prevent a clean native-ear pass.
