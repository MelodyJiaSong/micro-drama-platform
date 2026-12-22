# On-screen text (screen by screen)

For each narration line, the text blocks visible just before it ends: `[level size px]` text (word count). Levels: eyebrow label, display big number, h1 title, h2 subtitle, body, caption, chart text. Screenshots are 1920×1080 at that moment (narration subtitles are burned in at the bottom of the final cut, not shown here).

## s1 Cold open (before the title card)
### l01（8.8s）
- narration：You’re choosing a coding assistant for your team. Look at these simulated results. Twelve attempts each, six passes each. Looks like a tie.
- [div 25px] SIMULATION（1 words）
- [h1 76px] Which agent wins?（3 words）
- [chart 54px] A（1 words）
- [chart 54px] B（1 words）
- [chart 116px] 6 / 12（2 words）
- [chart 116px] 6 / 12（2 words）
- total（excl. eyebrow & chart）：2 blocks，4 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/en/s1_l01.png`
### l02（13.1s）
- narration：Give me three patches per task and a reliable way to pick a good one, and I’ll take A. But count only the tasks an agent got right all three times, and B wins.
- [div 25px] SIMULATION（1 words）
- [h1 76px] Who picks the patch?（4 words）
- [chart 49px] Pick one   /   Pass every time（5 words）
- total（excl. eyebrow & chart）：2 blocks，5 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/en/s1_l02.png`
### l03（11.5s）
- narration：How can that flip the ranking? Let’s look at one patch. Our assistant can read code, edit files and run tests on its own. That makes it an AI agent.
- [div 25px] SIMULATION（1 words）
- [h1 76px] Coding agent（2 words）
- [chart 44px] Read code（2 words）
- [chart 44px] Edit files（2 words）
- [chart 44px] Run tests（2 words）
- total（excl. eyebrow & chart）：2 blocks，3 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/en/s1_l03.png`
### l04（11.2s）
- narration：Give it a repeatable task, record what it does, and check the result against the user’s requirements. That’s an agent eval. Let’s start with a misleading green check mark.
- [div 25px] SIMULATION（1 words）
- [h1 76px] Agent eval（2 words）
- [chart 44px] Task（1 words）
- [chart 44px] Run log（2 words）
- [chart 44px] Checks（1 words）
- [div 27px] Anthropic · Demystifying evals for AI agents（6 words）
- total（excl. eyebrow & chart）：3 blocks，9 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/en/s1_l04.png`

## c_problem（chapter card）
- A misleading green check
- screenshot：``

## s2 A misleading green check
### l05（8.5s）
- narration：Here’s the task. Remove duplicate tags. Keep them in the order they first appeared. For A, B, A, we want A, B.
- [div 25px] SIMULATION（1 words）
- [h1 76px] Keep the original order（4 words）
- [chart 53px] A（1 words）
- [chart 53px] B（1 words）
- [chart 53px] A（1 words）
- [chart 53px] A（1 words）
- [chart 53px] B（1 words）
- total（excl. eyebrow & chart）：2 blocks，5 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/en/s2_l05.png`
### l06（8.1s）
- narration：Suppose the agent removes duplicates, then sorts the tags alphabetically. It runs just that test. Green. Would you merge the patch?
- [div 25px] SIMULATION（1 words）
- [h1 76px] Would you merge?（3 words）
- [chart 50px] sorted(set(tags))（3 words）
- [chart 53px] A（1 words）
- [chart 53px] B（1 words）
- [chart 53px] A（1 words）
- [chart 53px] A（1 words）
- [chart 53px] B（1 words）
- total（excl. eyebrow & chart）：2 blocks，4 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/en/s2_l06.png`
### l07（9.6s）
- narration：Try B, A, B. We want B first, but the patch puts A first. In our original example, the two orders just happened to match.
- [div 25px] SIMULATION（1 words）
- [h1 76px] Try a different input（4 words）
- [chart 53px] B（1 words）
- [chart 53px] A（1 words）
- [chart 43px] Expected（1 words）
- [chart 53px] B（1 words）
- [chart 53px] A（1 words）
- [chart 53px] B（1 words）
- [chart 53px] A（1 words）
- [chart 53px] B（1 words）
- [chart 43px] Sorted（1 words）
- total（excl. eyebrow & chart）：2 blocks，5 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/en/s2_l07.png`
### l08（7.7s）
- narration：So a bad patch can pass. Can a good patch fail just because of the way the test was written?
- [div 25px] SIMULATION（1 words）
- [h1 76px] Can good patches fail?（4 words）
- [chart 44px] Bad patch passes（3 words）
- [chart 44px] Good patch fails?（3 words）
- total（excl. eyebrow & chart）：2 blocks，5 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/en/s2_l08.png`

## c_experiment（chapter card）
- When the test is wrong
- screenshot：``

