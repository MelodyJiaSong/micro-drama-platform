## s1 Who reviews the AI? [冷开场]
- l01: Two people logged in. The dashboard says three. Your AI code reviewer left this comment. “The logic is correct. Consider a clearer table name.” How would you grade that review?
- l02: Imagine you’re building this code assistant. You tweak the prompt. Think of the bugs the assistant struggled to explain last time. How many can it explain clearly now? Your team might have to read hundreds of comments all over again.
- l03: You could ask another large language model to evaluate each comment against criteria you set. That’s what people mean by LLM as a judge.

## s2 What did the engineer see? [章:problem]
- l04: Your teammate would open the ticket first. If the judge sees only the comment, can it tell what the dashboard should count?
- l05: Let’s open that ticket. How many people logged in today? Each person counts once, no matter how often they logged in.
- l06: Today’s table has one row per login. Lin logged in once this morning and again this afternoon. Zhou logged in once. Three rows, two people.

## s3 What went wrong? [章:experiment]
- l07: The SQL query uses count star. That counts rows. Run it and we get three. Count distinct user IDs instead and we get two.
- l08: So why not just write a unit test and assert that the result equals two? You can. That tells us whether the query gets this example right.
- l09: But we’re building the code assistant. We want to know if its review explains to the developer why the dashboard counted too many people.
- l10: Suppose we just ask the judge to rate the review out of ten. It might give that review an eight for suggesting a clearer table name. But the assistant said the logic was correct. It missed the bug entirely.

## s4 How should the judge decide? [章:lens]
- l11: How can we help the judge spot that mistake? Show it the ticket and the original query. Let it see the three login records and the actual test results. Then give it the assistant’s comment.
- l12: Now spell out what it takes to pass. Those criteria are your rubric. Here we only care whether the review explains this particular bug.
- l13: What would a good explanation cover? It should say that someone who logs in twice gets counted twice, and that this inflates the user count. Leave out either point and the review fails this check.
- l14: Let’s ask for a verdict and a quote to back it up. For the first comment, we’d expect something like this. Fail. The assistant said, “The logic is correct.” It never mentioned that Lin was counted twice or that the total was one too high.

## s5 Try different wording [章:real]
- l15: Even a simple keyword check gets this one right. I wrote a line of code that passes any review containing the word “deduplicate.” Our first comment never mentions it, so it fails. How could we fool this check?
- l16: Keep the SQL and change the comment. “No need to deduplicate these logins. The user count is correct.” The code sees “deduplicate” and passes the comment. It missed the word “no.”
- l17: Now try this. “Lin logged in twice, so you counted one person as two. Your total is one too high.” The keyword check rejects it. But that explains the bug, so the judge should pass it.

## s6 Can you trust the judge? [章:fix]
- l18: If you tune your judge on these examples and then test it on them, the results can look too good. Set aside fresh code and comments before you start tuning.
- l19: Have engineers and the judge grade the same material independently. If engineers disagree, have them check the ticket and test results together until they agree. Compare their verdicts with the judge’s. How many poor reviews got through? How many good ones were rejected?
- l20: Once the error rates are acceptable, have both versions of your assistant review the same code. A unit test checks how many people the query counts. Use the same judge on both reviews to see which one explains where that extra person came from.
