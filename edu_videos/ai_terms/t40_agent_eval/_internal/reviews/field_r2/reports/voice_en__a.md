# English narration · Round 2

I read the English lines in playback order for a developer who is new to AI. I assessed the script by ear in my head. No audio was provided.

## 评分表

- V1 3 证据：l02 “I’ll take A” sounds like a real choice, and l24 “We gave it three tries on each task” sounds like a colleague reporting back.
- V2 3 证据：l11 names the tag example before discussing order. In l16 the question about one random attempt now gets its own answer, “it’s fifty-fifty.”
- V3 3 证据：l14 explains how to earn a point before giving the four and two totals. In l19 “that sorted the tags” singles out a particular patch.
- V4 2 证据：l20 “Until we test it, we don’t know if it helps” could be shorter after “Run both versions several times.” The caution itself is useful.
- V5 3 证据：l18 uses three short questions to set up “you’ve got a trace.” The pause after “ask them this” in l24 gives the final question room.
- V6 3 证据：No line sounds unnatural. The five lines with the most room for minor tightening or a breath, in descending order, are l20, l10, l04, l12 and l23. The retell table provides alternatives for all five.
- R 3 证据：I7 l02 resolved, all three tries now apply to each task. I8 l11 resolved, the scoring code and tags are named. I9 l14 resolved, points replace “covers.” I10 l16 resolved, the switch to a random draw is explicit. I11 l19 resolved, the sorting patch is identified as simulated. I12 l22 resolved, the listener knows to vary the request. I13 l24 resolved, the speaker gives the number of tries first and reports a past result. No prior suggestion was declined.

## 问题表

| 位置 | 维度 | 级别 | 原文 | 问题 | 改写 |
|---|---|---|---|---|---|
| l20 | V4 | 建议 | Run both versions several times. Until we test it, we don’t know if it helps. | The last sentence repeats the idea of testing. It could be folded into the instruction about running both versions. | We could ask the agent to find a counterexample to its own fix before submitting it. Change just that instruction. Run both versions several times to see if it helps. |

## 逐句复述

