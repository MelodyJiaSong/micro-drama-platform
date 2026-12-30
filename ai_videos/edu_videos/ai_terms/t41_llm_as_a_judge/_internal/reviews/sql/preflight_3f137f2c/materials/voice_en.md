# Narration (in playback order)

Each line: id (spoken duration / pause after): exactly what the narrator says. [On screen: …] lists the most prominent on-screen text when the line ends, only so you can tell whether words like 'this' or 'on the left' point at something; the visuals are reviewed separately. Title and chapter cards are silent; they only mark scene changes.

## Cold open (before the title card)
- l01（11.5s / pause 0.3s）：Two people logged in. The dashboard says three. Your AI code reviewer left this comment. “The logic is correct. Consider a clearer table name.” How would you grade that review?  [On screen: 「Who reviews the AI?」, a chart]
- l02（15.4s / pause 0.3s）：Imagine you’re building this code assistant. You tweak the prompt. Think of the bugs the assistant struggled to explain last time. How many can it explain clearly now? Your team might have to read hundreds of comments all over again.  [On screen: 「After each prompt change」, a chart]
- l03（9.2s）：You could ask another large language model to evaluate each comment against criteria you set. That’s what people mean by LLM as a judge.  [On screen: 「LLM as a Judge」, 「Zheng et al. · MT-Bench · §3」, a chart]

> [On screen: title card (series + episode title)]

> [On screen: chapter card “Open the ticket”]

## What did the engineer see?
- l04（8.5s / pause 0.4s）：Your teammate would open the ticket first. If the judge sees only the comment, can it tell what the dashboard should count?  [On screen: 「What’s missing?」, a chart]
- l05（8.1s / pause 0.4s）：Let’s open that ticket. How many people logged in today? Each person counts once, no matter how often they logged in.  [On screen: 「How many people logged in?」, a chart]
- l06（9.6s）：Today’s table has one row per login. Lin logged in once this morning and again this afternoon. Zhou logged in once. Three rows, two people.  [On screen: 「Three logins. How many people?」, a chart]

> [On screen: chapter card “What are we testing?”]

## What went wrong?
- l07（9.2s / pause 0.3s）：The SQL query uses count star. That counts rows. Run it and we get three. Count distinct user IDs instead and we get two.  [On screen: 「Run the SQL」, 「SQLite · Built-in Aggregate Functions」, a chart]
- l08（10.4s / pause 0.3s）：So why not just write a unit test and assert that the result equals two? You can. That tells us whether the query gets this example right.  [On screen: 「Unit test」, a chart]
- l09（9.2s / pause 0.3s）：But we’re building the code assistant. We want to know if its review explains to the developer why the dashboard counted too many people.  [On screen: 「Did the review explain it?」, a chart]
- l10（15.0s）：Suppose we just ask the judge to rate the review out of ten. It might give that review an eight for suggesting a clearer table name. But the assistant said the logic was correct. It missed the bug entirely.  [On screen: 「Eight out of ten?」, a chart]

> [On screen: chapter card “Set the criteria”]

## How should the judge decide?
- l11（14.2s / pause 0.3s）：How can we help the judge spot that mistake? Show it the ticket and the original query. Let it see what happened when you ran the test on those three rows. Then give it the assistant’s comment.  [On screen: 「What does the judge see?」, a chart]
- l12（9.2s / pause 0.4s）：Now spell out what it takes to pass. Those criteria are your rubric. Here we only care whether the review explains this particular bug.  [On screen: 「The rubric」, 「Hamel Husain · Using LLM-as-a-Judge」, a chart]
- l13（13.5s / pause 0.4s）：What would a good explanation cover? It should say that someone who logs in twice gets counted twice, and that this inflates the user count. Leave out either point and the review fails this check.  [On screen: 「Both points matter」, a chart]
- l14（17.3s）：Let’s ask for a verdict and a quote to back it up. For the first comment, we’d expect something like this. Fail. The assistant said, “The logic is correct.” It never mentioned that Lin was counted twice or that the total was one too high.  [On screen: 「Verdict and quote」, a chart]

> [On screen: chapter card “Change the comment”]

## Try different wording
- l15（14.6s / pause 0.3s）：Even a simple keyword check gets this one right. I wrote a line of code that passes any review containing the word “deduplicate.” Our first comment never mentions it, so it fails. How could we fool this check?  [On screen: 「Just look for a keyword?」, a chart]
- l16（11.9s / pause 0.4s）：Keep the SQL and change the comment. “No need to deduplicate these logins. The user count is correct.” The code sees “deduplicate” and passes the comment. It missed the word “no.”  [On screen: 「Right word, wrong meaning」, a chart]
- l17（13.8s）：Now try this. “Lin logged in twice, so you counted one person as two. Your total is one too high.” The keyword check rejects it. But that explains the bug, so the judge should pass it.  [On screen: 「No keyword needed」, a chart]

> [On screen: chapter card “Test the judge”]

## Can you trust the judge?
- l18（11.5s / pause 0.3s）：If you tune your judge on these examples and then test it on them, the results can look too good. Set aside fresh code and comments before you start tuning.  [On screen: 「Set aside fresh cases」, 「OpenAI · Evaluation best practices」, a chart]
- l19（16.5s / pause 0.3s）：Have engineers and the judge grade the same material independently. If engineers disagree, have them check the ticket and test results together until they agree. Compare their verdicts with the judge’s. How many poor reviews got through? How many good ones were rejected?  [On screen: 「Compare with engineers」, 「OpenAI · Evaluation best practices」, a chart]
- l20（16.9s）：Once the error rates are acceptable, have both versions of your assistant review the same code. A unit test checks how many people the query counts. Use the same judge on both reviews to see which one explains where that extra person came from.  [On screen: 「Compare both versions」, 「AI narration / MiSans」, a chart]

