---
worker_id: voice306
stage: sql_r2
role: validator
level: voice
work_unit_id: t41_llm_as_a_judge
status: complete
confidence: high
---

## 评分表

- V1 3 证据：l08 “You can” answers the obvious objection directly. l19 “If engineers disagree” gives the listener a real situation to consider.
- V2 3 证据：l10 ends with the missed bug. l11 asks “How can we help the judge spot that mistake?” before offering the evidence. The change of topic follows the example.
- V3 3 证据：l02 introduces the old failures before asking “How many can it explain clearly now?” l10 names both the review and the table suggestion.
- V4 3 证据：l16 shows one bad comment getting through. l17 shows the opposite failure, which explains why l19 asks two questions. No whole sentence felt disposable.
- V5 3 证据：l19 uses a longer conditional followed by a short comparison and two short questions. l20 returns to “that extra person” from the opening.
- V6 3 证据：All 74 sentences have retells. The five most demanding phrases by ear are in l18 sentence 1, l13 sentence 2, l09 sentence 2, l19 sentence 2 and l14 sentence 5. Each has a natural break, and none needs replacement.
- R 3 证据：I15 l02 resolved, with separate sentences for the change, old bugs and new results. I16 l08 resolved with “You can”. I17 l10 resolved by naming “that review” and the table. I18 l11 resolved by asking a question and showing the evidence in stages. I19 l19 resolved by comparing verdicts on both sides after the engineers agree. All five changes address the original issues without introducing new ones. No rejected suggestions.

## 问题表

结论：无问题

## 逐句复述

