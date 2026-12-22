# English narration · Round 3

I read the English narration line by line for a developer new to AI. All 24 spoken lines match round two. This review covers the script only.

## 评分表

- V1 3 证据：l01 “Looks like a tie” and l02 “I’ll take A” sound like someone weighing two options with a colleague. The quote in l24 has the same conversational tone.
- V2 3 证据：l08 asks whether a good patch can fail. l09 answers with “It can.” The return to “our tag example” in l11 gives the listener the right context before talking about order.
- V3 3 证据：l14 awards a point per task before giving the totals. l15 explicitly asks about all three tries, then l16 names the pool of twelve attempts for the random draw.
- V4 2 证据：l20 mentions running both versions and testing the change in consecutive sentences. The repetition is audible but gives the caveat a beat of its own.
- V5 3 证据：l06 “Green. Would you merge the patch?” invites a decision. The questions in l18 give the listener time to picture an agent working through the code.
- V6 3 证据：All 24 lines sound natural. Ranked by scope for tighter wording or a breath, the five closest calls are l20, l10, l04, l12 and l23. The table offers spoken alternatives for each.
- R 3 证据：I16 l20 resolved by review. The author kept both sentences. The reason holds up because “Run both versions several times” tells us how to test the change and “we don’t know if it helps” states what remains unknown. The mild repetition is acceptable. No new issue appeared.

## 问题表

| 位置 | 维度 | 级别 | 原文 | 问题 | 改写 |
|---|---|---|---|---|---|
| l20 | V4 | 记录 | Run both versions several times. Until we test it, we don’t know if it helps. | Testing comes up twice, but the separate sentence makes the uncertainty clear. Keep the original. | Run both versions several times. Until we test it, we don’t know if it helps. |

## 逐句复述

