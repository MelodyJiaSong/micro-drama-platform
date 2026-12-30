# On-screen text (screen by screen)

For each narration line, the text blocks visible just before it ends: `[level size px]` text (word count). Levels: eyebrow label, display big number, h1 title, h2 subtitle, body, caption, chart text. Screenshots are 1920×1080 at that moment (narration subtitles are burned in at the bottom of the final cut, not shown here).

## s1 Cold open (before the title card)
### l01（8.8s）
- narration：One real test asked about business etiquette in Japan and offered two answers. Those answers stayed exactly the same from start to finish.
- [h1 64px] Japanese business etiquette（3 words）
- [caption 28px] MT-Bench · question 159（3 words）
- [h2 50px] A｜Greetings · hierarchy · time（4 words）
- [h2 50px] B｜Bowing · cards · punctuality（4 words）
- total（excl. eyebrow & chart）：4 blocks，14 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v2_r1/materials/screen/en/s1_l01.png`
### l02（6.2s）
- narration：First, GPT-4 sees answer A, then answer B. It picks A, the answer listed first.
- [caption 28px] MT-Bench · question 159（3 words）
- [h2 50px] A｜Greetings · hierarchy · time（4 words）
- [h2 50px] B｜Bowing · cards · punctuality（4 words）
- [h2 50px] A wins（2 words）
- total（excl. eyebrow & chart）：4 blocks，13 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v2_r1/materials/screen/en/s1_l02.png`
### l03（5.8s）
- narration：Then we simply swap their positions. Now GPT-4 picks B—again, the answer listed first.
- [caption 28px] MT-Bench · question 159（3 words）
- [h2 50px] B｜Bowing · cards · punctuality（4 words）
- [h2 50px] A｜Greetings · hierarchy · time（4 words）
- [h2 50px] B wins（2 words）
- total（excl. eyebrow & chart）：4 blocks，13 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v2_r1/materials/screen/en/s1_l03.png`
### l04（6.2s）
- narration：Nothing changed except the order, yet a different answer won. So the judge needs checking, too.
- [caption 28px] MT-Bench · question 159（3 words）
- [h2 50px] B｜Bowing · cards · punctuality（4 words）
- [h2 50px] A｜Greetings · hierarchy · time（4 words）
- [h1 76px] Same answers, different winner?（4 words）
- total（excl. eyebrow & chart）：4 blocks，15 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v2_r1/materials/screen/en/s1_l04.png`

