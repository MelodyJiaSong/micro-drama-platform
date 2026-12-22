## s1 Who should review these? [冷开场]
- l01: You run a support team. Ten thousand replies need checking every day. Your most experienced rep knows which promises to watch out for. Can one person read them all?
- l02: A large language model can review replies in batches. This saves staff time, though model calls cost money too. When you ask a model to grade an answer, you’re using it as a judge. That’s what people mean by LLM as a judge.
- l03: But how does your best rep know whether a reply is accurate? They pull up the order. If your program sends the model only the reply, how can it check what really happened?

## s2 How does a person decide? [章:problem]
- l04: Your rep has worked here for years. They know which promises could get the store into trouble. How would a model know what matters to you if you just asked for a quality check?
- l05: Before I hand this job to a model, I’d ask the rep to walk me through one review. What do they look up? Why would they stop a reply from going out? That’s what we need to teach the model.
- l06: Here’s an order on our reviewer’s screen. The customer asks, “Please cancel my order.” Support drafts a reply. “Hi, your order has been canceled.”

## s3 What went wrong? [章:experiment]
- l07: Here’s a tempting prompt. “Rate this support reply out of ten.” Imagine the model gives it a nine because it’s polite and direct.
- l08: Our reviewer says, “Hang on. Don’t send that.” They check the order record from when the reply was written. It says, “Cancellation requested. Waiting for the seller to confirm.”
- l09: Only the request went through. At this store, the order stays active until the seller confirms. A customer who thinks it’s canceled might go ahead and place another order somewhere else.
- l10: That’s what the model missed when it gave that reply a nine. Even a person reading just the reply couldn’t know whether the order had actually been canceled.

## s4 How do we teach the judge? [章:lens]
- l11: Let’s try a better prompt. Give the model the customer’s message, the draft, and the order record from when the draft was written. Include the store policy the reviewer already knows.
- l12: But even with the same evidence, one reviewer might focus on tone and another on promises. We need to spell out what counts as a pass or a fail. That’s our rubric.
- l13: We’ll check just one thing. If the seller hasn’t confirmed yet, fail any reply that says the order is canceled. Pass a reply that says the request went through and confirmation is still pending.
- l14: Ask for a verdict and quotes from the order record and the draft. Here’s what we’d expect. Fail. The record says, “Waiting for the seller to confirm.” The draft says, “your order has been canceled.” Now you can check the decision.

## s5 Did it understand? [章:real]
- l15: Even if it gets this one right, would you trust it with ten thousand replies? I wrote a line of code that blocks any reply containing the text “cancel.” It catches this one too.
- l16: Keep the order record the same and test the model with two new replies. First, “We’ve submitted your cancellation request. We’re still waiting for the seller to confirm.” That should pass. The code blocks it because it finds “cancel” inside “cancellation.”
- l17: Second, “We’ve already voided your order.” The code lets it through. But if I told you that, you’d think the job was done. The model needs to flag this reply and let the first one through.

## s6 When can we rely on it? [章:fix]
- l18: Testing on the examples you used to tune the prompt can make the judge look better than it is. Set aside fresh replies before writing your rubric or prompt. Give the model and your reviewers the same records. Have them grade independently.
- l19: If reviewers disagree, check the policy and records together. Track down any missing information. Once the reviewers agree, count how many false promises the model missed and how many good replies it blocked.
- l20: Back to those ten thousand replies. I’d start by having the model flag suspicious drafts for people to review. I’d also sample the ones it passed. If it confuses a request with a completed cancellation, it could repeat that mistake hundreds of times.
