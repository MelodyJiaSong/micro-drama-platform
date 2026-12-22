# Narration (in playback order)

Each line: id (spoken duration / pause after): exactly what the narrator says. [On screen: …] lists the most prominent on-screen text when the line ends, only so you can tell whether words like 'this' or 'on the left' point at something; the visuals are reviewed separately. Title and chapter cards are silent; they only mark scene changes.

## Cold open (before the title card)
- l01（8.8s / pause 0.3s）：You’re choosing a coding assistant for your team. Look at these simulated results. Twelve attempts each, six passes each. Looks like a tie.
- l02（13.1s / pause 0.3s）：Give me three patches per task and a reliable way to pick a good one, and I’ll take A. Ask which one solved more tasks three times in a row, and I’ll take B.
- l03（11.5s / pause 0.4s）：How can that flip the ranking? Let’s look at one patch. Our assistant can read code, edit files and run tests on its own. That makes it an AI agent.
- l04（11.2s）：Give it a repeatable task, record what it does, and check the result against the user’s requirements. That’s an agent eval. Let’s start with a misleading green check mark.

> [On screen: title card (series + episode title)]

> [On screen: chapter card “A misleading green check”]

## A misleading green check
- l05（8.5s / pause 0.4s）：Here’s the task. Remove duplicate tags. Keep them in the order they first appeared. For A, B, A, we want A, B.
- l06（8.1s / pause 0.4s）：Suppose the agent removes duplicates, then sorts the tags alphabetically. It runs just that test. Green. Would you merge the patch?
- l07（9.6s / pause 0.3s）：Try B, A, B. We want B first, but the patch puts A first. In our original example, the two orders just happened to match.
- l08（7.7s）：So a bad patch can pass. Can a good patch fail just because of the way the test was written?

> [On screen: chapter card “When the test is wrong”]

## When the test is wrong
- l09（7.7s / pause 0.3s）：It can. When OpenAI reviewed a coding benchmark, they found a task about using Python type hints to generate diagrams.
- l10（12.3s / pause 0.4s）：The task never specified a name for an internal function. But the test imported it by name. Pick a different name and a working solution could fail before the test even runs.
- l11（10.8s / pause 0.3s）：That’s why I test my grader with two patches first. A different implementation that preserves the order should pass. The one that quietly sorts the tags should fail.
- l12（10.8s）：Now we can score our two contenders. We prepared twelve simulated patches for each and ran actual Python tests on them. That’s where our opening scores came from.

> [On screen: chapter card “Same score, opposite rankings”]

## Same score, opposite rankings
- l13（9.6s / pause 0.3s）：Four tasks, three attempts each. Read across each row. A got every task right at least once. B missed two tasks on all three attempts.
- l14（10.8s / pause 0.3s）：Count a task if at least one patch passes. A covers all four tasks. B covers just two. If we can reliably pick a passing patch, A wins.
- l15（7.3s / pause 0.3s）：Now which tasks passed three times in a row? For A, none. For B, two. This time B wins.
- l16（10.0s）：At least once or every time? Pick one of the twelve attempts at random for each agent, and both have a fifty percent chance of passing.

> [On screen: chapter card “Follow the trace”]

## Follow the trace
- l17（11.9s / pause 0.3s）：Four simulated tasks can’t tell us which agent to ship. In a real eval, the agent writes the patches. Start every run from the same clean checkout, with no previous solutions.
- l18（9.2s / pause 0.4s）：Which files did it read? What did it change? Which tests did it run? Put those events in order and you’ve got a trace.
- l19（10.0s / pause 0.4s）：Back to our simulated patch. Suppose the agent tried only the first example. It passed. Our B, A, B test failed. What would you change first?
- l20（13.5s）：We could ask the agent to find a counterexample to its own fix before submitting it. Change just that instruction. Run both versions several times. Until we test it, we don’t know if it helps.

> [On screen: chapter card “Where to start tomorrow”]

## Where to start tomorrow
- l21（10.4s / pause 0.4s）：To build your first eval, pull a few real failures and remove private data. For each one, write down what the user wanted and what actually happened.
- l22（10.8s / pause 0.4s）：Group similar mistakes. Pick one worth fixing and turn it into a repeatable task. Add a contrasting case to catch the agent doing more than the user asked.
- l23（12.7s / pause 0.4s）：If the user asks for sorted tags, sort them. If they ask to remove duplicates and preserve order, don’t sort. Run both tests on every change. Save some fresh tasks for release day.
- l24（10.0s）：Next time you hear, “Every task had at least one passing patch out of three,” ask one question. Who picks a working patch for the user?

