# Narration (in playback order)

Each line: id (spoken duration / pause after): exactly what the narrator says. [On screen: …] lists the most prominent on-screen text when the line ends, only so you can tell whether words like 'this' or 'on the left' point at something; the visuals are reviewed separately. Title and chapter cards are silent; they only mark scene changes.

## Cold open (before the title card)
- l01（6.9s / pause 0.4s）：LLM as a judge means using a large language model to grade an answer against criteria you set.  [On screen: 「LLM as a judge」, 「Zheng et al. / MT-Bench §3」, a chart]
- l02（10.0s）：A coding assistant writes, “Count each user ID once.” The fix works. But does that comment explain the bug? Let’s ask a model to grade it.  [On screen: 「Does the comment explain the bug?」, a chart]

> [On screen: title card (series + episode title)]

## How do people and models compare?
- l03（10.4s / pause 0.4s）：Ask two engineers, “Would you accept this comment?” One says, “Sure, the fix works.” The other says, “How can it pass if it never explains the bug?”  [On screen: 「Two engineers, two criteria」, a chart]
- l04（17.3s）：A teammate can check the ticket or ask you. Our judge has no tools, so we have to give it the ticket. Grading hundreds of comments in batches saves time. But one vague rule can make the judge repeat the same mistake across the batch.  [On screen: 「People versus models」, a chart]

> [On screen: chapter card “Gather examples and evidence”]

## Gather examples and evidence
- l05（11.2s / pause 0.3s）：Let’s build a judge in four steps. We’ll start with that ticket. It asks, “How many people logged in today?” Without that question, counting logins would make sense too.  [On screen: 「People or logins?」, a chart]
- l06（11.9s / pause 0.3s）：This table holds only today’s logins. Each user has a unique ID. Lin logged in twice and Zhou once. The original query counts three rows. Counting distinct IDs gives us two.  [On screen: 「Three logins, two people」, 「SQLite / Built-in Aggregate Functions」, a chart]
- l07（10.0s / pause 0.3s）：An assertion checks whether the query returns two. We’re grading the comment, “Count each user ID once.” Does it explain why we counted an extra person?  [On screen: 「What are we testing?」, a chart]
- l08（11.9s）：Keep each ticket with its code and comments. Set some tickets aside for testing. Don’t use those to tune the judge’s instructions. Have engineers grade the rest independently and compare notes.  [On screen: 「Split by ticket」, 「Hamel Husain / Using LLM-as-a-Judge」, a chart]

> [On screen: chapter card “What counts as a pass?”]

## What counts as a pass?
- l09（15.4s / pause 0.4s）：In step two, we decide what counts as a pass. We asked two questions about the same comment in Chinese. Did it suggest a fix that works? The judge said yes. Did it explain the bug? The judge said no.  [On screen: 「“Count each user ID once.”」, 「Translated from one batch of Chinese reviews」, a chart]
- l10（13.1s / pause 0.4s）：Ask “Was it helpful?” and a fix alone might pass. Our rubric asks for two things. When someone logs in twice, the original query counts them twice. That makes the user count too high.  [On screen: 「What counts as an explanation?」, a chart]
- l11（12.3s）：“Lin logged in twice and got counted as two people. That puts the total one too high.” The judge passed this comment. It explains both cause and effect without suggesting a fix.  [On screen: 「Why does this pass?」, 「Translated from the Chinese review」, a chart]

> [On screen: chapter card “Check the judge’s response”]

## Check the judge’s response
- l12（13.1s / pause 0.3s）：Now for step three. What do we send the judge? The ticket, query, data and test results give it context. We keep the rubric separate. The comment goes in its own field as data.  [On screen: 「What does the judge see?」, a chart]
- l13（13.5s / pause 0.4s）：Ask for a verdict, a quote and a reason in JSON. The judge rejected our first comment. Its quote translates to “Count each user ID once.” The comment gave a fix without explaining the overcount.  [On screen: 「JSON verdict · FAIL」, 「Translated and abridged from the Chinese review」, a chart]
- l14（13.8s / pause 0.3s）：Check the format. Accept only pass, fail or abstain. A pass or fail requires an exact quote from the comment. Suppose it quotes “Actual three, expected two.” That’s from the test, so the response is invalid.  [On screen: 「Where’s that quote from?」, a chart]
- l15（15.4s）：If the judge needs the missing ticket to decide, it should abstain and say why. Then we can accept a null quote. Track abstentions and invalid replies separately for human review. With enough evidence, a missing explanation is a fail.  [On screen: 「Three different outcomes」, a chart]

> [On screen: chapter card “Test the judge”]

## Test the judge
- l16（16.9s / pause 0.4s）：A real quote can still back up a wrong verdict. For step four, have engineers grade the saved comments independently. Did each explain the double count and its effect? Resolve disagreements. Give the judge the same evidence, hide the engineers’ answers, then compare verdicts.  [On screen: 「Grade independently」, 「OpenAI / Evaluation best practices」, a chart]
- l17（15.4s / pause 0.3s）：Of the comments engineers rejected, what fraction slipped through? Of the ones they approved, what fraction did the judge block? Suppose engineers passed ninety and failed ten. Approve everything and you get ninety percent agreement while missing all ten failures.  [On screen: 「Can we trust 90% agreement?」, 「Simulated labels / Always-pass program」, a chart]
- l18（9.6s / pause 0.4s）：What fraction got a valid pass or fail? A judge that always abstains makes no wrong calls, but people still have to read every comment.  [On screen: 「What if it always abstains?」, 「Simulated labels / Always-abstain program」, a chart]
- l19（12.7s / pause 0.4s）：Did a fix without an explanation slip through? Add our two earlier examples to the prompt. Explain why the one-line fix fails and the comment about Lin passes. Retest on fresh cases.  [On screen: 「Add examples, then retest」, a chart]
- l20（15.0s / pause 0.4s）：Once both error rates and the review workload are acceptable, keep the judge model and prompt fixed. Run the old and new assistants on the same code. Grade each comment separately and spot-check cases where the verdict changed.  [On screen: 「Same judge, updated assistant」, a chart]
- l21（10.8s）：“Count each user ID once.” Good fix. No explanation. Your team sets the standard. Test whether the model can spot that difference before you use it at scale.  [On screen: 「Test before you scale」, 「AI narration / MiSans」, a chart]

