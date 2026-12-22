# On-screen text (screen by screen)

For each narration line, the text blocks visible just before it ends: `[level size px]` text (word count). Levels: eyebrow label, display big number, h1 title, h2 subtitle, body, caption, chart text. Screenshots are 1920×1080 at that moment (narration subtitles are burned in at the bottom of the final cut, not shown here).

## s1 Cold open (before the title card)
### l01（11.5s）
- narration：Two people logged in. The dashboard says three. Your AI code reviewer left this comment. “The logic is correct. Consider a clearer table name.” How would you grade that review?
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] Who reviews the AI?（4 words）
- [chart 48px] People（1 words）
- [chart 48px] Reported（1 words）
- [chart 44px] AI review（2 words）
- [chart 124px] 2（1 words）
- [chart 124px] 3（1 words）
- [chart 51px] Logic is correct（3 words）
- total（excl. eyebrow & chart）：1 blocks，4 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/en/s1_l01.png`
### l02（15.0s）
- narration：Imagine you’re building this code assistant. After each prompt change, you want to know how many bugs it now explains clearly that it struggled to explain before. Your team might have to read hundreds of comments all over again.
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] After each prompt change（4 words）
- [chart 42px] Engineers（1 words）
- [chart 42px] This time（2 words）
- [chart 51px] Hundreds of reviews（3 words）
- [chart 51px] Clearer?（1 words）
- total（excl. eyebrow & chart）：1 blocks，4 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/en/s1_l02.png`
### l03（9.2s）
- narration：You could ask another large language model to evaluate each comment against criteria you set. That’s what people mean by LLM as a judge.
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] LLM as a Judge（4 words）
- [chart 48px] Assistant（1 words）
- [chart 48px] Comment（1 words）
- [chart 48px] Judge（1 words）
- [div 28px] Zheng et al. · MT-Bench · §3（5 words）
- total（excl. eyebrow & chart）：2 blocks，9 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/en/s1_l03.png`

## c_problem（chapter card）
- Open the ticket
- screenshot：``

## s2 What did the engineer see?
### l04（8.5s）
- narration：Your teammate would open the ticket first. If the judge sees only the comment, can it tell what the dashboard should count?
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] What’s missing?（2 words）
- [chart 42px] Engineer（1 words）
- [chart 42px] Judge（1 words）
- [chart 51px] Reads ticket（2 words）
- [chart 51px] Sees only review（3 words）
- total（excl. eyebrow & chart）：1 blocks，2 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/en/s2_l04.png`
### l05（8.1s）
- narration：Let’s open that ticket. How many people logged in today? Each person counts once, no matter how often they logged in.
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] How many people logged in?（5 words）
- [chart 75px] Count once（2 words）
- [chart 54px] One person（2 words）
- total（excl. eyebrow & chart）：1 blocks，5 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/en/s2_l05.png`
### l06（9.6s）
- narration：Today’s table has one row per login. Lin logged in once this morning and again this afternoon. Zhou logged in once. Three rows, two people.
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] Three logins. How many people?（5 words）
- [chart 55px] Lin（1 words）
- [chart 55px] Lin（1 words）
- [chart 55px] Zhou（1 words）
- [chart 43px] 09:00（2 words）
- [chart 43px] 14:00（2 words）
- [chart 43px] 16:00（2 words）
- [chart 50px] Same person（2 words）
- [chart 50px] Another（1 words）
- total（excl. eyebrow & chart）：1 blocks，5 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/en/s2_l06.png`

## c_experiment（chapter card）
- What are we testing?
- screenshot：``

## s3 What went wrong?
### l07（9.2s）
- narration：The SQL query uses count star. That counts rows. Run it and we get three. Count distinct user IDs instead and we get two.
- [eyebrow 26px] SQL RUN（2 words）
- [h1 78px] Run the SQL（3 words）
- [chart 90px] 3（1 words）
- [chart 58px] COUNT(*)（1 words）
- [chart 90px] 2（1 words）
- [chart 58px] COUNT(DISTINCT user_id)（4 words）
- [div 28px] SQLite · Built-in Aggregate Functions（4 words）
- total（excl. eyebrow & chart）：2 blocks，7 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/en/s3_l07.png`
### l08（10.0s）
- narration：So why not just write a unit test and assert that the result equals two? Absolutely. That tells us whether the query gets this example right.
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] Unit test（2 words）
- [chart 69px] assert result == 2（3 words）
- [chart 55px] Actual   3（2 words）
- total（excl. eyebrow & chart）：1 blocks，2 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/en/s3_l08.png`
### l09（9.2s）
- narration：But we’re building the code assistant. We want to know if its review explains to the developer why the dashboard counted too many people.
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] Did the review explain it?（5 words）
- [chart 42px] Grading（1 words）
- [chart 42px] Explain why（2 words）
- [chart 51px] AI comment（2 words）
- [chart 51px] Count too high（3 words）
- total（excl. eyebrow & chart）：1 blocks，5 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/en/s3_l09.png`
### l10（14.2s）
- narration：Suppose we just ask the judge to rate the review out of ten. It might give it an eight for suggesting a specific improvement. But the assistant said the logic was correct. It missed the bug entirely.
- [eyebrow 26px] EXAMPLE VERDICT（2 words）
- [h1 78px] Eight out of ten?（4 words）
- [chart 139px] 8/10（2 words）
- [chart 55px] Specific suggestion（2 words）
- [chart 55px] Missed the bug（3 words）
- total（excl. eyebrow & chart）：1 blocks，4 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/en/s3_l10.png`

## c_lens（chapter card）
- Set the criteria
- screenshot：``

