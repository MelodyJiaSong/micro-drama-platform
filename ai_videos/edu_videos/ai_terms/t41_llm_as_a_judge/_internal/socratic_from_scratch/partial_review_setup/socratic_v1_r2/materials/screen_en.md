# On-screen text (screen by screen)

For each narration line, the text blocks visible just before it ends: `[level size px]` text (word count). Levels: eyebrow label, display big number, h1 title, h2 subtitle, body, caption, chart text. Screenshots are 1920×1080 at that moment (narration subtitles are burned in at the bottom of the final cut, not shown here).

## s1 Cold open (before the title card)
### l01（7.7s）
- narration：In the official records, one question asks about business etiquette in Japan. The two answers stay exactly the same throughout.
- [h1 64px] One question about Japanese business etiquette（6 words）
- [caption 28px] MT-Bench · question 159 · both answers stay unchanged（7 words）
- [h2 50px] Answer A（2 words）
- [h2 50px] Answer B（2 words）
- [caption 28px] Greetings · hierarchy · time（3 words）
- [caption 28px] Bowing · cards · punctuality（3 words）
- total（excl. eyebrow & chart）：6 blocks，23 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s1_l01.png`
### l02（6.2s）
- narration：First, GPT-4 sees answer A, then answer B. It picks A, the answer listed first.
- [h1 64px] One question about Japanese business etiquette（6 words）
- [caption 28px] MT-Bench · question 159 · both answers stay unchanged（7 words）
- [h2 50px] Answer A（2 words）
- [h2 50px] Answer B（2 words）
- [caption 28px] Greetings · hierarchy · time（3 words）
- [caption 28px] Bowing · cards · punctuality（3 words）
- [h2 50px] GPT-4: A wins（3 words）
- total（excl. eyebrow & chart）：7 blocks，26 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s1_l02.png`
### l03（5.8s）
- narration：Then we simply swap their positions. Now GPT-4 picks B—again, the answer listed first.
- [h1 64px] One question about Japanese business etiquette（6 words）
- [caption 28px] MT-Bench · question 159 · both answers stay unchanged（7 words）
- [h2 50px] Answer B（2 words）
- [h2 50px] Answer A（2 words）
- [caption 28px] Bowing · cards · punctuality（3 words）
- [caption 28px] Greetings · hierarchy · time（3 words）
- [h2 50px] GPT-4: B wins（3 words）
- total（excl. eyebrow & chart）：7 blocks，26 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s1_l03.png`
### l04（7.3s）
- narration：Nothing changed except the order, yet a different answer won. That is why a judge’s output needs auditing too.
- [h1 64px] One question about Japanese business etiquette（6 words）
- [caption 28px] MT-Bench · question 159 · both answers stay unchanged（7 words）
- [h2 50px] Answer B（2 words）
- [h2 50px] Answer A（2 words）
- [caption 28px] Bowing · cards · punctuality（3 words）
- [caption 28px] Greetings · hierarchy · time（3 words）
- [h2 50px] GPT-4: B wins（3 words）
- [h1 76px] The answers stayed put. Why did the winner change?（9 words）
- total（excl. eyebrow & chart）：8 blocks，35 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s1_l04.png`

