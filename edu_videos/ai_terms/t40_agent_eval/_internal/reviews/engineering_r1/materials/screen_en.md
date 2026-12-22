# On-screen text (screen by screen)

For each narration line, the text blocks visible just before it ends: `[level size px]` text (word count). Levels: eyebrow label, display big number, h1 title, h2 subtitle, body, caption, chart text. Screenshots are 1920×1080 at that moment (narration subtitles are burned in at the bottom of the final cut, not shown here).

## s1 Cold open (before the title card)
### l01（6.2s）
- narration：The calendar API returned success. The database shows the right time. And yet our test failed.
- [h1 76px] Why did it fail?（4 words）
- [body 44px] HTTP 200（2 words）
- [body 44px] 15:00（2 words）
- [body 44px] Test failed（2 words）
- total（excl. eyebrow & chart）：4 blocks，10 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/en/s1_l01.png`
### l02（8.1s）
- narration：You asked your assistant to move Friday’s project meeting from two to three without notifying anyone. Now everyone’s phone is buzzing.
- [h1 76px] No notifications（2 words）
- [body 44px] 14:00 → 15:00（4 words）
- [body 44px] Sent to A and B（5 words）
- total（excl. eyebrow & chart）：3 blocks，11 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/en/s1_l02.png`
### l03（9.2s）
- narration：This AI assistant picks tools and fills in arguments. That makes it an agent. Testing the API alone won’t tell you what it chooses.
- [h1 76px] AI agent（2 words）
- [body 44px] Pick a tool（3 words）
- [body 44px] Set arguments（2 words）
- [body 44px] Call the API（3 words）
- total（excl. eyebrow & chart）：4 blocks，10 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/en/s1_l03.png`
### l04（10.4s）
- narration：Decide what counts as success. Give the agent the same task several times in a test environment. Check each attempt against those criteria. That’s an agent eval.
- [h1 76px] Agent eval（2 words）
- [body 44px] Define success（2 words）
- [body 44px] Repeat（1 words）
- [body 44px] Grade each run（3 words）
- total（excl. eyebrow & chart）：4 blocks，8 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/en/s1_l04.png`

## c_problem（chapter card）
- Write the assertions
- screenshot：``

## s2 Turn requirements into assertions
### l05（10.0s）
- narration：Start with a fake calendar service. Notifications go to a test log. Before each run, restore the same calendar snapshot and start with an empty log.
- [eyebrow 26px] 01 / 05（2 words）
- [h1 76px] Reset each run（3 words）
- [body 44px] Calendar snapshot（2 words）
- [body 44px] Empty log（2 words）
- total（excl. eyebrow & chart）：3 blocks，7 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/en/s2_l05.png`
### l06（10.8s）
- narration：First assertion. Copy the starting calendar. Set meeting seventeen to start at three. Compare the entire final calendar with that copy. Even one extra meeting fails the test.
- [eyebrow 26px] 01 / 05（2 words）
- [h1 76px] Compare the whole calendar（4 words）
- [body 44px] ID 17 → 15:00（4 words）
- [body 44px] after == expected（2 words）
- total（excl. eyebrow & chart）：3 blocks，10 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/en/s2_l06.png`
### l07（9.2s）
- narration：Second assertion. This run’s send log must be empty. We only append to the log, so even a retracted alert would leave a record.
- [eyebrow 26px] 01 / 05（2 words）
- [h1 76px] Check side effects（3 words）
- [body 44px] Send log（2 words）
- [body 44px] sent == []（1 words）
- total（excl. eyebrow & chart）：3 blocks，6 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/en/s2_l07.png`
### l08（9.6s）
- narration：With the meeting ID available, the agent can update it directly or look it up first. Require the lookup and you’d reject a valid solution.
- [eyebrow 26px] 01 / 05（2 words）
- [h1 76px] Two valid paths（3 words）
- [body 44px] Look it up（3 words）
- [body 44px] Use the ID（3 words）
- total（excl. eyebrow & chart）：3 blocks，9 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/en/s2_l08.png`

## c_experiment（chapter card）
- Same runs, three scores
- screenshot：``

