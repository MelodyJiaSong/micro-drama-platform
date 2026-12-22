# On-screen text (screen by screen)

For each narration line, the text blocks visible just before it ends: `[level size px]` text (word count). Levels: eyebrow label, display big number, h1 title, h2 subtitle, body, caption, chart text. Screenshots are 1920×1080 at that moment (narration subtitles are burned in at the bottom of the final cut, not shown here).

## s1 Cold open (before the title card)
### l01（8.8s）
- narration：You’re choosing a coding assistant for your team. Look at these simulated results. Twelve attempts each, six passes each. Looks like a tie.
- total（excl. eyebrow & chart）：0 blocks，0 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/en/s1_l01.png`
### l02（13.1s）
- narration：Give me three patches per task and a reliable way to pick a good one, and I’ll take A. Ask which one solved more tasks three times in a row, and I’ll take B.
- screen unchanged from previous line
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/en/s1_l02.png`
### l03（11.5s）
- narration：How can that flip the ranking? Let’s look at one patch. Our assistant can read code, edit files and run tests on its own. That makes it an AI agent.
- screen unchanged from previous line
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/en/s1_l03.png`
### l04（11.2s）
- narration：Give it a repeatable task, record what it does, and check the result against the user’s requirements. That’s an agent eval. Let’s start with a misleading green check mark.
- screen unchanged from previous line
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/en/s1_l04.png`

## c_problem（chapter card）
- A misleading green check
- screenshot：``

## s2 A misleading green check
### l05（8.5s）
- narration：Here’s the task. Remove duplicate tags. Keep them in the order they first appeared. For A, B, A, we want A, B.
- total（excl. eyebrow & chart）：0 blocks，0 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/en/s2_l05.png`
### l06（8.1s）
- narration：Suppose the agent removes duplicates, then sorts the tags alphabetically. It runs just that test. Green. Would you merge the patch?
- screen unchanged from previous line
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/en/s2_l06.png`
### l07（9.6s）
- narration：Try B, A, B. We want B first, but the patch puts A first. In our original example, the two orders just happened to match.
- screen unchanged from previous line
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/en/s2_l07.png`
### l08（7.7s）
- narration：So a bad patch can pass. Can a good patch fail just because of the way the test was written?
- screen unchanged from previous line
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/en/s2_l08.png`

## c_experiment（chapter card）
- When the test is wrong
- screenshot：``

## s3 When the test is wrong
### l09（7.7s）
- narration：It can. When OpenAI reviewed a coding benchmark, they found a task about using Python type hints to generate diagrams.
- total（excl. eyebrow & chart）：0 blocks，0 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/en/s3_l09.png`
### l10（12.3s）
- narration：The task never specified a name for an internal function. But the test imported it by name. Pick a different name and a working solution could fail before the test even runs.
- screen unchanged from previous line
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/en/s3_l10.png`
### l11（10.8s）
- narration：That’s why I test my grader with two patches first. A different implementation that preserves the order should pass. The one that quietly sorts the tags should fail.
- screen unchanged from previous line
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/en/s3_l11.png`
### l12（10.8s）
- narration：Now we can score our two contenders. We prepared twelve simulated patches for each and ran actual Python tests on them. That’s where our opening scores came from.
- screen unchanged from previous line
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/en/s3_l12.png`

## c_lens（chapter card）
- Same score, opposite rankings
- screenshot：``

## s4 Same score, opposite rankings
### l13（9.6s）
- narration：Four tasks, three attempts each. Read across each row. A got every task right at least once. B missed two tasks on all three attempts.
- total（excl. eyebrow & chart）：0 blocks，0 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/en/s4_l13.png`
### l14（10.8s）
- narration：Count a task if at least one patch passes. A covers all four tasks. B covers just two. If we can reliably pick a passing patch, A wins.
- screen unchanged from previous line
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/en/s4_l14.png`
### l15（7.3s）
- narration：Now which tasks passed three times in a row? For A, none. For B, two. This time B wins.
- screen unchanged from previous line
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/en/s4_l15.png`
### l16（10.0s）
- narration：At least once or every time? Pick one of the twelve attempts at random for each agent, and both have a fifty percent chance of passing.
- screen unchanged from previous line
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/en/s4_l16.png`

## c_real（chapter card）
- Follow the trace
- screenshot：``

## s5 Follow the trace
### l17（11.9s）
- narration：Four simulated tasks can’t tell us which agent to ship. In a real eval, the agent writes the patches. Start every run from the same clean checkout, with no previous solutions.
- total（excl. eyebrow & chart）：0 blocks，0 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/en/s5_l17.png`
### l18（9.2s）
- narration：Which files did it read? What did it change? Which tests did it run? Put those events in order and you’ve got a trace.
- screen unchanged from previous line
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/en/s5_l18.png`
### l19（10.0s）
- narration：Back to our simulated patch. Suppose the agent tried only the first example. It passed. Our B, A, B test failed. What would you change first?
- screen unchanged from previous line
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/en/s5_l19.png`
### l20（13.5s）
- narration：We could ask the agent to find a counterexample to its own fix before submitting it. Change just that instruction. Run both versions several times. Until we test it, we don’t know if it helps.
- screen unchanged from previous line
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/en/s5_l20.png`

## c_fix（chapter card）
- Where to start tomorrow
- screenshot：``

## s6 Where to start tomorrow
### l21（10.4s）
- narration：To build your first eval, pull a few real failures and remove private data. For each one, write down what the user wanted and what actually happened.
- total（excl. eyebrow & chart）：0 blocks，0 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/en/s6_l21.png`
### l22（10.8s）
- narration：Group similar mistakes. Pick one worth fixing and turn it into a repeatable task. Add a contrasting case to catch the agent doing more than the user asked.
- screen unchanged from previous line
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/en/s6_l22.png`
### l23（12.7s）
- narration：If the user asks for sorted tags, sort them. If they ask to remove duplicates and preserve order, don’t sort. Run both tests on every change. Save some fresh tasks for release day.
- screen unchanged from previous line
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/en/s6_l23.png`
### l24（10.0s）
- narration：Next time you hear, “Every task had at least one passing patch out of three,” ask one question. Who picks a working patch for the user?
- screen unchanged from previous line
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/field_r1/materials/screen/en/s6_l24.png`

