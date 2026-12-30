# Narration (in playback order)

Each line: id (spoken duration / pause after): exactly what the narrator says. [On screen: …] lists the most prominent on-screen text when the line ends, only so you can tell whether words like 'this' or 'on the left' point at something; the visuals are reviewed separately. Title and chapter cards are silent; they only mark scene changes.

## Cold open (before the title card)
- l01（9.2s / pause 0.3s）：One question from an official public dataset asks about business etiquette in Japan. The two answers stay exactly the same from start to finish.  [On screen: 「Japanese business etiquette」, 「Answer 1 / Greetings, hierarchy, time」]
- l02（6.5s / pause 0.3s）：First, GPT-4 sees answer one, then answer two. It picks answer one, the one listed first.  [On screen: 「Answer 1 / Greetings, hierarchy, time」, 「Answer 2 / Bowing, cards, punctuality」]
- l03（5.8s / pause 0.3s）：Then we swap their positions. Now GPT-4 picks answer two—again, the answer listed first.  [On screen: 「Answer 2 / Bowing, cards, punctuality」, 「Answer 1 / Greetings, hierarchy, time」]
- l04（6.2s）：Nothing changed except the order, yet a different answer won. So the judge needs checking, too.  [On screen: 「Same answers, different winner?」, 「Answer 2 / Bowing, cards, punctuality」]

> [On screen: title card (series + episode title)]

## Meet the judge
- l05（12.7s / pause 0.3s）：LLM stands for large language model. LLM-as-a-Judge means asking that kind of AI to score answers, pick a winner, or give feedback, using the question and a set of rules.  [On screen: 「LLM as a judge」, 「→」]
- l06（7.7s / pause 0.3s）：But a verdict like that still needs checking. It doesn’t automatically match what people prefer, and it isn’t necessarily true.  [On screen: 「Verdicts need verification」, 「≠ human preference」]
- l07（8.5s）：We won’t run the models again. We’ll check existing judgments from MT-Bench, where the same answers were tested in both orders.  [On screen: 「Audit the saved judgments」, 「MT-Bench」]

> [On screen: chapter card “One pair, two orders”]

## Keep identities straight
- l08（9.2s / pause 0.3s）：We keep the test instructions the same and use only the first round. There are 50 questions, with 30 pairs of answers for each.  [On screen: 「50」, 「30」]
- l09（12.7s / pause 0.3s）：Each pair is judged in both orders. Across the whole set, that gives us 1,500 pairs and 3,000 judgments. We checked every record. The answers are identical both times. Only the positions change.  [On screen: 「1,500 pairs · 3,000 judgments」, 「Original: A=model 1 | B=model 2」]
- l10（10.8s / pause 0.4s）：A and B only mark where an answer appears. They don’t tell you which model wrote it. Before comparing verdicts, work out which model actually won each time.  [On screen: 「Position is not identity」, 「Original: A wins → model 1」]
- l11（11.5s）：In the reversed order, three records have no readable winner. We leave those pairs out, but keep the raw records and report all three exclusions. That leaves 1,497 complete pairs.  [On screen: 「1,500」, 「3」]

> [On screen: chapter card “When verdicts change”]

## When order changes the verdict
- l12（10.0s / pause 0.3s）：In 234 of them, the two verdicts differ once we compare models by name rather than position. That’s a conflict rate of 15.6 percent.  [On screen: 「234」, 「15.6%」]
- l13（5.0s / pause 0.4s）：The other 1,263 pairs give the same verdict. That’s 84.4 percent.  [On screen: 「1,263」, 「84.4%」]
- l14（7.7s / pause 0.3s）：If one verdict is a tie and the other is a win, that’s a conflict. Two ties count as consistent.  [On screen: 「What counts as a conflict?」, 「Tie ↔ win / conflict」]
- l15（15.4s）：But the conflict rate is not an error rate, and consistency does not mean accuracy. These records don’t tell us which answers people preferred, or which answers were actually right. So 84.4 percent is not an accuracy score.  [On screen: 「Consistency is not accuracy」, 「Conflict rate ≠ error rate」]

> [On screen: chapter card “Does position matter?”]

## Position is not correctness
- l16（11.5s / pause 0.3s）：Using those same complete pairs, let’s count individual judgments, not answer pairs. There are 2,844 judgments with a winner. A tie has no winner, so we leave those results out.  [On screen: 「Define the denominator」, 「→」]
- l17（8.5s / pause 0.4s）：The first answer won 1,554 times, or 54.6 percent. The second answer won 1,290 times, or 45.4 percent.  [On screen: 「54.6%」, 「45.4%」]
- l18（16.9s / pause 0.4s）：That 54.6 percent is just how often the judge picked the first answer. It is not a measure of answer quality or accuracy. We don’t know what causes this pattern, whether chance explains the gap, or whether other models show it too.  [On screen: 「First-position wins ≠ accuracy」, 「Not answer quality」]
- l19（14.2s）：Choosing the same answer twice can still mean choosing wrong twice. So don’t let the judge decide what passes on its own. Have people review cases, or use objective tests to check whether it is actually right.  [On screen: 「Agreement can still be wrong」, 「No approval by judge alone」]

> [On screen: chapter card “Check the judge”]

## Check the judge
- l20（8.1s / pause 0.3s）：Keep the judge model, prompt, and scoring rules fixed. Try both orders, and save both outputs with the model names attached.  [On screen: 「Freeze, swap, save」, 「→」]
- l21（10.0s / pause 0.3s）：Count how often the verdict flips and how often the first answer wins. Always give the raw counts and explain what each percentage is based on.  [On screen: 「Report counts and denominators」, 「Conflicts / complete pairs」]
- l22（11.5s / pause 0.4s）：If the verdicts conflict, something goes wrong, or the output has no readable winner, mark that pair as undecided or send it to a human reviewer. Don’t approve it automatically.  [On screen: 「No automatic approval」, 「→」]
- l23（15.8s / pause 0.4s）：Customer-service replies may have no single right answer. When you build the judge, keep some realistic customer-service cases unused. Have people check whether it wrongly approved or rejected those replies. For math, check reference answers. For code, run tests.  [On screen: 「Then verify correctness」, 「Support: human review」]
- l24（11.5s）：Repeat the audit whenever you change the model, prompt, or scoring rules, or when your questions or data differ from what you used before. Don’t reuse the old audit results.  [On screen: 「Rerun after changes」, 「Model」]

## One question to keep
- l25（7.3s / pause 0.3s）：Don’t just ask the judge who won. Ask whether it makes the same choice when the answers trade places.  [On screen: 「Recheck the judge」, 「Original verdict」]
- l26（11.5s）：If you already evaluate answers this way, run each pair in both orders today. First check whether the two verdicts agree, then separately check whether the judge is actually right.  [On screen: 「Swap and rerun today」, 「→」]

