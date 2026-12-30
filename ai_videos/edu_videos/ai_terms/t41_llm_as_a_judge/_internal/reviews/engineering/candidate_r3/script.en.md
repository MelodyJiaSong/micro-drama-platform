## s1 What does the judge grade? [cold open]
- l01: LLM as a judge means using a large language model to grade an answer against criteria you set.
- l02: A coding assistant writes, “Count each user ID once.” The fix works. But does that comment explain the bug? Let’s ask a model to grade it.

## s2 How do people and models compare?
- l03: Ask two engineers, “Would you accept this comment?” One says, “Sure, the fix works.” The other says, “How can it pass if it never explains the bug?”
- l04: A teammate can check the ticket or ask you. Our judge has no tools, so we have to give it the ticket. Grading hundreds of comments in batches saves time. But one vague rule can make the judge repeat the same mistake across the batch.

## s3 Gather examples and evidence [chapter:experiment]
- l05: Let’s build a judge in four steps. We’ll start with that ticket. It asks, “How many people logged in today?” Without that question, counting logins would make sense too.
- l06: This table holds only today’s logins. Each user has a unique ID. Lin logged in twice and Zhou once. The original query counts three rows. Counting distinct IDs gives us two.
- l07: An assertion checks whether the query returns two. We’re grading the comment, “Count each user ID once.” Does it explain why we counted an extra person?
- l08: Keep each ticket with its code and comments. Set some tickets aside for testing. Don’t use those to tune the judge’s instructions. Have engineers grade the rest independently and compare notes.

## s4 What counts as a pass? [chapter:lens]
- l09: In step two, we decide what counts as a pass. We asked two questions about the same comment in Chinese. Did it suggest a fix that works? The judge said yes. Did it explain the bug? The judge said no.
- l10: Ask “Was it helpful?” and a fix alone might pass. Our rubric asks for two things. When someone logs in twice, the original query counts them twice. That makes the user count too high.
- l11: “Lin logged in twice and got counted as two people. That puts the total one too high.” The judge passed this comment. It explains both cause and effect without suggesting a fix.

## s5 Check the judge’s response [chapter:real]
- l12: Now for step three. What do we send the judge? The ticket, query, data and test results give it context. We keep the rubric separate. The comment goes in its own field as data.
- l13: Ask for a verdict, a quote and a reason in JSON. The judge rejected our first comment. Its quote translates to “Count each user ID once.” The comment gave a fix without explaining the overcount.
- l14: Check the format. Accept only pass, fail or abstain. A pass or fail requires an exact quote from the comment. Suppose it quotes “Actual three, expected two.” That’s from the test, so the response is invalid.
- l15: If the judge needs the missing ticket to decide, it should abstain and say why. Then we can accept a null quote. Track abstentions and invalid replies separately for human review. With enough evidence, a missing explanation is a fail.

## s6 Test the judge [chapter:fix]
- l16: A real quote can still back up a wrong verdict. For step four, have engineers grade the saved comments independently. Did each explain the double count and its effect? Resolve disagreements. Give the judge the same evidence, hide the engineers’ answers, then compare verdicts.
- l17: Of the comments engineers rejected, what fraction slipped through? Of the ones they approved, what fraction did the judge block? Suppose engineers passed ninety and failed ten. Approve everything and you get ninety percent agreement while missing all ten failures.
- l18: What fraction got a valid pass or fail? A judge that always abstains makes no wrong calls, but people still have to read every comment.
- l19: Did a fix without an explanation slip through? Add our two earlier examples to the prompt. Explain why the one-line fix fails and the comment about Lin passes. Retest on fresh cases.
- l20: Once both error rates and the review workload are acceptable, keep the judge model and prompt fixed. Run the old and new assistants on the same code. Grade each comment separately and spot-check cases where the verdict changed.
- l21: “Count each user ID once.” Good fix. No explanation. Your team sets the standard. Test whether the model can spot that difference before you use it at scale.
