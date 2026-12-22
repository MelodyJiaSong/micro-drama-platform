# Script (English)

### s1 Who should review these?（冷开场）
| 句号 | English |
|---|---|
| l01 | You run a support team with ten thousand replies to review every day. Your most experienced rep knows which promises to watch out for. Can one person read them all? |
| l02 | With a large language model, you can write a program to send those replies for review in batches. Using a model to evaluate answers like this is called LLM as a judge. |
| l03 | But watch your rep review a reply. They open the order and check what actually happened. If your program sends the model only the reply, how could it possibly know? |

### s2 How does a person decide?（章节 problem）
| 句号 | English |
|---|---|
| l04 | Let’s sit in on one review. What the rep looks up tells us what evidence to give the model. Why they flag a reply tells us what to put in the grading criteria. |
| l05 | There’s one more step. Even two experienced reviewers can disagree. They need to work through those differences before we can use their judgments to test the model. |
| l06 | Let’s follow one order through all three steps. The customer asks, “Please cancel my order.” Support replies, “Hi, your order has been canceled.” |

### s3 What went wrong?（章节 experiment）
| 句号 | English |
|---|---|
| l07 | Here’s a tempting prompt. “Rate this support reply out of ten.” Imagine the model gives it a nine because it’s polite and direct. |
| l08 | The experienced rep stops that message. They pull up the order record as it stood when the reply was written. It says, “Cancellation requested. Waiting for the seller to confirm.” |
| l09 | Only the request went through. At this store, the order stays active until the seller confirms. A customer who thinks it’s canceled might go ahead and place another order somewhere else. |
| l10 | That’s what the nine missed. Even a person reading just that reply couldn’t tell whether the order had actually been canceled. |

### s4 How do we teach the judge?（章节 lens）
| 句号 | English |
|---|---|
| l11 | Let’s rebuild our request. Send the customer’s message, the support reply, and the order record from that moment. Now the model and the rep have the same evidence. |
| l12 | But even with the same evidence, one reviewer might focus on tone and another on promises. We need to spell out what counts as a pass or a fail. That’s our rubric. |
| l13 | We’ll check just one thing. If the seller hasn’t confirmed yet, fail any reply that says the order is canceled. Pass a reply that says the request went through and confirmation is still pending. |
| l14 | Ask the model to quote the evidence. The record says, “Waiting for the seller to confirm.” The reply says, “your order has been canceled.” Now you can check why the judge failed that reply. |

### s5 Did it understand?（章节 real）
| 句号 | English |
|---|---|
| l15 | Could the model have gotten that one right by accident? A line of code that blocks any reply containing the text “cancel” would catch it too. |
| l16 | Try this reply. “We’ve submitted your cancellation request. We’re still waiting for the seller to confirm.” That should pass our rubric. But the code spots “cancel” inside “cancellation” and blocks it. |
| l17 | Now try the opposite. The seller hasn’t confirmed, but support says, “We’ve already voided your order.” The code lets it through. The word cancel is missing, but the promise is still there. |

### s6 When can we rely on it?（章节 fix）
| 句号 | English |
|---|---|
| l18 | To see whether the model can tell the difference, set aside replies you didn’t use to write the rubric. Give the model and your reviewers the same records. Have them grade independently. |
| l19 | Compare the results with the human judgments you’ve checked. How many false promises slipped through? How many good replies got blocked? If the order record is missing, have someone investigate. |
| l20 | So before handing reviews to a model, sit down with an experienced rep. What did they look up? What rule did they apply? Then test on fresh replies. Can the model tell a submitted request from a completed cancellation? |