| 句号 | 原句 | 跟朋友会怎么说 | 判 |
|---|---|---|---|
| l01 | You’re choosing a coding assistant for your team. Look at these simulated results. Twelve attempts each, six passes each. Looks like a tie.  | You’re picking a coding assistant for your team. Take a look at these simulated results. Twelve tries each, six passes each. Looks like a tie. | natural |
| l02 | Give me three patches per task and a reliable way to pick a good one, and I’ll take A. But count only the tasks an agent got right all three times, and B wins.  | Give me three patches per task and a reliable way to pick a good one, and I’ll go with A. But count only the tasks the agent got right all three times, and B wins. | natural |
| l03 | How can that flip the ranking? Let’s look at one patch. Our assistant can read code, edit files and run tests on its own. That makes it an AI agent.  | How does that flip the ranking? Let’s look at one patch. Our assistant can read code, edit files and run tests by itself. That makes it an AI agent. | natural |
| l04 | Give it a repeatable task, record what it does, and check the result against the user’s requirements. That’s an agent eval. Let’s start with a misleading green check mark.  | Give it a task you can run again, record what it does, and check the result against what the user asked for. That’s an agent eval. Let’s start with a misleading green check mark. | natural |
| l05 | Here’s the task. Remove duplicate tags. Keep them in the order they first appeared. For A, B, A, we want A, B.  | Here’s the job. Remove duplicate tags. Keep them in the order you first saw them. For A, B, A, we want A, B. | natural |
| l06 | Suppose the agent removes duplicates, then sorts the tags alphabetically. It runs just that test. Green. Would you merge the patch?  | Say the agent removes duplicates, then sorts the tags alphabetically. It runs just that test. Green. Would you merge it? | natural |
| l07 | Try B, A, B. We want B first, but the patch puts A first. In our original example, the two orders just happened to match.  | Try B, A, B. We want B first, but the patch puts A first. In that first example, the two orders just happened to match. | natural |
| l08 | So a bad patch can pass. Can a good patch fail just because of the way the test was written?  | So a bad patch can pass. Can a good one fail just because of how somebody wrote the test? | natural |
| l09 | It can. When OpenAI reviewed a coding benchmark, they found a task about using Python type hints to generate diagrams.  | It can. When OpenAI went back through a coding benchmark, they found a task about using Python type hints to draw diagrams. | natural |
| l10 | The task never specified a name for an internal function. But the test imported it by name. Pick a different name and a working solution could fail before the test even runs.  | The task never said what to call an internal function. But the test imported it by name. Pick a different name and a working solution could fail before the test even runs. | natural |
| l11 | So I test the code that scores the patches, too. Take our tag example. A different fix that keeps the original order should pass. The patch that sorts the tags should fail.  | So I test the code that scores the patches, too. Take that tag example. A different fix that keeps the original order should pass. The one that sorts the tags should fail. | natural |
| l12 | Now we can score our two contenders. We prepared twelve simulated patches for each and ran actual Python tests on them. That’s where our opening scores came from.  | Now we can score our two contenders. We made up twelve patches for each and ran real Python tests on them. That’s where those first scores came from. | natural |
| l13 | Four tasks, three attempts each. Read across each row. A got every task right at least once. B missed two tasks on all three attempts.  | Four tasks, three tries each. Read across each row. A got every task right at least once. B missed two tasks all three times. | natural |
| l14 | Give the agent a point for each task where at least one patch passes. That’s four points for A and two for B. If we can reliably pick a passing patch, A wins.  | Give the agent a point for each task where at least one patch passes. That’s four for A and two for B. If we can reliably pick a passing patch, A wins. | natural |
| l15 | Now which tasks passed three times in a row? For A, none. For B, two. This time B wins.  | Now which tasks passed three times straight? For A, none. For B, two. B wins this time. | natural |
| l16 | So far we’ve looked at three tries per task. What if we pick just one of each agent’s twelve attempts at random? Either way, it’s fifty-fifty.  | So far we’ve looked at three tries per task. What if we pick one of each agent’s twelve attempts at random? Either way, it’s fifty-fifty. | natural |
| l17 | Four simulated tasks can’t tell us which agent to ship. In a real eval, the agent writes the patches. Start every run from the same clean checkout, with no previous solutions.  | Four made-up tasks can’t tell us which agent to ship. In a real eval, the agent writes the patches. Start every run from the same clean checkout, with no old solutions left over. | natural |
| l18 | Which files did it read? What did it change? Which tests did it run? Put those events in order and you’ve got a trace.  | Which files did it read? What did it change? What tests did it run? Put all that in order and you’ve got a trace. | natural |
| l19 | Remember our simulated patch that sorted the tags? Suppose the agent tried only the first example. It passed. Our B, A, B test failed. What would you change first?  | Remember that simulated patch that sorted the tags? Say the agent tried just the first example. It passed. Our B, A, B test failed. What would you change first? | natural |
| l20 | We could ask the agent to find a counterexample to its own fix before submitting it. Change just that instruction. Run both versions several times. Until we test it, we don’t know if it helps.  | We could ask the agent to find a counterexample to its own fix before it submits it. Change just that instruction. Run both versions a few times. We won’t know if it helps until we try it. | natural |
| l21 | To build your first eval, pull a few real failures and remove private data. For each one, write down what the user wanted and what actually happened.  | For your first eval, pull up a few real failures and strip out any private data. For each one, write down what the user wanted and what actually happened. | natural |
| l22 | Group similar mistakes. Pick one worth fixing and turn it into a task you can run again. Then change what the user asks for and see if the agent does too much.  | Group similar mistakes. Pick one worth fixing and make it a task you can run again. Then change what the user asks for and see if the agent does too much. | natural |
| l23 | If the user asks for sorted tags, sort them. If they ask to remove duplicates and preserve order, don’t sort. Run both tests on every change. Save some fresh tasks for release day.  | If the user asks for sorted tags, sort them. If they ask to remove duplicates and keep the original order, don’t sort. Run both tests on every change. Save a few fresh tasks for release day. | natural |
| l24 | Next time someone says, “We gave it three tries on each task, and it got every one right at least once,” ask them this. Who picks a working patch for the user?  | Next time somebody says, “We gave it three tries on each task, and it got every one right at least once,” ask them this. Who picks a working patch for the user? | natural |

## 整体观察

Keep the merge question in l06, the plain-language definition of a trace in l18 and the final question in l24.
The five chapter titles sound natural. No must-fix issues remain.
