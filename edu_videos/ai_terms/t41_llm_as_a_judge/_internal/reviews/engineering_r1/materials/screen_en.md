# On-screen text (screen by screen)

For each narration line, the text blocks visible just before it ends: `[level size px]` text (word count). Levels: eyebrow label, display big number, h1 title, h2 subtitle, body, caption, chart text. Screenshots are 1920×1080 at that moment (narration subtitles are burned in at the bottom of the final cut, not shown here).

## s1 Cold open (before the title card)
### l01（6.9s）
- narration：LLM as a judge means using a large language model to grade an answer against criteria you set.
- [eyebrow 28px] Definition（1 words）
- [eyebrow 28px] AI Glossary（2 words）
- [h1 77px] LLM as a judge（4 words）
- [chart 49px] Answer（1 words）
- [chart 77px] Verdict（1 words）
- [chart 52px] LLM（1 words）
- [chart 46px] + Criteria（1 words）
- [div 28px] Zheng et al. / MT-Bench §3（5 words）
- total（excl. eyebrow & chart）：2 blocks，9 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r1/materials/screen/en/s1_l01.png`
### l02（9.6s）
- narration：A coding assistant writes, “Count each user ID once.” The fix works. Does the comment explain the bug? A second model call grades that comment.
- [eyebrow 28px] Definition（1 words）
- [eyebrow 28px] Code review（2 words）
- [h1 77px] Does the fix explain the bug?（6 words）
- [chart 55px] “Count each user ID once”（5 words）
- [chart 49px] Assistant（1 words）
- [chart 49px] Judge（1 words）
- total（excl. eyebrow & chart）：1 blocks，6 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r1/materials/screen/en/s1_l02.png`

## s2 How do people and models compare?
### l03（10.4s）
- narration：Ask two engineers, “Would you accept this comment?” One says, “Sure, the fix works.” The other says, “How can it pass if it never explains the bug?”
- [eyebrow 28px] People and models（3 words）
- [eyebrow 28px] Code review（2 words）
- [h1 77px] Two engineers, two criteria（4 words）
- [chart 40px] Engineer A（2 words）
- [chart 40px] Engineer B（2 words）
- [chart 54px] The fix works（3 words）
- [chart 54px] No explanation（2 words）
- total（excl. eyebrow & chart）：1 blocks，4 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r1/materials/screen/en/s2_l03.png`
### l04（16.5s）
- narration：A teammate can ask you or check the ticket. Our judge has no tools, so you have to supply it. Rereading hundreds of comments takes time. A model can grade in batches, but vague rules can make one mistake recur hundreds of times.
- [eyebrow 28px] People and models（3 words）
- [eyebrow 28px] Code review（2 words）
- [h1 77px] People and models（3 words）
- [chart 40px] Engineer（1 words）
- [chart 40px] Our judge（2 words）
- [chart 49px] Can ask for context（4 words）
- [chart 49px] Sees supplied inputs（3 words）
- total（excl. eyebrow & chart）：1 blocks，3 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r1/materials/screen/en/s2_l04.png`

## c_experiment（chapter card）
- Gather examples and evidence
- screenshot：``

