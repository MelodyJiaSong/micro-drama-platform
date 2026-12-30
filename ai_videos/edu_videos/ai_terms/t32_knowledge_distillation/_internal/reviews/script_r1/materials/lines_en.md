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
| l07 | The teacher gives answers to learn from. After training, the student works alone. |
| l08 | So distillation isn't chopping off weights or squeezing the teacher's file. |
| l09 | We retrain the student to judge like its teacher. |
| l10 | Why bother? A hard label offers little to learn from. |
| l11 | One handwritten digit makes that easy to see. |

### s2 Beyond the answer（章节 analogy）
| 句号 | English |
|---|---|
| l12 | Suppose the correct answer for this image is two. |
| l13 | An ordinary label says only: it's a two, and nothing else. |
| l14 | But the teacher might say two gets roughly fifty-six percent, one gets forty-four, and three and seven share the tiny remainder. |
| l15 | A soft answer gives a confidence score for every possibility, instead of just naming a winner. |
| l16 | It says this two looks much like a one. |
| l17 | That gives the student an extra clue the next time it sees a two that's hard to tell apart from a one. |
| l18 | These percentages are the teacher's judgment, not how much the image is really a two. |

### s3 A real experiment（章节 experiment）
| 句号 | English |
|---|---|
| l19 | Let's go beyond the analogy and run a real experiment. |
| l20 | We have 1,797 handwritten digits, each just 8 × 8 pixels. |
| l21 | We'll train on 1,078 digits, use 360 to choose settings, and keep 359 for the final test. |
| l22 | The teacher has 17,226 parameters, while the student has just 1,210. That's ninety-three percent fewer. |
| l23 | Both students start identically and see the same images for the same training steps. |
| l24 | One gets hard labels. The other gets hard labels and soft teacher answers. |
| l25 | We use validation images to choose softness and the balance between targets, never test images. |
| l26 | On the final test, the teacher gets 350 answers right. |
| l27 | The label-only student gets 346. |
| l28 | The student with soft answers gets 348. |
| l29 | Their accuracies differ by only about one percentage point. |
| l30 | That's only two extra correct answers, so it doesn't prove that distillation always helps. |
| l31 | Yet with ninety-three percent fewer parameters, the student nearly matches the teacher. |

### s4 Why it works（章节 lens）
| 句号 | English |
|---|---|
| l32 | So why do soft answers help? A label points to the right answer, while the teacher also shows which other answers are similar. |
| l33 | There's a setting called temperature that can spread those confidence scores out more evenly. |
| l34 | Turn the temperature up, and the less likely answers become easier to see. Once training is over, the student goes back to normal temperature. |
| l35 | Usually, students learn from both correct labels and soft answers. |
| l36 | But students can inherit their teacher's mistakes. |
| l37 | Things can still go wrong if the teacher is weak, the student is too small, or the settings are poorly chosen. |

### s5 Distillation in practice（章节 real）
| 句号 | English |
|---|---|
| l38 | DistilBERT is a classic real-world example. |
| l39 | In 2019, it learned from BERT's answers and how BERT represented information during initial training. |
| l40 | The authors reported that it used forty percent fewer parameters and generated predictions sixty percent faster. |
| l41 | On GLUE, a test of language understanding, it kept ninety-seven percent of BERT's overall performance. |
| l42 | That ninety-seven percent is an overall score, not the accuracy on every task. |
| l43 | Quantization changes how numbers are stored, while distillation trains a smaller model—and you can use both together. |
| l44 | You save computing power every time the small model runs, but training the teacher still isn't free. |

### s6 Outro（包装卡 outro）
| 句号 | English |
|---|---|
| l45 | Distillation doesn't copy the big model. It trains a small one to learn its judgments. |
| l46 | The teacher doesn't just name a winner. It also shows how plausible the other answers are. |
| l47 | You still need to ask whether the teacher is good enough, and whether the student is big enough to learn from it. |
| l48 | Next time, we'll look at mixture of experts, where a model calls on just a few specialists at a time. |
