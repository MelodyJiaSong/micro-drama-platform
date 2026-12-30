## s1 Which agent would you pick? [冷开场]
- l01: You’re choosing a coding assistant for your team. Look at these simulated results. Twelve attempts each, six passes each. Looks like a tie.
- l02: Give me three patches per task and a reliable way to pick a good one, and I’ll take A. But count only the tasks an agent got right all three times, and B wins.
- l03: How can that flip the ranking? Let’s look at one patch. Our assistant can read code, edit files and run tests on its own. That makes it an AI agent.
- l04: Give it a repeatable task, record what it does, and check the result against the user’s requirements. That’s an agent eval. Let’s start with a misleading green check mark.

## s2 A misleading green check [章:problem]
- l05: Here’s the task. Remove duplicate tags. Keep them in the order they first appeared. For A, B, A, we want A, B.
- l06: Suppose the agent removes duplicates, then sorts the tags alphabetically. It runs just that test. Green. Would you merge the patch?
- l07: Try B, A, B. We want B first, but the patch puts A first. In our original example, the two orders just happened to match.
- l08: So a bad patch can pass. Can a good patch fail just because of the way the test was written?

## s3 When the test is wrong [章:experiment]
- l09: It can. When OpenAI reviewed a coding benchmark, they found a task about using Python type hints to generate diagrams.
- l10: The task never specified a name for an internal function. But the test imported it by name. Pick a different name and a working solution could fail before the test even runs.
- l11: So I test the code that scores the patches, too. Take our tag example. A different fix that keeps the original order should pass. The patch that sorts the tags should fail.
- l12: Now we can score our two contenders. We prepared twelve simulated patches for each and ran actual Python tests on them. That’s where our opening scores came from.

## s4 Who wins under each rule? [章:lens]
- l13: Four tasks, three attempts each. Read across each row. A got every task right at least once. B missed two tasks on all three attempts.
- l14: Give the agent a point for each task where at least one patch passes. That’s four points for A and two for B. If we can reliably pick a passing patch, A wins.
- l15: Now which tasks passed three times in a row? For A, none. For B, two. This time B wins.
- l16: So far we’ve looked at three tries per task. What if we pick just one of each agent’s twelve attempts at random? Either way, it’s fifty-fifty.

## s5 Follow the trace [章:real]
- l17: Four simulated tasks can’t tell us which agent to ship. In a real eval, the agent writes the patches. Start every run from the same clean checkout, with no previous solutions.
- l18: Which files did it read? What did it change? Which tests did it run? Put those events in order and you’ve got a trace.
- l19: Remember our simulated patch that sorted the tags? Suppose the agent tried only the first example. It passed. Our B, A, B test failed. What would you change first?
- l20: We could ask the agent to find a counterexample to its own fix before submitting it. Change just that instruction. Run both versions several times. Until we test it, we don’t know if it helps.

## s6 Where to start tomorrow [章:fix]
- l21: To build your first eval, pull a few real failures and remove private data. For each one, write down what the user wanted and what actually happened.
- l22: Group similar mistakes. Pick one worth fixing and turn it into a task you can run again. Then change what the user asks for and see if the agent does too much.
- l23: If the user asks for sorted tags, sort them. If they ask to remove duplicates and preserve order, don’t sort. Run both tests on every change. Save some fresh tasks for release day.
- l24: Next time someone says, “We gave it three tries on each task, and it got every one right at least once,” ask them this. Who picks a working patch for the user?
