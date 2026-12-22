---
worker_id: voice305
stage: 2
role: validator
level: voice_en
work_unit_id: voice_en__a
status: complete
blockers: []
confidence: high
---

## 逐句复述

| 句号 | 原句 | 跟朋友会怎么说 | 判 |
|---|---|---|---|
| l01 | You run a support team. | Say you run a support team. | natural |
| l01 | Ten thousand replies need checking every day. | You have ten thousand replies to check every day. | natural |
| l01 | Your most experienced rep knows which promises to watch out for. | Your best rep knows what promises to watch for. | natural |
| l01 | Can one person read them all? | Could one person read all of them? | natural |
| l02 | A large language model can review replies in batches. | A large language model can check replies in batches. | natural |
| l02 | This saves staff time, though model calls cost money too. | That saves your team time, though you pay for model calls too. | natural |
| l02 | When you ask a model to grade an answer, you’re using it as a judge. | When you get a model to grade an answer, it’s acting as a judge. | natural |
| l02 | That’s what people mean by LLM as a judge. | That’s what people mean by LLM as a judge. | natural |
| l03 | But how does your best rep know whether a reply is accurate? | How does your best rep tell if the reply’s accurate? | natural |
| l03 | They pull up the order. | They pull up the order. | natural |
| l03 | If your program sends the model only the reply, how can it check what really happened? | If all your program sends is the reply, how can the model check what happened? | natural |
| l04 | Your rep has worked here for years. | Your rep’s been here for years. | natural |
| l04 | They know which promises could get the store into trouble. | They know which promises could get the store in trouble. | natural |
| l04 | How would a model know what matters to you if you just asked for a quality check? | If you just asked for a quality check, how would the model know what you care about? | natural |
| l05 | Before I hand this job to a model, I’d ask the rep to walk me through one review. | Before handing this to a model, I’d ask the rep to walk me through a review. | natural |
| l05 | What do they look up? | What do they check? | natural |
| l05 | Why would they stop a reply from going out? | What would make them stop a reply from going out? | natural |
| l05 | That’s what we need to teach the model. | That’s what we need to teach the model. | natural |
| l06 | Here’s an order on our reviewer’s screen. | Here’s the order our rep’s looking at. | natural |
| l06 | The customer asks, “Please cancel my order.” | The customer says, “Please cancel my order.” | natural |
| l06 | Support drafts a reply. | The support team drafts a reply. | natural |
| l06 | “Hi, your order has been canceled.” | “Hi, your order’s been canceled.” | natural |
| l07 | Here’s a tempting prompt. | Here’s a prompt you might try. | natural |
| l07 | “Rate this support reply out of ten.” | “Give this reply a score out of ten.” | natural |
| l07 | Imagine the model gives it a nine because it’s polite and direct. | Say the model gives it a nine for being polite and direct. | natural |
| l08 | Our reviewer says, “Hang on. | Our rep says, “Hang on. | natural |
| l08 | Don’t send that.” | Don’t send that.” | natural |
| l08 | They check the order record from when the reply was written. | They check what the order record said when the team wrote the reply. | natural |
| l08 | It says, “Cancellation requested. | It says, “Cancellation requested. | natural |
| l08 | Waiting for the seller to confirm.” | Waiting for the seller to confirm.” | natural |
| l09 | Only the request went through. | All that went through was the request. | natural |
| l09 | At this store, the order stays active until the seller confirms. | Here the order stays active until the seller confirms. | natural |
| l09 | A customer who thinks it’s canceled might go ahead and place another order somewhere else. | If you think it’s canceled, you might just order again somewhere else. | natural |
| l10 | That’s what the model missed when it gave that reply a nine. | That’s what the model missed when it gave that reply a nine. | natural |
| l10 | Even a person reading just the reply couldn’t know whether the order had actually been canceled. | A person couldn’t tell from the reply alone if the order had actually been canceled. | natural |
| l11 | Let’s try a better prompt. | Let’s try a better prompt. | natural |
| l11 | Give the model the customer’s message, the draft, and the order record from when the draft was written. | Give the model the customer’s message, the draft and the order record at the time of the draft. | natural |
| l11 | Include the store policy the reviewer already knows. | Include the store rules the rep already knows. | natural |
| l12 | But even with the same evidence, one reviewer might focus on tone and another on promises. | Even with all that, one person might care about tone, another about promises. | natural |
| l12 | We need to spell out what counts as a pass or a fail. | We have to spell out what passes and what fails. | natural |
| l12 | That’s our rubric. | That’s the rubric. | natural |
| l13 | We’ll check just one thing. | Let’s check just one thing. | natural |
| l13 | If the seller hasn’t confirmed yet, fail any reply that says the order is canceled. | If the seller hasn’t confirmed, fail any reply saying the order’s canceled. | natural |
| l13 | Pass a reply that says the request went through and confirmation is still pending. | Pass it if it says the request went through and we’re waiting for confirmation. | natural |
| l14 | Ask for a verdict and quotes from the order record and the draft. | Ask for a verdict and quotes from the order record and the draft. | natural |
| l14 | Here’s what we’d expect. | Here’s what we’d want it to say. | natural |
| l14 | Fail. | Fail. | natural |
| l14 | The record says, “Waiting for the seller to confirm.” | The record says, “Waiting for the seller to confirm.” | natural |
| l14 | The draft says, “your order has been canceled.” | The draft says, “Your order has been canceled.” | natural |
| l14 | Now you can check the decision. | Now you can check its call. | natural |
| l15 | Even if it gets this one right, would you trust it with ten thousand replies? | Even if it gets this one right, would you trust it with ten thousand replies? | natural |
| l15 | I wrote a line of code that blocks any reply containing the text “cancel.” | I wrote one line of code to block any reply that contains “cancel.” | natural |
| l15 | It catches this one too. | It catches this one too. | natural |
| l16 | Keep the order record the same and test the model with two new replies. | Keep the order record as it is and try two more replies. | natural |
| l16 | First, “We’ve submitted your cancellation request. | First, “We’ve sent in your cancellation request. | natural |
| l16 | We’re still waiting for the seller to confirm.” | We’re still waiting for the seller to confirm.” | natural |
| l16 | That should pass. | That should pass. | natural |
| l16 | The code blocks it because it finds “cancel” inside “cancellation.” | The code blocks it because “cancellation” has “cancel” in it. | natural |
| l17 | Second, “We’ve already voided your order.” | Second, “We’ve already voided your order.” | natural |
| l17 | The code lets it through. | The code lets that one through. | natural |
| l17 | But if I told you that, you’d think the job was done. | But if I said that to you, you’d think it was done. | natural |
| l17 | The model needs to flag this reply and let the first one through. | The model should flag this one and let the first one through. | natural |
| l18 | Testing on the examples you used to tune the prompt can make the judge look better than it is. | Testing on the same examples you used to tweak your prompt can make the judge look better than it is. | natural |
| l18 | Set aside fresh replies before writing your rubric or prompt. | Save some fresh replies before you write the rubric or the prompt. | natural |
| l18 | Give the model and your reviewers the same records. | Show the model and the reviewers the same records. | natural |
| l18 | Have them grade independently. | Let them grade separately. | natural |
| l19 | If reviewers disagree, check the policy and records together. | If the reviewers disagree, check the policy and the records together. | natural |
| l19 | Track down any missing information. | Look up anything that’s missing. | natural |
| l19 | Once the reviewers agree, count how many false promises the model missed and how many good replies it blocked. | Once they agree, count how many false promises the model missed and how many good replies it blocked. | natural |
| l20 | Back to those ten thousand replies. | Back to those ten thousand replies. | natural |
| l20 | I’d start by having the model flag suspicious drafts for people to review. | I’d start by having the model flag suspicious drafts for people to check. | natural |
| l20 | I’d also sample the ones it passed. | I’d also spot-check some of the ones it passed. | natural |
| l20 | If it confuses a request with a completed cancellation, it could repeat that mistake hundreds of times. | If it mistakes a request for a completed cancellation, it could make that mistake hundreds of times. | natural |

