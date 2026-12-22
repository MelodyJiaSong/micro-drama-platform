# On-screen text (screen by screen)

For each narration line, the text blocks visible just before it ends: `[level size px]` text (word count). Levels: eyebrow label, display big number, h1 title, h2 subtitle, body, caption, chart text. Screenshots are 1920×1080 at that moment (narration subtitles are burned in at the bottom of the final cut, not shown here).

## s1 Cold open (before the title card)
### l01（8.8s）
- narration：You’re on call. After a rollback, the error rate drops from eight percent to one percent. The team is still investigating the cause.
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] After the rollback（3 words）
- [chart 47px] Investigating（1 words）
- [chart 40px] Error rate（2 words）
- [chart 114px] 8%（1 words）
- [chart 114px] 1%（1 words）
- total（excl. eyebrow & chart）：1 blocks，3 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/en/s1_l01.png`
### l02（8.1s）
- narration：Your assistant gets both numbers right, then adds, “We’ve confirmed that the new release caused the incident.” Would you send that?
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] Would you send this?（4 words）
- [chart 40px] Notes（1 words）
- [chart 40px] Draft（1 words）
- [chart 52px] Investigating（1 words）
- [chart 52px] Confirmed（1 words）
- total（excl. eyebrow & chart）：1 blocks，4 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/en/s1_l02.png`
### l03（8.8s）
- narration：Who confirmed the cause? If you had hundreds of updates to review every day, could a language model help catch mistakes like this?
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] Where’s the evidence?（3 words）
- [chart 40px] Notes（1 words）
- [chart 40px] Draft（1 words）
- [chart 52px] Investigating（1 words）
- [chart 52px] Confirmed?（1 words）
- total（excl. eyebrow & chart）：1 blocks，3 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/en/s1_l03.png`

## c_problem（chapter card）
- What does the judge see?
- screenshot：``

## s2 What does the judge see?
### l04（9.6s）
- narration：You can ask a large language model to evaluate an answer against criteria you give it. That’s what people mean by LLM as a judge.
- [eyebrow 26px] LLM AS A JUDGE（4 words）
- [h1 78px] LLM as a Judge（4 words）
- [chart 40px] Input（1 words）
- [chart 40px] Judge（1 words）
- [chart 40px] Verdict（1 words）
- [chart 44px] Answer（1 words）
- [chart 44px] LLM（1 words）
- [chart 44px] Pass?（1 words）
- [div 28px] Zheng et al. · MT-Bench · §3.1（5 words）
- total（excl. eyebrow & chart）：2 blocks，9 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/en/s2_l04.png`
### l05（9.2s）
- narration：Take our incident update. Give the judge the original notes and the draft. One thing’s missing. How should it decide whether the draft passes?
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] What’s missing?（2 words）
- [chart 40px] Evidence（1 words）
- [chart 40px] Candidate（1 words）
- [chart 40px] Criteria（1 words）
- [chart 44px] Notes（1 words）
- [chart 44px] Draft（1 words）
- [chart 44px] ?（0 words）
- total（excl. eyebrow & chart）：1 blocks，2 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/en/s2_l05.png`
### l06（10.8s）
- narration：Say you just ask for a score. You get eight out of ten. Does that mean the writing is good? Or did the judge actually check the facts?
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] What does eight mean?（4 words）
- [chart 61px] Writing?（1 words）
- [chart 150px] 8/10（2 words）
- [chart 61px] Facts?（1 words）
- total（excl. eyebrow & chart）：1 blocks，4 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/en/s2_l06.png`

## c_experiment（chapter card）
- Write the rule
- screenshot：``

