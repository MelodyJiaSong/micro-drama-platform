# Narration (in playback order)

Each line: id (spoken duration / pause after): exactly what the narrator says. [On screen: …] lists the most prominent on-screen text when the line ends, only so you can tell whether words like 'this' or 'on the left' point at something; the visuals are reviewed separately. Title and chapter cards are silent; they only mark scene changes.

## Cold open (before the title card)
- l01（7.7s / pause 0.3s）：In the official records, one question asks about business etiquette in Japan. The two answers stay exactly the same throughout.  [On screen: 「One question about Japanese business etiquette」, 「Answer A」]
- l02（6.2s / pause 0.4s）：First, GPT-4 sees answer A, then answer B. It picks A, the answer listed first.  [On screen: 「One question about Japanese business etiquette」, 「Answer A」]
- l03（5.8s / pause 0.4s）：Then we simply swap their positions. Now GPT-4 picks B—again, the answer listed first.  [On screen: 「One question about Japanese business etiquette」, 「Answer B」]
- l04（7.3s）：Nothing changed except the order, yet a different answer won. That is why a judge’s output needs auditing too.  [On screen: 「The answers stayed put. Why did the winner change?」, 「One question about Japanese business etiquette」]

> [On screen: title card (series + episode title)]

## Meet the judge
- l05（9.2s / pause 0.3s）：LLM-as-a-Judge means asking a language model to score answers, choose a winner, or write feedback using a question and a rubric.  [On screen: 「LLM as a judge」, 「→」]
- l06（6.5s / pause 0.3s）：But its verdict is an evaluation to verify, not automatic proof of human preference or objective truth.  [On screen: 「Verdicts need verification」, 「≠ human preference」]
- l07（8.8s）：We won’t rerun any models. We’ll audit historical GPT-4 judgments, saved by MT-Bench, for the same answers presented in both orders.  [On screen: 「Audit the saved judgments」, 「MT-Bench」]

> [On screen: chapter card “One pair, two orders”]

## Keep identities straight
- l08（8.5s / pause 0.4s）：Using one prompt version and the first turn only, our scope covers fifty questions and thirty model matchups: 1,500 dual-order records.  [On screen: 「50」, 「30」]
- l09（8.1s / pause 0.4s）：Every record was checked: the answers are identical in both rounds. Only the positions labeled Assistant A and Assistant B change.  [On screen: 「Same answers, new positions」, 「Round 1 A | B」]
- l10（6.9s / pause 0.3s）：Those labels describe positions, not fixed identities. Before comparing verdicts, map each winner back to the actual model.  [On screen: 「Position is not identity」, 「→」]
- l11（8.5s）：Three records contain errors. We exclude those three pairs from complete-pair statistics, but report the exclusions instead of quietly dropping them.  [On screen: 「1500」, 「3」]

> [On screen: chapter card “When verdicts change”]

## When order changes the verdict
- l12（8.8s / pause 0.3s）：That leaves 1,497 complete pairs. In 234, swapping the order changes which fixed identity wins: a conflict rate of 15.6 percent.  [On screen: 「234」, 「15.6%」]
- l13（4.2s / pause 0.4s）：The other 1,263 pairs stay consistent, or 84.4 percent.  [On screen: 「1263」, 「84.4%」]
- l14（5.4s / pause 0.4s）：A tie becoming a win counts as a conflict. Two ties count as consistent.  [On screen: 「What counts as a conflict?」, 「undefined」]
- l15（8.5s）：But conflict is not an error rate, and consistency is not accuracy. This dataset gives us no human or objective answer labels.  [On screen: 「Consistency is not accuracy」, 「Conflict ≠ error rate」]

> [On screen: chapter card “Does position matter?”]

## Position is not correctness
- l16（8.5s / pause 0.4s）：Using those same complete pairs, we now count individual judgments with a winner. Ties have no winner, so they leave this calculation.  [On screen: 「Define the denominator」, 「→」]
- l17（12.7s / pause 0.4s）：Of 2,844 non-tie judgments, 1,554 choose the answer currently listed first: 54.6 percent. The other 1,290 choose second: 45.4 percent. The denominator is individual judgments, not answer pairs.  [On screen: 「54.6%」, 「45.4%」]
- l18（8.1s / pause 0.4s）：That points to position-related selection. It does not establish the cause, statistical significance, or whether other models behave this way.  [On screen: 「A signal with limits」, 「No cause」]
- l19（9.6s）：And choosing the same answer in both orders can still mean choosing wrong twice. Before automatic approval, check correctness with human holdouts or objective tests.  [On screen: 「Agreement can still be wrong」, 「A wins twice」]

> [On screen: chapter card “Audit the judge”]

## Add the audit
- l20（8.8s / pause 0.3s）：Freeze the judge model, prompt, and rubric. Run every pair in both orders, then save both raw outputs alongside the fixed candidate identities.  [On screen: 「Freeze, swap, save」, 「→」]
- l21（6.9s / pause 0.3s）：Measure order conflicts and first-position selections, always reporting both the counts and what they are divided by.  [On screen: 「Report counts and denominators」, 「Conflicts / valid pairs」]
- l22（7.3s / pause 0.4s）：Send conflicts, errors, and parsing failures to an abstention or human-review queue. Do not wave them through automatically.  [On screen: 「No automatic approval」, 「→」]
- l23（8.5s / pause 0.3s）：Use task-relevant human holdouts to catch bad approvals and bad rejections. For complex objective tasks, add reference answers, tests, or checkers.  [On screen: 「Then verify correctness」, 「Human holdouts: false approvals and rejections」]
- l24（4.6s）：Repeat the audit whenever the model, prompt, rubric, or data distribution changes.  [On screen: 「Rerun after changes」, 「Model」]

## One question to keep
- l25（7.3s / pause 0.3s）：Don’t just ask the judge who won. Ask whether it makes the same choice when the answers trade places.  [On screen: 「Same verdict after a swap?」, 「Not just: who won?」]
- l26（3.8s）：Today, add a dual-order audit to your existing evaluation.  [On screen: 「Add a dual-order audit today」, 「→」]

