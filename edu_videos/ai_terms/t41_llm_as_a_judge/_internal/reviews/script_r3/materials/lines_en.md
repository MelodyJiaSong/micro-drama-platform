# Script (English)

### s1 What does the judge grade?（冷开场）
| 句号 | English |
|---|---|
| l01 | LLM as a judge means using a large language model to grade an answer against criteria you set. You can also give it two answers and ask which is better. |
| l02 | Say you’re building a coding assistant. On the first call, it reviews some code and writes, “Count each user ID once.” On the second call, you ask the model, “Did that comment explain the bug?” |

### s2 How do people and models compare?
| 句号 | English |
|---|---|
| l03 | One engineer might say, “That fix works. I’d pass it.” Another might ask, “How can it pass if it never says what went wrong?” They’re answering different questions. |
| l04 | A teammate can check the ticket or ask you, but rereading hundreds of comments takes time. A model can grade them in batches. Our judge has no tools, so it can’t fetch a missing ticket. With vague criteria, it might repeat one mistake hundreds of times. |

### s3 Gather examples and evidence（章节 experiment）
| 句号 | English |
|---|---|
| l05 | Let’s build our first judge in four steps. First, gather examples and evidence. The ticket for that review asks how many people logged in today. Without it, counting logins would make sense too. |
| l06 | Three records. Lin logged in twice, Zhou once. Run the original query and it counts three rows. Count distinct user IDs and you get two. |
| l07 | An assertion checks whether the query returns two. Our assistant wrote, “Count each user ID once.” Did that explain why we counted an extra person? That’s what we’re grading. |
| l08 | Collect real code and review comments. Have engineers grade them independently. Where they disagree, check the ticket and test results together. Set some cases aside before you start tuning the prompt. |

### s4 Define a pass（章节 lens）
| 句号 | English |
|---|---|
| l09 | Second, define a pass. We tried two questions on that same comment. Is the fix correct? The model passed it. Does it explain the overcount? The model failed it. |
| l10 | “Was this helpful?” leaves too much open. Our rubric requires two things. The comment has to say that repeat logins count the same person more than once, and that this inflates the user count. |
| l11 | Try this one. “Lin logged in twice and got counted as two people. That puts the total one too high.” The judge passed it. It explains both cause and effect without suggesting a fix. |

### s5 Check the judge’s response（章节 real）
| 句号 | English |
|---|---|
| l12 | Third, call the judge and check its response. Give it the ticket, original query, data and test results as context. Keep the rubric separate. Put the comment in its own field and treat it as data. |
| l13 | Ask for three things in JSON. For that first comment, the verdict was fail. The quote was “Count each user ID once.” The reason? It gave a fix without explaining the overcount. |
| l14 | Suppose the judge quotes “Actual three, expected two.” Those numbers came from the test. Have your code check the format and look for the quote in the comment. Even with an exact match, the verdict could be wrong. |
| l15 | If the ticket is missing and the judge can’t decide, have it abstain. Track abstentions and invalid responses separately for human review. A missing explanation in the comment itself is a fail. |

### s6 Test the judge（章节 fix）
| 句号 | English |
|---|---|
| l16 | Fourth, test the judge. Run the cases you saved without showing it the human labels. Compare the verdicts one by one. How many bad comments passed? How many good ones failed? |
| l17 | Why separate them? Imagine engineers passed ninety comments and failed ten. I can write a program that passes everything. It agrees with them ninety percent of the time and misses every bad comment. |
| l18 | Look at the mistakes. Did a fix with no explanation slip through? Add our two contrasting examples to the prompt and explain each verdict. Then test again on fresh cases. |
| l19 | Once both error rates are acceptable, lock the judge’s model version and prompt. Have both assistant versions review the same code. Grade each version separately. Spot-check the cases where the verdict changed. Which got better? Which got worse? |
| l20 | Remember “Count each user ID once”? Good fix. No explanation. Once your team agrees on that distinction and you’ve checked that the judge gets it too, you can use it to check hundreds of explanations. |
