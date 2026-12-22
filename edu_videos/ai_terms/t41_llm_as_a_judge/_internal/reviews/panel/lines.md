
### s1 这句话能发吗？（冷开场）
| 句号 | 中文 | English |
|---|---|---|
| l01 | 你在值班。服务回滚后，错误率从百分之八降到了百分之一。故障原因还在查。 | You’re on call. After a rollback, the error rate drops from eight percent to one percent. The team is still investigating the cause. |
| l02 | 助手写的通报里，两个数字都对。可它又加了一句，已经确认，故障是新版引起的。你敢发吗？ | Your assistant gets both numbers right, then adds, “We’ve confirmed that the new release caused the incident.” Would you send that? |
| l03 | 谁确认过原因呢？要是每天得审几百条这样的消息，能不能请个大模型帮你挑出这种问题？ | Who confirmed the cause? If you had hundreds of updates to review every day, could a language model help catch mistakes like this? |

### s2 裁判看什么？（章节 problem）
| 句号 | 中文 | English |
|---|---|---|
| l04 | 让大语言模型按你给的标准，判断一份回答合不合格，这就是大模型当裁判，英文叫 LLM as a Judge。 | You can ask a large language model to evaluate an answer against criteria you give it. That’s what people mean by LLM as a judge. |
| l05 | 就拿刚才的通报来说。给裁判看原始记录，再给它看助手写的通报。还差一样东西。你打算让它怎么判？ | Take our incident update. Give the judge the original notes and the draft. One thing’s missing. How should it decide whether the draft passes? |
| l06 | 假设你只说，满分十分，给这段话打个分。它给了八分。你怎么知道，这八分是夸文笔好，还是说事实都核对过了？ | Say you just ask for a score. You get eight out of ten. Does that mean the writing is good? Or did the judge actually check the facts? |

### s3 把标准写清楚（章节 experiment）
| 句号 | 中文 | English |
|---|---|---|
| l07 | 咱们把评分标准写下来。英文里，这叫 Rubric。今天只查一件事，通报有没有把还在调查的原因，说成已经确认了？ | Let’s write down how we’ll grade the draft. That’s our rubric. We’ll check one thing. The team’s still looking into the cause. Does the draft say they’ve already confirmed it? |
| l08 | 看两种写法。回滚后，错误率下降了。这句只说先后，能过。新版导致了故障。这句断定了原因，证据不够，过不了。 | Compare two drafts. “The error rate fell after the rollback.” That just tells us what happened when. It passes. “The new release caused the incident.” That blames the release before we have the evidence. It fails. |
| l09 | 回到开头那条通报。让裁判摘出两边的原话。记录里写的是，故障原因还在查。通报里却说，已经确认。这样你就能复核，它为什么判这条不通过。 | Go back to the original draft. Ask the judge to quote both texts. The notes say “still investigating.” The draft says “We’ve confirmed.” Now you can check why the judge failed that draft. |
| l10 | 裁判说不通过，这条通报就一定得退回去吗？你写的是评分标准，裁判给的是判定结果。至于要不要退给值班员复核，得看你的程序怎么设。 | So who sends the draft back? You wrote the rubric, and the judge used it to give this draft a “fail.” Your code decides whether to send it back to the on-call engineer for review. |

### s4 九成一致，够吗？（章节 lens）
| 句号 | 中文 | English |
|---|---|---|
| l11 | 那怎么知道裁判靠不靠谱？咱们做个小实验。假设有一百条通报，人工看完，九十条合格，十条有问题。 | How would you test the judge itself? Imagine a hundred incident updates. A human reviewer approves ninety and finds problems with ten. |
| l12 | 我用一行代码，做了个只会说通过的假裁判。猜猜看，它跟人工的判断，有多少次是一致的？ | I wrote a one-line stand-in for the judge. It passes everything. How often do you think it agrees with the human reviewer? |
| l13 | 九十次。可人工挑出来的十条，它放过了几条？整整十条。十除以十，漏判率百分之百。 | Ninety times. Now take the ten updates the reviewer flagged. How many slipped through? All ten. So the judge missed a hundred percent of the bad updates. |

### s5 换个顺序再判（章节 real）
| 句号 | 中文 | English |
|---|---|---|
| l14 | 要是请模型挑一份更好的通报呢？头一回把甲放前面，第二回把乙放前面。要是它总挑排在前面的，那它头一回选的就是甲，第二回选的就是乙。 | What if you ask the model to pick the better of two drafts? Show it A, then B. Now reverse the order. If it picks the first one both times, it switched from A to B. |
| l15 | 有个团队试过。他们用的是当时的 GPT-4，提示词就用团队默认的那套。他们把相似的回答两两配对，调个顺序再评。只有百分之六十五的情况下，两次结果一样。 | One research team tried this with pairs of very similar answers. They used GPT-4 with their default prompt. When they swapped the answers, the judgments stayed consistent just sixty-five percent of the time. |
| l16 | 这个数说的是前后是否一致。选得对不对，还得另算。一次改判也不能说明模型总爱选第一份。遇到这样的分歧，咱们先交给人复核。 | That measures consistency. We still need to check whether the choice was right. One flip doesn’t prove the model always favors the first answer. When it switches, we ask a person to review the pair. |

### s6 怎么用在项目里？（章节 fix）
| 句号 | 中文 | English |
|---|---|---|
| l17 | 你要在项目里试试，可以先找几条以前写错的通报，把敏感信息去掉。请懂业务的同事各自判一遍，写下理由。看看大家在哪儿意见不一，再改评分标准。 | Want to try this on your project? Find a few updates your assistant got wrong. Remove sensitive details. Ask teammates who know the system to grade each one and explain why. Where they disagree, try making the rubric clearer. |
| l18 | 再拿一批没用来改标准的例子，让人和模型分开判。对着结果查两件事，错的放过了多少，好的又拦下了多少。 | Set aside fresh examples you didn’t use to refine the rules. Have people and the model grade them independently. How many bad answers slipped through? How many good ones got blocked? |
| l19 | 错误率这样的数字，能用代码核对就交给代码。可这句话有没有把猜测说成事实？这个可以请模型来判。证据对不上，就让人再看一遍。 | Use code to check numbers like the error rate when you can. Ask the model whether the draft presents a guess as a fact. If the evidence doesn’t line up, have someone review the draft. |
| l20 | 还记得开头那条通报吗？把它改成，回滚后，错误率从百分之八降到百分之一，原因还在调查。这次，按照你写的标准，能过吗？ | Here’s a new version of our opening update. “After the rollback, the error rate fell from eight percent to one percent. We’re still investigating the cause.” Would that pass your rubric? |
