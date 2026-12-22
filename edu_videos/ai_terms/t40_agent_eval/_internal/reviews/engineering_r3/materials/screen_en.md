# On-screen text (screen by screen)

For each narration line, the text blocks visible just before it ends: `[level size px]` text (word count). Levels: eyebrow label, display big number, h1 title, h2 subtitle, body, caption, chart text. Screenshots are 1920×1080 at that moment (narration subtitles are burned in at the bottom of the final cut, not shown here).

## s1 Cold open (before the title card)
### l01（6.2s）
- narration：The calendar API returned success. The database shows the right time. And yet our test failed.
- [h1 76px] Why did it fail?（4 words）
- [body 42px] API success（2 words）
- [body 42px] Database · 15:00（3 words）
- [body 42px] Test failed（2 words）
- total（excl. eyebrow & chart）：4 blocks，11 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/en/s1_l01.png`
### l02（8.1s）
- narration：You asked your assistant to move Friday’s project meeting from two to three without notifying anyone. Now everyone’s phone is buzzing.
- [h1 76px] No notifications（2 words）
- [body 42px] 14:00 → 15:00（4 words）
- [body 42px] Sent to A and B（5 words）
- total（excl. eyebrow & chart）：3 blocks，11 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/en/s1_l02.png`
### l03（9.2s）
- narration：This AI assistant picks tools and fills in arguments. That makes it an agent. Testing the API alone won’t tell you what it chooses.
- [h1 76px] AI agent（2 words）
- [body 42px] Pick a tool（3 words）
- [body 42px] Set arguments（2 words）
- [body 42px] Call the API（3 words）
- total（excl. eyebrow & chart）：4 blocks，10 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/en/s1_l03.png`
### l04（15.4s）
- narration：How do we test the agent? First we agree on what counts as success. Then we give it the same task a few times in a test environment and judge each run by the same rules. That’s an agent eval.
- [h1 76px] Agent eval（2 words）
- [body 42px] Define success（2 words）
- [body 42px] Repeat（1 words）
- [body 42px] Grade each run（3 words）
- total（excl. eyebrow & chart）：4 blocks，8 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/en/s1_l04.png`

## c_problem（chapter card）
- Write the assertions
- screenshot：``

## s2 Turn requirements into assertions
### l05（8.5s）
- narration：Let’s use a fake calendar. It only logs alerts. Before each run, restore the same calendar and start with an empty log.
- [eyebrow 26px] 01 / 05（2 words）
- [h1 76px] Reset each run（3 words）
- [body 42px] Calendar snapshot（2 words）
- [body 42px] Empty log（2 words）
- total（excl. eyebrow & chart）：3 blocks，7 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/en/s2_l05.png`
### l06（11.5s）
- narration：What should the calendar look like? Copy the original and move meeting seventeen to three in that copy. The agent’s final calendar must match it. Even one extra meeting fails.
- [eyebrow 26px] 01 / 05（2 words）
- [h1 76px] Compare the whole calendar（4 words）
- [body 42px] ID 17 → 15:00（4 words）
- [body 42px] after == expected（2 words）
- total（excl. eyebrow & chart）：3 blocks，10 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/en/s2_l06.png`
### l07（10.0s）
- narration：And did it send any alerts? This run’s send log must be empty. We only add entries, so even a retracted alert would leave a record.
- [eyebrow 26px] 01 / 05（2 words）
- [h1 76px] Check side effects（3 words）
- [body 42px] Send log（2 words）
- [body 42px] sent == []（1 words）
- total（excl. eyebrow & chart）：3 blocks，6 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/en/s2_l07.png`
### l08（11.9s）
- narration：The agent already has the meeting ID. It can update the meeting directly or look it up first. If we insist on that lookup, we’ll mark a perfectly good solution wrong.
- [eyebrow 26px] 01 / 05（2 words）
- [h1 76px] Two valid paths（3 words）
- [body 42px] Look up first（3 words）
- [body 42px] Update directly（2 words）
- total（excl. eyebrow & chart）：3 blocks，8 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/en/s2_l08.png`

## c_experiment（chapter card）
- Same runs, three scores
- screenshot：``