## s3 When the test is wrong
### l09（7.7s）
- narration：It can. When OpenAI reviewed a coding benchmark, they found a task about using Python type hints to generate diagrams.
- [div 25px] AGENT EVALS（2 words）
- [h1 76px] A real coding task（4 words）
- [chart 48px] UML（1 words）
- [chart 67px] Python（1 words）
- [chart 42px] Type hints（2 words）
- [div 27px] OpenAI · SWE-bench Verified · pylint-4551（4 words）
- total（excl. eyebrow & chart）：3 blocks，10 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/en/s3_l09.png`
### l10（12.3s）
- narration：The task never specified a name for an internal function. But the test imported it by name. Pick a different name and a working solution could fail before the test even runs.
- [div 25px] AGENT EVALS（2 words）
- [h1 76px] No required helper name（4 words）
- [chart 35px] pylint-4551（1 words）
- [chart 58px] import get_annotation（3 words）
- [chart 58px] ImportError（1 words）
- [div 27px] OpenAI · SWE-bench Verified · pylint-4551（4 words）
- total（excl. eyebrow & chart）：3 blocks，10 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/en/s3_l10.png`
### l11（12.3s）
- narration：So I test the code that scores the patches, too. Take our tag example. A different fix that keeps the original order should pass. The patch that sorts the tags should fail.
- [div 25px] SIMULATION（1 words）
- [h1 76px] Test the grader（3 words）
- [chart 44px] Preserves order（2 words）
- [chart 44px] Unwanted sort（2 words）
- [chart 53px] B（1 words）
- [chart 53px] A（1 words）
- [chart 53px] A（1 words）
- [chart 53px] B（1 words）
- [div 27px] Anthropic · Demystifying evals for AI agents（6 words）
- total（excl. eyebrow & chart）：3 blocks，10 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/en/s3_l11.png`
### l12（10.8s）
- narration：Now we can score our two contenders. We prepared twelve simulated patches for each and ran actual Python tests on them. That’s where our opening scores came from.
- [div 25px] SIMULATION（1 words）
- [h1 76px] Real tests, simulated patches（4 words）
- [chart 78px] Python（1 words）
- [chart 45px] 24 patches（2 words）
- total（excl. eyebrow & chart）：2 blocks，5 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/en/s3_l12.png`

## c_lens（chapter card）
- Who wins under each rule?
- screenshot：``

## s4 Who wins under each rule?
### l13（9.6s）
- narration：Four tasks, three attempts each. Read across each row. A got every task right at least once. B missed two tasks on all three attempts.
- [div 25px] SIMULATION（1 words）
- [h1 76px] One row per task（4 words）
- [chart 54px] A（1 words）
- [chart 54px] B（1 words）
- [chart 33px] 1（1 words）
- [chart 33px] 1（1 words）
- [chart 33px] 2（1 words）
- [chart 33px] 2（1 words）
- [chart 33px] 3（1 words）
- [chart 33px] 3（1 words）
- [chart 33px] 4（1 words）
- [chart 33px] 4（1 words）
- total（excl. eyebrow & chart）：2 blocks，5 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/en/s4_l13.png`
### l14（12.7s）
- narration：Give the agent a point for each task where at least one patch passes. That’s four points for A and two for B. If we can reliably pick a passing patch, A wins.
- [div 25px] SIMULATION（1 words）
- [h1 76px] At least oncepass@3（4 words）
- [span 50px] pass@3（2 words）
- [chart 56px] 4 / 4（2 words）
- [chart 56px] 2 / 4（2 words）
- [chart 54px] A（1 words）
- [chart 54px] B（1 words）
- [chart 33px] 1（1 words）
- [chart 33px] 1（1 words）
- [chart 33px] 2（1 words）
- [chart 33px] 2（1 words）
- [chart 33px] 3（1 words）
- [chart 33px] 3（1 words）
- [chart 33px] 4（1 words）
- [chart 33px] 4（1 words）
- [div 27px] Yao et al. · τ-bench · §3（5 words）
- total（excl. eyebrow & chart）：4 blocks，12 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/en/s4_l14.png`
### l15（7.3s）
- narration：Now which tasks passed three times in a row? For A, none. For B, two. This time B wins.
- [div 25px] SIMULATION（1 words）
- [h1 76px] All three attemptspass^3（4 words）
- [span 50px] pass^3（2 words）
- [chart 56px] 0 / 4（2 words）
- [chart 56px] 2 / 4（2 words）
- [chart 54px] A（1 words）
- [chart 54px] B（1 words）
- [chart 33px] 1（1 words）
- [chart 33px] 1（1 words）
- [chart 33px] 2（1 words）
- [chart 33px] 2（1 words）
- [chart 33px] 3（1 words）
- [chart 33px] 3（1 words）
- [chart 33px] 4（1 words）
- [chart 33px] 4（1 words）
- [div 27px] Yao et al. · τ-bench · §3（5 words）
- total（excl. eyebrow & chart）：4 blocks，12 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/en/s4_l15.png`
### l16（10.0s）
- narration：So far we’ve looked at three tries per task. What if we pick just one of each agent’s twelve attempts at random? Either way, it’s fifty-fifty.
- [div 25px] SIMULATION（1 words）
- [h1 76px] Pick one run at random（5 words）
- [chart 54px] A（1 words）
- [chart 54px] B（1 words）
- [chart 116px] 6 / 12（2 words）
- [chart 116px] 6 / 12（2 words）
- total（excl. eyebrow & chart）：2 blocks，6 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/en/s4_l16.png`

