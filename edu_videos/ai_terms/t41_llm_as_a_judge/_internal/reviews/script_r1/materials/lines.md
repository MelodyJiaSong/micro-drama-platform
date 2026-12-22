# 讲稿（中英对照）

### s1 这句话能发吗？（冷开场）
| 句号 | 中文 | English |
|---|---|---|
| l01 | 你在值班。刚把服务回滚，错误率就从百分之八降到了百分之一。故障原因还在查。 | You’re on call. You roll back a deployment, and the error rate drops from eight percent to one percent. The team is still investigating the cause. |
| l02 | 这时，助手起草了一条通报。它把两个数字都写进去了，又加了一句，已经确认，故障是新版引起的。你敢发吗？ | Your assistant drafts an incident update. It includes both numbers and adds, “We’ve confirmed that the new release caused the outage.” Would you send it? |
| l03 | 数字都对，可谁确认过原因呢？要是每天得审几百条这样的消息，能不能请个大模型帮你挑出这种问题？ | The numbers check out. But who confirmed the cause? If you had hundreds of updates to review every day, could a language model help catch mistakes like this? |

### s2 裁判看什么？（章节 problem）
| 句号 | 中文 | English |
|---|---|---|
| l04 | 让大语言模型按你给的标准，判断一份回答合不合格，这就是大模型当裁判，英文叫 LLM as a Judge。 | You can ask a large language model to evaluate an answer against criteria you give it. That’s what people mean by LLM as a judge. |
| l05 | 就拿刚才的通报来说。给裁判看原始记录，再给它看助手写的通报。还差一样东西。你打算让它怎么判？ | Take our incident update. Give the judge the original notes and the draft. One thing’s missing. How should it decide whether the draft passes? |
| l06 | 你要是只说，给这段话打个分。满分十分，它给了八分。你怎么知道，这八分是夸文笔好，还是说事实都核对过了？ | Say you just ask for a score. You get eight out of ten. Does that mean the writing is good? Or did the judge actually check the facts? |

### s3 把标准写清楚（章节 experiment）
| 句号 | 中文 | English |
|---|---|---|
| l07 | 咱们把评分标准写下来。英文里，这叫 Rubric。今天只查一件事，通报有没有把还在调查的原因，说成已经确认了？ | Let’s write down our grading criteria. That’s our rubric. Today we’ll check just one thing. Does the draft present a cause that’s still under investigation as confirmed? |
| l08 | 看两种写法。回滚后，错误率下降了。这句只说先后，能过。新版导致了故障。这句断定了原因，证据不够，过不了。 | Compare two drafts. “The error rate fell after the rollback.” That gives us the sequence of events. It passes. “The new release caused the outage.” That claims a cause without enough evidence. It fails. |
| l09 | 让裁判把两边的原话都摘出来。记录里是原因还在查，通报里却是已经确认。对照着看，你就能复核它为什么判这条不通过。 | Ask the judge to quote both texts. The notes say “still investigating.” The draft says “we’ve confirmed.” Now you can check the evidence behind the judge’s decision to fail that draft. |
| l10 | 分清三件事。刚才写的规则是评分标准。不通过，是裁判给这条通报的判定。把它退回给值班员复核，是你的程序做的决定。 | Keep three things separate. The rule we wrote is the rubric. Fail is the verdict on this draft. Sending it back to the on-call engineer for review is a decision your code makes. |

### s4 九成一致，够吗？（章节 lens）
| 句号 | 中文 | English |
|---|---|---|
| l11 | 那怎么知道裁判靠不靠谱？咱们做个小实验。假设有一百条通报，人工看完，九十条合格，十条有问题。 | How would you test the judge itself? Imagine a hundred incident updates. A human reviewer approves ninety and finds problems with ten. |
| l12 | 我用一行代码，做了个只会说通过的假裁判。猜猜看，它跟人工的判断，有多少次是一致的？ | I wrote a one-line stand-in for the judge. It passes everything. How often do you think it agrees with the human reviewer? |
| l13 | 九十次。可把人工挑出来的十条单独拿出来看，十条它全放过了。你最想让它抓的错，它一个也没抓到。 | Ninety times. Now look just at the ten updates the reviewer flagged. All ten got through. Our judge missed every single error we wanted it to catch. |

### s5 换个顺序再判（章节 real）
| 句号 | 中文 | English |
|---|---|---|
| l14 | 刚才是一次只评一条通报。要是有两个版本，想让模型挑出更好的那个，你可以先做个测试。把两份答案的位置换一下。 | So far we’ve graded one draft at a time. What if you want a model to choose the better of two drafts? Try swapping their order and asking again. |
| l15 | 有个研究团队就这么试过。他们让模型比较了很多对答案，每一对都很相似。用当时的 GPT-4和默认提示词，换了顺序再判，前后判断一致的比例只有百分之六十五。 | One research team tried this with pairs of very similar answers. They used GPT-4 with their default prompt. When they swapped the answers, the judgments stayed consistent just sixty-five percent of the time. |
| l16 | 这个数说的是那次实验里，换个顺序，判断还能不能保持一致。至于选得对不对，还得另找人核对。 | That figure tells us how often the decision held up when the order changed in that experiment. To find out whether the choice was right, you still need an independent check. |

### s6 怎么用在项目里？（章节 fix）
| 句号 | 中文 | English |
|---|---|---|
| l17 | 回到你的项目。先找几条真实的错例，去掉敏感信息。让熟悉业务的人先判，写下理由。大家意见不一的地方，拿来改评分标准。 | Start with a few real failures. Remove sensitive details. Ask people who know the work to judge each example and explain why. Use disagreements to refine your rubric. |
| l18 | 再拿一批没用来改标准的例子，让人和模型分开判。对着结果查两件事，错的放过了多少，好的又拦下了多少。 | Set aside fresh examples you didn’t use to refine the rules. Have people and the model grade them independently. How many bad answers slipped through? How many good ones got blocked? |
| l19 | 像错误率这样的数字，能用代码核对就交给代码。像一句话有没有把猜测说成事实，再请模型来判断。证据对不上，就交给人复核。 | Use code to check numbers like the error rate when you can. Ask the model whether a draft presents a guess as a fact. If the evidence doesn’t line up, send it to a person. |
| l20 | 还记得开头那条通报吗？把它改成，回滚后，错误率从百分之八降到百分之一，原因还在调查。这次，按照你写的标准，能过吗？ | Here’s a new version of our opening update. “After the rollback, the error rate fell from eight percent to one percent. We’re still investigating the cause.” Would that pass your rubric? |
