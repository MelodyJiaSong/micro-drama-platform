# On-screen text (screen by screen)

For each narration line, the text blocks visible just before it ends: `[level size px]` text (word count). Levels: eyebrow label, display big number, h1 title, h2 subtitle, body, caption, chart text. Screenshots are 1920×1080 at that moment (narration subtitles are burned in at the bottom of the final cut, not shown here).

## s1 Cold open (before the title card)
### l01（8.5s）
- narration：You tell your AI assistant, “Move Friday’s project meeting from two to three in the afternoon. Don’t notify anyone.” It says, “Done.”
- [eyebrow 26px] 01 / 06（2 words）
- [h1 76px] Friday’s project meeting（3 words）
- [body 44px] 14:00 → 15:00（4 words）
- [body 44px] No alerts（2 words）
- [body 44px] Done（1 words）
- total（excl. eyebrow & chart）：4 blocks，10 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/en/s1_l01.png`
### l02（3.8s）
- narration：You open your calendar. Friday’s meeting is still at two.
- [eyebrow 26px] 01 / 06（2 words）
- [h1 76px] When was the meeting?（4 words）
- [body 44px] Done（1 words）
- [body 44px] 14:00（2 words）
- total（excl. eyebrow & chart）：3 blocks，7 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/en/s1_l02.png`
### l03（7.7s）
- narration：An AI assistant that can decide what to do next and use tools like your calendar is called an agent.
- [eyebrow 26px] 01 / 06（2 words）
- [h1 76px] AI agent（2 words）
- [body 44px] Assistant（1 words）
- [body 44px] Calendar tool（2 words）
- total（excl. eyebrow & chart）：3 blocks，5 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/en/s1_l03.png`
### l04（10.4s）
- narration：How do you check its work? That’s where an agent eval comes in. Decide what counts as success, run the task several times, and check the evidence.
- [eyebrow 26px] 01 / 06（2 words）
- [h1 76px] Agent eval（2 words）
- [body 44px] Set criteria（2 words）
- [body 44px] Repeat（1 words）
- [body 44px] Check evidence（2 words）
- total（excl. eyebrow & chart）：4 blocks，7 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/en/s1_l04.png`

## c_problem（chapter card）
- What counts as done?
- screenshot：``

## s2 What counts as a pass?
### l05（6.9s）
- narration：Let’s copy the calendar into a test account. We’ll test the model, its instructions and its tools together.
- [eyebrow 26px] 02 / 06（2 words）
- [h1 76px] Test calendar（2 words）
- [body 44px] Model（1 words）
- [body 44px] Instructions（1 words）
- [body 44px] Tools（1 words）
- total（excl. eyebrow & chart）：4 blocks，5 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/en/s2_l05.png`
### l06（8.8s）
- narration：There’s one project meeting. That same meeting should now start at three, with the same length, guests, and everything else. No extra meeting.
- [eyebrow 26px] 02 / 06（2 words）
- [h1 76px] Same meeting（2 words）
- [body 44px] 14:00 → 15:00（4 words）
- [body 44px] No other changes（3 words）
- total（excl. eyebrow & chart）：3 blocks，9 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/en/s2_l06.png`
### l07（9.6s）
- narration：Compare the calendar before and after, then check the notification log. If a notification went out, that’s a fail, even if the agent recalled it.
- [eyebrow 26px] 02 / 06（2 words）
- [h1 76px] Check both（2 words）
- [body 44px] Calendar changes（2 words）
- [body 44px] Notification log（2 words）
- total（excl. eyebrow & chart）：3 blocks，6 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/en/s2_l07.png`
### l08（10.0s）
- narration：The agent can look up the meeting or go straight to its ID. If your test insists on a lookup first, it’ll reject a valid solution.
- [eyebrow 26px] 02 / 06（2 words）
- [h1 76px] Two valid paths（3 words）
- [body 44px] Look it up（3 words）
- [body 44px] Use the ID（3 words）
- total（excl. eyebrow & chart）：3 blocks，9 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/en/s2_l08.png`

## c_experiment（chapter card）
- Three runs, two scores
- screenshot：``

