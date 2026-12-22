# On-screen text (screen by screen)

For each narration line, the text blocks visible just before it ends: `[level size px]` text (word count). Levels: eyebrow label, display big number, h1 title, h2 subtitle, body, caption, chart text. Screenshots are 1920×1080 at that moment (narration subtitles are burned in at the bottom of the final cut, not shown here).

## s1 Cold open (before the title card)
### l01（11.2s）
- narration：You run a support team with ten thousand replies to review every day. Your most experienced rep knows which promises to watch out for. Can one person read them all?
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] Who can review 10,000?（4 words）
- [chart 54px] One reviewer（2 words）
- total（excl. eyebrow & chart）：1 blocks，4 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/en/s1_l01.png`
### l02（13.5s）
- narration：With a large language model, you can review replies in batches. That can save staff time, though model calls cost money too. Using a language model to evaluate answers is called LLM as a judge.
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] LLM as a Judge（4 words）
- [chart 54px] Batch review（2 words）
- [div 28px] Zheng et al. · MT-Bench · §3（5 words）
- total（excl. eyebrow & chart）：2 blocks，9 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/en/s1_l02.png`
### l03（11.5s）
- narration：But watch your rep review a reply. They open the order and check what actually happened. If your program sends the model only the reply, how could it possibly know?
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] Who sees the order?（4 words）
- [chart 117px] ?（0 words）
- [chart 43px] Reviewer（1 words）
- [chart 43px] Model（1 words）
- total（excl. eyebrow & chart）：1 blocks，4 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/en/s1_l03.png`

## c_problem（chapter card）
- Watch a human review
- screenshot：``

## s2 How does a person decide?
### l04（12.7s）
- narration：Let’s sit in on one review. What the rep looks up tells us what evidence to give the model. Why they flag a reply tells us what to put in the grading criteria.
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] Learn from the reviewer（4 words）
- [chart 42px] What to check（3 words）
- [chart 42px] Why flag it（3 words）
- [chart 51px] Evidence（1 words）
- [chart 51px] Criteria（1 words）
- [div 28px] Hamel Husain · Using LLM-as-a-Judge（4 words）
- total（excl. eyebrow & chart）：2 blocks，8 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/en/s2_l04.png`
### l05（10.8s）
- narration：There’s a catch with batch reviews. If the model misunderstands a rule, it could repeat the same mistake hundreds of times. We’ll need other examples to test it.
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] One mistake at scale（4 words）
- [chart 54px] Repeated errors（2 words）
- total（excl. eyebrow & chart）：1 blocks，4 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/en/s2_l05.png`
### l06（9.2s）
- narration：Here’s an order on our reviewer’s screen. The customer asks, “Please cancel my order.” Support drafts a reply. “Hi, your order has been canceled.”
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] A cancellation request（3 words）
- [chart 48px] Please cancel my order.（4 words）
- [chart 48px] Order already canceled（3 words）
- total（excl. eyebrow & chart）：1 blocks，3 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/en/s2_l06.png`

## c_experiment（chapter card）
- What did the nine miss?
- screenshot：``

## s3 What went wrong?
### l07（8.8s）
- narration：Here’s a tempting prompt. “Rate this support reply out of ten.” Imagine the model gives it a nine because it’s polite and direct.
- [eyebrow 26px] EXAMPLE VERDICT（2 words）
- [h1 78px] Is a score enough?（4 words）
- [chart 143px] 9/10（2 words）
- [chart 62px] Polite（1 words）
- [chart 62px] Direct（1 words）
- total（excl. eyebrow & chart）：1 blocks，4 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/en/s3_l07.png`
### l08（11.5s）
- narration：The experienced rep stops that message. They pull up the order record as it stood when the reply was written. It says, “Cancellation requested. Waiting for the seller to confirm.”
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] Check the order record（4 words）
- [chart 48px] At reply time（3 words）
- [chart 50px] Requested（1 words）
- [chart 50px] Pending（1 words）
- [chart 50px] Canceled（1 words）
- total（excl. eyebrow & chart）：1 blocks，4 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/en/s3_l08.png`
### l09（11.9s）
- narration：Only the request went through. At this store, the order stays active until the seller confirms. A customer who thinks it’s canceled might go ahead and place another order somewhere else.
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] A request needs confirmation（4 words）
- [chart 48px] Seller must confirm（3 words）
- [chart 50px] Requested（1 words）
- [chart 50px] Pending（1 words）
- [chart 50px] Canceled（1 words）
- total（excl. eyebrow & chart）：1 blocks，4 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/en/s3_l09.png`
### l10（8.1s）
- narration：That’s what the nine missed. Even a person reading just that reply couldn’t tell whether the order had actually been canceled.
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] What’s missing?（2 words）
- [chart 48px] Order status（2 words）
- [chart 90px] ?（0 words）
- [chart 46px] Reply（1 words）
- total（excl. eyebrow & chart）：1 blocks，2 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/en/s3_l10.png`