## 评分表

- V1 3 证据：l03 asks how a rep knows the answer is accurate. l08 “Hang on. Don’t send that.” sounds like the person I’d actually hear on the other end of that question.
- V2 3 证据：l04 raises the risk of a vague quality check, l05 asks what the rep checks, and l06 follows the order straight away. “Is a high score enough?” needs no prior number.
- V3 3 证据：l14 names the order record and the draft. l18 identifies the examples used to tune the prompt, and l19 tells me to wait for reviewer agreement before counting errors.
- V4 2 证据：l14 “Here’s what we’d expect” is optional if a pause signals the sample verdict. l20 earns its return to ten thousand by showing how a mistake could repeat.
- V5 3 证据：The two short questions at l05 give a 15.4-second passage breathing room. l18 breaks its explanation into a warning and three short, speakable instructions.
- V6 3 证据：The one possible cut at l14 has a spoken alternative. Five lines are ranked by reading difficulty below. No line sounds off in the current context.
- R 2 证据：I31 resolved at l02 by addressing the listener. I32 resolved at l03 by asking about accuracy. I33 resolved at l05 with two questions. I34 resolved with “How reviewers decide.” I35 resolved by moving batch risk to l20. I36 resolved with “Is a high score enough?” I37 resolved at l08 with direct speech. I38 resolved at l10 by naming the model. I39 resolved at l11 with “prompt.” I40 resolved at l14 with two named sources. I41 remains optional and unchanged at l14 despite the general edit note. I42 resolved at l17 by asking what the listener would infer. I43 resolved at l18 by linking the test to prompt tuning. I44 resolved at l19 with reviewer agreement. I45 resolved at l20 by naming the cancellation error. No rejection rationale was supplied. No new must-fix issue.

## 问题表

| 位置 | 维度 | 级别 | 原文 | 问题 | 改写 |
|---|---|---|---|---|---|
| l14 | V4 | 建议 | Here’s what we’d expect. | This still works as a spoken cue for the hypothetical answer. If the narrator pauses, a shorter cue will do. | For example, “Fail.” |

## 整体观察

By reading difficulty, the top five are l18 on reusing examples, l11 on the order record, l19 on the two counts, l14 on quoting both sources and l02 on the term. These are natural lines. Give the listener time to hear the key distinctions.
Keep the two questions in l05, the interruption in l08, and the contrast between the two test replies in l16–17.
Reviewed the supplied text for spoken rhythm and checked the chapter titles. No recording was assessed.