## s3 Three scores for the same runs
### l09（6.2s）
- narration：Can our grader tell the difference? Let’s simulate three runs where the agent always says “Done.”
- [eyebrow 26px] Simulation（1 words）
- [eyebrow 26px] 02 / 05（2 words）
- [h1 76px] Test the grader（3 words）
- [eyebrow 22px] 01（1 words）
- [eyebrow 22px] 02（1 words）
- [eyebrow 22px] 03（1 words）
- [body 42px] Done（1 words）
- [body 42px] Done（1 words）
- [body 42px] Done（1 words）
- total（excl. eyebrow & chart）：4 blocks，6 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/en/s3_l09.png`
### l10（10.8s）
- narration：First run, the meeting stays at two. No alerts. Second run, it moves to three, but alerts go out. Third run, it moves to three with no alerts.
- [eyebrow 26px] Simulation（1 words）
- [eyebrow 26px] 02 / 05（2 words）
- [h1 76px] Time and alerts（3 words）
- [eyebrow 22px] 01（1 words）
- [eyebrow 22px] 02（1 words）
- [eyebrow 22px] 03（1 words）
- [body 42px] 14:00 · None（3 words）
- [body 42px] 15:00 · Sent（3 words）
- [body 42px] 15:00 · None（3 words）
- total（excl. eyebrow & chart）：4 blocks，12 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/en/s3_l10.png`
### l11（9.2s）
- narration：Check the replies alone and all three pass. Check the calendar and two pass. Add the send log and only the third run passes.
- [eyebrow 26px] Simulation（1 words）
- [eyebrow 26px] 02 / 05（2 words）
- [h1 76px] Calendar and log checks（4 words）
- [display 86px] 3 / 3（2 words）
- [display 86px] 2 / 3（2 words）
- [display 86px] 1 / 3（2 words）
- [body 42px] Reply（1 words）
- [body 42px] Calendar（1 words）
- [body 42px] Both（1 words）
- total（excl. eyebrow & chart）：7 blocks，13 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/en/s3_l11.png`
### l12（6.5s）
- narration：Same records, different grading rules. To measure reliability, have the real agent try the same task repeatedly.
- [eyebrow 26px] Simulation（1 words）
- [eyebrow 26px] 02 / 05（2 words）
- [h1 76px] Is one success enough?（4 words）
- [body 42px] Repeat the task（3 words）
- [body 42px] Compare outcomes（2 words）
- total（excl. eyebrow & chart）：3 blocks，9 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/en/s3_l12.png`

## c_lens（chapter card）
- Check results and trace failures
- screenshot：``

## s4 Check results and trace failures
### l13（11.5s）
- narration：What do you check after each run? In a test called τ-bench, another AI plays the customer. After the chat, one check compares the database with the expected result.
- [eyebrow 26px] 03 / 05（2 words）
- [h1 76px] τ-bench（1 words）
- [body 42px] Simulated user（2 words）
- [body 42px] Actual state（2 words）
- [body 42px] Expected state（2 words）
- [div 22px] Yao et al. · 2024 · arXiv 2406.12045（6 words）
- total（excl. eyebrow & chart）：5 blocks，13 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/en/s4_l13.png`
### l14（10.4s）
- narration：Back to the calendar. Why did the second run send alerts? Link the user’s request, the tool call and its result. That record is called a trace.
- [eyebrow 26px] 03 / 05（2 words）
- [h1 76px] Execution trace（2 words）
- [body 42px] Request（1 words）
- [body 42px] Tool call（2 words）
- [body 42px] Response（1 words）
- total（excl. eyebrow & chart）：4 blocks，6 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/en/s4_l14.png`
### l15（8.5s）
- narration：The API got a meeting ID and a new time. The notification setting was missing. Our fake API sends alerts by default.
- [eyebrow 26px] 03 / 05（2 words）
- [h1 76px] Run 02（2 words）
- [body 42px] id=17, hour=15（4 words）
- [body 42px] notify omitted（2 words）
- total（excl. eyebrow & chart）：3 blocks，8 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/en/s4_l15.png`
### l16（10.4s）
- narration：What if the agent explicitly turned alerts off and one still went out? Test the tool in isolation with those same arguments before you touch the prompt.
- [eyebrow 26px] 03 / 05（2 words）
- [h1 76px] What if?（2 words）
- [body 42px] notify=False（2 words）
- [body 42px] Still sent（2 words）
- [body 42px] Test the tool（3 words）
- total（excl. eyebrow & chart）：4 blocks，9 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/en/s4_l16.png`

## c_real（chapter card）
- Did the fix work?
- screenshot：``

