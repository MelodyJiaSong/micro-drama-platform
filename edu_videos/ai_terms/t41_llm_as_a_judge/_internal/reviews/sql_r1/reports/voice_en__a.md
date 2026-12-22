---
worker_id: voice306
stage: sql_r1
role: validator
level: voice
work_unit_id: t41_llm_as_a_judge
status: complete
confidence: high
---

## 评分表

- V1 1 证据：l19 shifts into procedural prose with “Resolve disagreements among engineers” and then compares a judge with decisions.
- V2 1 证据：l11 opens a chapter with back-to-back commands and a five-item inventory after “Include the ticket”.
- V3 1 证据：l02 delays “that it struggled to explain before” until after “it now explains clearly”. On first hearing I had already closed the question.
- V4 2 证据：l08 “Absolutely.” could go. The next sentence already says what the test does. A short answer to “why not” would work better.
- V5 2 证据：l06 “Three rows, two people” lands cleanly. In l19 three instructions in a row flatten the rhythm before the two short questions.
- V6 3 证据：The table ranks the five roughest passages, l02, l19, l11, l08 and l10, with a spoken replacement for each.

## 问题表

| 位置 | 维度 | 级别 | 原文 | 问题 | 改写 |
|---|---|---|---|---|---|
| l02 | V3 | 必改 | After each prompt change, you want to know how many bugs it now explains clearly that it struggled to explain before. | The cold open makes me go back and attach “that” to “bugs” across another clause. Establish the old failures first. | You tweak the prompt. Think of all the bugs the assistant struggled to explain last time. How many can it explain clearly now? |
| l19 | V1 | 必改 | Resolve disagreements among engineers using the ticket and test results. Compare the judge with their decisions. | The second command compares an actor to a set of outcomes. The first sounds like a written instruction and leaves the listener to infer who settles the dispute. | If the engineers disagree, have them check the ticket and the test results together until they agree. How often did the judge and the engineers make the same call? |
| l11 | V2 | 必改 | Give the judge what the engineer saw. Include the ticket, the original query, the three rows, the test results, and the assistant’s comment. | A chapter turn becomes a checklist. The test is easier to picture if the rows and the result are linked by an action. | Show the judge the ticket and the original query. Let it see what happened when you ran the test on those three rows. Then give it the assistant’s comment. |
| l08 | V4 | 建议 | Absolutely. | Slightly awkward answer to “why not”. The test has a clear but limited use. | You can. |
| l10 | V3 | 建议 | It might give it an eight for suggesting a specific improvement. | Two different referents for “it” in four words, with the actual suggestion now several lines back. | The judge might give that review an eight because it suggests a clearer table name. |

## 逐句复述

