# Script (English)

### s1 What does the judge grade?（冷开场）
| 句号 | English |
|---|---|
| l01 | LLM as a judge means using a large language model to grade an answer against criteria you set. |
| l02 | A coding assistant says, “Count each user ID once.” The fix works. Does that explain the bug? We call a model again to grade the comment. |

### s2 How do people and models compare?
| 句号 | English |
|---|---|
| l03 | Ask two engineers, “Would you accept this comment?” One says, “Sure, the fix works.” The other asks, “How can it pass if it never explains the bug?” They’re grading different things. |
| l04 | A teammate can open the ticket or ask you. Our judge has no tools, so it only sees the ticket if you send it. Each update means hundreds of comments to read. Models can grade in batches, but one vague rule can cause hundreds of mistakes. |

### s3 Gather examples and evidence（章节 experiment）
| 句号 | English |
|---|---|
| l05 | Let’s build our first judge in four steps. First, gather examples and evidence. The ticket asks, “How many people logged in today?” Without it, counting logins would make sense too. |
| l06 | This table holds only today’s logins. Each user has a unique ID. Lin logged in twice and Zhou once. The original query counts three rows. Counting distinct IDs gives us two. |
| l07 | An assertion checks whether the query returns two. We’re grading the comment, “Count each user ID once.” Does it explain why we counted an extra person? |
| l08 | Group real code and comments by ticket. Have engineers grade one set independently and compare notes. Save the other tickets for testing. Keep them out of prompt tuning. |

### s4 Define a pass（章节 lens）
| 句号 | English |
|---|---|
| l09 | Second, define a pass. In one batch, we had a model grade the same Chinese comment two ways. Did it give the right fix? Yes. Did it explain the overcount? No. |
| l10 | Ask “Was it helpful?” and a fix might be enough. Our rubric requires two points. The query counts the same person again each time they log in. That makes the user count too high. |
| l11 | “Lin logged in twice and got counted as two people. That puts the total one too high.” The judge passed this comment. It explains both cause and effect without suggesting a fix. |

### s5 Check the judge’s response（章节 real）
| 句号 | English |
|---|---|
| l12 | Third, call the judge and check its response. Send the ticket, original query, data and test results as context. Keep the criteria separate. Treat the comment as data in its own field. |
| l13 | Ask for a verdict, a quote and a reason in JSON. The judge rejected our first comment. The quote translates to “Count each user ID once.” It gave a fix without explaining the overcount. |
| l14 | Check the format. Accept only pass, fail or abstain. A pass or fail needs an exact quote from the comment. “Actual three, expected two” comes from the test, so that response is invalid. |
| l15 | If a missing ticket prevents a decision, have the judge abstain and say what’s missing. The quote can be null. Track abstentions and invalid replies separately for human review. With all the evidence available, a missing explanation is a fail. |

### s6 Test the judge（章节 fix）
| 句号 | English |
|---|---|
| l16 | Fourth, test the judge. An exact quote doesn’t guarantee a correct verdict. Have engineers grade the reserved cases independently using both criteria. Resolve disagreements against the original text. Give the model the same evidence without the human labels, then compare. |
| l17 | How many inadequate explanations slipped through? How many good ones got blocked? Suppose engineers approve ninety out of a hundred comments. A program that passes everything gets ninety percent agreement and misses all ten failures. |
| l18 | Check how many cases get a valid pass or fail. A judge that always abstains makes no wrong calls, but people still have to read every comment. |
| l19 | Did a fix without an explanation slip through? Add our two earlier examples to the prompt. Explain why the one-line fix fails and the comment about Lin passes. Retest on fresh cases. |
| l20 | Once both error rates and the review workload are acceptable, keep the judge’s model version and prompt fixed. Next time you update your assistant, run both versions on the same code. Grade each comment separately and spot-check the cases where verdicts changed. |
| l21 | “Count each user ID once.” Good fix. No explanation. Decide which matters, test whether your judge can tell the difference, then use it to grade comments in batches. |
