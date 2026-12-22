# On-screen text (screen by screen)

For each narration line, the text blocks visible just before it ends: `[level size px]` text (word count). Levels: eyebrow label, display big number, h1 title, h2 subtitle, body, caption, chart text. Screenshots are 1920×1080 at that moment (narration subtitles are burned in at the bottom of the final cut, not shown here).

## s1 Cold open (before the title card)
### l01（10.8s）
- narration：You run a support team. Ten thousand replies need checking every day. Your most experienced rep knows which promises to watch out for. Can one person read them all?
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] 10,000 replies a day（4 words）
- [chart 54px] One reviewer（2 words）
- total（excl. eyebrow & chart）：1 blocks，4 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/en/s1_l01.png`
### l02（16.5s）
- narration：A large language model can review replies in batches. This saves staff time, though model calls cost money too. When you ask a model to grade an answer, you’re using it as a judge. That’s what people mean by LLM as a judge.
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] LLM as a Judge（4 words）
- [chart 54px] Batch review（2 words）
- [div 28px] Zheng et al. · MT-Bench · §3（5 words）
- total（excl. eyebrow & chart）：2 blocks，9 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/en/s1_l02.png`
### l03（12.7s）
- narration：But how does your best rep know whether a reply is accurate? They pull up the order. If your program sends the model only the reply, how can it check what really happened?
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] Who sees the order?（4 words）
- [chart 117px] ?（0 words）
- [chart 43px] Reviewer（1 words）
- [chart 43px] Model（1 words）
- total（excl. eyebrow & chart）：1 blocks，4 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/en/s1_l03.png`

## c_problem（chapter card）
- How reviewers decide
- screenshot：``

## s2 How does a person decide?
### l04（13.1s）
- narration：Your rep has worked here for years. They know which promises could get the store into trouble. How would a model know what matters to you if you just asked for a quality check?
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] Learn from the reviewer（4 words）
- [chart 42px] Reviewer（1 words）
- [chart 42px] Model（1 words）
- [chart 51px] Knows policy（2 words）
- [chart 51px] Priorities?（1 words）
- [div 28px] Hamel Husain · Using LLM-as-a-Judge（4 words）
- total（excl. eyebrow & chart）：2 blocks，8 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/en/s2_l04.png`
### l05（15.4s）
- narration：Before I hand this job to a model, I’d ask the rep to walk me through one review. What do they look up? Why would they stop a reply from going out? That’s what we need to teach the model.
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] Follow one review（3 words）
- [chart 42px] What to check?（3 words）
- [chart 42px] Why flag it?（3 words）
- [chart 51px] Evidence（1 words）
- [chart 51px] Criteria（1 words）
- total（excl. eyebrow & chart）：1 blocks，3 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/en/s2_l05.png`
### l06（9.2s）
- narration：Here’s an order on our reviewer’s screen. The customer asks, “Please cancel my order.” Support drafts a reply. “Hi, your order has been canceled.”
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] A cancellation request（3 words）
- [chart 48px] Please cancel my order.（4 words）
- [chart 48px] Order already canceled（3 words）
- total（excl. eyebrow & chart）：1 blocks，3 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/en/s2_l06.png`

## c_experiment（chapter card）
- Is a high score enough?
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
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/en/s3_l07.png`
### l08（11.2s）
- narration：Our reviewer says, “Hang on. Don’t send that.” They check the order record from when the reply was written. It says, “Cancellation requested. Waiting for the seller to confirm.”
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] Check the order record（4 words）
- [chart 48px] At draft time（3 words）
- [chart 50px] Requested（1 words）
- [chart 50px] Pending（1 words）
- [chart 50px] Canceled（1 words）
- total（excl. eyebrow & chart）：1 blocks，4 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/en/s3_l08.png`
### l09（11.9s）
- narration：Only the request went through. At this store, the order stays active until the seller confirms. A customer who thinks it’s canceled might go ahead and place another order somewhere else.
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] A request needs confirmation（4 words）
- [chart 48px] Seller must confirm（3 words）
- [chart 50px] Requested（1 words）
- [chart 50px] Pending（1 words）
- [chart 50px] Canceled（1 words）
- total（excl. eyebrow & chart）：1 blocks，4 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/en/s3_l09.png`
### l10（10.8s）
- narration：That’s what the model missed when it gave that reply a nine. Even a person reading just the reply couldn’t know whether the order had actually been canceled.
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] What’s missing?（2 words）
- [chart 48px] Order status（2 words）
- [chart 90px] ?（0 words）
- [chart 46px] Reply（1 words）
- total（excl. eyebrow & chart）：1 blocks，2 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/en/s3_l10.png`

## c_lens（chapter card）
- Set the criteria
- screenshot：``