## s3 Gather examples and evidence
### l05（10.8s）
- narration：Let’s build a judge in four steps. First, gather examples and evidence. The ticket asks, “How many people logged in today?” Without it, counting logins makes sense too.
- [eyebrow 28px] 01 / Gather examples and evidence（5 words）
- [eyebrow 28px] Code review（2 words）
- [h1 77px] People or logins?（3 words）
- [chart 59px] How many people logged in today?（6 words）
- [chart 60px] People（1 words）
- [chart 60px] Logins（1 words）
- total（excl. eyebrow & chart）：1 blocks，3 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r1/materials/screen/en/s3_l05.png`
### l06（11.9s）
- narration：This table holds only today’s logins. Each user has a unique ID. Lin logged in twice and Zhou once. The original query counts three rows. Counting distinct IDs gives us two.
- [eyebrow 28px] 01 / Gather examples and evidence（5 words）
- [eyebrow 28px] SQLite run（2 words）
- [h1 77px] Three logins, two people（4 words）
- [chart 43px] Lin（1 words）
- [chart 40px] 09:00（2 words）
- [chart 83px] 3（1 words）
- [chart 46px] COUNT(*)（1 words）
- [chart 43px] Lin（1 words）
- [chart 40px] 14:00（2 words）
- [chart 83px] 2（1 words）
- [chart 46px] COUNT(DISTINCT user_id)（4 words）
- [chart 43px] Zhou（1 words）
- [chart 40px] 16:00（2 words）
- [div 28px] SQLite / Built-in Aggregate Functions（4 words）
- total（excl. eyebrow & chart）：2 blocks，8 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r1/materials/screen/en/s3_l06.png`
### l07（10.0s）
- narration：An assertion checks whether the query returns two. We’re grading the comment, “Count each user ID once.” Does it explain why we counted an extra person?
- [eyebrow 28px] 01 / Gather examples and evidence（5 words）
- [eyebrow 28px] Code review（2 words）
- [h1 77px] What are we testing?（4 words）
- [chart 40px] Assertion（1 words）
- [chart 40px] Comment（1 words）
- [chart 54px] result == 2（2 words）
- [chart 54px] Why the overcount?（3 words）
- total（excl. eyebrow & chart）：1 blocks，4 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r1/materials/screen/en/s3_l07.png`
### l08（10.8s）
- narration：Group real code and comments by ticket. Reserve some tickets for testing and keep them out of prompt tuning. Have engineers grade the rest independently and compare notes.
- [eyebrow 28px] 01 / Gather examples and evidence（5 words）
- [eyebrow 28px] Code review（2 words）
- [h1 77px] Split by ticket（3 words）
- [chart 40px] Development（1 words）
- [chart 40px] Testing（1 words）
- [chart 49px] Trial reviews（2 words）
- [chart 49px] Reserved tickets（2 words）
- [div 28px] Hamel Husain / Using LLM-as-a-Judge（4 words）
- total（excl. eyebrow & chart）：2 blocks，7 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r1/materials/screen/en/s3_l08.png`

## c_lens（chapter card）
- Define a pass
- screenshot：``