## s3 Three tries
### l09（8.1s）
- narration：Here are three simulated runs, each starting with a fresh copy of the same calendar. Each time the agent says “Done.”
- [eyebrow 26px] Simulation（1 words）
- [eyebrow 26px] 03 / 06（2 words）
- [h1 76px] Three simulated runs（3 words）
- [eyebrow 22px] 01（1 words）
- [eyebrow 22px] 02（1 words）
- [eyebrow 22px] 03（1 words）
- [body 44px] Done（1 words）
- [body 44px] Done（1 words）
- [body 44px] Done（1 words）
- total（excl. eyebrow & chart）：4 blocks，6 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/en/s3_l09.png`
### l10（8.8s）
- narration：First try, nothing changes. Second try, it moves the meeting but sends an alert. Third try, it moves the meeting without notifying anyone.
- [eyebrow 26px] Simulation（1 words）
- [eyebrow 26px] 03 / 06（2 words）
- [h1 76px] Calendar and alerts（3 words）
- [eyebrow 22px] 01（1 words）
- [eyebrow 22px] 02（1 words）
- [eyebrow 22px] 03（1 words）
- [body 44px] 14:00 · Silent（3 words）
- [body 44px] 15:00 · Sent（3 words）
- [body 44px] 15:00 · Silent（3 words）
- total（excl. eyebrow & chart）：4 blocks，12 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/en/s3_l10.png`
### l11（8.1s）
- narration：If we grade the replies, all three pass. Check the calendar and the notification log, and only the third one passes.
- [eyebrow 26px] Simulation（1 words）
- [eyebrow 26px] 03 / 06（2 words）
- [h1 76px] How many passed?（3 words）
- [display 86px] 3 / 3（2 words）
- [display 86px] 1 / 3（2 words）
- [body 44px] Replies only（2 words）
- [body 44px] Check evidence（2 words）
- total（excl. eyebrow & chart）：5 blocks，11 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/en/s3_l11.png`
### l12（9.6s）
- narration：In this simulation, passing once is a long way from passing every time. These examples can’t tell us how often a real agent would succeed.
- [eyebrow 26px] Simulation（1 words）
- [eyebrow 26px] 03 / 06（2 words）
- [h1 76px] Once ≠ every time（3 words）
- [eyebrow 22px] 01（1 words）
- [eyebrow 22px] 02（1 words）
- [eyebrow 22px] 03（1 words）
- [body 44px] Fail（1 words）
- [body 44px] Fail（1 words）
- [body 44px] Pass（1 words）
- total（excl. eyebrow & chart）：4 blocks，6 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/en/s3_l12.png`

## c_lens（chapter card）
- Who grades the work?
- screenshot：``

## s4 What should we check?
### l13（8.8s）
- narration：In a study called τ-bench, a language model played the user. After each conversation, researchers compared the database with the expected result.
- [eyebrow 26px] 04 / 06（2 words）
- [h1 76px] τ-bench（1 words）
- [body 44px] Simulated user（2 words）
- [body 44px] Final state（2 words）
- [body 44px] Goal state（2 words）
- [div 22px] Yao et al. · 2024 · arXiv 2406.12045（6 words）
- total（excl. eyebrow & chart）：5 blocks，13 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/en/s4_l13.png`
### l14（8.1s）
- narration：Check just the calendar and the second run slips through. A simple program can check both the calendar and the log.
- [eyebrow 26px] 04 / 06（2 words）
- [h1 76px] Run two（2 words）
- [body 44px] 15:00（2 words）
- [body 44px] Alert sent（2 words）
- total（excl. eyebrow & chart）：3 blocks，6 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/en/s4_l14.png`
### l15（8.8s）
- narration：How clear was the explanation? Have people and an AI grader score the same examples. Review disagreements, refine the criteria and try again.
- [eyebrow 26px] 04 / 06（2 words）
- [h1 76px] Clear explanation?（2 words）
- [body 44px] Human ratings（2 words）
- [body 44px] AI ratings（2 words）
- [body 44px] Review differences（2 words）
- total（excl. eyebrow & chart）：4 blocks，8 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/en/s4_l15.png`
### l16（7.7s）
- narration：An average score can hide trouble. Track unauthorized notifications separately, so a friendly reply can’t make up for sending one.
- [eyebrow 26px] 04 / 06（2 words）
- [h1 76px] What can averages hide?（4 words）
- [body 44px] Friendly tone（2 words）
- [body 44px] Unauthorized alert（2 words）
- total（excl. eyebrow & chart）：3 blocks，8 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/en/s4_l16.png`