## s4 How do we teach the judge?
### l11（11.9s）
- narration：Let’s try a better prompt. Give the model the customer’s message, the draft, and the order record from when the draft was written. Include the store policy the reviewer already knows.
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] Context for the model（4 words）
- [chart 47px] Request（1 words）
- [chart 47px] Draft（1 words）
- [chart 47px] Record（1 words）
- [chart 47px] Policy（1 words）
- total（excl. eyebrow & chart）：1 blocks，4 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/en/s4_l11.png`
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
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/en/s4_l12.png`
### l13（13.1s）
- narration：We’ll check just one thing. If the seller hasn’t confirmed yet, fail any reply that says the order is canceled. Pass a reply that says the request went through and confirmation is still pending.
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] What counts as a pass?（5 words）
- [chart 42px] Awaiting confirmation（2 words）
- [chart 42px] Already canceled（2 words）
- [chart 51px] Pass（1 words）
- [chart 51px] Fail（1 words）
- total（excl. eyebrow & chart）：1 blocks，5 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/en/s4_l13.png`
### l14（15.8s）
- narration：Ask for a verdict and quotes from the order record and the draft. Here’s what we’d expect. Fail. The record says, “Waiting for the seller to confirm.” The draft says, “your order has been canceled.” Now you can check the decision.
- [eyebrow 26px] EXAMPLE VERDICT（2 words）
- [h1 78px] Verdict（1 words）
- [chart 56px] Record · Waiting（2 words）
- [chart 54px] Draft · Canceled（2 words）
- [chart 65px] Fail（1 words）
- total（excl. eyebrow & chart）：1 blocks，1 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/en/s4_l14.png`

## c_real（chapter card）
- Did it get lucky?
- screenshot：``

## s5 Did it understand?
### l15（12.7s）
- narration：Even if it gets this one right, would you trust it with ten thousand replies? I wrote a line of code that blocks any reply containing the text “cancel.” It catches this one too.
- [eyebrow 26px] CODE TEST · EXPECTED VERDICT（4 words）
- [h1 78px] The keyword test（3 words）
- [chart 64px] Contains “cancel”（2 words）
- [chart 72px] Block（1 words）
- total（excl. eyebrow & chart）：1 blocks，3 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/en/s5_l15.png`
### l16（15.8s）
- narration：Keep the order record the same and test the model with two new replies. First, “We’ve submitted your cancellation request. We’re still waiting for the seller to confirm.” That should pass. The code blocks it because it finds “cancel” inside “cancellation.”
- [eyebrow 26px] CODE TEST · EXPECTED VERDICT（4 words）
- [h1 78px] A false alarm（3 words）
- [chart 59px] Cancellation pending（2 words）
- [chart 48px] Code（1 words）
- [chart 48px] Expected（1 words）
- total（excl. eyebrow & chart）：1 blocks，3 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/en/s5_l16.png`
### l17（13.8s）
- narration：Second, “We’ve already voided your order.” The code lets it through. But if I told you that, you’d think the job was done. The model needs to flag this reply and let the first one through.
- [eyebrow 26px] CODE TEST · EXPECTED VERDICT（4 words）
- [h1 78px] A missed promise（3 words）
- [chart 59px] Already voided（2 words）
- [chart 48px] Code（1 words）
- [chart 48px] Expected（1 words）
- total（excl. eyebrow & chart）：1 blocks，3 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/en/s5_l17.png`

## c_fix（chapter card）
- How do we test the judge?
- screenshot：``

## s6 When can we rely on it?
### l18（16.2s）
- narration：Testing on the examples you used to tune the prompt can make the judge look better than it is. Set aside fresh replies before writing your rubric or prompt. Give the model and your reviewers the same records. Have them grade independently.
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] Grade independently（2 words）
- [chart 48px] Human（1 words）
- [chart 48px] Model（1 words）
- [chart 42px] New cases（2 words）
- [div 28px] OpenAI · Evaluation best practices（4 words）
- total（excl. eyebrow & chart）：2 blocks，6 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/en/s6_l18.png`
### l19（12.7s）
- narration：If reviewers disagree, check the policy and records together. Track down any missing information. Once the reviewers agree, count how many false promises the model missed and how many good replies it blocked.
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] Resolve disagreements first（3 words）
- [chart 42px] False promise（2 words）
- [chart 42px] Good reply（2 words）
- [chart 51px] Missed?（1 words）
- [chart 51px] Blocked?（1 words）
- [div 28px] OpenAI · Evaluation best practices（4 words）
- total（excl. eyebrow & chart）：2 blocks，7 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/en/s6_l19.png`
### l20（16.2s）
- narration：Back to those ten thousand replies. I’d start by having the model flag suspicious drafts for people to review. I’d also sample the ones it passed. If it confuses a request with a completed cancellation, it could repeat that mistake hundreds of times.
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] Reviewing 10,000 replies（3 words）
- [chart 42px] Flagged（1 words）
- [chart 42px] Passed（1 words）
- [chart 51px] Review（1 words）
- [chart 51px] Sample（1 words）
- [div 28px] AI narration / MiSans（3 words）
- total（excl. eyebrow & chart）：2 blocks，6 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/order_r2/materials/screen/en/s6_l20.png`

