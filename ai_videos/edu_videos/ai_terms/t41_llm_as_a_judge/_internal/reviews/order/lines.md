
### s1 换谁来审？（冷开场）
| 句号 | 中文 | English |
|---|---|---|
| l01 | 假设你带着一个客服团队。每天有一万条客服回复要检查。交给老员工，他知道哪些话不能随便承诺，可他一天看得完吗？ | You run a support team. Ten thousand replies need checking every day. Your most experienced rep knows which promises to watch out for. Can one person read them all? |
| l02 | 用大语言模型，就可以写个程序，把回复分批交给它审。这样能省下人力，当然，调用模型也要花钱。让模型评价回答，就叫大模型当裁判，英文叫 LLM as a Judge。 | A large language model can review replies in batches. This saves staff time, though model calls cost money too. When you ask a model to grade an answer, you’re using it as a judge. That’s what people mean by LLM as a judge. |
| l03 | 可老员工审一条回复，会点开订单，查查事情到底办到了哪一步。你写的程序要是只把回复发给模型，它上哪儿查去？ | But how does your best rep know whether a reply is accurate? They pull up the order. If your program sends the model only the reply, how can it check what really happened? |

### s2 老员工凭什么判？（章节 problem）
| 句号 | 中文 | English |
|---|---|---|
| l04 | 还有，老员工在店里干了好几年，知道哪些承诺得格外小心。你只跟模型说一句，帮我把把关，它怎么知道你最在意哪一点？ | Your rep has worked here for years. They know which promises could get the store into trouble. How would a model know what matters to you if you just asked for a quality check? |
| l05 | 要把这份工作交给模型，我会先请老员工带我审一条。看他查了什么，听他说说为什么这么判。把这两件事记下来，才好教给模型。 | Before I hand this job to a model, I’d ask the rep to walk me through one review. What do they look up? Why would they stop a reply from going out? That’s what we need to teach the model. |
| l06 | 先看老员工手里这笔订单。顾客说，帮我取消订单。客服准备这样回，您好，您的订单已经取消了。 | Here’s an order on our reviewer’s screen. The customer asks, “Please cancel my order.” Support drafts a reply. “Hi, your order has been canceled.” |

### s3 这句话错在哪儿？（章节 experiment）
| 句号 | 中文 | English |
|---|---|---|
| l07 | 给模型的提示词，你可能会这么写。请给这条客服回复打个分，满分十分。假设模型给了九分，理由是态度礼貌，回答直接。 | Here’s a tempting prompt. “Rate this support reply out of ten.” Imagine the model gives it a nine because it’s polite and direct. |
| l08 | 老员工却说，这句不能发。他调出了客服写下这句回复时的订单记录。上面写着，取消申请已提交，等待商家确认。 | Our reviewer says, “Hang on. Don’t send that.” They check the order record from when the reply was written. It says, “Cancellation requested. Waiting for the seller to confirm.” |
| l09 | 提交的是申请。这家店规定，商家点了确认，订单才算取消。顾客一听订单已经取消，可能就去别家又下了一单。 | Only the request went through. At this store, the order stays active until the seller confirms. A customer who thinks it’s canceled might go ahead and place another order somewhere else. |
| l10 | 所以，九分能说明这句话可以发吗？换个人来打分也一样，光看回复，谁知道订单到底取消了没有？ | That’s what the model missed when it gave that reply a nine. Even a person reading just the reply couldn’t know whether the order had actually been canceled. |

### s4 怎么把判断教给模型？（章节 lens）
| 句号 | 中文 | English |
|---|---|---|
| l11 | 咱们把提示词改一改。把顾客的请求、客服的回复，还有写回复时的订单记录，一起交给模型。别忘了，老员工知道的店规，也得写进去。 | Let’s try a better prompt. Give the model the customer’s message, the draft, and the order record from when the draft was written. Include the store policy the reviewer already knows. |
| l12 | 可是，看同样的材料，有人看重礼貌，有人更在意承诺。咱们得把这次究竟要查什么写清楚。这就是评分标准，英文叫 Rubric。 | But even with the same evidence, one reviewer might focus on tone and another on promises. We need to spell out what counts as a pass or a fail. That’s our rubric. |
| l13 | 这次只查一件事。订单还在等确认，客服却说已经取消了，就判不通过。要是明确说申请已提交，还得等商家确认，这一项就通过。 | We’ll check just one thing. If the seller hasn’t confirmed yet, fail any reply that says the order is canceled. Pass a reply that says the request went through and confirmation is still pending. |
| l14 | 请模型说说过不过，把订单记录和回复里的原话也摘出来。比如，它可以这么说。不通过。记录写着等待商家确认，回复却说已经取消了。你一看就能核对。 | Ask for a verdict and quotes from the order record and the draft. Here’s what we’d expect. Fail. The record says, “Waiting for the seller to confirm.” The draft says, “your order has been canceled.” Now you can check the decision. |

### s5 它真的看懂了吗？（章节 real）
| 句号 | 中文 | English |
|---|---|---|
| l15 | 就算这回判对了，能放心让它审一万条吗？我写了行代码，只要回复里有取消两个字，就一律拦下。刚才那条，它也能拦住。 | Even if it gets this one right, would you trust it with ten thousand replies? I wrote a line of code that blocks any reply containing the text “cancel.” It catches this one too. |
| l16 | 咱们把订单记录原样留着，换两句回复考考模型。第一句，您的取消申请已提交，还在等商家确认。这句应该通过。可那行代码一看到取消两个字，就给拦了。 | Keep the order record the same and test the model with two new replies. First, “We’ve submitted your cancellation request. We’re still waiting for the seller to confirm.” That should pass. The code blocks it because it finds “cancel” inside “cancellation.” |
| l17 | 第二句，这单已经帮您撤掉了。没写取消两个字，代码放过去了。可撤掉了，不也是说事情办成了吗？模型得拦住这句，放过上一句，才算过了这道题。 | Second, “We’ve already voided your order.” The code lets it through. But if I told you that, you’d think the job was done. The model needs to flag this reply and let the first one through. |

### s6 什么时候能交给它？（章节 fix）
| 句号 | 中文 | English |
|---|---|---|
| l18 | 要是咱们拿这两句调过提示词，再拿原题考，就容易高估模型。怎么考才公平？专门留一批回复，定标准、改提示词时都别碰。让同事和模型拿到一样的材料，各判各的。 | Testing on the examples you used to tune the prompt can make the judge look better than it is. Set aside fresh replies before writing your rubric or prompt. Give the model and your reviewers the same records. Have them grade independently. |
| l19 | 同事之间有分歧，先对着店规和记录核实。缺了记录，就先去查。等大家有了结论，再看模型放过了多少条乱承诺的回复，又拦错了多少条好回复。 | If reviewers disagree, check the policy and records together. Track down any missing information. Once the reviewers agree, count how many false promises the model missed and how many good replies it blocked. |
| l20 | 回到那一万条回复。我会先让模型挑出可疑的，交给人复核。它放过的，也得抽查。万一它把申请取消当成已经取消，同一种错，就可能一连犯上百次。 | Back to those ten thousand replies. I’d start by having the model flag suspicious drafts for people to review. I’d also sample the ones it passed. If it confuses a request with a completed cancellation, it could repeat that mistake hundreds of times. |
