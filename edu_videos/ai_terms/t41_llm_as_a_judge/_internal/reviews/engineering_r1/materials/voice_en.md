# Narration (in playback order)

Each line: id (spoken duration / pause after): exactly what the narrator says. [On screen: …] lists the most prominent on-screen text when the line ends, only so you can tell whether words like 'this' or 'on the left' point at something; the visuals are reviewed separately. Title and chapter cards are silent; they only mark scene changes.

## Cold open (before the title card)
- l01（6.9s / pause 0.4s）：LLM as a judge means using a large language model to grade an answer against criteria you set.  [On screen: 「LLM as a judge」, 「Zheng et al. / MT-Bench §3」, a chart]
- l02（9.6s）：A coding assistant writes, “Count each user ID once.” The fix works. Does the comment explain the bug? A second model call grades that comment.  [On screen: 「Does the fix explain the bug?」, a chart]

> [On screen: title card (series + episode title)]

## How do people and models compare?
- l03（10.4s / pause 0.4s）：Ask two engineers, “Would you accept this comment?” One says, “Sure, the fix works.” The other says, “How can it pass if it never explains the bug?”  [On screen: 「Two engineers, two criteria」, a chart]
- l04（16.5s）：A teammate can ask you or check the ticket. Our judge has no tools, so you have to supply it. Rereading hundreds of comments takes time. A model can grade in batches, but vague rules can make one mistake recur hundreds of times.  [On screen: 「People and models」, a chart]

> [On screen: chapter card “Gather examples and evidence”]

## Gather examples and evidence
- l05（10.8s / pause 0.3s）：Let’s build a judge in four steps. First, gather examples and evidence. The ticket asks, “How many people logged in today?” Without it, counting logins makes sense too.  [On screen: 「People or logins?」, a chart]
- l06（11.9s / pause 0.4s）：This table holds only today’s logins. Each user has a unique ID. Lin logged in twice and Zhou once. The original query counts three rows. Counting distinct IDs gives us two.  [On screen: 「Three logins, two people」, 「SQLite / Built-in Aggregate Functions」, a chart]
- l07（10.0s / pause 0.4s）：An assertion checks whether the query returns two. We’re grading the comment, “Count each user ID once.” Does it explain why we counted an extra person?  [On screen: 「What are we testing?」, a chart]
- l08（10.8s）：Group real code and comments by ticket. Reserve some tickets for testing and keep them out of prompt tuning. Have engineers grade the rest independently and compare notes.  [On screen: 「Split by ticket」, 「Hamel Husain / Using LLM-as-a-Judge」, a chart]

> [On screen: chapter card “Define a pass”]

## Define a pass
- l09（9.6s / pause 0.3s）：Second, define a pass. We asked the model to grade the original Chinese comment two ways. Correct fix? Yes. Did it explain the overcount? No.  [On screen: 「One comment, two verdicts」, 「Translated from one batch of Chinese reviews」, a chart]
- l10（11.9s / pause 0.4s）：“Was it helpful?” might reward a fix alone. Our rubric requires the comment to explain two things. Repeat logins count the same person more than once. That inflates the user count.  [On screen: 「What counts as an explanation?」, a chart]
- l11（12.3s）：“Lin logged in twice and got counted as two people. That puts the total one too high.” The judge passed this comment. It explains both cause and effect without suggesting a fix.  [On screen: 「Why does this pass?」, 「Translated from the Chinese review」, a chart]

> [On screen: chapter card “Check the judge’s response”]

## Check the judge’s response
- l12（11.9s / pause 0.3s）：Third, call the judge and check its response. Send the ticket, query, data and test results as context. Keep the rubric separate. Put the comment in its own field as data.  [On screen: 「What does the judge see?」, a chart]
- l13（13.5s / pause 0.3s）：Ask for a verdict, a quote and a reason in JSON. The judge rejected our first comment. Its quote translates to “Count each user ID once.” The comment gave a fix without explaining the overcount.  [On screen: 「Read the JSON response」, 「Translated and abridged from the Chinese review」, a chart]
- l14（13.8s / pause 0.4s）：Check the format. Accept only pass, fail or abstain. A pass or fail requires an exact quote from the comment. Suppose it quotes “Actual three, expected two.” That’s from the test, so the response is invalid.  [On screen: 「Where’s that quote from?」, a chart]
- l15（13.5s）：If a missing ticket prevents a decision, abstain, say what’s missing and allow a null quote. Track abstentions and invalid replies separately for human review. Given enough evidence, an unexplained bug means the comment fails.  [On screen: 「Missing evidence or missing explanation?」, a chart]

> [On screen: chapter card “Test the judge”]

## Test the judge
- l16（14.2s / pause 0.3s）：Fourth, test the judge. A real quote doesn’t guarantee a correct verdict. Have engineers grade the reserved cases independently using both criteria. Resolve disagreements together. Give the judge the same evidence, hide the labels, then compare verdicts.  [On screen: 「Grade independently」, 「OpenAI / Evaluation best practices」, a chart]
- l17（15.8s / pause 0.4s）：Of the comments engineers rejected, what fraction did the judge pass? Of the ones they approved, what fraction did it block? Say ninety passed and ten failed. A program that passes everything gets ninety percent agreement, yet misses all ten failures.  [On screen: 「What if everything passes?」, 「Simulated labels / Always-pass program」, a chart]
- l18（9.6s / pause 0.4s）：What fraction got a valid pass or fail? A judge that always abstains makes no wrong calls, but people still have to read every comment.  [On screen: 「What if it always abstains?」, 「Simulated labels / Always-abstain program」, a chart]
- l19（12.7s / pause 0.4s）：Did a fix without an explanation slip through? Add our two earlier examples to the prompt. Explain why the one-line fix fails and the comment about Lin passes. Retest on fresh cases.  [On screen: 「Teach the distinction」, a chart]
- l20（14.2s / pause 0.4s）：Once both error rates and the review workload are acceptable, freeze the judge version and prompt. When you update the assistant, run both versions on the same code. Grade each comment separately and spot-check changed verdicts.  [On screen: 「Same judge, updated assistant」, a chart]
- l21（10.8s）：“Count each user ID once.” Good fix. No explanation. Decide which matters, test whether your judge can tell the difference, then use it to grade comments in batches.  [On screen: 「Correct fix, no explanation」, 「AI narration / MiSans」, a chart]

