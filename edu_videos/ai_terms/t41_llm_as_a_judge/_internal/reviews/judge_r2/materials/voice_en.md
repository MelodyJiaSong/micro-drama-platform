# Narration (in playback order)

Each line: id (spoken duration / pause after): exactly what the narrator says. [On screen: …] lists the most prominent on-screen text when the line ends, only so you can tell whether words like 'this' or 'on the left' point at something; the visuals are reviewed separately. Title and chapter cards are silent; they only mark scene changes.

## Cold open (before the title card)
- l01（8.8s / pause 0.3s）：You’re on call. After a rollback, the error rate drops from eight percent to one percent. The team is still investigating the cause.  [On screen: 「After the rollback」, a chart]
- l02（8.1s / pause 0.3s）：Your assistant gets both numbers right, then adds, “We’ve confirmed that the new release caused the incident.” Would you send that?  [On screen: 「Would you send this?」, a chart]
- l03（8.8s）：Who confirmed the cause? If you had hundreds of updates to review every day, could a language model help catch mistakes like this?  [On screen: 「Where’s the evidence?」, a chart]

> [On screen: title card (series + episode title)]

> [On screen: chapter card “What does the judge see?”]

## What does the judge see?
- l04（9.6s / pause 0.3s）：You can ask a large language model to evaluate an answer against criteria you give it. That’s what people mean by LLM as a judge.  [On screen: 「LLM as a Judge」, 「Zheng et al. · MT-Bench · §3.1」, a chart]
- l05（9.2s / pause 0.4s）：Take our incident update. Give the judge the original notes and the draft. One thing’s missing. How should it decide whether the draft passes?  [On screen: 「What’s missing?」, a chart]
- l06（10.8s）：Say you just ask for a score. You get eight out of ten. Does that mean the writing is good? Or did the judge actually check the facts?  [On screen: 「What does eight mean?」, a chart]

> [On screen: chapter card “Write the rule”]

## Write the rule
- l07（11.5s / pause 0.3s）：Let’s write down how we’ll grade the draft. That’s our rubric. We’ll check one thing. The team’s still looking into the cause. Does the draft say they’ve already confirmed it?  [On screen: 「Rubric」, 「Hamel Husain · Using LLM-as-a-Judge」, a chart]
- l08（13.8s / pause 0.3s）：Compare two drafts. “The error rate fell after the rollback.” That just tells us what happened when. It passes. “The new release caused the incident.” That blames the release before we have the evidence. It fails.  [On screen: 「Sequence or cause?」, a chart]
- l09（12.7s / pause 0.3s）：Go back to the original draft. Ask the judge to quote both texts. The notes say “still investigating.” The draft says “We’ve confirmed.” Now you can check why the judge failed that draft.  [On screen: 「Check the quotes」, a chart]
- l10（13.8s）：So who sends the draft back? You wrote the rubric, and the judge used it to give this draft a “fail.” Your code decides whether to send it back to the on-call engineer for review.  [On screen: 「Rule, verdict, action」, a chart]

> [On screen: chapter card “Is 90% agreement enough?”]

## Is 90% agreement enough?
- l11（8.1s / pause 0.3s）：How would you test the judge itself? Imagine a hundred incident updates. A human reviewer approves ninety and finds problems with ten.  [On screen: 「100 human reviews」, a chart]
- l12（9.2s / pause 0.4s）：I wrote a one-line stand-in for the judge. It passes everything. How often do you think it agrees with the human reviewer?  [On screen: 「A dummy judge」, a chart]
- l13（10.0s）：Ninety times. Now take the ten updates the reviewer flagged. How many slipped through? All ten. So the judge missed a hundred percent of the bad updates.  [On screen: 「How many slipped through?」, a chart]

> [On screen: chapter card “Swap the answers”]

## Swap the answers
- l14（13.8s / pause 0.3s）：What if you ask the model to pick the better of two drafts? Show it A, then B. Now reverse the order. If it picks the first one both times, it switched from A to B.  [On screen: 「Swap the answers」, 「Zheng et al. · MT-Bench · §3.3」, a chart]
- l15（13.1s / pause 0.3s）：One research team tried this with pairs of very similar answers. They used GPT-4 with their default prompt. When they swapped the answers, the judgments stayed consistent just sixty-five percent of the time.  [On screen: 「Same verdict after swapping?」, 「Zheng et al. · MT-Bench · Table 2 · 2023」, a chart]
- l16（13.5s）：That measures consistency. We still need to check whether the choice was right. One flip doesn’t prove the model always favors the first answer. When it switches, we ask a person to review the pair.  [On screen: 「Two different questions」, 「Zheng et al. · MT-Bench · Table 2 · 2023」, a chart]

> [On screen: chapter card “Try it on your project”]

## Try it on your project
- l17（15.0s / pause 0.3s）：Want to try this on your project? Find a few updates your assistant got wrong. Remove sensitive details. Ask teammates who know the system to grade each one and explain why. Where they disagree, try making the rubric clearer.  [On screen: 「Start with human reviews」, 「Hamel Husain · Using LLM-as-a-Judge」, a chart]
- l18（11.9s / pause 0.3s）：Set aside fresh examples you didn’t use to refine the rules. Have people and the model grade them independently. How many bad answers slipped through? How many good ones got blocked?  [On screen: 「Test on new examples」, 「OpenAI · Evaluation best practices」, a chart]
- l19（13.5s / pause 0.3s）：Use code to check numbers like the error rate when you can. Ask the model whether the draft presents a guess as a fact. If the evidence doesn’t line up, have someone review the draft.  [On screen: 「Who checks what?」, a chart]
- l20（11.9s）：Here’s a new version of our opening update. “After the rollback, the error rate fell from eight percent to one percent. We’re still investigating the cause.” Would that pass your rubric?  [On screen: 「Does this version pass?」, 「AI narration / MiSans」, a chart]