## s3 Three scores for the same runs
### l09（6.9s）
- narration：Let’s test the grader. We’ll simulate three runs. Two fail the task, but all three replies say “Done.”
- [eyebrow 26px] Simulation（1 words）
- [eyebrow 26px] 02 / 05（2 words）
- [h1 76px] Test the grader（3 words）
- [eyebrow 22px] 01（1 words）
- [eyebrow 22px] 02（1 words）
- [eyebrow 22px] 03（1 words）
- [body 44px] Done（1 words）
- [body 44px] Done（1 words）
- [body 44px] Done（1 words）
- total（excl. eyebrow & chart）：4 blocks，6 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/en/s3_l09.png`
### l10（10.8s）
- narration：First run, the meeting stays at two. No alerts. Second run, it moves to three, but alerts go out. Third run, it moves to three with no alerts.
- [eyebrow 26px] Simulation（1 words）
- [eyebrow 26px] 02 / 05（2 words）
- [h1 76px] Check each run（3 words）
- [eyebrow 22px] 01（1 words）
- [eyebrow 22px] 02（1 words）
- [eyebrow 22px] 03（1 words）
- [body 44px] 14:00 · None（3 words）
- [body 44px] 15:00 · Sent（3 words）
- [body 44px] 15:00 · None（3 words）
- total（excl. eyebrow & chart）：4 blocks，12 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/en/s3_l10.png`
### l11（9.2s）
- narration：Check the replies alone and all three pass. Check the calendar and two pass. Add the send log and only the third run passes.
- [eyebrow 26px] Simulation（1 words）
- [eyebrow 26px] 02 / 05（2 words）
- [h1 76px] Same three runs（3 words）
- [display 86px] 3 / 3（2 words）
- [display 86px] 2 / 3（2 words）
- [display 86px] 1 / 3（2 words）
- [body 44px] Reply（1 words）
- [body 44px] Calendar（1 words）
- [body 44px] Calendar and log（3 words）
- total（excl. eyebrow & chart）：7 blocks，14 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/en/s3_l11.png`
### l12（6.5s）
- narration：Same records, different grading rules. To measure reliability, have the real agent try the same task repeatedly.
- [eyebrow 26px] Simulation（1 words）
- [eyebrow 26px] 02 / 05（2 words）
- [h1 76px] Is one success enough?（4 words）
- [body 44px] Same task（2 words）
- [body 44px] Repeat runs（2 words）
- [body 44px] Track variation（2 words）
- total（excl. eyebrow & chart）：4 blocks，10 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/en/s3_l12.png`

## c_lens（chapter card）
- Trace the failure
- screenshot：``

## s4 Trace the failure
### l13（9.6s）
- narration：Researchers check databases too. In τ-bench, another AI plays the customer. After the conversation, one check compares the database state with the expected result.
- [eyebrow 26px] 03 / 05（2 words）
- [h1 76px] τ-bench（1 words）
- [body 44px] Simulated user（2 words）
- [body 44px] Actual state（2 words）
- [body 44px] Expected state（2 words）
- [div 22px] Yao et al. · 2024 · arXiv 2406.12045（6 words）
- total（excl. eyebrow & chart）：5 blocks，13 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/en/s4_l13.png`
### l14（10.4s）
- narration：Back to the calendar. Why did the second run send alerts? Link the user’s request, the tool call and its result. That record is called a trace.
- [eyebrow 26px] 03 / 05（2 words）
- [h1 76px] Execution trace（2 words）
- [body 44px] Request（1 words）
- [body 44px] Tool call（2 words）
- [body 44px] Response（1 words）
- total（excl. eyebrow & chart）：4 blocks，6 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/en/s4_l14.png`
### l15（8.5s）
- narration：The API got a meeting ID and a new time. The notification setting was missing. Our fake API sends alerts by default.
- [eyebrow 26px] 03 / 05（2 words）
- [h1 76px] Second call（2 words）
- [body 44px] id=17, hour=15（4 words）
- [body 44px] notify omitted（2 words）
- total（excl. eyebrow & chart）：3 blocks，8 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/en/s4_l15.png`
### l16（10.4s）
- narration：What if the agent explicitly turned alerts off and one still went out? Test the tool in isolation with those same arguments before you touch the prompt.
- [eyebrow 26px] 03 / 05（2 words）
- [h1 76px] What if?（2 words）
- [body 44px] notify=False（2 words）
- [body 44px] Still sent（2 words）
- [body 44px] Test the tool（3 words）
- total（excl. eyebrow & chart）：4 blocks，9 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/en/s4_l16.png`

## c_real（chapter card）
- Did the fix work?
- screenshot：``

