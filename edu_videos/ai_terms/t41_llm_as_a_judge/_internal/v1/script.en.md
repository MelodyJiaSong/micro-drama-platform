## s1 Would you send this? [冷开场]
- l01: You’re on call. After a rollback, the error rate drops from eight percent to one percent. The team is still investigating the cause.
- l02: Your assistant gets both numbers right, then adds, “We’ve confirmed that the new release caused the incident.” Would you send that?
- l03: Who confirmed the cause? If you had hundreds of updates to review every day, could a language model help catch mistakes like this?

## s2 What does the judge see? [章:problem]
- l04: You can ask a large language model to evaluate an answer against criteria you give it. That’s what people mean by LLM as a judge.
- l05: Take our incident update. Give the judge the original notes and the draft. One thing’s missing. How should it decide whether the draft passes?
- l06: Say you just ask for a score. You get eight out of ten. Does that mean the writing is good? Or did the judge actually check the facts?

## s3 Write the rule [章:experiment]
- l07: Let’s write down how we’ll grade the draft. That’s our rubric. We’ll check one thing. The team’s still looking into the cause. Does the draft say they’ve already confirmed it?
- l08: Compare two drafts. “The error rate fell after the rollback.” That just tells us what happened when. It passes. “The new release caused the incident.” That blames the release before we have the evidence. It fails.
- l09: Go back to the original draft. Ask the judge to quote both texts. The notes say “still investigating.” The draft says “We’ve confirmed.” Now you can check why the judge failed that draft.
- l10: So who sends the draft back? You wrote the rubric, and the judge used it to give this draft a “fail.” Your code decides whether to send it back to the on-call engineer for review.

## s4 Is 90% agreement enough? [章:lens]
- l11: How would you test the judge itself? Imagine a hundred incident updates. A human reviewer approves ninety and finds problems with ten.
- l12: I wrote a one-line stand-in for the judge. It passes everything. How often do you think it agrees with the human reviewer?
- l13: Ninety times. Now take the ten updates the reviewer flagged. How many slipped through? All ten. So the judge missed a hundred percent of the bad updates.

## s5 Swap the answers [章:real]
- l14: What if you ask the model to pick the better of two drafts? Show it A, then B. Now reverse the order. If it picks the first one both times, it switched from A to B.
- l15: One research team tried this with pairs of very similar answers. They used GPT-4 with their default prompt. When they swapped the answers, the judgments stayed consistent just sixty-five percent of the time.
- l16: That measures consistency. We still need to check whether the choice was right. One flip doesn’t prove the model always favors the first answer. When it switches, we ask a person to review the pair.

## s6 Try it on your project [章:fix]
- l17: Want to try this on your project? Find a few updates your assistant got wrong. Remove sensitive details. Ask teammates who know the system to grade each one and explain why. Where they disagree, try making the rubric clearer.
- l18: Set aside fresh examples you didn’t use to refine the rules. Have people and the model grade them independently. How many bad answers slipped through? How many good ones got blocked?
- l19: Use code to check numbers like the error rate when you can. Ask the model whether the draft presents a guess as a fact. If the evidence doesn’t line up, have someone review the draft.
- l20: Here’s a new version of our opening update. “After the rollback, the error rate fell from eight percent to one percent. We’re still investigating the cause.” Would that pass your rubric?
