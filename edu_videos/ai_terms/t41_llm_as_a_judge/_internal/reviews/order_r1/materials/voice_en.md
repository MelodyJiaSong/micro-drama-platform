# Narration (in playback order)

Each line: id (spoken duration / pause after): exactly what the narrator says. [On screen: …] lists the most prominent on-screen text when the line ends, only so you can tell whether words like 'this' or 'on the left' point at something; the visuals are reviewed separately. Title and chapter cards are silent; they only mark scene changes.

## Cold open (before the title card)
- l01（11.2s / pause 0.3s）：You run a support team with ten thousand replies to review every day. Your most experienced rep knows which promises to watch out for. Can one person read them all?  [On screen: 「Who can review 10,000?」, a chart]
- l02（13.5s / pause 0.3s）：With a large language model, you can review replies in batches. That can save staff time, though model calls cost money too. Using a language model to evaluate answers is called LLM as a judge.  [On screen: 「LLM as a Judge」, 「Zheng et al. · MT-Bench · §3」, a chart]
- l03（11.5s）：But watch your rep review a reply. They open the order and check what actually happened. If your program sends the model only the reply, how could it possibly know?  [On screen: 「Who sees the order?」, a chart]

> [On screen: title card (series + episode title)]

> [On screen: chapter card “Watch a human review”]

## How does a person decide?
- l04（12.7s / pause 0.3s）：Let’s sit in on one review. What the rep looks up tells us what evidence to give the model. Why they flag a reply tells us what to put in the grading criteria.  [On screen: 「Learn from the reviewer」, 「Hamel Husain · Using LLM-as-a-Judge」, a chart]
- l05（10.8s / pause 0.4s）：There’s a catch with batch reviews. If the model misunderstands a rule, it could repeat the same mistake hundreds of times. We’ll need other examples to test it.  [On screen: 「One mistake at scale」, a chart]
- l06（9.2s）：Here’s an order on our reviewer’s screen. The customer asks, “Please cancel my order.” Support drafts a reply. “Hi, your order has been canceled.”  [On screen: 「A cancellation request」, a chart]

> [On screen: chapter card “What did the nine miss?”]

## What went wrong?
- l07（8.8s / pause 0.3s）：Here’s a tempting prompt. “Rate this support reply out of ten.” Imagine the model gives it a nine because it’s polite and direct.  [On screen: 「Is a score enough?」, a chart]
- l08（11.5s / pause 0.3s）：The experienced rep stops that message. They pull up the order record as it stood when the reply was written. It says, “Cancellation requested. Waiting for the seller to confirm.”  [On screen: 「Check the order record」, a chart]
- l09（11.9s / pause 0.4s）：Only the request went through. At this store, the order stays active until the seller confirms. A customer who thinks it’s canceled might go ahead and place another order somewhere else.  [On screen: 「A request needs confirmation」, a chart]
- l10（8.1s）：That’s what the nine missed. Even a person reading just that reply couldn’t tell whether the order had actually been canceled.  [On screen: 「What’s missing?」, a chart]

> [On screen: chapter card “Write the rubric”]

## How do we teach the judge?
- l11（13.5s / pause 0.4s）：Let’s rebuild our request. Give the model the customer’s message, the draft, and the order record from when the draft was written. The reviewer also knows the store policy. We need to include that too.  [On screen: 「Give both reviewers context」, a chart]
- l12（12.3s / pause 0.3s）：But even with the same evidence, one reviewer might focus on tone and another on promises. We need to spell out what counts as a pass or a fail. That’s our rubric.  [On screen: 「Rubric」, 「Hamel Husain · Using LLM-as-a-Judge」, a chart]
- l13（13.1s / pause 0.4s）：We’ll check just one thing. If the seller hasn’t confirmed yet, fail any reply that says the order is canceled. Pass a reply that says the request went through and confirmation is still pending.  [On screen: 「What counts as a pass?」, a chart]
- l14（15.0s）：Ask the judge for a verdict and quotes from both texts. Here’s what we’d expect. Fail. The record says, “Waiting for the seller to confirm.” The draft says, “your order has been canceled.” Now you can check the decision.  [On screen: 「What counts as a pass?」, a chart]

> [On screen: chapter card “Did it get lucky?”]

## Did it understand?
- l15（11.2s / pause 0.3s）：Even if the model gets this right, is that enough? I wrote a line of code that blocks any reply containing the text “cancel.” It catches this one too.  [On screen: 「Verdict」, a chart]
- l16（15.8s / pause 0.3s）：Keep the order record the same and test the model with two new replies. First, “We’ve submitted your cancellation request. We’re still waiting for the seller to confirm.” That should pass. The code blocks it because it finds “cancel” inside “cancellation.”  [On screen: 「Verdict」, a chart]
- l17（13.8s）：Second, “We’ve already voided your order.” The code lets it through. But “voided” still promises the job is done. To pass this test, the model needs to flag this reply and let the previous one through.  [On screen: 「Verdict」, a chart]

> [On screen: chapter card “How do we test the judge?”]

## When can we rely on it?
- l18（14.6s / pause 0.3s）：Testing on familiar examples can make the judge look better than it is. Save some replies you never used to tune the prompt or rubric. Give reviewers and the model the same records and have them grade independently.  [On screen: 「A promise without “cancel”」, a chart]
- l19（13.1s / pause 0.4s）：If reviewers disagree, check the policy and records together. Track down any missing information. Once you’ve settled the labels, count how many false promises the model missed and how many good replies it blocked.  [On screen: 「A promise without “cancel”」, a chart]
- l20（13.8s）：Back to those ten thousand replies. I’d start by having the model flag suspicious drafts for people to review. I’d also sample the ones it passed. Even one missed promise about a canceled order is worth investigating.  [On screen: 「A promise without “cancel”」, a chart]