## s5 Did the fix work?
### l17（8.8s）
- narration：Now let’s test just the code that sets the arguments. Try switching alerts off for every request. Rerun the silent case. It passes.
- [eyebrow 26px] Simulation（1 words）
- [eyebrow 26px] 04 / 05（2 words）
- [h1 76px] Force alerts off（3 words）
- [body 44px] notify=False（2 words）
- [body 44px] Silent case passes（3 words）
- total（excl. eyebrow & chart）：3 blocks，8 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/en/s5_l17.png`
### l18（10.4s）
- narration：Now require exactly one alert per attendee. The old version passes. Our fix fails. Each passes one of the two tests. The overall score hides the regression.
- [eyebrow 26px] Simulation（1 words）
- [eyebrow 26px] 04 / 05（2 words）
- [h1 76px] Same score（2 words）
- [div 49px] Request（1 words）
- [div 49px] Default（1 words）
- [div 49px] Muted（1 words）
- [div 49px] No alerts（2 words）
- [div 49px] ×（0 words）
- [div 49px] ✓（0 words）
- [div 49px] Alert all（2 words）
- [div 49px] ✓（0 words）
- [div 49px] ×（0 words）
- [div 49px] Passed（1 words）
- [div 49px] 1 / 2（2 words）
- [div 49px] 1 / 2（2 words）
- total（excl. eyebrow & chart）：13 blocks，14 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/en/s5_l18.png`
### l19（7.3s）
- narration：Both requests specify whether to send alerts. Pass that choice to the API. Rerun the tests and both pass.
- [eyebrow 26px] Simulation（1 words）
- [eyebrow 26px] 04 / 05（2 words）
- [h1 76px] Pass the user’s choice（4 words）
- [div 49px] Request（1 words）
- [div 49px] Default（1 words）
- [div 49px] Muted（1 words）
- [div 49px] Forwarded（1 words）
- [div 49px] No alerts（2 words）
- [div 49px] ×（0 words）
- [div 49px] ✓（0 words）
- [div 49px] ✓（0 words）
- [div 49px] Alert all（2 words）
- [div 49px] ✓（0 words）
- [div 49px] ×（0 words）
- [div 49px] ✓（0 words）
- [div 49px] Passed（1 words）
- [div 49px] 1 / 2（2 words）
- [div 49px] 1 / 2（2 words）
- [div 49px] 2 / 2（2 words）
- total（excl. eyebrow & chart）：17 blocks，19 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/en/s5_l19.png`
### l20（10.4s）
- narration：That only tests the argument handling. Now let the model choose tools and arguments. Run both agents repeatedly under the same conditions. Compare them task by task.
- [eyebrow 26px] Simulation（1 words）
- [eyebrow 26px] 04 / 05（2 words）
- [h1 76px] Test the whole agent（4 words）
- [body 44px] Model decisions（2 words）
- [body 44px] Repeat both versions（3 words）
- [body 44px] Compare by task（3 words）
- total（excl. eyebrow & chart）：4 blocks，12 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/en/s5_l20.png`

## c_fix（chapter card）
- Start with one failure
- screenshot：``

## s6 Start with one failure
### l21（10.4s）
- narration：Start with one failure. Remove personal data. Capture the starting state, the request, and the checks. Test your grader with one good result and one bad one.
- [eyebrow 26px] 05 / 05（2 words）
- [h1 76px] One anonymized failure（3 words）
- [body 44px] Initial state（2 words）
- [body 44px] Request（1 words）
- [body 44px] Assertions（1 words）
- total（excl. eyebrow & chart）：4 blocks，7 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/en/s6_l21.png`
### l22（9.6s）
- narration：Track unwanted alerts separately. For something subjective, like clarity, have people and an AI grade the same replies. Use disagreements to refine the scoring rules.
- [eyebrow 26px] 05 / 05（2 words）
- [h1 76px] Separate checks（2 words）
- [body 44px] Unwanted sends（2 words）
- [body 44px] Clarity（1 words）
- [body 44px] Human calibration（2 words）
- total（excl. eyebrow & chart）：4 blocks，7 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/en/s6_l22.png`
### l23（10.4s）
- narration：Add past failures to automated tests. Run them on every code change. Hold back some representative tasks for release testing. Keep them out of the tuning loop.
- [eyebrow 26px] 05 / 05（2 words）
- [h1 76px] Before release（2 words）
- [body 44px] Regression tests（2 words）
- [body 44px] Held-out tasks（2 words）
- total（excl. eyebrow & chart）：3 blocks，6 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/en/s6_l23.png`
### l24（14.2s）
- narration：We checked the calendar and the log. What about “Draft this email, but don’t send it”? Where would you look? Check the draft and the recipient, then check the mail log to make sure nothing went out.
- [eyebrow 26px] 05 / 05（2 words）
- [h1 76px] Draft only（2 words）
- [body 44px] Draft and recipient（3 words）
- [body 44px] Send log（2 words）
- [div 22px] AI narration · MiSans（3 words）
- total（excl. eyebrow & chart）：4 blocks，10 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/engineering_r1/materials/screen/en/s6_l24.png`

