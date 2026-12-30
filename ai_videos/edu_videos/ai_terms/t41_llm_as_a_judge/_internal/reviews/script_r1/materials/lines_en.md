# Script (English)

### s1 Would you send this?（冷开场）
| 句号 | English |
|---|---|
| l01 | You’re on call. You roll back a deployment, and the error rate drops from eight percent to one percent. The team is still investigating the cause. |
| l02 | Your assistant drafts an incident update. It includes both numbers and adds, “We’ve confirmed that the new release caused the outage.” Would you send it? |
| l03 | The numbers check out. But who confirmed the cause? If you had hundreds of updates to review every day, could a language model help catch mistakes like this? |

### s2 What does the judge see?（章节 problem）
| 句号 | English |
|---|---|
| l04 | You can ask a large language model to evaluate an answer against criteria you give it. That’s what people mean by LLM as a judge. |
| l05 | Take our incident update. Give the judge the original notes and the draft. One thing’s missing. How should it decide whether the draft passes? |
| l06 | Say you just ask for a score. You get eight out of ten. Does that mean the writing is good? Or did the judge actually check the facts? |

### s3 Write the rule（章节 experiment）
| 句号 | English |
|---|---|
| l07 | Let’s write down our grading criteria. That’s our rubric. Today we’ll check just one thing. Does the draft present a cause that’s still under investigation as confirmed? |
| l08 | Compare two drafts. “The error rate fell after the rollback.” That gives us the sequence of events. It passes. “The new release caused the outage.” That claims a cause without enough evidence. It fails. |
| l09 | Ask the judge to quote both texts. The notes say “still investigating.” The draft says “we’ve confirmed.” Now you can check the evidence behind the judge’s decision to fail that draft. |
| l10 | Keep three things separate. The rule we wrote is the rubric. Fail is the verdict on this draft. Sending it back to the on-call engineer for review is a decision your code makes. |

### s4 Is 90% agreement enough?（章节 lens）
| 句号 | English |
|---|---|
| l11 | How would you test the judge itself? Imagine a hundred incident updates. A human reviewer approves ninety and finds problems with ten. |
| l12 | I wrote a one-line stand-in for the judge. It passes everything. How often do you think it agrees with the human reviewer? |
| l13 | Ninety times. Now look just at the ten updates the reviewer flagged. All ten got through. Our judge missed every single error we wanted it to catch. |

### s5 Swap the answers（章节 real）
| 句号 | English |
|---|---|
| l14 | So far we’ve graded one draft at a time. What if you want a model to choose the better of two drafts? Try swapping their order and asking again. |
| l15 | One research team tried this with pairs of very similar answers. They used GPT-4 with their default prompt. When they swapped the answers, the judgments stayed consistent just sixty-five percent of the time. |
| l16 | That figure tells us how often the decision held up when the order changed in that experiment. To find out whether the choice was right, you still need an independent check. |

### s6 Try it on your project（章节 fix）
| 句号 | English |
|---|---|
| l17 | Start with a few real failures. Remove sensitive details. Ask people who know the work to judge each example and explain why. Use disagreements to refine your rubric. |
| l18 | Set aside fresh examples you didn’t use to refine the rules. Have people and the model grade them independently. How many bad answers slipped through? How many good ones got blocked? |
| l19 | Use code to check numbers like the error rate when you can. Ask the model whether a draft presents a guess as a fact. If the evidence doesn’t line up, send it to a person. |
| l20 | Here’s a new version of our opening update. “After the rollback, the error rate fell from eight percent to one percent. We’re still investigating the cause.” Would that pass your rubric? |