## s4 How should the judge decide?
### l11（8.8s）
- narration：Give the judge what the engineer saw. Include the ticket, the original query, the three rows, the test results, and the assistant’s comment.
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] What does the judge see?（5 words）
- [chart 47px] Ticket（1 words）
- [chart 47px] SQL（1 words）
- [chart 47px] Rows（1 words）
- [chart 47px] Results（1 words）
- [chart 47px] Review（1 words）
- total（excl. eyebrow & chart）：1 blocks，5 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/en/s4_l11.png`
### l12（9.2s）
- narration：Now spell out what it takes to pass. Those criteria are your rubric. Here we only care whether the review explains this particular bug.
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] The rubric（2 words）
- [chart 42px] Review（1 words）
- [chart 42px] Criteria（1 words）
- [chart 51px] Explains the bug?（3 words）
- [chart 51px] What passes?（2 words）
- [div 28px] Hamel Husain · Using LLM-as-a-Judge（4 words）
- total（excl. eyebrow & chart）：2 blocks，6 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/en/s4_l12.png`
### l13（13.5s）
- narration：What would a good explanation cover? It should say that someone who logs in twice gets counted twice, and that this inflates the user count. Leave out either point and the review fails this check.
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] Both points matter（3 words）
- [chart 42px] Cause（1 words）
- [chart 42px] Effect（1 words）
- [chart 51px] Same person twice（3 words）
- [chart 51px] Count too high（3 words）
- total（excl. eyebrow & chart）：1 blocks，3 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/en/s4_l13.png`
### l14（17.3s）
- narration：Let’s ask for a verdict and a quote to back it up. For the first comment, we’d expect something like this. Fail. The assistant said, “The logic is correct.” It never mentioned that Lin was counted twice or that the total was one too high.
- [eyebrow 26px] EXAMPLE VERDICT（2 words）
- [h1 78px] Verdict and quote（3 words）
- [chart 59px] “The logic is correct.”（4 words）
- [chart 65px] Fail（1 words）
- total（excl. eyebrow & chart）：1 blocks，3 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/en/s4_l14.png`

## c_real（chapter card）
- Change the comment
- screenshot：``

## s5 Try different wording
### l15（14.6s）
- narration：Even a simple keyword check gets this one right. I wrote a line of code that passes any review containing the word “deduplicate.” Our first comment never mentions it, so it fails. How could we fool this check?
- [eyebrow 26px] CODE TEST · EXPECTED VERDICT（4 words）
- [h1 78px] Just look for a keyword?（5 words）
- [chart 58px] The logic is correct（4 words）
- [chart 48px] Keyword（1 words）
- [chart 48px] Expected（1 words）
- total（excl. eyebrow & chart）：1 blocks，5 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/en/s5_l15.png`
### l16（11.9s）
- narration：Keep the SQL and change the comment. “No need to deduplicate these logins. The user count is correct.” The code sees “deduplicate” and passes the comment. It missed the word “no.”
- [eyebrow 26px] CODE TEST · EXPECTED VERDICT（4 words）
- [h1 78px] Right word, wrong meaning（4 words）
- [chart 58px] No need to deduplicate（4 words）
- [chart 48px] Keyword（1 words）
- [chart 48px] Expected（1 words）
- total（excl. eyebrow & chart）：1 blocks，4 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/en/s5_l16.png`
### l17（13.8s）
- narration：Now try this. “Lin logged in twice, so you counted one person as two. Your total is one too high.” The keyword check rejects it. But that explains the bug, so the judge should pass it.
- [eyebrow 26px] CODE TEST · EXPECTED VERDICT（4 words）
- [h1 78px] No keyword needed（3 words）
- [chart 58px] One counted twice, total too high（6 words）
- [chart 48px] Keyword（1 words）
- [chart 48px] Expected（1 words）
- total（excl. eyebrow & chart）：1 blocks，3 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/en/s5_l17.png`

## c_fix（chapter card）
- Test the judge
- screenshot：``

## s6 Can you trust the judge?
### l18（11.5s）
- narration：If you tune your judge on these examples and then test it on them, the results can look too good. Set aside fresh code and comments before you start tuning.
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] Set aside fresh cases（4 words）
- [chart 42px] Tuning（1 words）
- [chart 42px] Testing（1 words）
- [chart 51px] Seen cases（2 words）
- [chart 51px] Held-out cases（2 words）
- [div 28px] OpenAI · Evaluation best practices（4 words）
- total（excl. eyebrow & chart）：2 blocks，8 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/en/s6_l18.png`
### l19（14.6s）
- narration：Have engineers and the judge grade the same material independently. Resolve disagreements among engineers using the ticket and test results. Compare the judge with their decisions. How many poor reviews got through? How many good ones were rejected?
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] Compare with engineers（3 words）
- [chart 42px] Poor review（2 words）
- [chart 42px] Good review（2 words）
- [chart 51px] Passed（1 words）
- [chart 51px] Rejected（1 words）
- [div 28px] OpenAI · Evaluation best practices（4 words）
- total（excl. eyebrow & chart）：2 blocks，7 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/en/s6_l19.png`
### l20（16.9s）
- narration：Once the error rates are acceptable, have both versions of your assistant review the same code. A unit test checks how many people the query counts. Use the same judge on both reviews to see which one explains where that extra person came from.
- [eyebrow 26px] EXAMPLE（1 words）
- [h1 78px] Compare both versions（3 words）
- [chart 42px] Unit test（2 words）
- [chart 42px] Same judge（2 words）
- [chart 51px] How many users?（3 words）
- [chart 51px] Who explained it?（3 words）
- [div 28px] AI narration / MiSans（3 words）
- total（excl. eyebrow & chart）：2 blocks，6 words
- screenshot：`edu_videos/ai_terms/t41_llm_as_a_judge/_internal/reviews/sql_r1/materials/screen/en/s6_l20.png`