## s2 Meet the judge
### l05（9.2s）
- narration：LLM-as-a-Judge means asking a language model to score answers, choose a winner, or write feedback using a question and a rubric.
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
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s2_l05.png`
### l06（6.5s）
- narration：But its verdict is an evaluation to verify, not automatic proof of human preference or objective truth.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] Verdicts need verification（3 words）
- [h2 46px] ≠ human preference（2 words）
- [h2 46px] ≠ objective truth（2 words）
- [micro 22px] Zheng et al. · 2023（4 words）
- total（excl. eyebrow & chart）：6 blocks，17 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s2_l06.png`
### l07（8.8s）
- narration：We won’t rerun any models. We’ll audit historical GPT-4 judgments, saved by MT-Bench, for the same answers presented in both orders.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] Audit the saved judgments（4 words）
- [h2 46px] MT-Bench（1 words）
- [h2 46px] GPT-4 · two orders（3 words）
- [micro 22px] MT-Bench · official judgments（3 words）
- total（excl. eyebrow & chart）：6 blocks，17 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s2_l07.png`

## c_experiment（chapter card）
- One pair, two orders
- screenshot：``

## s3 Keep identities straight
### l08（8.5s）
- narration：Using one prompt version and the first turn only, our scope covers fifty questions and thirty model matchups: 1,500 dual-order records.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] 50 questions, 30 matchups（4 words）
- [div 104px] 50（1 words）
- [div 104px] 30（1 words）
- [div 104px] 1500（1 words）
- [caption 28px] questions（1 words）
- [caption 28px] model matchups（2 words）
- [caption 28px] dual-order records（2 words）
- [micro 22px] MT-Bench · pair-v2 · turn 1（4 words）
- total（excl. eyebrow & chart）：10 blocks，22 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s3_l08.png`
### l09（8.1s）
- narration：Every record was checked: the answers are identical in both rounds. Only the positions labeled Assistant A and Assistant B change.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] Same answers, new positions（4 words）
- [h2 46px] Round 1 A | B（4 words）
- [h2 46px] Round 2 B | A（4 words）
- [h2 46px] Identical answer text（3 words）
- [micro 22px] MT-Bench · 1500 / 1500 swaps verified（5 words）
- total（excl. eyebrow & chart）：7 blocks，26 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s3_l09.png`
### l10（6.9s）
- narration：Those labels describe positions, not fixed identities. Before comparing verdicts, map each winner back to the actual model.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] Position is not identity（4 words）
- [h2 46px] A / B / position（3 words）
- [h2 46px] Model 1 / Model 2 / fixed identity（6 words）
- [div 64px] →（0 words）
- [micro 22px] MT-Bench · identity mapping（3 words）
- total（excl. eyebrow & chart）：7 blocks，22 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s3_l10.png`
### l11（8.5s）
- narration：Three records contain errors. We exclude those three pairs from complete-pair statistics, but report the exclusions instead of quietly dropping them.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] Report exclusions（2 words）
- [div 104px] 1500（1 words）
- [div 104px] 3（1 words）
- [div 104px] 1497（1 words）
- [caption 28px] scoped pairs（2 words）
- [caption 28px] pairs with errors（3 words）
- [caption 28px] complete pairs（2 words）
- [micro 22px] MT-Bench · 3 errors in g2（5 words）
- total（excl. eyebrow & chart）：10 blocks，23 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s3_l11.png`

## c_lens（chapter card）
- When verdicts change
- screenshot：``

## s4 When order changes the verdict
### l12（8.8s）
- narration：That leaves 1,497 complete pairs. In 234, swapping the order changes which fixed identity wins: a conflict rate of 15.6 percent.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] 234 pairs changed（3 words）
- [div 104px] 234（1 words）
- [div 104px] 15.6%（1 words）
- [caption 28px] pairs in conflict（3 words）
- [caption 28px] conflict rate（2 words）
- [h2 46px] Denominator: 1,497 complete pairs（4 words）
- [micro 22px] MT-Bench · 234 / 1497（3 words）
- total（excl. eyebrow & chart）：9 blocks，23 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s4_l12.png`
### l13（4.2s）
- narration：The other 1,263 pairs stay consistent, or 84.4 percent.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] 1,263 pairs agreed（3 words）
- [div 104px] 1263（1 words）
- [div 104px] 84.4%（1 words）
- [caption 28px] consistent pairs（2 words）
- [caption 28px] consistent share（2 words）
- [micro 22px] MT-Bench · 1263 / 1497（3 words）
- total（excl. eyebrow & chart）：8 blocks，18 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s4_l13.png`
### l14（5.4s）
- narration：A tie becoming a win counts as a conflict. Two ties count as consistent.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] What counts as a conflict?（5 words）
- [h2 46px] undefined（1 words）
- [h2 46px] undefined（1 words）
- [micro 22px] MT-Bench · tie handling（3 words）
- total（excl. eyebrow & chart）：6 blocks，16 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s4_l14.png`
### l15（8.5s）
- narration：But conflict is not an error rate, and consistency is not accuracy. This dataset gives us no human or objective answer labels.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] Consistency is not accuracy（4 words）
- [h2 46px] Conflict ≠ error rate（3 words）
- [h2 46px] Consistency ≠ accuracy（2 words）
- [micro 22px] No human or objective labels in this analysis（8 words）
- total（excl. eyebrow & chart）：6 blocks，23 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s4_l15.png`

## c_real（chapter card）
- Does position matter?
- screenshot：``

## s5 Position is not correctness
### l16（8.5s）
- narration：Using those same complete pairs, we now count individual judgments with a winner. Ties have no winner, so they leave this calculation.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] Define the denominator（3 words）
- [div 64px] →（0 words）
- [h2 46px] 1,497 complete pairs（3 words）
- [h2 46px] Individual non-tie judgments（3 words）
- [h2 46px] Ties have no winner（4 words）
- [micro 22px] Complete pairs only（3 words）
- total（excl. eyebrow & chart）：8 blocks，22 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s5_l16.png`
### l17（12.7s）
- narration：Of 2,844 non-tie judgments, 1,554 choose the answer currently listed first: 54.6 percent. The other 1,290 choose second: 45.4 percent. The denominator is individual judgments, not answer pairs.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] First position: 54.6%（3 words）
- [div 88px] 54.6%（1 words）
- [h2 46px] First 1,554（2 words）
- [h2 46px] Second 1,290（2 words）
- [div 88px] 45.4%（1 words）
- [caption 28px] Denominator: 2,844 non-tie judgments（4 words）
- [micro 22px] MT-Bench · 1554 + 1290 = 2844（4 words）
- total（excl. eyebrow & chart）：9 blocks，23 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s5_l17.png`
### l18（8.1s）
- narration：That points to position-related selection. It does not establish the cause, statistical significance, or whether other models behave this way.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] A signal with limits（4 words）
- [h2 46px] No cause（2 words）
- [h2 46px] No significance（2 words）
- [h2 46px] No generalization（2 words）
- [micro 22px] Historical GPT-4 · pair-v2 · turn 1（5 words）
- total（excl. eyebrow & chart）：7 blocks，21 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s5_l18.png`
### l19（9.6s）
- narration：And choosing the same answer in both orders can still mean choosing wrong twice. Before automatic approval, check correctness with human holdouts or objective tests.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] Agreement can still be wrong（5 words）
- [h2 46px] A wins twice（3 words）
- [h2 46px] Both can be wrong（4 words）
- [h2 46px] Human holdouts（2 words）
- [h2 46px] Objective tests（2 words）
- [micro 22px] JudgeBench · correctness needs evidence（4 words）
- total（excl. eyebrow & chart）：8 blocks，26 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s5_l19.png`

## c_fix（chapter card）
- Audit the judge
- screenshot：``

## s6 Add the audit
### l20（8.8s）
- narration：Freeze the judge model, prompt, and rubric. Run every pair in both orders, then save both raw outputs alongside the fixed candidate identities.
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
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s6_l20.png`
### l21（6.9s）
- narration：Measure order conflicts and first-position selections, always reporting both the counts and what they are divided by.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] Report counts and denominators（4 words）
- [h2 46px] Conflicts / valid pairs（3 words）
- [h2 46px] First wins / non-tie judgments（4 words）
- [micro 22px] Engineering protocol · this episode（4 words）
- total（excl. eyebrow & chart）：6 blocks，21 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s6_l21.png`
### l22（7.3s）
- narration：Send conflicts, errors, and parsing failures to an abstention or human-review queue. Do not wave them through automatically.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] No automatic approval（3 words）
- [div 64px] →（0 words）
- [h2 46px] Conflict（1 words）
- [h2 46px] Error（1 words）
- [h2 46px] Parse failure（2 words）
- [h2 46px] Abstain / human（2 words）
- [micro 22px] Engineering protocol · this episode（4 words）
- total（excl. eyebrow & chart）：9 blocks，19 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s6_l22.png`
### l23（8.5s）
- narration：Use task-relevant human holdouts to catch bad approvals and bad rejections. For complex objective tasks, add reference answers, tests, or checkers.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] Then verify correctness（3 words）
- [h2 46px] Human holdouts: false approvals and rejections（6 words）
- [h2 46px] References, tests, checkers（3 words）
- [micro 22px] JudgeBench · task-relevant validation（3 words）
- total（excl. eyebrow & chart）：6 blocks，21 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s6_l23.png`
### l24（4.6s）
- narration：Repeat the audit whenever the model, prompt, rubric, or data distribution changes.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] Rerun after changes（3 words）
- [h2 46px] Model（1 words）
- [h2 46px] Prompt（1 words）
- [h2 46px] Rubric（1 words）
- [h2 46px] Data（1 words）
- [h2 46px] Rerun the audit（3 words）
- [micro 22px] Engineering protocol · this episode（4 words）
- total（excl. eyebrow & chart）：9 blocks，20 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s6_l24.png`

## s7 One question to keep
### l25（7.3s）
- narration：Don’t just ask the judge who won. Ask whether it makes the same choice when the answers trade places.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] Same verdict after a swap?（5 words）
- [h2 46px] Not just: who won?（4 words）
- [h2 46px] Also ask: what after a swap?（6 words）
- total（excl. eyebrow & chart）：5 blocks，21 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s7_l25.png`
### l26（3.8s）
- narration：Today, add a dual-order audit to your existing evaluation.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] Add a dual-order audit today（5 words）
- [h2 46px] First check consistency（3 words）
- [h2 46px] Then verify correctness separately（4 words）
- [div 64px] →（0 words）
- total（excl. eyebrow & chart）：6 blocks，18 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s7_l26.png`