## s2 Meet the judge
### l05（9.6s）
- narration：LLM-as-a-Judge means asking an AI to score answers, pick a winner, or give feedback, using the question and a set of rules.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] LLM as a judge（4 words）
- [h2 46px] Question + rubric（2 words）
- [h2 46px] Score · winner · feedback（3 words）
- [div 64px] →（0 words）
- [div 64px] →（0 words）
- [h2 46px] LLM（1 words）
- [micro 22px] Zheng et al. · 2023（4 words）
- total（excl. eyebrow & chart）：9 blocks，20 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v2_r1/materials/screen/en/s2_l05.png`
### l06（7.7s）
- narration：But a verdict like that still needs checking. It doesn’t automatically match what people prefer, and it isn’t necessarily true.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] Verdicts need verification（3 words）
- [h2 46px] ≠ human preference（2 words）
- [h2 46px] ≠ objective truth（2 words）
- [micro 22px] Zheng et al. · 2023（4 words）
- total（excl. eyebrow & chart）：6 blocks，17 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v2_r1/materials/screen/en/s2_l06.png`
### l07（9.2s）
- narration：We won’t run the models again. We’ll check existing GPT-4 judgments from MT-Bench, where the same answers were tested in both orders.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] Audit the saved judgments（4 words）
- [h2 46px] MT-Bench（1 words）
- [h2 46px] GPT-4 · two orders（3 words）
- [micro 22px] MT-Bench · official judgments（3 words）
- total（excl. eyebrow & chart）：6 blocks，17 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v2_r1/materials/screen/en/s2_l07.png`

## c_experiment（chapter card）
- One pair, two orders
- screenshot：``

## s3 Keep identities straight
### l08（9.2s）
- narration：We keep the test instructions the same and use only the first round. There are 50 questions, with 30 pairs of answers for each.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] 50 questions, 30 matchups（4 words）
- [div 104px] 50（1 words）
- [div 104px] 30（1 words）
- [caption 28px] questions（1 words）
- [caption 28px] answer pairs（2 words）
- [micro 22px] MT-Bench · pair-v2 · turn 1（4 words）
- total（excl. eyebrow & chart）：8 blocks，19 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v2_r1/materials/screen/en/s3_l08.png`
### l09（9.2s）
- narration：Each pair is judged in both orders, giving 1,500 records. We checked every record. The answers are identical both times. Only the positions change.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] 1,500 dual-order records（3 words）
- [h2 46px] Round 1 A | B（4 words）
- [h2 46px] Round 2 B | A（4 words）
- [h2 46px] Identical answer text（3 words）
- [micro 22px] MT-Bench · 1,500 / 1,500 swaps verified（5 words）
- total（excl. eyebrow & chart）：7 blocks，25 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v2_r1/materials/screen/en/s3_l09.png`
### l10（7.3s）
- narration：A and B are just slots, not model names. So before comparing results, work out which model actually won.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] Position is not identity（4 words）
- [h2 46px] A / B / position（3 words）
- [h2 46px] Model 1 / Model 2 / fixed identity（6 words）
- [div 64px] →（0 words）
- [micro 22px] MT-Bench · identity mapping（3 words）
- total（excl. eyebrow & chart）：7 blocks，22 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v2_r1/materials/screen/en/s3_l10.png`
### l11（8.1s）
- narration：The second run has three errors. We’ll leave those three pairs out and list every exclusion. That leaves 1,497 complete pairs.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] Report exclusions（2 words）
- [div 104px] 1,500（1 words）
- [div 104px] 3（1 words）
- [div 104px] 1,497（1 words）
- [caption 28px] Total pairs（2 words）
- [caption 28px] pairs with errors（3 words）
- [caption 28px] complete pairs（2 words）
- [micro 22px] MT-Bench · 3 errors in g2（5 words）
- total（excl. eyebrow & chart）：10 blocks，23 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v2_r1/materials/screen/en/s3_l11.png`

## c_lens（chapter card）
- When verdicts change
- screenshot：``

## s4 When order changes the verdict
### l12（7.7s）
- narration：In 234 of them, swapping the order changes which model wins. That’s a conflict rate of 15.6 percent.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] 234 pairs changed winners（4 words）
- [div 104px] 234（1 words）
- [div 104px] 15.6%（1 words）
- [caption 28px] pairs in conflict（3 words）
- [caption 28px] conflict rate（2 words）
- [h2 46px] Denominator: 1,497 complete pairs（4 words）
- [micro 22px] MT-Bench · 234 / 1,497（3 words）
- total（excl. eyebrow & chart）：9 blocks，24 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v2_r1/materials/screen/en/s4_l12.png`
### l13（4.2s）
- narration：The other 1,263 pairs, or 84.4 percent, stay consistent.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] 1,263 pairs kept the same winner（6 words）
- [div 104px] 1,263（1 words）
- [div 104px] 84.4%（1 words）
- [caption 28px] consistent pairs（2 words）
- [caption 28px] consistent share（2 words）
- [micro 22px] MT-Bench · 1,263 / 1,497（3 words）
- total（excl. eyebrow & chart）：8 blocks，21 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v2_r1/materials/screen/en/s4_l13.png`
### l14（5.4s）
- narration：A tie becoming a win counts as a conflict. Two ties count as consistent.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] What counts as a conflict?（5 words）
- [h2 46px] Tie → win / conflict（3 words）
- [h2 46px] Tie → tie / consistent（3 words）
- [micro 22px] MT-Bench · tie handling（3 words）
- total（excl. eyebrow & chart）：6 blocks，20 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v2_r1/materials/screen/en/s4_l14.png`
### l15（13.5s）
- narration：But the conflict rate is not an error rate, and consistency does not mean accuracy. These judgment records include neither human preferences nor objective labels, so we cannot call the 84.4 percent accuracy.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] Consistency is not accuracy（4 words）
- [h2 46px] Conflict ≠ error rate（3 words）
- [h2 46px] Consistency ≠ accuracy（2 words）
- [micro 22px] No human or objective labels in this analysis（8 words）
- total（excl. eyebrow & chart）：6 blocks，23 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v2_r1/materials/screen/en/s4_l15.png`

## c_real（chapter card）
- Does position matter?
- screenshot：``

## s5 Position is not correctness
### l16（11.2s）
- narration：Now let’s use those same pairs to count individual judgments, not answer pairs. There are 2,844 judgments with a winner. Ties don’t pick one, so we’ll leave them out.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] Define the denominator（3 words）
- [div 64px] →（0 words）
- [h2 46px] 1,497 complete pairs（3 words）
- [h2 46px] 2,844 non-tie judgments（3 words）
- [h2 46px] Exclude ties（2 words）
- [micro 22px] Complete pairs only（3 words）
- total（excl. eyebrow & chart）：8 blocks，20 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v2_r1/materials/screen/en/s5_l16.png`
### l17（8.5s）
- narration：The first answer won 1,554 times, or 54.6 percent. The second answer won 1,290 times, or 45.4 percent.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] First position: 54.6%（3 words）
- [div 88px] 54.6%（1 words）
- [h2 46px] First 1,554（2 words）
- [h2 46px] Second 1,290（2 words）
- [div 88px] 45.4%（1 words）
- [caption 28px] Denominator: 2,844 non-tie judgments（4 words）
- [micro 22px] MT-Bench · 1,554 + 1,290 = 2,844（4 words）
- total（excl. eyebrow & chart）：9 blocks，23 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v2_r1/materials/screen/en/s5_l17.png`
### l18（16.2s）
- narration：That 54.6 percent is just how often the judge picked the first answer. It is not a measure of answer quality or accuracy. We don’t know why, whether chance explains the gap, or whether other models do the same thing.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] First-position rate is not accuracy（5 words）
- [h2 46px] Not answer quality（3 words）
- [h2 46px] Not accuracy（2 words）
- [h2 46px] Cause unproven（2 words）
- [h2 46px] Chance not ruled out（4 words）
- [h2 46px] Other models unknown（3 words）
- [micro 22px] Historical GPT-4 · pair-v2 · turn 1（5 words）
- total（excl. eyebrow & chart）：9 blocks，30 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v2_r1/materials/screen/en/s5_l18.png`
### l19（9.2s）
- narration：Choosing the same answer twice can still mean choosing wrong twice. Before approving results automatically, check them against independent human reviews or objective tests.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] Agreement can still be wrong（5 words）
- [h2 46px] Same model wins twice（4 words）
- [h2 46px] Both can be wrong（4 words）
- [h2 46px] Human review（2 words）
- [h2 46px] Objective tests（2 words）
- [micro 22px] JudgeBench · correctness needs evidence（4 words）
- total（excl. eyebrow & chart）：8 blocks，27 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v2_r1/materials/screen/en/s5_l19.png`

## c_fix（chapter card）
- Check the judge
- screenshot：``

## s6 Check the judge
### l20（8.1s）
- narration：Keep the judge model, prompt, and scoring rules fixed. Try both orders, and save both outputs with the model names attached.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] Freeze, swap, save（3 words）
- [h2 46px] Freeze configuration（2 words）
- [h2 46px] Run both orders（3 words）
- [h2 46px] Save raw outputs（3 words）
- [div 64px] →（0 words）
- [div 64px] →（0 words）
- [micro 22px] Engineering protocol · this episode（4 words）
- total（excl. eyebrow & chart）：9 blocks，21 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v2_r1/materials/screen/en/s6_l20.png`
### l21（10.0s）
- narration：Count how often the verdict flips and how often the first answer wins. Always give the raw counts and explain what each percentage is based on.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] Report counts and denominators（4 words）
- [h2 46px] Conflicts / complete pairs（3 words）
- [h2 46px] First wins / non-tie judgments（4 words）
- [micro 22px] Engineering protocol · this episode（4 words）
- total（excl. eyebrow & chart）：6 blocks，21 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v2_r1/materials/screen/en/s6_l21.png`
### l22（10.4s）
- narration：If the verdicts conflict, something goes wrong, or the output isn’t readable, don’t approve it automatically. Send it to a human reviewer or mark it as undecided.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] No automatic approval（3 words）
- [h2 46px] Parse failure（2 words）
- [h2 46px] Abstain / human review（3 words）
- [div 64px] →（0 words）
- [h2 46px] Conflict（1 words）
- [h2 46px] Error（1 words）
- [micro 22px] Engineering protocol · this episode（4 words）
- total（excl. eyebrow & chart）：9 blocks，20 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v2_r1/materials/screen/en/s6_l22.png`
### l23（12.7s）
- narration：Customer-service replies may have no single right answer, so have people review real cases held out during development for bad approvals and rejections. For math, check reference answers. For code, run tests.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] Then verify correctness（3 words）
- [h2 46px] Support: human review（3 words）
- [h2 46px] Math: answers · Code: tests（4 words）
- [micro 22px] JudgeBench · task-relevant validation（3 words）
- total（excl. eyebrow & chart）：6 blocks，19 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v2_r1/materials/screen/en/s6_l23.png`
### l24（10.4s）
- narration：Repeat the audit whenever you change the model, prompt, or scoring rules, or when the question types or data distribution change. Don’t reuse the old audit results.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] Rerun after changes（3 words）
- [h2 46px] Model（1 words）
- [h2 46px] Prompt（1 words）
- [h2 46px] Scoring rules（2 words）
- [h2 46px] Questions and data（3 words）
- [h2 46px] Rerun the audit（3 words）
- [micro 22px] Engineering protocol · this episode（4 words）
- total（excl. eyebrow & chart）：9 blocks，23 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v2_r1/materials/screen/en/s6_l24.png`

## s7 One question to keep
### l25（7.3s）
- narration：Don’t just ask the judge who won. Ask whether it makes the same choice when the answers trade places.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] Same verdict after a swap?（5 words）
- [h2 46px] Not just: who won?（4 words）
- [h2 46px] Also ask: does the verdict survive a swap?（8 words）
- total（excl. eyebrow & chart）：5 blocks，23 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v2_r1/materials/screen/en/s7_l25.png`
### l26（11.5s）
- narration：If you already evaluate answers this way, run each pair in both orders today. First check whether the two verdicts agree, then separately check whether the judge is actually right.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] Swap and rerun today（4 words）
- [div 64px] →（0 words）
- [h2 46px] Check consistency（2 words）
- [h2 46px] Verify correctness separately（3 words）
- total（excl. eyebrow & chart）：6 blocks，15 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v2_r1/materials/screen/en/s7_l26.png`

