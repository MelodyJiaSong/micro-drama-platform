# Narration (in playback order)

Each line: id (spoken duration / pause after): exactly what the narrator says. [On screen: …] lists the most prominent on-screen text when the line ends, only so you can tell whether words like 'this' or 'on the left' point at something; the visuals are reviewed separately. Title and chapter cards are silent; they only mark scene changes.

## Cold open (before the title card)
- l01（8.8s / pause 0.3s）：One real test asked about business etiquette in Japan and offered two answers. Those answers stayed exactly the same from start to finish.  [On screen: 「Japanese business etiquette」, 「A｜Greetings · hierarchy · time」]
- l02（6.2s / pause 0.4s）：First, GPT-4 sees answer A, then answer B. It picks A, the answer listed first.  [On screen: 「Japanese business etiquette」, 「A｜Greetings · hierarchy · time」]
- l03（5.8s / pause 0.4s）：Then we simply swap their positions. Now GPT-4 picks B—again, the answer listed first.  [On screen: 「Japanese business etiquette」, 「B｜Bowing · cards · punctuality」]
- l04（6.2s）：Nothing changed except the order, yet a different answer won. So the judge needs checking, too.  [On screen: 「Same answers, different winner?」, 「Japanese business etiquette」]

> [On screen: title card (series + episode title)]

## Meet the judge
- l05（9.2s / pause 0.3s）：LLM-as-a-Judge means asking a language model to score answers, choose a winner, or write feedback using a question and a rubric.  [On screen: 「LLM as a judge」, 「→」]
- l06（7.7s / pause 0.3s）：But a verdict like that still needs checking. It doesn’t automatically match what people prefer, and it isn’t necessarily true.  [On screen: 「Verdicts need verification」, 「≠ human preference」]
- l07（9.6s）：We won’t rerun any models. We’re going to check old GPT-4 judgments saved by MT-Bench, where the same answers appeared in both orders.  [On screen: 「Audit the saved judgments」, 「MT-Bench」]

> [On screen: chapter card “One pair, two orders”]

## Keep identities straight
- l08（10.4s / pause 0.4s）：We’re using one prompt template and just the first turn: 50 questions and 30 model matchups, giving us 1,500 records with the answers tested in both orders.  [On screen: 「50」, 「30」]
- l09（6.5s / pause 0.3s）：We checked every record. The answers are identical both times. Only the A and B positions change.  [On screen: 「Same answers, new positions」, 「Round 1 A | B」]
- l10（7.3s / pause 0.4s）：A and B are just slots, not model names. So before comparing results, work out which model actually won.  [On screen: 「Position is not identity」, 「→」]
- l11（9.6s）：The second run has three errors. We leave those three pairs out of complete-pair statistics, but report the exclusions instead of quietly dropping them.  [On screen: 「1,500」, 「3」]

> [On screen: chapter card “When verdicts change”]

## When order changes the verdict
- l12（9.6s / pause 0.3s）：That leaves 1,497 complete pairs. In 234 of them, swapping the order changes which model wins. That’s a conflict rate of 15.6 percent.  [On screen: 「234」, 「15.6%」]
- l13（4.2s / pause 0.4s）：The other 1,263 pairs stay consistent, or 84.4 percent.  [On screen: 「1,263」, 「84.4%」]
- l14（5.4s / pause 0.4s）：A tie becoming a win counts as a conflict. Two ties count as consistent.  [On screen: 「What counts as a conflict?」, 「Tie → win / conflict」]
- l15（10.4s）：But conflict is not an error rate, and consistency is not accuracy. This dataset doesn’t tell us which answers people preferred, or which ones were actually right.  [On screen: 「Consistency is not accuracy」, 「Conflict ≠ error rate」]

> [On screen: chapter card “Does position matter?”]

## Position is not correctness
- l16（8.8s / pause 0.3s）：Now let’s use those same pairs to count each judgment that picked a winner. Ties don’t pick one, so we’ll leave them out.  [On screen: 「Define the denominator」, 「→」]
- l17（18.8s / pause 0.4s）：We have 2,844 judgments that picked a winner. In 1,554 of them, the judge chose whichever answer was listed first. That’s 54.6 percent. The other 1,290 chose the answer listed second, or 45.4 percent. Notice what we’re dividing by here: individual judgments, not answer pairs.  [On screen: 「54.6%」, 「45.4%」]
- l18（11.5s / pause 0.4s）：So the judge seems to favor whichever answer comes first. But this doesn’t tell us why, whether the difference is statistically significant, or whether other models do the same thing.  [On screen: 「A signal with limits」, 「Cause unproven」]
- l19（10.4s）：And choosing the same answer in both orders can still mean choosing wrong twice. Before approving results automatically, check them against independent human reviews or objective tests.  [On screen: 「Agreement can still be wrong」, 「Same model wins twice」]

> [On screen: chapter card “Check the judge”]

## Check the judge
- l20（8.1s / pause 0.3s）：Keep the judge model, prompt, and scoring rules fixed. Try both orders, and save both outputs with the model names attached.  [On screen: 「Freeze, swap, save」, 「→」]
- l21（8.8s / pause 0.3s）：Count how often the verdict flips and how often the first answer wins, and always give the totals and what you divided by.  [On screen: 「Report counts and denominators」, 「Conflicts / complete pairs」]
- l22（11.2s / pause 0.4s）：If verdicts conflict, something goes wrong, or the output isn’t readable, send that case to a person—or let the system say it can’t decide. Don’t wave it through automatically.  [On screen: 「No automatic approval」, 「→」]
- l23（11.9s / pause 0.4s）：Have people check cases the judge hasn’t seen during development, so you can catch bad approvals and rejections. For tasks with a right answer, add reference answers, tests, or automated checkers.  [On screen: 「Then verify correctness」, 「Human holdouts: catch bad approvals and rejections」]
- l24（6.9s）：Repeat the audit whenever you change the model, prompt, or rubric, or when the data starts looking different.  [On screen: 「Rerun after changes」, 「Model」]

## One question to keep
- l25（7.3s / pause 0.3s）：Don’t just ask the judge who won. Ask whether it makes the same choice when the answers trade places.  [On screen: 「Same verdict after a swap?」, 「Not just: who won?」]
- l26（5.0s）：If you already evaluate answers this way, add a two-order check today.  [On screen: 「Add a dual-order audit today」, 「→」]

