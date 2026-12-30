# 讲稿（中英对照）

### s1 换谁来审？（冷开场）
| 句号 | 中文 | English |
|---|---|---|
| l01 | 假设你带着一个客服团队。每天有一万条客服回复要检查。交给老员工，他知道哪些话不能随便承诺，可他一天看得完吗？ | You run a support team with ten thousand replies to review every day. Your most experienced rep knows which promises to watch out for. Can one person read them all? |
| l02 | 换成大语言模型，你可以写个程序，把一万条回复分批交给它审。让模型来评价回答，这就叫大模型当裁判，英文叫 LLM as a Judge。 | With a large language model, you can write a program to send those replies for review in batches. Using a model to evaluate answers like this is called LLM as a judge. |
| l03 | 可老员工审一条回复，会点开订单，查查事情到底办到了哪一步。你写的程序要是只把回复发给模型，它上哪儿查去？ | But watch your rep review a reply. They open the order and check what actually happened. If your program sends the model only the reply, how could it possibly know? |

### s2 老员工凭什么判？（章节 problem）
| 句号 | 中文 | English |
|---|---|---|
| l04 | 所以，先跟着老员工审一条。看他查了什么，你就知道该给模型哪些材料。听他为什么拦下来，你就知道评分标准该怎么写。 | Let’s sit in on one review. What the rep looks up tells us what evidence to give the model. Why they flag a reply tells us what to put in the grading criteria. |
| l05 | 还有一步。两位老员工也可能意见不一。得先让他们把分歧说清楚，咱们才知道，该拿什么样的判断去检验模型。 | There’s one more step. Even two experienced reviewers can disagree. They need to work through those differences before we can use their judgments to test the model. |
| l06 | 就拿这笔订单试试。顾客说，帮我取消订单。客服回，您好，您的订单已经取消了。 | Let’s follow one order through all three steps. The customer asks, “Please cancel my order.” Support replies, “Hi, your order has been canceled.” |

### s3 这句话错在哪儿？（章节 experiment）
| 句号 | 中文 | English |
|---|---|---|
| l07 | 先看一种很容易写出来的提示词。请评价这条客服回复，满分十分。假设模型给了九分，理由是，态度礼貌，回答直接。 | Here’s a tempting prompt. “Rate this support reply out of ten.” Imagine the model gives it a nine because it’s polite and direct. |
| l08 | 老员工却说，这句不能发。他把客服回复那一刻的订单记录调了出来。上面写着，取消申请已提交，等待商家确认。 | The experienced rep stops that message. They pull up the order record as it stood when the reply was written. It says, “Cancellation requested. Waiting for the seller to confirm.” |
| l09 | 注意，提交的是申请。这家店规定，商家点了确认，订单才算取消。顾客听到已经取消了，很可能就放心地去别家又下了一单。 | Only the request went through. At this store, the order stays active until the seller confirms. A customer who thinks it’s canceled might go ahead and place another order somewhere else. |
| l10 | 现在你能看出，九分漏掉了什么。就算把打分换成人，光看那句回复，他也没法知道订单到底取消了没有。 | That’s what the nine missed. Even a person reading just that reply couldn’t tell whether the order had actually been canceled. |

### s4 怎么把判断教给模型？（章节 lens）
| 句号 | 中文 | English |
|---|---|---|
| l11 | 咱们重新写这个请求。把顾客说的话、客服的回复，还有当时的订单记录，一起交给裁判。现在，模型和老员工看到的材料一样了。 | Let’s rebuild our request. Send the customer’s message, the support reply, and the order record from that moment. Now the model and the rep have the same evidence. |
| l12 | 可是，看同样的材料，有人看重礼貌，有人更在意承诺。咱们得把这次究竟要查什么写清楚。这就是评分标准，英文叫 Rubric。 | But even with the same evidence, one reviewer might focus on tone and another on promises. We need to spell out what counts as a pass or a fail. That’s our rubric. |
| l13 | 这次只查一件事。订单还在等确认，客服却说已经取消了，就判不通过。要是明确说申请已提交，还得等商家确认，这一项就通过。 | We’ll check just one thing. If the seller hasn’t confirmed yet, fail any reply that says the order is canceled. Pass a reply that says the request went through and confirmation is still pending. |
| l14 | 再让模型把依据摘出来。订单记录里是，等待商家确认。客服说的却是，已经取消了。把这两句摆在一起，你就能复核它为什么判不通过。 | Ask the model to quote the evidence. The record says, “Waiting for the seller to confirm.” The reply says, “your order has been canceled.” Now you can check why the judge failed that reply. |

### s5 它真的看懂了吗？（章节 real）
| 句号 | 中文 | English |
|---|---|---|
| l15 | 可模型判对了这一条，会不会只是碰巧？比如，你写一行代码，回复里只要出现取消这两个字，就一律拦下。刚才那条，它也能拦住。 | Could the model have gotten that one right by accident? A line of code that blocks any reply containing the text “cancel” would catch it too. |
| l16 | 换成这句试试。您的取消申请已提交，还在等商家确认。按照咱们的标准，这句应该过。可那行代码一看到取消两个字，又给拦了。 | Try this reply. “We’ve submitted your cancellation request. We’re still waiting for the seller to confirm.” That should pass our rubric. But the code spots “cancel” inside “cancellation” and blocks it. |
| l17 | 再反过来。订单明明还在等确认，客服却说，这单已经帮您撤掉了。这句话里没有取消这两个字，那行代码就放过去了。你看，咱们要查的是这句话承诺了什么。 | Now try the opposite. The seller hasn’t confirmed, but support says, “We’ve already voided your order.” The code lets it through. The word cancel is missing, but the promise is still there. |

### s6 什么时候能交给它？（章节 fix）
| 句号 | 中文 | English |
|---|---|---|
| l18 | 要知道模型能不能分清这些说法，先留一批写标准时没用过的回复。让熟悉业务的同事和模型看同样的记录，各自判，谁也别看对方的答案。 | To see whether the model can tell the difference, set aside replies you didn’t use to write the rubric. Give the model and your reviewers the same records. Have them grade independently. |
| l19 | 然后对着人工复核过的结果，专门查两类错误。乱承诺的，模型放过了几条？说得没问题的，它又拦错了几条？要是订单记录缺了，就让人去核实。 | Compare the results with the human judgments you’ve checked. How many false promises slipped through? How many good replies got blocked? If the order record is missing, have someone investigate. |
| l20 | 所以，下次你想把审核交给模型，先请老员工带你审一条。问他，你查了什么？凭什么判？再拿新例子考考模型。它能分清申请已提交和事情已办成吗？ | So before handing reviews to a model, sit down with an experienced rep. What did they look up? What rule did they apply? Then test on fresh replies. Can the model tell a submitted request from a completed cancellation? |
