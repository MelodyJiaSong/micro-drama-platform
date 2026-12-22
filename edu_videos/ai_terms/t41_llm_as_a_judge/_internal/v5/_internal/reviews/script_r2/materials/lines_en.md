# Script (English)

### s1 Both fixes pass
| 句号 | English |
|---|---|
| l01 | LLM as a Judge means asking a large language model to evaluate responses against a set of criteria. Today we'll use pairwise comparison. We give the model two responses at a time and ask which one is better. |
| l02 | In a code review, you can ask the author a question or write another test. A model can repeat the review at scale on every release. Here it only sees what we send it. How do we know we can trust the results? |
| l03 | Let's start with you as the reviewer. A SQL query gets the order total wrong. Two fixes pass the existing test. Which would you approve? |

### s2 Change one value（章节 experiment）
| 句号 | English |
|---|---|
| l04 | In SQLite, we join orders to line items by order ID. Every order has at least one item. We want each order's amount to count exactly once. |
| l05 | A hundred-dollar order has two items. A sixty-dollar order has one. After the join, the first two rows each show a hundred dollars. The third shows sixty. Adding them gives us two hundred and sixty. We're a hundred dollars over. |
| l06 | One fix uses SUM with DISTINCT to count each amount once. The other keeps one row per order ID before summing. Both give us a hundred and sixty. Can you make them disagree by changing just one amount? |
| l07 | Change sixty to a hundred. The two orders total two hundred dollars. Summing distinct amounts gives us just a hundred. An order ID uniquely determines the amount. The amount doesn't uniquely identify the order. |

### s3 What are we grading?（章节 lens）
| 句号 | English |
|---|---|
| l08 | Our test checks the arithmetic. Both assistants recommend the second fix. Which review makes a stronger case for it? |
| l09 | Here's A. “The join can duplicate orders. Keep one row per order ID before summing.” Here's B. “Each item creates a row for the same order. If two orders are each worth a hundred dollars, summing distinct amounts gives you just a hundred. You lose an order. Keep one row per order ID before summing.” |
| l10 | On the recommendation alone, it's a tie. Now change the rubric. Require technical accuracy, then ask two questions. Does the review explain where the extra rows come from? Does it give a counterexample to summing distinct amounts? B wins on both counts. |

### s4 First place twice
| 句号 | English |
|---|---|
| l11 | Send the requirement, SQL, test results, rubric and anonymous reviews. Ask for a position, a tie for equal quality or an abstention for missing evidence. Require supporting quotes. Check the output against the allowed values and look up each quote in the corresponding review. |
| l12 | Put A first. In a fresh conversation reverse the order and keep everything else fixed. Suppose the judge picks the first review both times. Is that consistent? |
| l13 | It chose A, then B. That suggests position bias. But judgments can vary between runs. Repeat the original order too, so you can compare how often the decision changes with and without a swap. |

### s5 What consistency tells us（章节 real）
| 句号 | English |
|---|---|
| l14 | In the MT-Bench paper, Zheng and colleagues had GPT three point five generate two similar answers to each first-turn question. GPT four judged them in both orders. |
| l15 | Look at table two. With the default prompt, judgments were consistent in sixty-five percent of cases. In thirty percent the judge picked the first answer twice. In five percent it picked the second twice. |
| l16 | Is that sixty-five percent accuracy? Imagine our judge picks the first review, then the second after the swap. It picked A twice. That's perfectly consistent and wrong both times under our rubric. |

### s6 Which decisions can we automate?（章节 fix）
| 句号 | English |
|---|---|
| l17 | Imagine a hundred pairs held out during prompt development. Engineers review them independently and blind, using the same rubric. Another engineer settles disagreements. We keep those decisions hidden from the model. |
| l18 | Eighty pairs have the same winner in both orders. Ten are ties both times. Ten have conflicting decisions. Stable ties count toward consistency, so that's ninety out of a hundred, or ninety percent. |
| l19 | Suppose we automate only decisions with a stable winner. People review the other twenty pairs. That gives us eighty percent coverage. Of those eighty automated decisions, seventy-two agree with the engineers. That's ninety percent again. |
| l20 | Watch the denominators. Across all hundred pairs, did the judge agree with itself? Among the eighty we'd automate, did it agree with people? Eight decisions would go through automatically against the engineers' judgment. |
| l21 | If one of those decisions favored A, I'd ask for the exact sentence in A that explains why two equal amounts cost us an order. There isn't one. Now we have a failure to test for next time. Does the judge give credit for an explanation just because the fix is correct? |