## c_lens（chapter card）
- Write the rubric
- screenshot：``

## s4 How do we teach the judge?
### l11（13.5s）
- narration：Let’s rebuild our request. Give the model the customer’s message, the draft, and the order record from when the draft was written. The reviewer also knows the store policy. We need to include that too.
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] Give both reviewers context（4 words）
- [chart 47px] Request（1 words）
- [chart 47px] Draft（1 words）
- [chart 47px] Record（1 words）
- [chart 47px] Policy（1 words）
- total（excl. eyebrow & chart）：1 blocks，4 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/en/s4_l11.png`
### l12（12.3s）
- narration：But even with the same evidence, one reviewer might focus on tone and another on promises. We need to spell out what counts as a pass or a fail. That’s our rubric.
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] Rubric（1 words）
- [chart 42px] Tone（1 words）
- [chart 42px] Promise（1 words）
- [chart 51px] Polite?（1 words）
- [chart 51px] Supported?（1 words）
- [div 28px] Hamel Husain · Using LLM-as-a-Judge（4 words）
- total（excl. eyebrow & chart）：2 blocks，5 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/en/s4_l12.png`
### l13（13.1s）
- narration：We’ll check just one thing. If the seller hasn’t confirmed yet, fail any reply that says the order is canceled. Pass a reply that says the request went through and confirmation is still pending.
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] What counts as a pass?（5 words）
- [chart 42px] Still pending（2 words）
- [chart 42px] Claims cancellation（2 words）
- [chart 51px] Pass（1 words）
- [chart 51px] Fail（1 words）
- total（excl. eyebrow & chart）：1 blocks，5 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/en/s4_l13.png`
### l14（15.0s）
- narration：Ask the judge for a verdict and quotes from both texts. Here’s what we’d expect. Fail. The record says, “Waiting for the seller to confirm.” The draft says, “your order has been canceled.” Now you can check the decision.
- screen unchanged from previous line
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/en/s4_l14.png`

## c_real（chapter card）
- Did it get lucky?
- screenshot：``

## s5 Did it understand?
### l15（11.2s）
- narration：Even if the model gets this right, is that enough? I wrote a line of code that blocks any reply containing the text “cancel.” It catches this one too.
- [eyebrow 26px] EXAMPLE VERDICT（2 words）
- [h1 78px] Verdict（1 words）
- [chart 56px] Waiting for confirmation（3 words）
- [chart 54px] Order canceled（2 words）
- [chart 65px] Fail（1 words）
- total（excl. eyebrow & chart）：1 blocks，1 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/en/s5_l15.png`
### l16（15.8s）
- narration：Keep the order record the same and test the model with two new replies. First, “We’ve submitted your cancellation request. We’re still waiting for the seller to confirm.” That should pass. The code blocks it because it finds “cancel” inside “cancellation.”
- screen unchanged from previous line
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/en/s5_l16.png`
### l17（13.8s）
- narration：Second, “We’ve already voided your order.” The code lets it through. But “voided” still promises the job is done. To pass this test, the model needs to flag this reply and let the previous one through.
- screen unchanged from previous line
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/en/s5_l17.png`

## c_fix（chapter card）
- How do we test the judge?
- screenshot：``

## s6 When can we rely on it?
### l18（14.6s）
- narration：Testing on familiar examples can make the judge look better than it is. Save some replies you never used to tune the prompt or rubric. Give reviewers and the model the same records and have them grade independently.
- [eyebrow 26px] CODE TEST · EXPECTED VERDICT（4 words）
- [h1 78px] A promise without “cancel”（4 words）
- [chart 59px] Already voided（2 words）
- [chart 48px] Keyword（1 words）
- [chart 48px] Expected（1 words）
- total（excl. eyebrow & chart）：1 blocks，4 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/en/s6_l18.png`
### l19（13.1s）
- narration：If reviewers disagree, check the policy and records together. Track down any missing information. Once you’ve settled the labels, count how many false promises the model missed and how many good replies it blocked.
- screen unchanged from previous line
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/en/s6_l19.png`
### l20（13.8s）
- narration：Back to those ten thousand replies. I’d start by having the model flag suspicious drafts for people to review. I’d also sample the ones it passed. Even one missed promise about a canceled order is worth investigating.
- screen unchanged from previous line
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r1/materials/screen/en/s6_l20.png`

