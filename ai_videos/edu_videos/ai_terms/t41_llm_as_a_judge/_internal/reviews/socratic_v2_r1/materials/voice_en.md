# Narration (in playback order)

Each line: id (spoken duration / pause after): exactly what the narrator says. [On screen: …] lists the most prominent on-screen text when the line ends, only so you can tell whether words like 'this' or 'on the left' point at something; the visuals are reviewed separately. Title and chapter cards are silent; they only mark scene changes.

## Cold open (before the title card)
- l01（8.8s / pause 0.3s）：One real test asked about business etiquette in Japan and offered two answers. Those answers stayed exactly the same from start to finish.  [On screen: 「Japanese business etiquette」, 「A｜Greetings · hierarchy · time」]
- l02（6.2s / pause 0.4s）：First, GPT-4 sees answer A, then answer B. It picks A, the answer listed first.  [On screen: 「A｜Greetings · hierarchy · time」, 「B｜Bowing · cards · punctuality」]
- l03（5.8s / pause 0.4s）：Then we simply swap their positions. Now GPT-4 picks B—again, the answer listed first.  [On screen: 「B｜Bowing · cards · punctuality」, 「A｜Greetings · hierarchy · time」]
- l04（6.2s）：Nothing changed except the order, yet a different answer won. So the judge needs checking, too.  [On screen: 「Same answers, different winner?」, 「B｜Bowing · cards · punctuality」]

> [On screen: title card (series + episode title)]

## Meet the judge
- l05（9.6s / pause 0.3s）：LLM-as-a-Judge means asking an AI to score answers, pick a winner, or give feedback, using the question and a set of rules.  [On screen: 「LLM as a judge」, 「→」]
- l06（7.7s / pause 0.4s）：But a verdict like that still needs checking. It doesn’t automatically match what people prefer, and it isn’t necessarily true.  [On screen: 「Verdicts need verification」, 「≠ human preference」]
- l07（9.2s）：We won’t run the models again. We’ll check existing GPT-4 judgments from MT-Bench, where the same answers were tested in both orders.  [On screen: 「Audit the saved judgments」, 「MT-Bench」]

> [On screen: chapter card “One pair, two orders”]

## Keep identities straight
- l08（9.2s / pause 0.3s）：We keep the test instructions the same and use only the first round. There are 50 questions, with 30 pairs of answers for each.  [On screen: 「50」, 「30」]
- l09（9.2s / pause 0.4s）：Each pair is judged in both orders, giving 1,500 records. We checked every record. The answers are identical both times. Only the positions change.  [On screen: 「1,500 dual-order records」, 「Round 1 A | B」]
- l10（7.3s / pause 0.4s）：A and B are just slots, not model names. So before comparing results, work out which model actually won.  [On screen: 「Position is not identity」, 「→」]
- l11（8.1s）：The second run has three errors. We’ll leave those three pairs out and list every exclusion. That leaves 1,497 complete pairs.  [On screen: 「1,500」, 「3」]

> [On screen: chapter card “When verdicts change”]

## When order changes the verdict
- l12（7.7s / pause 0.3s）：In 234 of them, swapping the order changes which model wins. That’s a conflict rate of 15.6 percent.  [On screen: 「234」, 「15.6%」]
- l13（4.2s / pause 0.4s）：The other 1,263 pairs, or 84.4 percent, stay consistent.  [On screen: 「1,263」, 「84.4%」]
- l14（5.4s / pause 0.3s）：A tie becoming a win counts as a conflict. Two ties count as consistent.  [On screen: 「What counts as a conflict?」, 「Tie → win / conflict」]
- l15（13.5s）：But the conflict rate is not an error rate, and consistency does not mean accuracy. These judgment records include neither human preferences nor objective labels, so we cannot call the 84.4 percent accuracy.  [On screen: 「Consistency is not accuracy」, 「Conflict ≠ error rate」]

> [On screen: chapter card “Does position matter?”]

## Position is not correctness
- l16（11.2s / pause 0.3s）：Now let’s use those same pairs to count individual judgments, not answer pairs. There are 2,844 judgments with a winner. Ties don’t pick one, so we’ll leave them out.  [On screen: 「Define the denominator」, 「→」]
- l17（8.5s / pause 0.3s）：The first answer won 1,554 times, or 54.6 percent. The second answer won 1,290 times, or 45.4 percent.  [On screen: 「54.6%」, 「45.4%」]
- l18（16.2s / pause 0.3s）：That 54.6 percent is just how often the judge picked the first answer. It is not a measure of answer quality or accuracy. We don’t know why, whether chance explains the gap, or whether other models do the same thing.  [On screen: 「First-position rate is not accuracy」, 「Not answer quality」]
- l19（9.2s）：Choosing the same answer twice can still mean choosing wrong twice. Before approving results automatically, check them against independent human reviews or objective tests.  [On screen: 「Agreement can still be wrong」, 「Same model wins twice」]

> [On screen: chapter card “Check the judge”]

## Check the judge
- l20（8.1s / pause 0.3s）：Keep the judge model, prompt, and scoring rules fixed. Try both orders, and save both outputs with the model names attached.  [On screen: 「Freeze, swap, save」, 「→」]
- l21（10.0s / pause 0.3s）：Count how often the verdict flips and how often the first answer wins. Always give the raw counts and explain what each percentage is based on.  [On screen: 「Report counts and denominators」, 「Conflicts / complete pairs」]
- l22（10.4s / pause 0.3s）：If the verdicts conflict, something goes wrong, or the output isn’t readable, don’t approve it automatically. Send it to a human reviewer or mark it as undecided.  [On screen: 「No automatic approval」, 「→」]
- l23（12.7s / pause 0.4s）：Customer-service replies may have no single right answer, so have people review real cases held out during development for bad approvals and rejections. For math, check reference answers. For code, run tests.  [On screen: 「Then verify correctness」, 「Support: human review」]
- l24（10.4s）：Repeat the audit whenever you change the model, prompt, or scoring rules, or when the question types or data distribution change. Don’t reuse the old audit results.  [On screen: 「Rerun after changes」, 「Model」]

## One question to keep
- l25（7.3s / pause 0.3s）：Don’t just ask the judge who won. Ask whether it makes the same choice when the answers trade places.  [On screen: 「Same verdict after a swap?」, 「Not just: who won?」]
- l26（11.5s）：If you already evaluate answers this way, run each pair in both orders today. First check whether the two verdicts agree, then separately check whether the judge is actually right.  [On screen: 「Swap and rerun today」, 「→」]