## s4 Define a pass
### l09（9.6s）
- narration：Second, define a pass. We asked the model to grade the original Chinese comment two ways. Correct fix? Yes. Did it explain the overcount? No.
- [eyebrow 28px] 02 / Define a pass（4 words）
- [eyebrow 28px] Recorded verdict（2 words）
- [h1 77px] One comment, two verdicts（4 words）
- [chart 55px] “Count each user ID once”（5 words）
- [chart 40px] Correct fix（2 words）
- [chart 40px] Explains the bug（3 words）
- [chart 53px] Pass（1 words）
- [chart 53px] Fail（1 words）
- [div 28px] Translated from one batch of Chinese reviews（7 words）
- total（excl. eyebrow & chart）：2 blocks，11 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r1/materials/screen/en/s4_l09.png`
### l10（11.9s）
- narration：“Was it helpful?” might reward a fix alone. Our rubric requires the comment to explain two things. Repeat logins count the same person more than once. That inflates the user count.
- [eyebrow 28px] 02 / Define a pass（4 words）
- [eyebrow 28px] Code review（2 words）
- [h1 77px] What counts as an explanation?（5 words）
- [chart 40px] Cause（1 words）
- [chart 40px] Effect（1 words）
- [chart 40px] Pass（1 words）
- [chart 49px] Counted twice（2 words）
- [chart 49px] Total too high（3 words）
- [chart 49px] Both stated（2 words）
- total（excl. eyebrow & chart）：1 blocks，5 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r1/materials/screen/en/s4_l10.png`
### l11（12.3s）
- narration：“Lin logged in twice and got counted as two people. That puts the total one too high.” The judge passed this comment. It explains both cause and effect without suggesting a fix.
- [eyebrow 28px] 02 / Define a pass（4 words）
- [eyebrow 28px] Recorded verdict（2 words）
- [h1 77px] Why does this pass?（4 words）
- [chart 55px] Lin counted twice（3 words）
- [chart 58px] Pass（1 words）
- [chart 55px] One extra person（3 words）
- [div 28px] Translated from the Chinese review（5 words）
- total（excl. eyebrow & chart）：2 blocks，9 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r1/materials/screen/en/s4_l11.png`

## c_real（chapter card）
- Check the judge’s response
- screenshot：``

## s5 Check the judge’s response
### l12（11.9s）
- narration：Third, call the judge and check its response. Send the ticket, query, data and test results as context. Keep the rubric separate. Put the comment in its own field as data.
- [eyebrow 28px] 03 / Check the judge’s response（5 words）
- [eyebrow 28px] Code review（2 words）
- [h1 77px] What does the judge see?（5 words）
- [chart 43px] Context（1 words）
- [chart 43px] Ticket · Query · Data · Tests（4 words）
- [chart 59px] Judge（1 words）
- [chart 43px] Criteria（1 words）
- [chart 43px] Cause + effect（2 words）
- [chart 43px] Input（1 words）
- [chart 43px] Review comment（2 words）
- total（excl. eyebrow & chart）：1 blocks，5 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r1/materials/screen/en/s5_l12.png`
### l13（13.5s）
- narration：Ask for a verdict, a quote and a reason in JSON. The judge rejected our first comment. Its quote translates to “Count each user ID once.” The comment gave a fix without explaining the overcount.
- [eyebrow 28px] 03 / Check the judge’s response（5 words）
- [eyebrow 28px] Recorded verdict（2 words）
- [h1 77px] Read the JSON response（4 words）
- [chart 47px] FAIL（1 words）
- [chart 42px] Verdict（1 words）
- [chart 47px] Count each user ID once.（5 words）
- [chart 42px] Quote（1 words）
- [chart 47px] Fix without explanation（3 words）
- [chart 42px] Reason（1 words）
- [div 28px] Translated and abridged from the Chinese review（7 words）
- total（excl. eyebrow & chart）：2 blocks，11 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r1/materials/screen/en/s5_l13.png`
### l14（13.8s）
- narration：Check the format. Accept only pass, fail or abstain. A pass or fail requires an exact quote from the comment. Suppose it quotes “Actual three, expected two.” That’s from the test, so the response is invalid.
- [eyebrow 28px] 03 / Check the judge’s response（5 words）
- [eyebrow 28px] Code review（2 words）
- [h1 77px] Where’s that quote from?（4 words）
- [chart 55px] “Actual 3, expected 2”（4 words）
- [chart 58px] Invalid（1 words）
- [chart 45px] From the test（3 words）
- [chart 45px] Not in review（3 words）
- total（excl. eyebrow & chart）：1 blocks，4 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r1/materials/screen/en/s5_l14.png`
### l15（13.5s）
- narration：If a missing ticket prevents a decision, abstain, say what’s missing and allow a null quote. Track abstentions and invalid replies separately for human review. Given enough evidence, an unexplained bug means the comment fails.
- [eyebrow 28px] 03 / Check the judge’s response（5 words）
- [eyebrow 28px] Code review（2 words）
- [h1 77px] Missing evidence or missing explanation?（5 words）
- [chart 40px] Missing ticket（2 words）
- [chart 40px] Bad quote（2 words）
- [chart 40px] No explanation（2 words）
- [chart 49px] Abstain（1 words）
- [chart 49px] Invalid（1 words）
- [chart 49px] Fail（1 words）
- total（excl. eyebrow & chart）：1 blocks，5 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r1/materials/screen/en/s5_l15.png`

## c_fix（chapter card）
- Test the judge
- screenshot：``

## s6 Test the judge
### l16（14.2s）
- narration：Fourth, test the judge. A real quote doesn’t guarantee a correct verdict. Have engineers grade the reserved cases independently using both criteria. Resolve disagreements together. Give the judge the same evidence, hide the labels, then compare verdicts.
- [eyebrow 28px] 04 / Test the judge（4 words）
- [eyebrow 28px] Code review（2 words）
- [h1 77px] Grade independently（2 words）
- [chart 48px] Engineers（1 words）
- [chart 56px] Test cases（2 words）
- [chart 55px] Compare（1 words）
- [chart 48px] Model（1 words）
- [div 28px] OpenAI / Evaluation best practices（4 words）
- total（excl. eyebrow & chart）：2 blocks，6 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r1/materials/screen/en/s6_l16.png`
### l17（15.8s）
- narration：Of the comments engineers rejected, what fraction did the judge pass? Of the ones they approved, what fraction did it block? Say ninety passed and ten failed. A program that passes everything gets ninety percent agreement, yet misses all ten failures.
- [eyebrow 28px] 04 / Test the judge（4 words）
- [eyebrow 28px] Simulation（1 words）
- [h1 77px] What if everything passes?（4 words）
- [chart 65px] 90%（1 words）
- [chart 47px] 90 / 100（2 words）
- [chart 42px] Agreement（1 words）
- [chart 65px] 100%（1 words）
- [chart 47px] 10 / 10（2 words）
- [chart 42px] False passes（2 words）
- [chart 65px] 0%（1 words）
- [chart 47px] 0 / 90（2 words）
- [chart 42px] False fails（2 words）
- [div 28px] Simulated labels / Always-pass program（4 words）
- total（excl. eyebrow & chart）：2 blocks，8 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r1/materials/screen/en/s6_l17.png`
### l18（9.6s）
- narration：What fraction got a valid pass or fail? A judge that always abstains makes no wrong calls, but people still have to read every comment.
- [eyebrow 28px] 04 / Test the judge（4 words）
- [eyebrow 28px] Simulation（1 words）
- [h1 77px] What if it always abstains?（5 words）
- [chart 65px] 0%（1 words）
- [chart 47px] 0 / 100（2 words）
- [chart 42px] Decisions（1 words）
- [chart 65px] 100%（1 words）
- [chart 47px] 100 / 100（2 words）
- [chart 42px] To review（2 words）
- [div 28px] Simulated labels / Always-abstain program（4 words）
- total（excl. eyebrow & chart）：2 blocks，9 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r1/materials/screen/en/s6_l18.png`
### l19（12.7s）
- narration：Did a fix without an explanation slip through? Add our two earlier examples to the prompt. Explain why the one-line fix fails and the comment about Lin passes. Retest on fresh cases.
- [eyebrow 28px] 04 / Test the judge（4 words）
- [eyebrow 28px] Code review（2 words）
- [h1 77px] Teach the distinction（3 words）
- [chart 40px] Just a fix（3 words）
- [chart 40px] Explains why（2 words）
- [chart 40px] Fresh cases（2 words）
- [chart 49px] Fail（1 words）
- [chart 49px] Pass（1 words）
- [chart 49px] Retest（1 words）
- total（excl. eyebrow & chart）：1 blocks，3 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r1/materials/screen/en/s6_l19.png`
### l20（14.2s）
- narration：Once both error rates and the review workload are acceptable, freeze the judge version and prompt. When you update the assistant, run both versions on the same code. Grade each comment separately and spot-check changed verdicts.
- [eyebrow 28px] 04 / Test the judge（4 words）
- [eyebrow 28px] Code review（2 words）
- [h1 77px] Same judge, updated assistant（4 words）
- [chart 40px] Same code（2 words）
- [chart 40px] Same judge（2 words）
- [chart 40px] Changed verdicts（2 words）
- [chart 49px] Two versions（2 words）
- [chart 49px] Grade each（2 words）
- [chart 49px] Spot-check（1 words）
- total（excl. eyebrow & chart）：1 blocks，4 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r1/materials/screen/en/s6_l20.png`
### l21（10.8s）
- narration：“Count each user ID once.” Good fix. No explanation. Decide which matters, test whether your judge can tell the difference, then use it to grade comments in batches.
- [eyebrow 28px] 04 / Test the judge（4 words）
- [eyebrow 28px] Code review（2 words）
- [h1 77px] Correct fix, no explanation（4 words）
- [chart 55px] “Count each user ID once”（5 words）
- [chart 57px] Correct fix（2 words）
- [chart 57px] No explanation（2 words）
- [div 28px] AI narration / MiSans（3 words）
- total（excl. eyebrow & chart）：2 blocks，7 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r1/materials/screen/en/s6_l21.png`