| 句号 | 原句 | 跟朋友会怎么说 | 判 |
|---|---|---|---|
| l01 | Two people logged in. | Two people signed in. | natural |
| l01 | The dashboard says three. | The dashboard says there were three. | natural |
| l01 | Your AI code reviewer left this comment. | Here’s what your AI code reviewer said. | natural |
| l01 | “The logic is correct. | “The logic’s fine. | natural |
| l01 | Consider a clearer table name.” | I’d give the table a clearer name.” | natural |
| l01 | How would you grade that review? | What grade would you give that review? | natural |
| l02 | Imagine you’re building this code assistant. | Say you’re building this assistant. | natural |
| l02 | After each prompt change, you want to know how many bugs it now explains clearly that it struggled to explain before. | You tweak the prompt. Remember those bugs the assistant had trouble explaining? How many can it explain clearly now? | clearly off |
| l02 | Your team might have to read hundreds of comments all over again. | Your team might have to go through hundreds of comments again. | natural |
| l03 | You could ask another large language model to evaluate each comment against criteria you set. | You could have another large language model check each comment against your rules. | natural |
| l03 | That’s what people mean by LLM as a judge. | That’s what people mean by LLM as a judge. | natural |
| l04 | Your teammate would open the ticket first. | The first thing your teammate would do is open the ticket. | natural |
| l04 | If the judge sees only the comment, can it tell what the dashboard should count? | If all the judge gets is the comment, how would it know what the dashboard’s supposed to count? | natural |
| l05 | Let’s open that ticket. | Let’s pull that ticket up. | natural |
| l05 | How many people logged in today? | How many people signed in today? | natural |
| l05 | Each person counts once, no matter how often they logged in. | Each person counts once, even if they logged in a dozen times. | natural |
| l06 | Today’s table has one row per login. | Today’s table has a row for each login. | natural |
| l06 | Lin logged in once this morning and again this afternoon. | Lin signed in this morning and again this afternoon. | natural |
| l06 | Zhou logged in once. | Zhou only signed in once. | natural |
| l06 | Three rows, two people. | That’s three rows, but two people. | natural |
| l07 | The SQL query uses count star. | The query uses count star. | natural |
| l07 | That counts rows. | That counts the rows. | natural |
| l07 | Run it and we get three. | Run it and you get three. | natural |
| l07 | Count distinct user IDs instead and we get two. | Count distinct user IDs and you get two. | natural |
| l08 | So why not just write a unit test and assert that the result equals two? | Why not just write a unit test that checks whether you get two? | natural |
| l08 | Absolutely. | You can. | a bit off |
| l08 | That tells us whether the query gets this example right. | That’ll tell you if the query works for this example. | natural |
| l09 | But we’re building the code assistant. | But we’re working on the code assistant. | natural |
| l09 | We want to know if its review explains to the developer why the dashboard counted too many people. | Did its review tell the developer why the dashboard showed too many people? | natural |
| l10 | Suppose we just ask the judge to rate the review out of ten. | Say we just ask the judge for a score out of ten. | natural |
| l10 | It might give it an eight for suggesting a specific improvement. | The judge might give that review an eight because it suggests a specific change. | a bit off |
| l10 | But the assistant said the logic was correct. | But the assistant said the logic was fine. | natural |
| l10 | It missed the bug entirely. | It missed the whole bug. | natural |
| l11 | Give the judge what the engineer saw. | Show the judge what the engineer saw. | natural |
| l11 | Include the ticket, the original query, the three rows, the test results, and the assistant’s comment. | Give it the ticket and the original query. Show it what the test returned for those three rows. Then give it the comment. | a bit off |
| l12 | Now spell out what it takes to pass. | Now tell it what a review has to do to pass. | natural |
| l12 | Those criteria are your rubric. | That’s your rubric. | natural |
| l12 | Here we only care whether the review explains this particular bug. | All we care about here is whether the review explains this bug. | natural |
| l13 | What would a good explanation cover? | So what would that sound like? | natural |
| l13 | It should say that someone who logs in twice gets counted twice, and that this inflates the user count. | It should say that if you log in twice, you get counted twice, and that makes the total too high. | natural |
| l13 | Leave out either point and the review fails this check. | If the review misses either point, it fails this check. | natural |
| l14 | Let’s ask for a verdict and a quote to back it up. | Let’s ask for a verdict and a quote that supports it. | natural |
| l14 | For the first comment, we’d expect something like this. | Here’s what we’d expect for that first comment. | natural |
| l14 | Fail. | Fail. | natural |
| l14 | The assistant said, “The logic is correct.” | The assistant said, “The logic is correct.” | natural |
| l14 | It never mentioned that Lin was counted twice or that the total was one too high. | It didn’t mention Lin got counted twice or that the total was one too high. | natural |
| l15 | Even a simple keyword check gets this one right. | Even a keyword check can get this one right. | natural |
| l15 | I wrote a line of code that passes any review containing the word “deduplicate.” | I wrote a line of code that gives any review a pass if it says “deduplicate.” | natural |
| l15 | Our first comment never mentions it, so it fails. | That first comment doesn’t say it, so it fails. | natural |
| l15 | How could we fool this check? | How could we trick that check? | natural |
| l16 | Keep the SQL and change the comment. | Same SQL, different comment. | natural |
| l16 | “No need to deduplicate these logins. | “You don’t have to deduplicate these logins. | natural |
| l16 | The user count is correct.” | The count is right.” | natural |
| l16 | The code sees “deduplicate” and passes the comment. | The code sees “deduplicate” and lets the comment through. | natural |
| l16 | It missed the word “no.” | It missed the “no.” | natural |
| l17 | Now try this. | Try this one. | natural |
| l17 | “Lin logged in twice, so you counted one person as two. | “Lin signed in twice, so you counted one person as two. | natural |
| l17 | Your total is one too high.” | That puts you one over.” | natural |
| l17 | The keyword check rejects it. | The keyword check throws that out. | natural |
| l17 | But that explains the bug, so the judge should pass it. | But it explains the bug, so the judge should give it a pass. | natural |
| l18 | If you tune your judge on these examples and then test it on them, the results can look too good. | If you test the judge on the same examples you used to tune it, it can look better than it is. | natural |
| l18 | Set aside fresh code and comments before you start tuning. | Save some new code and comments for the test before you start tuning. | natural |
| l19 | Have engineers and the judge grade the same material independently. | Ask the engineers and the judge to grade the same stuff separately. | natural |
| l19 | Resolve disagreements among engineers using the ticket and test results. | If the engineers disagree, have them check the ticket and the test results together. | a bit off |
| l19 | Compare the judge with their decisions. | Did the judge and the engineers make the same calls? | clearly off |
| l19 | How many poor reviews got through? | How many bad reviews got a pass? | natural |
| l19 | How many good ones were rejected? | How many good ones got turned down? | natural |
| l20 | Once the error rates are acceptable, have both versions of your assistant review the same code. | Once you’re happy with those error rates, have both versions of the assistant review the same code. | natural |
| l20 | A unit test checks how many people the query counts. | A unit test checks how many people the query counted. | natural |
| l20 | Use the same judge on both reviews to see which one explains where that extra person came from. | Let the same judge read both reviews. Which one explains where that extra person came from? | natural |

## 整体观察

I read all 70 sentences across 20 narration blocks aloud in my head. No audio was supplied. The issue table ranks the five roughest passages.
Keep the discrepancy in l01, the punchy count in l06 and the “no” reveal in l16. Each gives the listener a chance to catch something before the narrator explains it.