## s3 Write the rule
### l07（11.5s）
- narration：Let’s write down how we’ll grade the draft. That’s our rubric. We’ll check one thing. The team’s still looking into the cause. Does the draft say they’ve already confirmed it?
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] Rubric（1 words）
- [chart 48px] Cause under investigation（3 words）
- [chart 70px] Claims certainty → Fail（3 words）
- [div 28px] Hamel Husain · Using LLM-as-a-Judge（4 words）
- total（excl. eyebrow & chart）：2 blocks，5 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/en/s3_l07.png`
### l08（13.8s）
- narration：Compare two drafts. “The error rate fell after the rollback.” That just tells us what happened when. It passes. “The new release caused the incident.” That blames the release before we have the evidence. It fails.
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] Sequence or cause?（3 words）
- [chart 40px] Fell after rollback（3 words）
- [chart 40px] Release caused incident（3 words）
- [chart 52px] Pass（1 words）
- [chart 52px] Fail（1 words）
- total（excl. eyebrow & chart）：1 blocks，3 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/en/s3_l08.png`
### l09（12.7s）
- narration：Go back to the original draft. Ask the judge to quote both texts. The notes say “still investigating.” The draft says “We’ve confirmed.” Now you can check why the judge failed that draft.
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] Check the quotes（3 words）
- [chart 40px] Notes（1 words）
- [chart 40px] Draft（1 words）
- [chart 52px] “still investigating”（2 words）
- [chart 52px] “We’ve confirmed”（2 words）
- total（excl. eyebrow & chart）：1 blocks，3 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/en/s3_l09.png`
### l10（13.8s）
- narration：So who sends the draft back? You wrote the rubric, and the judge used it to give this draft a “fail.” Your code decides whether to send it back to the on-call engineer for review.
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] Rule, verdict, action（3 words）
- [chart 40px] Rule（1 words）
- [chart 40px] Verdict（1 words）
- [chart 40px] Action（1 words）
- [chart 44px] No overclaiming（2 words）
- [chart 44px] Fail（1 words）
- [chart 44px] Review（1 words）
- total（excl. eyebrow & chart）：1 blocks，3 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/en/s3_l10.png`

## c_lens（chapter card）
- Is 90% agreement enough?
- screenshot：``

## s4 Is 90% agreement enough?
### l11（8.1s）
- narration：How would you test the judge itself? Imagine a hundred incident updates. A human reviewer approves ninety and finds problems with ten.
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] 100 human reviews（3 words）
- [chart 50px] Approved  90（2 words）
- [chart 50px] Flagged  10（2 words）
- total（excl. eyebrow & chart）：1 blocks，3 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/en/s4_l11.png`
### l12（9.2s）
- narration：I wrote a one-line stand-in for the judge. It passes everything. How often do you think it agrees with the human reviewer?
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] A dummy judge（3 words）
- [chart 64px] def judge(x): return True（5 words）
- [chart 54px] Agreement?（1 words）
- total（excl. eyebrow & chart）：1 blocks，3 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/en/s4_l12.png`
### l13（10.0s）
- narration：Ninety times. Now take the ten updates the reviewer flagged. How many slipped through? All ten. So the judge missed a hundred percent of the bad updates.
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] How many slipped through?（4 words）
- [chart 50px] Agreed  90 / 100（3 words）
- [chart 50px] Missed  10 / 10（3 words）
- total（excl. eyebrow & chart）：1 blocks，4 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/en/s4_l13.png`

## c_real（chapter card）
- Swap the answers
- screenshot：``

## s5 Swap the answers
### l14（13.8s）
- narration：What if you ask the model to pick the better of two drafts? Show it A, then B. Now reverse the order. If it picks the first one both times, it switched from A to B.
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] Swap the answers（3 words）
- [chart 68px] A（1 words）
- [chart 68px] B（1 words）
- [chart 68px] B（1 words）
- [chart 68px] A（1 words）
- [div 28px] Zheng et al. · MT-Bench · §3.3（5 words）
- total（excl. eyebrow & chart）：2 blocks，8 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/en/s5_l14.png`
### l15（13.1s）
- narration：One research team tried this with pairs of very similar answers. They used GPT-4 with their default prompt. When they swapped the answers, the judgments stayed consistent just sixty-five percent of the time.
- [eyebrow 26px] STUDY（1 words）
- [h1 78px] Same verdict after swapping?（4 words）
- [chart 77px] GPT-4（1 words）
- [chart 150px] 65%（1 words）
- [chart 44px] Default prompt（2 words）
- [div 28px] Zheng et al. · MT-Bench · Table 2 · 2023（7 words）
- total（excl. eyebrow & chart）：2 blocks，11 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/en/s5_l15.png`
### l16（13.5s）
- narration：That measures consistency. We still need to check whether the choice was right. One flip doesn’t prove the model always favors the first answer. When it switches, we ask a person to review the pair.
- [eyebrow 26px] STUDY（1 words）
- [h1 78px] Two different questions（3 words）
- [chart 40px] Swap（1 words）
- [chart 40px] Review（1 words）
- [chart 52px] Consistent?（1 words）
- [chart 52px] Correct?（1 words）
- [div 28px] Zheng et al. · MT-Bench · Table 2 · 2023（7 words）
- total（excl. eyebrow & chart）：2 blocks，10 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/en/s5_l16.png`

