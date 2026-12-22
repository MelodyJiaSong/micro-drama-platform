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
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/en/s1_l01.png`
### l02（10.0s）
- narration：A coding assistant writes, “Count each user ID once.” The fix works. But does that comment explain the bug? Let’s ask a model to grade it.
- [eyebrow 28px] Definition（1 words）
- [eyebrow 28px] Code review（2 words）
- [h1 77px] Does the comment explain the bug?（6 words）
- [chart 55px] “Count each user ID once.”（5 words）
- [chart 49px] Assistant（1 words）
- [chart 49px] Judge（1 words）
- total（excl. eyebrow & chart）：1 blocks，6 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/en/s1_l02.png`

## s2 How do people and models compare?
### l03（10.4s）
- narration：Ask two engineers, “Would you accept this comment?” One says, “Sure, the fix works.” The other says, “How can it pass if it never explains the bug?”
- [eyebrow 28px] People and models（3 words）
- [eyebrow 28px] Code review（2 words）
- [h1 77px] Two engineers, two criteria（4 words）
- [chart 40px] Engineer A（2 words）
- [chart 40px] Engineer B（2 words）
- [chart 54px] Working fix（2 words）
- [chart 54px] No explanation（2 words）
- total（excl. eyebrow & chart）：1 blocks，4 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/en/s2_l03.png`
### l04（17.3s）
- narration：A teammate can check the ticket or ask you. Our judge has no tools, so we have to give it the ticket. Grading hundreds of comments in batches saves time. But one vague rule can make the judge repeat the same mistake across the batch.
- [eyebrow 28px] People and models（3 words）
- [eyebrow 28px] Code review（2 words）
- [h1 77px] People versus models（3 words）
- [chart 40px] Engineer（1 words）
- [chart 40px] Our judge（2 words）
- [chart 49px] Can ask questions（3 words）
- [chart 49px] Supplied context only（3 words）
- total（excl. eyebrow & chart）：1 blocks，3 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/en/s2_l04.png`

## c_experiment（chapter card）
- Gather examples and evidence
- screenshot：``

## s3 Gather examples and evidence
### l05（11.2s）
- narration：Let’s build a judge in four steps. We’ll start with that ticket. It asks, “How many people logged in today?” Without that question, counting logins would make sense too.
- [eyebrow 28px] 01 / Gather examples and evidence（5 words）
- [eyebrow 28px] Code review（2 words）
- [h1 77px] People or logins?（3 words）
- [chart 59px] Today’s unique users（3 words）
- [chart 60px] People（1 words）
- [chart 60px] Logins（1 words）
- total（excl. eyebrow & chart）：1 blocks，3 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/en/s3_l05.png`
### l06（11.9s）
- narration：This table holds only today’s logins. Each user has a unique ID. Lin logged in twice and Zhou once. The original query counts three rows. Counting distinct IDs gives us two.
- [eyebrow 28px] 01 / Gather examples and evidence（5 words）
- [eyebrow 28px] SQLite run（2 words）
- [h1 77px] Three logins, two people（4 words）
- [chart 48px] Lin（1 words）
- [chart 48px] Zhou（1 words）
- [chart 73px] 3（1 words）
- [chart 53px] COUNT(*)（1 words）
- [chart 73px] 2（1 words）
- [chart 53px] COUNT(DISTINCT user_id)（4 words）
- [div 28px] SQLite / Built-in Aggregate Functions（4 words）
- total（excl. eyebrow & chart）：2 blocks，8 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/en/s3_l06.png`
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
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/en/s3_l07.png`
### l08（11.9s）
- narration：Keep each ticket with its code and comments. Set some tickets aside for testing. Don’t use those to tune the judge’s instructions. Have engineers grade the rest independently and compare notes.
- [eyebrow 28px] 01 / Gather examples and evidence（5 words）
- [eyebrow 28px] Code review（2 words）
- [h1 77px] Split by ticket（3 words）
- [chart 40px] Development（1 words）
- [chart 40px] Testing（1 words）
- [chart 49px] Trial reviews（2 words）
- [chart 49px] Held-out tickets（2 words）
- [div 28px] Hamel Husain / Using LLM-as-a-Judge（4 words）
- total（excl. eyebrow & chart）：2 blocks，7 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/en/s3_l08.png`

## c_lens（chapter card）
- What counts as a pass?
- screenshot：``