| 句号 | 原句 | 跟朋友会怎么说 | 判 |
|---|---|---|---|
| l01 | Two people logged in. | Two people signed in. | natural |
| l01 | The dashboard says three. | The dashboard says there were three. | natural |
| l01 | Your AI code reviewer left this comment. | Here’s the comment your AI reviewer left. | natural |
| l01 | “The logic is correct. | “The logic checks out. | natural |
| l01 | Consider a clearer table name.” | Maybe give the table a clearer name.” | natural |
| l01 | How would you grade that review? | What grade would you give that review? | natural |
| l02 | Imagine you’re building this code assistant. | Say you’re building this assistant. | natural |
| l02 | You tweak the prompt. | You change the prompt a little. | natural |
| l02 | Think of the bugs the assistant struggled to explain last time. | Remember the bugs it had trouble explaining the last time around? | natural |
| l02 | How many can it explain clearly now? | How many can it explain clearly this time? | natural |
| l02 | Your team might have to read hundreds of comments all over again. | Your team might end up reading hundreds of comments again. | natural |
| l03 | You could ask another large language model to evaluate each comment against criteria you set. | You could ask another large language model to check each comment against your rules. | natural |
| l03 | That’s what people mean by LLM as a judge. | That’s what people mean by LLM as a judge. | natural |
| l04 | Your teammate would open the ticket first. | The first thing your teammate would do is look at the ticket. | natural |
| l04 | If the judge sees only the comment, can it tell what the dashboard should count? | If the judge only sees the comment, how would it know what to count? | natural |
| l05 | Let’s open that ticket. | Let’s pull up the ticket. | natural |
| l05 | How many people logged in today? | How many people signed in today? | natural |
| l05 | Each person counts once, no matter how often they logged in. | Each person counts once, even if they logged in a dozen times. | natural |
| l06 | Today’s table has one row per login. | In today’s table you get a row for each login. | natural |
| l06 | Lin logged in once this morning and again this afternoon. | Lin signed in this morning and again this afternoon. | natural |
| l06 | Zhou logged in once. | Zhou signed in once. | natural |
| l06 | Three rows, two people. | Three rows for two people. | natural |
| l07 | The SQL query uses count star. | The query uses count star. | natural |
| l07 | That counts rows. | That counts the rows. | natural |
| l07 | Run it and we get three. | Run it and you get three. | natural |
| l07 | Count distinct user IDs instead and we get two. | Count distinct user IDs and you get two. | natural |
| l08 | So why not just write a unit test and assert that the result equals two? | Why not write a unit test that checks if we get two? | natural |
| l08 | You can. | You can. | natural |
| l08 | That tells us whether the query gets this example right. | That tells you if the query works for this example. | natural |
| l09 | But we’re building the code assistant. | But we’re working on the assistant. | natural |
| l09 | We want to know if its review explains to the developer why the dashboard counted too many people. | We want to know if the review tells the developer why the dashboard counted too many people. | natural |
| l10 | Suppose we just ask the judge to rate the review out of ten. | Say we just ask for a score out of ten. | natural |
| l10 | It might give that review an eight for suggesting a clearer table name. | The judge might give the review an eight for suggesting a better table name. | natural |
| l10 | But the assistant said the logic was correct. | But the assistant said the logic was fine. | natural |
| l10 | It missed the bug entirely. | It completely missed the bug. | natural |
| l11 | How can we help the judge spot that mistake? | How do we help the judge catch that? | natural |
| l11 | Show it the ticket and the original query. | Give it the ticket and the original query. | natural |
| l11 | Let it see the three login records and the actual test results. | Show it those three login records and what the test returned. | natural |
| l11 | Then give it the assistant’s comment. | Then show it the assistant’s comment. | natural |
| l12 | Now spell out what it takes to pass. | Now tell it what the review has to do to pass. | natural |
| l12 | Those criteria are your rubric. | That’s your rubric. | natural |
| l12 | Here we only care whether the review explains this particular bug. | All we care about here is whether the review explains this bug. | natural |
| l13 | What would a good explanation cover? | What would a good explanation include? | natural |
| l13 | It should say that someone who logs in twice gets counted twice, and that this inflates the user count. | It should say that if you log in twice, you get counted twice, and that makes the total too high. | natural |
| l13 | Leave out either point and the review fails this check. | Miss either point and the review fails the check. | natural |
| l14 | Let’s ask for a verdict and a quote to back it up. | Let’s ask for a verdict and a quote that supports it. | natural |
| l14 | For the first comment, we’d expect something like this. | Here’s what we’d expect for that first comment. | natural |
| l14 | Fail. | Fail. | natural |
| l14 | The assistant said, “The logic is correct.” | The assistant said, “The logic is correct.” | natural |
| l14 | It never mentioned that Lin was counted twice or that the total was one too high. | It didn’t say Lin got counted twice or that the total was one too high. | natural |
| l15 | Even a simple keyword check gets this one right. | Even a keyword check can get this one right. | natural |
| l15 | I wrote a line of code that passes any review containing the word “deduplicate.” | I wrote a line of code that lets a review through if it says “deduplicate.” | natural |
| l15 | Our first comment never mentions it, so it fails. | The first comment doesn’t say it, so it fails. | natural |
| l15 | How could we fool this check? | How could we trick that check? | natural |
| l16 | Keep the SQL and change the comment. | Same SQL, different comment. | natural |
| l16 | “No need to deduplicate these logins. | “No need to deduplicate the logins. | natural |
| l16 | The user count is correct.” | The count is right.” | natural |
| l16 | The code sees “deduplicate” and passes the comment. | The code spots “deduplicate” and lets that through. | natural |
| l16 | It missed the word “no.” | It missed the “no.” | natural |
| l17 | Now try this. | Here’s another one. | natural |
| l17 | “Lin logged in twice, so you counted one person as two. | “Lin signed in twice, so you counted one person as two. | natural |
| l17 | Your total is one too high.” | You’re one over.” | natural |
| l17 | The keyword check rejects it. | The keyword check throws that out. | natural |
| l17 | But that explains the bug, so the judge should pass it. | But it explains the bug, so the judge should give it a pass. | natural |
| l18 | If you tune your judge on these examples and then test it on them, the results can look too good. | If you tune the judge on the same examples you use to test it, the results could look too good. | natural |
| l18 | Set aside fresh code and comments before you start tuning. | Save some fresh code and comments before you start tuning. | natural |
| l19 | Have engineers and the judge grade the same material independently. | Give the engineers and the judge the same material to grade separately. | natural |
| l19 | If engineers disagree, have them check the ticket and test results together until they agree. | If the engineers disagree, have them go back to the ticket and the test results together until they agree. | natural |
| l19 | Compare their verdicts with the judge’s. | See how their calls line up with the judge’s. | natural |
| l19 | How many poor reviews got through? | How many bad reviews got a pass? | natural |
| l19 | How many good ones were rejected? | How many good ones got turned down? | natural |
| l20 | Once the error rates are acceptable, have both versions of your assistant review the same code. | Once you’re happy with those error rates, have both versions of the assistant review the same code. | natural |
| l20 | A unit test checks how many people the query counts. | The unit test checks how many people the query counted. | natural |
| l20 | Use the same judge on both reviews to see which one explains where that extra person came from. | Ask the same judge to read both reviews and see which one explains where that extra person came from. | natural |

## 整体观察

I read the 74 sentences in 20 narration blocks in playback order, speaking them in my head. No recording was provided.
Keep the l02 question about earlier failures, the missing “no” in l16 and the return to the extra person in l20.
