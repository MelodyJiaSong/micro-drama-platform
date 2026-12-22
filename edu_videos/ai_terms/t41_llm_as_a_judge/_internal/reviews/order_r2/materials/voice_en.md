# Narration (in playback order)

Each line: id (spoken duration / pause after): exactly what the narrator says. [On screen: …] lists the most prominent on-screen text when the line ends, only so you can tell whether words like 'this' or 'on the left' point at something; the visuals are reviewed separately. Title and chapter cards are silent; they only mark scene changes.

## Cold open (before the title card)
- l01（10.8s / pause 0.3s）：You run a support team. Ten thousand replies need checking every day. Your most experienced rep knows which promises to watch out for. Can one person read them all?  [On screen: 「10,000 replies a day」, a chart]
- l02（16.5s / pause 0.4s）：A large language model can review replies in batches. This saves staff time, though model calls cost money too. When you ask a model to grade an answer, you’re using it as a judge. That’s what people mean by LLM as a judge.  [On screen: 「LLM as a Judge」, 「Zheng et al. · MT-Bench · §3」, a chart]
- l03（12.7s）：But how does your best rep know whether a reply is accurate? They pull up the order. If your program sends the model only the reply, how can it check what really happened?  [On screen: 「Who sees the order?」, a chart]

> [On screen: title card (series + episode title)]

> [On screen: chapter card “How reviewers decide”]

## How does a person decide?
- l04（13.1s / pause 0.3s）：Your rep has worked here for years. They know which promises could get the store into trouble. How would a model know what matters to you if you just asked for a quality check?  [On screen: 「Learn from the reviewer」, 「Hamel Husain · Using LLM-as-a-Judge」, a chart]
- l05（15.4s / pause 0.4s）：Before I hand this job to a model, I’d ask the rep to walk me through one review. What do they look up? Why would they stop a reply from going out? That’s what we need to teach the model.  [On screen: 「Follow one review」, a chart]
- l06（9.2s）：Here’s an order on our reviewer’s screen. The customer asks, “Please cancel my order.” Support drafts a reply. “Hi, your order has been canceled.”  [On screen: 「A cancellation request」, a chart]

> [On screen: chapter card “Is a high score enough?”]

## What went wrong?
- l07（8.8s / pause 0.3s）：Here’s a tempting prompt. “Rate this support reply out of ten.” Imagine the model gives it a nine because it’s polite and direct.  [On screen: 「Is a score enough?」, a chart]
- l08（11.2s / pause 0.4s）：Our reviewer says, “Hang on. Don’t send that.” They check the order record from when the reply was written. It says, “Cancellation requested. Waiting for the seller to confirm.”  [On screen: 「Check the order record」, a chart]
- l09（11.9s / pause 0.4s）：Only the request went through. At this store, the order stays active until the seller confirms. A customer who thinks it’s canceled might go ahead and place another order somewhere else.  [On screen: 「A request needs confirmation」, a chart]
- l10（10.8s）：That’s what the model missed when it gave that reply a nine. Even a person reading just the reply couldn’t know whether the order had actually been canceled.  [On screen: 「What’s missing?」, a chart]

> [On screen: chapter card “Set the criteria”]

## How do we teach the judge?
- l11（11.9s / pause 0.3s）：Let’s try a better prompt. Give the model the customer’s message, the draft, and the order record from when the draft was written. Include the store policy the reviewer already knows.  [On screen: 「Context for the model」, a chart]
- l12（12.3s / pause 0.3s）：But even with the same evidence, one reviewer might focus on tone and another on promises. We need to spell out what counts as a pass or a fail. That’s our rubric.  [On screen: 「Rubric」, 「Hamel Husain · Using LLM-as-a-Judge」, a chart]
- l13（13.1s / pause 0.4s）：We’ll check just one thing. If the seller hasn’t confirmed yet, fail any reply that says the order is canceled. Pass a reply that says the request went through and confirmation is still pending.  [On screen: 「What counts as a pass?」, a chart]
- l14（15.8s）：Ask for a verdict and quotes from the order record and the draft. Here’s what we’d expect. Fail. The record says, “Waiting for the seller to confirm.” The draft says, “your order has been canceled.” Now you can check the decision.  [On screen: 「Verdict」, a chart]

> [On screen: chapter card “Did it get lucky?”]

## Did it understand?
- l15（12.7s / pause 0.3s）：Even if it gets this one right, would you trust it with ten thousand replies? I wrote a line of code that blocks any reply containing the text “cancel.” It catches this one too.  [On screen: 「The keyword test」, a chart]
- l16（15.8s / pause 0.4s）：Keep the order record the same and test the model with two new replies. First, “We’ve submitted your cancellation request. We’re still waiting for the seller to confirm.” That should pass. The code blocks it because it finds “cancel” inside “cancellation.”  [On screen: 「A false alarm」, a chart]
- l17（13.8s）：Second, “We’ve already voided your order.” The code lets it through. But if I told you that, you’d think the job was done. The model needs to flag this reply and let the first one through.  [On screen: 「A missed promise」, a chart]

> [On screen: chapter card “How do we test the judge?”]

## When can we rely on it?
- l18（16.2s / pause 0.3s）：Testing on the examples you used to tune the prompt can make the judge look better than it is. Set aside fresh replies before writing your rubric or prompt. Give the model and your reviewers the same records. Have them grade independently.  [On screen: 「Grade independently」, 「OpenAI · Evaluation best practices」, a chart]
- l19（12.7s / pause 0.4s）：If reviewers disagree, check the policy and records together. Track down any missing information. Once the reviewers agree, count how many false promises the model missed and how many good replies it blocked.  [On screen: 「Resolve disagreements first」, 「OpenAI · Evaluation best practices」, a chart]
- l20（16.2s）：Back to those ten thousand replies. I’d start by having the model flag suspicious drafts for people to review. I’d also sample the ones it passed. If it confuses a request with a completed cancellation, it could repeat that mistake hundreds of times.  [On screen: 「Reviewing 10,000 replies」, 「AI narration / MiSans」, a chart]