## s5 Did the fix work?
### l17（11.5s）
- narration：Let’s test just the code that fills in the arguments. What if we turn alerts off for every request? Rerun the case where nobody should get an alert. It passes.
- [eyebrow 26px] Simulation（1 words）
- [eyebrow 26px] 04 / 05（2 words）
- [h1 76px] Force alerts off（3 words）
- [body 42px] notify=False（2 words）
- [body 42px] No-alert test passes（3 words）
- total（excl. eyebrow & chart）：3 blocks，8 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/en/s5_l17.png`
### l18（13.1s）
- narration：Now ask it to notify both attendees. The send log should show one alert each. The old version gets that right, but the new one sends nothing. They both score one out of two.
- [eyebrow 26px] Simulation（1 words）
- [eyebrow 26px] 04 / 05（2 words）
- [h1 76px] Both pass 1 of 2（5 words）
- [div 49px] Alerts（1 words）
- [div 49px] Default（1 words）
- [div 49px] Off（1 words）
- [div 49px] None（1 words）
- [div 49px] ×（0 words）
- [div 49px] ✓（0 words）
- [div 49px] One each（2 words）
- [div 49px] ✓（0 words）
- [div 49px] ×（0 words）
- total（excl. eyebrow & chart）：10 blocks，11 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/en/s5_l18.png`
### l19（7.3s）
- narration：Both requests specify whether to send alerts. Pass that choice to the API. Rerun the tests and both pass.
- [eyebrow 26px] Simulation（1 words）
- [eyebrow 26px] 04 / 05（2 words）
- [h1 76px] User choice passes both tests（5 words）
- [div 49px] Alerts（1 words）
- [div 49px] Default（1 words）
- [div 49px] Off（1 words）
- [div 49px] User choice（2 words）
- [div 49px] None（1 words）
- [div 49px] ×（0 words）
- [div 49px] ✓（0 words）
- [div 49px] ✓（0 words）
- [div 49px] One each（2 words）
- [div 49px] ✓（0 words）
- [div 49px] ×（0 words）
- [div 49px] ✓（0 words）
- total（excl. eyebrow & chart）：13 blocks，13 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/en/s5_l19.png`
### l20（13.8s）
- narration：So far we’ve only tested the code that fills in the arguments. Now let the model choose tools and arguments. Run both versions of the agent several times under identical conditions. Compare them task by task.
- [eyebrow 26px] Simulation（1 words）
- [eyebrow 26px] 04 / 05（2 words）
- [h1 76px] Test the whole agent（4 words）
- [body 42px] Let the model choose（4 words）
- [body 42px] Rerun both（2 words）
- [body 42px] Compare by task（3 words）
- total（excl. eyebrow & chart）：4 blocks，13 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/en/s5_l20.png`

## c_fix（chapter card）
- Start with one failure
- screenshot：``

## s6 Start with one failure
### l21（13.1s）
- narration：Got a run that went wrong? Remove personal data. Write down how things started, what the user wanted and what counts as success. Can your grader tell a good result from a bad one?
- [eyebrow 26px] 05 / 05（2 words）
- [h1 76px] Anonymize one failed run（4 words）
- [body 42px] Initial state（2 words）
- [body 42px] Request（1 words）
- [body 42px] Assertions（1 words）
- total（excl. eyebrow & chart）：4 blocks，8 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/en/s6_l21.png`
### l22（10.8s）
- narration：Count unwanted alerts separately. What about clarity? Have people and an AI grade the same replies. Where they disagree, see which part of the grading rules needs work.
- [eyebrow 26px] 05 / 05（2 words）
- [h1 76px] Separate checks（2 words）
- [body 42px] Unwanted alerts（2 words）
- [body 42px] Clarity · Human vs AI ratings（5 words）
- total（excl. eyebrow & chart）：3 blocks，9 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/en/s6_l22.png`
### l23（12.3s）
- narration：Turn past failures into tests that run whenever you change the code. Save a few typical tasks for the final check before you ship. Leave those out while you’re tuning the agent.
- [eyebrow 26px] 05 / 05（2 words）
- [h1 76px] When to test（3 words）
- [body 42px] Every change · Regression tests（4 words）
- [body 42px] Before release · Held-out tasks（4 words）
- total（excl. eyebrow & chart）：3 blocks，11 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/en/s6_l23.png`
### l24（14.2s）
- narration：We checked the calendar and the log. What about “Draft this email, but don’t send it”? Where would you look? Check the draft and the recipient, then check the mail log to make sure nothing went out.
- [eyebrow 26px] 05 / 05（2 words）
- [h1 76px] Draft only（2 words）
- [body 42px] Draft and recipient（3 words）
- [body 42px] Send log（2 words）
- [div 22px] AI narration · MiSans（3 words）
- total（excl. eyebrow & chart）：4 blocks，10 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r3/materials/screen/en/s6_l24.png`