| 句号 | 原句 | 跟朋友会怎么说 | 判 |
|---|---|---|---|
| l01 | You’re choosing a coding assistant for your team. Look at these simulated results. Twelve attempts each, six passes each. Looks like a tie.  | You’re picking a coding assistant for your team. Look at these simulated results. Twelve tries each, six passes each. Looks like a tie. | natural |
| l02 | Give me three patches per task and a reliable way to pick a good one, and I’ll take A. But count only the tasks an agent got right all three times, and B wins.  | Give me three patches per task and a way to reliably pick a good one, and I’ll take A. But count only the tasks the agent got right all three times, and B wins. | natural |
| l03 | How can that flip the ranking? Let’s look at one patch. Our assistant can read code, edit files and run tests on its own. That makes it an AI agent.  | How does that flip the ranking? Let’s look at one patch. Our assistant can read code, edit files and run tests by itself. That makes it an AI agent. | natural |
| l04 | Give it a repeatable task, record what it does, and check the result against the user’s requirements. That’s an agent eval. Let’s start with a misleading green check mark.  | Give it a task you can repeat, record what it does, and check that the result matches what the user asked for. That’s an agent eval. Let’s start with a misleading green check mark. | natural |
| l05 | Here’s the task. Remove duplicate tags. Keep them in the order they first appeared. For A, B, A, we want A, B.  | Here’s the task. Remove duplicate tags. Keep them in the order you first saw them. For A, B, A, we want A, B. | natural |
| l06 | Suppose the agent removes duplicates, then sorts the tags alphabetically. It runs just that test. Green. Would you merge the patch?  | Say the agent removes duplicates and then sorts the tags alphabetically. It runs just that test. Green. Would you merge it? | natural |
| l07 | Try B, A, B. We want B first, but the patch puts A first. In our original example, the two orders just happened to match.  | Try B, A, B. We want B first, but the patch puts A first. In the first example the two orders just happened to match. | natural |
| l08 | So a bad patch can pass. Can a good patch fail just because of the way the test was written?  | So a bad patch can pass. Can a good one fail just because of how somebody wrote the test? | natural |
| l09 | It can. When OpenAI reviewed a coding benchmark, they found a task about using Python type hints to generate diagrams.  | Yep. When OpenAI went back through a coding benchmark, they found a task about using Python type hints to draw diagrams. | natural |
| l10 | The task never specified a name for an internal function. But the test imported it by name. Pick a different name and a working solution could fail before the test even runs.  | The task never said what to call an internal function. But the test imported it by name. Pick another name and a working solution could fail before the test even runs. | natural |
| l11 | So I test the code that scores the patches, too. Take our tag example. A different fix that keeps the original order should pass. The patch that sorts the tags should fail.  | So I test the code that scores the patches, too. Take that tag example. A different fix that keeps the original order should pass. The patch that sorts the tags should fail. | natural |
| l12 | Now we can score our two contenders. We prepared twelve simulated patches for each and ran actual Python tests on them. That’s where our opening scores came from.  | Now we can score our two contenders. We made up twelve patches for each and ran real Python tests on them. That’s where those first scores came from. | natural |
| l13 | Four tasks, three attempts each. Read across each row. A got every task right at least once. B missed two tasks on all three attempts.  | Four tasks, three tries each. Read across each row. A got every task right at least once. B missed two tasks all three times. | natural |
| l14 | Give the agent a point for each task where at least one patch passes. That’s four points for A and two for B. If we can reliably pick a passing patch, A wins.  | Give the agent a point for each task where at least one patch passes. That’s four for A and two for B. If we can reliably pick a passing patch, A wins. | natural |
| l15 | Now which tasks passed three times in a row? For A, none. For B, two. This time B wins.  | Now which tasks passed three times straight? For A, none. For B, two. B wins this time. | natural |
| l16 | So far we’ve looked at three tries per task. What if we pick just one of each agent’s twelve attempts at random? Either way, it’s fifty-fifty.  | So far we’ve looked at three tries per task. What if we pick one of each agent’s twelve attempts at random? Either way, it’s fifty-fifty. | natural |
| l17 | Four simulated tasks can’t tell us which agent to ship. In a real eval, the agent writes the patches. Start every run from the same clean checkout, with no previous solutions.  | Four made-up tasks can’t tell us which agent to ship. In a real eval, the agent writes the patches. Start every run from the same clean checkout with no previous solutions. | natural |
| l18 | Which files did it read? What did it change? Which tests did it run? Put those events in order and you’ve got a trace.  | Which files did it read? What did it change? What tests did it run? Put all that in order and you’ve got a trace. | natural |
| l19 | Remember our simulated patch that sorted the tags? Suppose the agent tried only the first example. It passed. Our B, A, B test failed. What would you change first?  | Remember that simulated patch that sorted the tags? Say the agent tried just the first example. It passed. Our B, A, B test failed. What would you change first? | natural |
| l20 | We could ask the agent to find a counterexample to its own fix before submitting it. Change just that instruction. Run both versions several times. Until we test it, we don’t know if it helps.  | We could ask the agent to find a counterexample to its own fix before submitting it. Change just that instruction. Run both versions several times to see if it helps. | natural |
| l21 | To build your first eval, pull a few real failures and remove private data. For each one, write down what the user wanted and what actually happened.  | For your first eval, pull up a few real failures and strip out any private data. For each one, write down what the user wanted and what actually happened. | natural |
| l22 | Group similar mistakes. Pick one worth fixing and turn it into a task you can run again. Then change what the user asks for and see if the agent does too much.  | Group similar mistakes. Pick one worth fixing and make it a task you can run again. Then change what the user asks for and see if the agent does too much. | natural |
| l23 | If the user asks for sorted tags, sort them. If they ask to remove duplicates and preserve order, don’t sort. Run both tests on every change. Save some fresh tasks for release day.  | If the user asks for sorted tags, sort them. If they ask to remove duplicates and keep the original order, don’t sort. Run both tests on every change. Save a few fresh tasks for release day. | natural |
| l24 | Next time someone says, “We gave it three tries on each task, and it got every one right at least once,” ask them this. Who picks a working patch for the user?  | Next time somebody says, “We gave it three tries on each task, and it got every one right at least once,” ask them this. Who picks a working patch for the user? | natural |

## 整体观察

Keep the decision to merge in l06, the explicit return to tags in l11 and the final question in l24.
All five silent chapter titles read naturally, including “Who wins under each rule?” No must-fix items remain.