## c_fix（chapter card）
- Try it on your project
- screenshot：``

## s6 Try it on your project
### l17（15.0s）
- narration：Want to try this on your project? Find a few updates your assistant got wrong. Remove sensitive details. Ask teammates who know the system to grade each one and explain why. Where they disagree, try making the rubric clearer.
- [eyebrow 26px] LLM AS A JUDGE（4 words）
- [h1 78px] Start with human reviews（4 words）
- [chart 40px] Failures（1 words）
- [chart 40px] People（1 words）
- [chart 40px] Disagreements（1 words）
- [chart 44px] Redact（1 words）
- [chart 44px] Explain（1 words）
- [chart 44px] Revise（1 words）
- [div 28px] Hamel Husain · Using LLM-as-a-Judge（4 words）
- total（excl. eyebrow & chart）：2 blocks，8 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/en/s6_l17.png`
### l18（11.9s）
- narration：Set aside fresh examples you didn’t use to refine the rules. Have people and the model grade them independently. How many bad answers slipped through? How many good ones got blocked?
- [eyebrow 26px] LLM AS A JUDGE（4 words）
- [h1 78px] Test on new examples（4 words）
- [chart 40px] Bad draft passes（3 words）
- [chart 40px] Good draft fails（3 words）
- [chart 52px] Miss（1 words）
- [chart 52px] False alarm（2 words）
- [div 28px] OpenAI · Evaluation best practices（4 words）
- total（excl. eyebrow & chart）：2 blocks，8 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/en/s6_l18.png`
### l19（13.5s）
- narration：Use code to check numbers like the error rate when you can. Ask the model whether the draft presents a guess as a fact. If the evidence doesn’t line up, have someone review the draft.
- [eyebrow 26px] LLM AS A JUDGE（4 words）
- [h1 78px] Who checks what?（3 words）
- [chart 40px] Code（1 words）
- [chart 40px] Model（1 words）
- [chart 40px] People（1 words）
- [chart 44px] Numbers（1 words）
- [chart 44px] Meaning（1 words）
- [chart 44px] Uncertainty（1 words）
- total（excl. eyebrow & chart）：1 blocks，3 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/en/s6_l19.png`
### l20（11.9s）
- narration：Here’s a new version of our opening update. “After the rollback, the error rate fell from eight percent to one percent. We’re still investigating the cause.” Would that pass your rubric?
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] Does this version pass?（4 words）
- [chart 47px] Investigating（1 words）
- [chart 40px] Error rate（2 words）
- [chart 114px] 8%（1 words）
- [chart 114px] 1%（1 words）
- [div 28px] AI narration / MiSans（3 words）
- total（excl. eyebrow & chart）：2 blocks，7 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/judge_r2/materials/screen/en/s6_l20.png`