## c_real（chapter card）
- Follow the trace
- screenshot：``

## s5 Follow the trace
### l17（11.9s）
- narration：Four simulated tasks can’t tell us which agent to ship. In a real eval, the agent writes the patches. Start every run from the same clean checkout, with no previous solutions.
- [div 25px] AGENT EVALS（2 words）
- [h1 76px] Start clean every time（4 words）
- [div 27px] Anthropic · Demystifying evals for AI agents（6 words）
- total（excl. eyebrow & chart）：3 blocks，12 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/en/s5_l17.png`
### l18（9.2s）
- narration：Which files did it read? What did it change? Which tests did it run? Put those events in order and you’ve got a trace.
- [div 25px] AGENT EVALS（2 words）
- [h1 76px] Execution trace（2 words）
- [chart 44px] Read（1 words）
- [chart 44px] Diff（1 words）
- [chart 44px] Test result（2 words）
- [div 27px] Anthropic · Demystifying evals for AI agents（6 words）
- total（excl. eyebrow & chart）：3 blocks，10 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/en/s5_l18.png`
### l19（11.2s）
- narration：Remember our simulated patch that sorted the tags? Suppose the agent tried only the first example. It passed. Our B, A, B test failed. What would you change first?
- [div 25px] SIMULATION（1 words）
- [h1 76px] What did we miss?（4 words）
- [chart 50px] A（1 words）
- [chart 50px] B（1 words）
- [chart 50px] A（1 words）
- [chart 50px] A（1 words）
- [chart 50px] B（1 words）
- [chart 40px] Agent test（2 words）
- [chart 50px] B（1 words）
- [chart 50px] A（1 words）
- [chart 50px] B（1 words）
- [chart 50px] A（1 words）
- [chart 50px] B（1 words）
- [chart 40px] Held-out test（2 words）
- total（excl. eyebrow & chart）：2 blocks，5 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/en/s5_l19.png`
### l20（13.5s）
- narration：We could ask the agent to find a counterexample to its own fix before submitting it. Change just that instruction. Run both versions several times. Until we test it, we don’t know if it helps.
- [div 25px] AGENT EVALS（2 words）
- [h1 76px] Change one thing（3 words）
- [chart 50px] Try a counterexample（3 words）
- [chart 46px] Baseline（1 words）
- [chart 86px] ?（0 words）
- [chart 46px] New version（2 words）
- total（excl. eyebrow & chart）：2 blocks，5 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/en/s5_l20.png`

## c_fix（chapter card）
- Where to start tomorrow
- screenshot：``

## s6 Where to start tomorrow
### l21（10.4s）
- narration：To build your first eval, pull a few real failures and remove private data. For each one, write down what the user wanted and what actually happened.
- [div 25px] AGENT EVALS（2 words）
- [h1 76px] Start with real failures（4 words）
- [chart 44px] Anonymize（1 words）
- [chart 44px] User request（2 words）
- [chart 44px] Outcome（1 words）
- [div 27px] Husain & Shankar · Error analysis（4 words）
- total（excl. eyebrow & chart）：3 blocks，10 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/en/s6_l21.png`
### l22（12.3s）
- narration：Group similar mistakes. Pick one worth fixing and turn it into a task you can run again. Then change what the user asks for and see if the agent does too much.
- [div 25px] AGENT EVALS（2 words）
- [h1 76px] Group similar failures（3 words）
- [chart 43px] Group failures, add a counterexample（5 words）
- [div 27px] Husain & Shankar · Error analysis（4 words）
- total（excl. eyebrow & chart）：3 blocks，9 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/en/s6_l22.png`
### l23（12.7s）
- narration：If the user asks for sorted tags, sort them. If they ask to remove duplicates and preserve order, don’t sort. Run both tests on every change. Save some fresh tasks for release day.
- [div 25px] AGENT EVALS（2 words）
- [h1 76px] Similar requests, opposite actions（4 words）
- [chart 44px] Sort requested（2 words）
- [chart 44px] Keep order（2 words）
- [chart 53px] A（1 words）
- [chart 53px] B（1 words）
- [chart 53px] B（1 words）
- [chart 53px] A（1 words）
- [div 27px] OpenAI · Testing Agent Skills Systematically with Evals（7 words）
- total（excl. eyebrow & chart）：3 blocks，13 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/en/s6_l23.png`
### l24（12.3s）
- narration：Next time someone says, “We gave it three tries on each task, and it got every one right at least once,” ask them this. Who picks a working patch for the user?
- [div 25px] AGENT EVALS（2 words）
- [h1 76px] Who picks for the user?（5 words）
- [chart 100px] ?（0 words）
- [div 27px] AI narration / MiSans（3 words）
- total（excl. eyebrow & chart）：3 blocks，10 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r2/materials/screen/en/s6_l24.png`