## s4 What counts as a pass?
### l09（15.4s）
- narration：In step two, we decide what counts as a pass. We asked two questions about the same comment in Chinese. Did it suggest a fix that works? The judge said yes. Did it explain the bug? The judge said no.
- [eyebrow 28px] 02 / What counts as a pass?（6 words）
- [eyebrow 28px] Recorded verdict（2 words）
- [h1 77px] “Count each user ID once.”（5 words）
- [chart 48px] Correct fix?（2 words）
- [chart 48px] Explains why?（2 words）
- [chart 64px] Pass（1 words）
- [chart 64px] Fail（1 words）
- [div 28px] Translated from one batch of Chinese reviews（7 words）
- total（excl. eyebrow & chart）：2 blocks，12 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/en/s4_l09.png`
### l10（13.1s）
- narration：Ask “Was it helpful?” and a fix alone might pass. Our rubric asks for two things. When someone logs in twice, the original query counts them twice. That makes the user count too high.
- [eyebrow 28px] 02 / What counts as a pass?（6 words）
- [eyebrow 28px] Code review（2 words）
- [h1 77px] What counts as an explanation?（5 words）
- [chart 40px] Cause（1 words）
- [chart 40px] Effect（1 words）
- [chart 45px] One person counted twice（4 words）
- [chart 45px] Inflated count（2 words）
- total（excl. eyebrow & chart）：1 blocks，5 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/en/s4_l10.png`
### l11（12.3s）
- narration：“Lin logged in twice and got counted as two people. That puts the total one too high.” The judge passed this comment. It explains both cause and effect without suggesting a fix.
- [eyebrow 28px] 02 / What counts as a pass?（6 words）
- [eyebrow 28px] Recorded verdict（2 words）
- [h1 77px] Why does this pass?（4 words）
- [chart 55px] Lin counted twice（3 words）
- [chart 58px] Pass（1 words）
- [chart 55px] One extra person（3 words）
- [div 28px] Translated from the Chinese review（5 words）
- total（excl. eyebrow & chart）：2 blocks，9 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/en/s4_l11.png`

## c_real（chapter card）
- Check the judge’s response
- screenshot：``

## s5 Check the judge’s response
### l12（13.1s）
- narration：Now for step three. What do we send the judge? The ticket, query, data and test results give it context. We keep the rubric separate. The comment goes in its own field as data.
- [eyebrow 28px] 03 / Check the judge’s response（5 words）
- [eyebrow 28px] Code review（2 words）
- [h1 77px] What does the judge see?（5 words）
- [chart 50px] Context（1 words）
- [chart 59px] Judge（1 words）
- [chart 50px] Rubric（1 words）
- [chart 50px] Comment（1 words）
- total（excl. eyebrow & chart）：1 blocks，5 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/en/s5_l12.png`
### l13（13.5s）
- narration：Ask for a verdict, a quote and a reason in JSON. The judge rejected our first comment. Its quote translates to “Count each user ID once.” The comment gave a fix without explaining the overcount.
- [eyebrow 28px] 03 / Check the judge’s response（5 words）
- [eyebrow 28px] Recorded verdict（2 words）
- [h1 77px] JSON verdict · FAIL（3 words）
- [chart 52px] Count each user ID once.（5 words）
- [chart 44px] quote（1 words）
- [chart 52px] No explanation（2 words）
- [chart 44px] reason（1 words）
- [div 28px] Translated and abridged from the Chinese review（7 words）
- total（excl. eyebrow & chart）：2 blocks，10 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/en/s5_l13.png`
### l14（13.8s）
- narration：Check the format. Accept only pass, fail or abstain. A pass or fail requires an exact quote from the comment. Suppose it quotes “Actual three, expected two.” That’s from the test, so the response is invalid.
- [eyebrow 28px] 03 / Check the judge’s response（5 words）
- [eyebrow 28px] Code review（2 words）
- [h1 77px] Where’s that quote from?（4 words）
- [chart 62px] “Actual 3, expected 2”（4 words）
- [chart 67px] Invalid（1 words）
- [chart 55px] Test（1 words）
- [chart 52px] No match（2 words）
- total（excl. eyebrow & chart）：1 blocks，4 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/en/s5_l14.png`
### l15（15.4s）
- narration：If the judge needs the missing ticket to decide, it should abstain and say why. Then we can accept a null quote. Track abstentions and invalid replies separately for human review. With enough evidence, a missing explanation is a fail.
- [eyebrow 28px] 03 / Check the judge’s response（5 words）
- [eyebrow 28px] Code review（2 words）
- [h1 77px] Three different outcomes（3 words）
- [chart 40px] Insufficient evidence（2 words）
- [chart 40px] Bad quote（2 words）
- [chart 40px] No explanation（2 words）
- [chart 54px] Abstain（1 words）
- [chart 54px] Invalid（1 words）
- [chart 54px] Fail（1 words）
- total（excl. eyebrow & chart）：1 blocks，3 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/en/s5_l15.png`

## c_fix（chapter card）
- Test the judge
- screenshot：``

## s6 Test the judge
### l16（16.9s）
- narration：A real quote can still back up a wrong verdict. For step four, have engineers grade the saved comments independently. Did each explain the double count and its effect? Resolve disagreements. Give the judge the same evidence, hide the engineers’ answers, then compare verdicts.
- [eyebrow 28px] 04 / Test the judge（4 words）
- [eyebrow 28px] Code review（2 words）
- [h1 77px] Grade independently（2 words）
- [chart 48px] Engineers（1 words）
- [chart 56px] Test cases（2 words）
- [chart 55px] Compare（1 words）
- [chart 48px] Model（1 words）
- [div 28px] OpenAI / Evaluation best practices（4 words）
- total（excl. eyebrow & chart）：2 blocks，6 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/en/s6_l16.png`
### l17（15.4s）
- narration：Of the comments engineers rejected, what fraction slipped through? Of the ones they approved, what fraction did the judge block? Suppose engineers passed ninety and failed ten. Approve everything and you get ninety percent agreement while missing all ten failures.
- [eyebrow 28px] 04 / Test the judge（4 words）
- [eyebrow 28px] Simulation（1 words）
- [h1 77px] Can we trust 90% agreement?（5 words）
- [chart 79px] 10 / 10（2 words）
- [chart 43px] False passes（2 words）
- [chart 79px] 0 / 90（2 words）
- [chart 43px] False rejections（2 words）
- [div 28px] Simulated labels / Always-pass program（4 words）
- total（excl. eyebrow & chart）：2 blocks，9 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/en/s6_l17.png`
### l18（9.6s）
- narration：What fraction got a valid pass or fail? A judge that always abstains makes no wrong calls, but people still have to read every comment.
- [eyebrow 28px] 04 / Test the judge（4 words）
- [eyebrow 28px] Simulation（1 words）
- [h1 77px] What if it always abstains?（5 words）
- [chart 79px] 0 / 100（2 words）
- [chart 43px] Decisions（1 words）
- [chart 79px] 100 / 100（2 words）
- [chart 43px] To review（2 words）
- [div 28px] Simulated labels / Always-abstain program（4 words）
- total（excl. eyebrow & chart）：2 blocks，9 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/en/s6_l18.png`
### l19（12.7s）
- narration：Did a fix without an explanation slip through? Add our two earlier examples to the prompt. Explain why the one-line fix fails and the comment about Lin passes. Retest on fresh cases.
- [eyebrow 28px] 04 / Test the judge（4 words）
- [eyebrow 28px] Code review（2 words）
- [h1 77px] Add examples, then retest（4 words）
- [chart 40px] Fix alone（2 words）
- [chart 40px] Cause and effect（3 words）
- [chart 54px] Fail（1 words）
- [chart 54px] Pass（1 words）
- total（excl. eyebrow & chart）：1 blocks，4 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/en/s6_l19.png`
### l20（15.0s）
- narration：Once both error rates and the review workload are acceptable, keep the judge model and prompt fixed. Run the old and new assistants on the same code. Grade each comment separately and spot-check cases where the verdict changed.
- [eyebrow 28px] 04 / Test the judge（4 words）
- [eyebrow 28px] Code review（2 words）
- [h1 77px] Same judge, updated assistant（4 words）
- [chart 40px] Both versions（2 words）
- [chart 40px] Judge（1 words）
- [chart 40px] Changes（1 words）
- [chart 49px] Same code（2 words）
- [chart 49px] Grades each（2 words）
- [chart 49px] Spot-check（1 words）
- total（excl. eyebrow & chart）：1 blocks，4 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/en/s6_l20.png`
### l21（10.8s）
- narration：“Count each user ID once.” Good fix. No explanation. Your team sets the standard. Test whether the model can spot that difference before you use it at scale.
- [eyebrow 28px] 04 / Test the judge（4 words）
- [eyebrow 28px] Code review（2 words）
- [h1 77px] Test before you scale（4 words）
- [chart 55px] “Count each user ID once.”（5 words）
- [chart 57px] Correct fix（2 words）
- [chart 57px] No explanation（2 words）
- [div 28px] AI narration / MiSans（3 words）
- total（excl. eyebrow & chart）：2 blocks，7 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/engineering_r3/materials/screen/en/s6_l21.png`

