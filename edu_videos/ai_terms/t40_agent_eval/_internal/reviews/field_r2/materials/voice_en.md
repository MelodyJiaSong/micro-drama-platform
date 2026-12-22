# Narration (in playback order)

Each line: id (spoken duration / pause after): exactly what the narrator says. [On screen: …] lists the most prominent on-screen text when the line ends, only so you can tell whether words like 'this' or 'on the left' point at something; the visuals are reviewed separately. Title and chapter cards are silent; they only mark scene changes.

## Cold open (before the title card)
- l01（8.8s / pause 0.3s）：You’re choosing a coding assistant for your team. Look at these simulated results. Twelve attempts each, six passes each. Looks like a tie.  [On screen: 「Which agent wins?」, 「SIMULATION」, a chart]
- l02（13.1s / pause 0.3s）：Give me three patches per task and a reliable way to pick a good one, and I’ll take A. But count only the tasks an agent got right all three times, and B wins.  [On screen: 「Who picks the patch?」, 「SIMULATION」, a chart]
- l03（11.5s / pause 0.4s）：How can that flip the ranking? Let’s look at one patch. Our assistant can read code, edit files and run tests on its own. That makes it an AI agent.  [On screen: 「Coding agent」, 「SIMULATION」, a chart]
- l04（11.2s）：Give it a repeatable task, record what it does, and check the result against the user’s requirements. That’s an agent eval. Let’s start with a misleading green check mark.  [On screen: 「Agent eval」, 「Anthropic · Demystifying evals for AI agents」, a chart]

> [On screen: title card (series + episode title)]

> [On screen: chapter card “A misleading green check”]

## A misleading green check
- l05（8.5s / pause 0.4s）：Here’s the task. Remove duplicate tags. Keep them in the order they first appeared. For A, B, A, we want A, B.  [On screen: 「Keep the original order」, 「SIMULATION」, a chart]
- l06（8.1s / pause 0.4s）：Suppose the agent removes duplicates, then sorts the tags alphabetically. It runs just that test. Green. Would you merge the patch?  [On screen: 「Would you merge?」, 「SIMULATION」, a chart]
- l07（9.6s / pause 0.3s）：Try B, A, B. We want B first, but the patch puts A first. In our original example, the two orders just happened to match.  [On screen: 「Try a different input」, 「SIMULATION」, a chart]
- l08（7.7s）：So a bad patch can pass. Can a good patch fail just because of the way the test was written?  [On screen: 「Can good patches fail?」, 「SIMULATION」, a chart]

> [On screen: chapter card “When the test is wrong”]

## When the test is wrong
- l09（7.7s / pause 0.3s）：It can. When OpenAI reviewed a coding benchmark, they found a task about using Python type hints to generate diagrams.  [On screen: 「A real coding task」, 「OpenAI · SWE-bench Verified · pylint-4551」, a chart]
- l10（12.3s / pause 0.4s）：The task never specified a name for an internal function. But the test imported it by name. Pick a different name and a working solution could fail before the test even runs.  [On screen: 「No required helper name」, 「OpenAI · SWE-bench Verified · pylint-4551」, a chart]
- l11（12.3s / pause 0.4s）：So I test the code that scores the patches, too. Take our tag example. A different fix that keeps the original order should pass. The patch that sorts the tags should fail.  [On screen: 「Test the grader」, 「Anthropic · Demystifying evals for AI agents」, a chart]
- l12（10.8s）：Now we can score our two contenders. We prepared twelve simulated patches for each and ran actual Python tests on them. That’s where our opening scores came from.  [On screen: 「Real tests, simulated patches」, 「SIMULATION」, a chart]

> [On screen: chapter card “Who wins under each rule?”]

## Who wins under each rule?
- l13（9.6s / pause 0.3s）：Four tasks, three attempts each. Read across each row. A got every task right at least once. B missed two tasks on all three attempts.  [On screen: 「One row per task」, 「SIMULATION」, a chart]
- l14（12.7s / pause 0.4s）：Give the agent a point for each task where at least one patch passes. That’s four points for A and two for B. If we can reliably pick a passing patch, A wins.  [On screen: 「At least oncepass@3」, 「pass@3」, a chart]
- l15（7.3s / pause 0.4s）：Now which tasks passed three times in a row? For A, none. For B, two. This time B wins.  [On screen: 「All three attemptspass^3」, 「pass^3」, a chart]
- l16（10.0s）：So far we’ve looked at three tries per task. What if we pick just one of each agent’s twelve attempts at random? Either way, it’s fifty-fifty.  [On screen: 「Pick one run at random」, 「SIMULATION」, a chart]

> [On screen: chapter card “Follow the trace”]

## Follow the trace
- l17（11.9s / pause 0.3s）：Four simulated tasks can’t tell us which agent to ship. In a real eval, the agent writes the patches. Start every run from the same clean checkout, with no previous solutions.  [On screen: 「Start clean every time」, 「Anthropic · Demystifying evals for AI agents」]
- l18（9.2s / pause 0.4s）：Which files did it read? What did it change? Which tests did it run? Put those events in order and you’ve got a trace.  [On screen: 「Execution trace」, 「Anthropic · Demystifying evals for AI agents」, a chart]
- l19（11.2s / pause 0.4s）：Remember our simulated patch that sorted the tags? Suppose the agent tried only the first example. It passed. Our B, A, B test failed. What would you change first?  [On screen: 「What did we miss?」, 「SIMULATION」, a chart]
- l20（13.5s）：We could ask the agent to find a counterexample to its own fix before submitting it. Change just that instruction. Run both versions several times. Until we test it, we don’t know if it helps.  [On screen: 「Change one thing」, 「AGENT EVALS」, a chart]

> [On screen: chapter card “Where to start tomorrow”]

## Where to start tomorrow
- l21（10.4s / pause 0.4s）：To build your first eval, pull a few real failures and remove private data. For each one, write down what the user wanted and what actually happened.  [On screen: 「Start with real failures」, 「Husain & Shankar · Error analysis」, a chart]
- l22（12.3s / pause 0.4s）：Group similar mistakes. Pick one worth fixing and turn it into a task you can run again. Then change what the user asks for and see if the agent does too much.  [On screen: 「Group similar failures」, 「Husain & Shankar · Error analysis」, a chart]
- l23（12.7s / pause 0.3s）：If the user asks for sorted tags, sort them. If they ask to remove duplicates and preserve order, don’t sort. Run both tests on every change. Save some fresh tasks for release day.  [On screen: 「Similar requests, opposite actions」, 「OpenAI · Testing Agent Skills Systematically with Evals」, a chart]
- l24（12.3s）：Next time someone says, “We gave it three tries on each task, and it got every one right at least once,” ask them this. Who picks a working patch for the user?  [On screen: 「Who picks for the user?」, 「AI narration / MiSans」, a chart]

