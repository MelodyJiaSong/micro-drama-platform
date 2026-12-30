## s1 What does the judge grade? [cold open]
- l01: LLM as a judge means using a large language model to grade an answer against criteria you set.
- l02: A coding assistant writes, “Count each user ID once.” The fix works. Does the comment explain the bug? A second model call grades that comment.

## s2 How do people and models compare?
- l03: Ask two engineers, “Would you accept this comment?” One says, “Sure, the fix works.” The other says, “How can it pass if it never explains the bug?”
- l04: A teammate can ask you or check the ticket. Our judge has no tools, so you have to supply it. Rereading hundreds of comments takes time. A model can grade in batches, but vague rules can make one mistake recur hundreds of times.

## s3 Gather examples and evidence [chapter:experiment]
- l05: Let’s build a judge in four steps. First, gather examples and evidence. The ticket asks, “How many people logged in today?” Without it, counting logins makes sense too.
- l06: This table holds only today’s logins. Each user has a unique ID. Lin logged in twice and Zhou once. The original query counts three rows. Counting distinct IDs gives us two.
- l07: An assertion checks whether the query returns two. We’re grading the comment, “Count each user ID once.” Does it explain why we counted an extra person?
- l08: Group real code and comments by ticket. Reserve some tickets for testing and keep them out of prompt tuning. Have engineers grade the rest independently and compare notes.

## s4 Define a pass [chapter:lens]
- l09: Second, define a pass. We asked the model to grade the original Chinese comment two ways. Correct fix? Yes. Did it explain the overcount? No.
- l10: “Was it helpful?” might reward a fix alone. Our rubric requires the comment to explain two things. Repeat logins count the same person more than once. That inflates the user count.
- l11: “Lin logged in twice and got counted as two people. That puts the total one too high.” The judge passed this comment. It explains both cause and effect without suggesting a fix.

## s5 Check the judge’s response [chapter:real]
- l12: Third, call the judge and check its response. Send the ticket, query, data and test results as context. Keep the rubric separate. Put the comment in its own field as data.
- l13: Ask for a verdict, a quote and a reason in JSON. The judge rejected our first comment. Its quote translates to “Count each user ID once.” The comment gave a fix without explaining the overcount.
- l14: Check the format. Accept only pass, fail or abstain. A pass or fail requires an exact quote from the comment. Suppose it quotes “Actual three, expected two.” That’s from the test, so the response is invalid.
- l15: If a missing ticket prevents a decision, abstain, say what’s missing and allow a null quote. Track abstentions and invalid replies separately for human review. Given enough evidence, an unexplained bug means the comment fails.

## s6 Test the judge [chapter:fix]
- l16: Fourth, test the judge. A real quote doesn’t guarantee a correct verdict. Have engineers grade the reserved cases independently using both criteria. Resolve disagreements together. Give the judge the same evidence, hide the labels, then compare verdicts.
- l17: Of the comments engineers rejected, what fraction did the judge pass? Of the ones they approved, what fraction did it block? Say ninety passed and ten failed. A program that passes everything gets ninety percent agreement, yet misses all ten failures.
- l18: What fraction got a valid pass or fail? A judge that always abstains makes no wrong calls, but people still have to read every comment.
- l19: Did a fix without an explanation slip through? Add our two earlier examples to the prompt. Explain why the one-line fix fails and the comment about Lin passes. Retest on fresh cases.
- l20: Once both error rates and the review workload are acceptable, freeze the judge version and prompt. When you update the assistant, run both versions on the same code. Grade each comment separately and spot-check changed verdicts.
- l21: “Count each user ID once.” Good fix. No explanation. Decide which matters, test whether your judge can tell the difference, then use it to grade comments in batches.
