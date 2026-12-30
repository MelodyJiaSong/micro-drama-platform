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
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s1_l01.png`
### l02（6.2s）
- narration：First, GPT-4 sees answer A, then answer B. It picks A, the answer listed first.
- [h1 64px] Japanese business etiquette（3 words）
- [caption 28px] MT-Bench · question 159（3 words）
- [h2 50px] A｜Greetings · hierarchy · time（4 words）
- [h2 50px] B｜Bowing · cards · punctuality（4 words）
- [h2 50px] GPT-4: A wins（3 words）
- total（excl. eyebrow & chart）：5 blocks，17 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s1_l02.png`
### l03（5.8s）
- narration：Then we simply swap their positions. Now GPT-4 picks B—again, the answer listed first.
- [h1 64px] Japanese business etiquette（3 words）
- [caption 28px] MT-Bench · question 159（3 words）
- [h2 50px] B｜Bowing · cards · punctuality（4 words）
- [h2 50px] A｜Greetings · hierarchy · time（4 words）
- [h2 50px] GPT-4: B wins（3 words）
- total（excl. eyebrow & chart）：5 blocks，17 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s1_l03.png`
### l04（6.2s）
- narration：Nothing changed except the order, yet a different answer won. So the judge needs checking, too.
- [h1 64px] Japanese business etiquette（3 words）
- [caption 28px] MT-Bench · question 159（3 words）
- [h2 50px] B｜Bowing · cards · punctuality（4 words）
- [h2 50px] A｜Greetings · hierarchy · time（4 words）
- [h1 76px] Same answers, different winner?（4 words）
- total（excl. eyebrow & chart）：5 blocks，18 words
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
### l06（7.7s）
- narration：But a verdict like that still needs checking. It doesn’t automatically match what people prefer, and it isn’t necessarily true.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] Verdicts need verification（3 words）
- [h2 46px] ≠ human preference（2 words）
- [h2 46px] ≠ objective truth（2 words）
- [micro 22px] Zheng et al. · 2023（4 words）
- total（excl. eyebrow & chart）：6 blocks，17 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s2_l06.png`
### l07（9.6s）
- narration：We won’t rerun any models. We’re going to check old GPT-4 judgments saved by MT-Bench, where the same answers appeared in both orders.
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
### l08（10.4s）
- narration：We’re using one prompt template and just the first turn: 50 questions and 30 model matchups, giving us 1,500 records with the answers tested in both orders.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] 50 questions, 30 matchups（4 words）
- [div 104px] 50（1 words）
- [div 104px] 30（1 words）
- [div 104px] 1,500（1 words）
- [caption 28px] questions（1 words）
- [caption 28px] model matchups（2 words）
- [caption 28px] dual-order records（2 words）
- [micro 22px] MT-Bench · pair-v2 · turn 1（4 words）
- total（excl. eyebrow & chart）：10 blocks，22 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s3_l08.png`
### l09（6.5s）
- narration：We checked every record. The answers are identical both times. Only the A and B positions change.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] Same answers, new positions（4 words）
- [h2 46px] Round 1 A | B（4 words）
- [h2 46px] Round 2 B | A（4 words）
- [h2 46px] Identical answer text（3 words）
- [micro 22px] MT-Bench · 1500 / 1500 swaps verified（5 words）
- total（excl. eyebrow & chart）：7 blocks，26 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s3_l09.png`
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
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s3_l10.png`
### l11（9.6s）
- narration：The second run has three errors. We leave those three pairs out of complete-pair statistics, but report the exclusions instead of quietly dropping them.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] Report exclusions（2 words）
- [div 104px] 1,500（1 words）
- [div 104px] 3（1 words）
- [div 104px] 1,497（1 words）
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
### l12（9.6s）
- narration：That leaves 1,497 complete pairs. In 234 of them, swapping the order changes which model wins. That’s a conflict rate of 15.6 percent.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] 234 pairs changed（3 words）
- [div 104px] 234（1 words）
- [div 104px] 15.6%（1 words）
- [caption 28px] pairs in conflict（3 words）
- [caption 28px] conflict rate（2 words）
- [h2 46px] Denominator: 1,497 complete pairs（4 words）
- [micro 22px] MT-Bench · 234 / 1,497（3 words）
- total（excl. eyebrow & chart）：9 blocks，23 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s4_l12.png`
### l13（4.2s）
- narration：The other 1,263 pairs stay consistent, or 84.4 percent.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] 1,263 pairs agreed（3 words）
- [div 104px] 1,263（1 words）
- [div 104px] 84.4%（1 words）
- [caption 28px] consistent pairs（2 words）
- [caption 28px] consistent share（2 words）
- [micro 22px] MT-Bench · 1,263 / 1,497（3 words）
- total（excl. eyebrow & chart）：8 blocks，18 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s4_l13.png`
### l14（5.4s）
- narration：A tie becoming a win counts as a conflict. Two ties count as consistent.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] What counts as a conflict?（5 words）
- [h2 46px] Tie → win / conflict（3 words）
- [h2 46px] Tie → tie / consistent（3 words）
- [micro 22px] MT-Bench · tie handling（3 words）
- total（excl. eyebrow & chart）：6 blocks，20 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s4_l14.png`
### l15（10.4s）
- narration：But conflict is not an error rate, and consistency is not accuracy. This dataset doesn’t tell us which answers people preferred, or which ones were actually right.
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
### l16（8.8s）
- narration：Now let’s use those same pairs to count each judgment that picked a winner. Ties don’t pick one, so we’ll leave them out.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] Define the denominator（3 words）
- [div 64px] →（0 words）
- [h2 46px] 1,497 complete pairs（3 words）
- [h2 46px] Individual non-tie judgments（3 words）
- [h2 46px] Exclude ties（2 words）
- [micro 22px] Complete pairs only（3 words）
- total（excl. eyebrow & chart）：8 blocks，20 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s5_l16.png`
### l17（18.8s）
- narration：We have 2,844 judgments that picked a winner. In 1,554 of them, the judge chose whichever answer was listed first. That’s 54.6 percent. The other 1,290 chose the answer listed second, or 45.4 percent. Notice what we’re dividing by here: individual judgments, not answer pairs.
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
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s5_l17.png`
### l18（11.5s）
- narration：So the judge seems to favor whichever answer comes first. But this doesn’t tell us why, whether the difference is statistically significant, or whether other models do the same thing.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] A signal with limits（4 words）
- [h2 46px] Cause unproven（2 words）
- [h2 46px] Significance untested（2 words）
- [h2 46px] Other models unknown（3 words）
- [micro 22px] Historical GPT-4 · pair-v2 · turn 1（5 words）
- total（excl. eyebrow & chart）：7 blocks，22 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s5_l18.png`
### l19（10.4s）
- narration：And choosing the same answer in both orders can still mean choosing wrong twice. Before approving results automatically, check them against independent human reviews or objective tests.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] Agreement can still be wrong（5 words）
- [h2 46px] Same model wins twice（4 words）
- [h2 46px] Both can be wrong（4 words）
- [h2 46px] Human review（2 words）
- [h2 46px] Objective tests（2 words）
- [micro 22px] JudgeBench · correctness needs evidence（4 words）
- total（excl. eyebrow & chart）：8 blocks，27 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s5_l19.png`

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
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s6_l20.png`
### l21（8.8s）
- narration：Count how often the verdict flips and how often the first answer wins, and always give the totals and what you divided by.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] Report counts and denominators（4 words）
- [h2 46px] Conflicts / complete pairs（3 words）
- [h2 46px] First wins / non-tie judgments（4 words）
- [micro 22px] Engineering protocol · this episode（4 words）
- total（excl. eyebrow & chart）：6 blocks，21 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s6_l21.png`
### l22（11.2s）
- narration：If verdicts conflict, something goes wrong, or the output isn’t readable, send that case to a person—or let the system say it can’t decide. Don’t wave it through automatically.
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
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s6_l22.png`
### l23（11.9s）
- narration：Have people check cases the judge hasn’t seen during development, so you can catch bad approvals and rejections. For tasks with a right answer, add reference answers, tests, or automated checkers.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] Then verify correctness（3 words）
- [h2 46px] Human holdouts: catch bad approvals and rejections（7 words）
- [h2 46px] References, tests, checkers（3 words）
- [micro 22px] JudgeBench · task-relevant validation（3 words）
- total（excl. eyebrow & chart）：6 blocks，22 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s6_l23.png`
### l24（6.9s）
- narration：Repeat the audit whenever you change the model, prompt, or rubric, or when the data starts looking different.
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
- [h2 46px] Also ask: does the verdict survive a swap?（8 words）
- total（excl. eyebrow & chart）：5 blocks，23 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s7_l25.png`
### l26（5.0s）
- narration：If you already evaluate answers this way, add a two-order check today.
- [div 22px] LLM AS A JUDGE（4 words）
- [div 22px] DUAL-ORDER AUDIT（2 words）
- [h1 76px] Add a dual-order audit today（5 words）
- [div 64px] →（0 words）
- [h2 46px] Check consistency（2 words）
- [h2 46px] Verify correctness separately（3 words）
- total（excl. eyebrow & chart）：6 blocks，16 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/socratic_v1_r2/materials/screen/en/s7_l26.png`