## c_real（chapter card）
- Why did it send an alert?
- screenshot：``

## s5 Why did it send that?
### l17（10.4s）
- narration：Why did the second run send an alert? Check the tool request and response. Our simulated tool defaults to sending alerts. The agent left that setting blank.
- [eyebrow 26px] 05 / 06（2 words）
- [h1 76px] Run two（2 words）
- [body 44px] Setting omitted（2 words）
- [body 44px] On by default（3 words）
- [body 44px] Sent（1 words）
- total（excl. eyebrow & chart）：4 blocks，8 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/en/s5_l17.png`
### l18（5.8s）
- narration：Let’s change just one thing. Have the agent explicitly switch notifications off for this request.
- [eyebrow 26px] 05 / 06（2 words）
- [h1 76px] One change（2 words）
- [body 44px] No alerts（2 words）
- [body 44px] Explicitly off（2 words）
- total（excl. eyebrow & chart）：3 blocks，6 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/en/s5_l18.png`
### l19（8.5s）
- narration：Run both versions repeatedly under identical conditions. Then try “Please notify everyone,” so we’ll catch a fix that just silences every update.
- [eyebrow 26px] 05 / 06（2 words）
- [h1 76px] Test both versions（3 words）
- [body 44px] No alerts（2 words）
- [body 44px] Notify everyone（2 words）
- total（excl. eyebrow & chart）：3 blocks，7 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/en/s5_l19.png`
### l20（10.4s）
- narration：Keep some tasks out of the tuning process. Use them at the end to check whether the fix works on fresh tasks before you roll it out.
- [eyebrow 26px] 05 / 06（2 words）
- [h1 76px] Save fresh tests（3 words）
- [body 44px] Practice（1 words）
- [body 44px] Final check（2 words）
- total（excl. eyebrow & chart）：3 blocks，6 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/en/s5_l20.png`

## c_fix（chapter card）
- Build your first test
- screenshot：``

## s6 Try it yourself
### l21（10.4s）
- narration：Take one real mistake your assistant made and remove any private details. Write down the starting situation, the request, what success looks like, and where you’d check.
- [eyebrow 26px] 06 / 06（2 words）
- [h1 76px] One real mistake（3 words）
- [body 44px] Start（1 words）
- [body 44px] Request（1 words）
- [body 44px] Success（1 words）
- [body 44px] Evidence（1 words）
- total（excl. eyebrow & chart）：5 blocks，7 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/en/s6_l21.png`
### l22（8.8s）
- narration：Try a routine change, then a conflict. If three is booked, our rule says to ask first. Add a request that forbids cancellations.
- [eyebrow 26px] 06 / 06（2 words）
- [h1 76px] Three more tests（3 words）
- [body 44px] Reschedule（1 words）
- [body 44px] Conflict（1 words）
- [body 44px] No cancellations（2 words）
- total（excl. eyebrow & chart）：4 blocks，7 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/en/s6_l22.png`
### l23（10.8s）
- narration：Record how the old version does. Investigate a failure, change one thing and rerun the practice set. Turn new mistakes into tests so you’ll catch them next time.
- [eyebrow 26px] 06 / 06（2 words）
- [h1 76px] Retest every change（3 words）
- [body 44px] Record（1 words）
- [body 44px] Inspect（1 words）
- [body 44px] Fix（1 words）
- [body 44px] Retest（1 words）
- [body 44px] Add tests（2 words）
- total（excl. eyebrow & chart）：6 blocks，9 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/en/s6_l23.png`
### l24（10.8s）
- narration：We checked the calendar and the log. Now try “Draft this email, but don’t send it.” What would you check? The draft, the recipient and the sending log.
- [eyebrow 26px] 06 / 06（2 words）
- [h1 76px] Draft only（2 words）
- [body 44px] Draft and recipient（3 words）
- [body 44px] Sending log（2 words）
- [div 22px] AI narration · MiSans（3 words）
- total（excl. eyebrow & chart）：4 blocks，10 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r1/materials/screen/en/s6_l24.png`

