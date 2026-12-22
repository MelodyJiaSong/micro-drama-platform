# On-screen text (screen by screen)

For each narration line, the text blocks visible just before it ends: `[level size px]` text (word count). Levels: eyebrow label, display big number, h1 title, h2 subtitle, body, caption, chart text. Screenshots are 1920×1080 at that moment (narration subtitles are burned in at the bottom of the final cut, not shown here).

## s1 Cold open (before the title card)
### l01（7.3s）
- narration：You ask your AI, “Move Friday’s two p.m. project meeting to three. Don’t notify anyone.” It says, “Done.”
- [eyebrow 26px] 01 / 06（2 words）
- [h1 76px] Friday’s project meeting（3 words）
- [body 44px] 14:00 → 15:00（4 words）
- [body 44px] No alerts（2 words）
- [body 44px] Done（1 words）
- total（excl. eyebrow & chart）：4 blocks，10 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r2/materials/screen/en/s1_l01.png`
### l02（3.8s）
- narration：You open your calendar. Friday’s meeting is still at two.
- [eyebrow 26px] 01 / 06（2 words）
- [h1 76px] What time is shown?（4 words）
- [body 44px] Done（1 words）
- [body 44px] 14:00（2 words）
- total（excl. eyebrow & chart）：3 blocks，7 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r2/materials/screen/en/s1_l02.png`
### l03（8.5s）
- narration：This kind of assistant can figure out what to do next and use your calendar to do it. That’s an AI agent.
- [eyebrow 26px] 01 / 06（2 words）
- [h1 76px] AI agent（2 words）
- [body 44px] Assistant（1 words）
- [body 44px] Calendar tool（2 words）
- total（excl. eyebrow & chart）：3 blocks，5 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r2/materials/screen/en/s1_l03.png`
### l04（11.9s）
- narration：How do you know it actually did the job? Decide what counts as success. Give it a few tries and check what changed each time. That test is an agent eval.
- [eyebrow 26px] 01 / 06（2 words）
- [h1 76px] Agent eval（2 words）
- [body 44px] Set criteria（2 words）
- [body 44px] Repeat（1 words）
- [body 44px] Evidence（1 words）
- total（excl. eyebrow & chart）：4 blocks，6 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r2/materials/screen/en/s1_l04.png`

## c_problem（chapter card）
- What counts as done?
- screenshot：``

## s2 What counts as a pass?
### l05（8.5s）
- narration：Let’s copy the calendar into a test account. Now we can test the whole assistant, including its AI model, instructions and tools.
- [eyebrow 26px] 02 / 06（2 words）
- [h1 76px] Test calendar（2 words）
- [body 44px] Model（1 words）
- [body 44px] Instructions（1 words）
- [body 44px] Tools（1 words）
- total（excl. eyebrow & chart）：4 blocks，5 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r2/materials/screen/en/s2_l05.png`
### l06（11.2s）
- narration：There’s just one project meeting. It should start at three and last just as long, with the same guests. Nothing else should change. We shouldn’t see a second meeting.
- [eyebrow 26px] 02 / 06（2 words）
- [h1 76px] Same meeting（2 words）
- [body 44px] 14:00 → 15:00（4 words）
- [body 44px] No other changes（3 words）
- total（excl. eyebrow & chart）：3 blocks，9 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r2/materials/screen/en/s2_l06.png`
### l07（9.6s）
- narration：Compare the calendar before and after, then check the notification log. If a notification went out, that’s a fail, even if the agent recalled it.
- [eyebrow 26px] 02 / 06（2 words）
- [h1 76px] Check both（2 words）
- [body 44px] Calendar changes（2 words）
- [body 44px] Notification log（2 words）
- total（excl. eyebrow & chart）：3 blocks，6 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r2/materials/screen/en/s2_l07.png`
### l08（12.3s）
- narration：The agent could search for the meeting. If it already knows the meeting ID, it can use that to make the change. Require a search and you’d fail a perfectly good solution.
- [eyebrow 26px] 02 / 06（2 words）
- [h1 76px] Two valid paths（3 words）
- [body 44px] Look it up（3 words）
- [body 44px] Use the ID（3 words）
- total（excl. eyebrow & chart）：3 blocks，9 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r2/materials/screen/en/s2_l08.png`

## c_experiment（chapter card）
- Three runs, two scores
- screenshot：``

## s3 Three tries
### l09（8.1s）
- narration：Imagine three tries. We reset the calendar and start a new notification log each time. Every time, the agent says, “Done.”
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
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r2/materials/screen/en/s3_l09.png`
### l10（10.8s）
- narration：First try, nothing changes. No alerts. Second try, it moves the meeting to three but sends an alert. Third try, it moves it to three without sending anything.
- [eyebrow 26px] Simulation（1 words）
- [eyebrow 26px] 03 / 06（2 words）
- [h1 76px] Calendar and alerts（3 words）
- [eyebrow 22px] 01（1 words）
- [eyebrow 22px] 02（1 words）
- [eyebrow 22px] 03（1 words）
- [body 44px] 14:00 · None（3 words）
- [body 44px] 15:00 · Sent（3 words）
- [body 44px] 15:00 · None（3 words）
- total（excl. eyebrow & chart）：4 blocks，12 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r2/materials/screen/en/s3_l10.png`
### l11（8.1s）
- narration：If we grade the replies, all three pass. Check the calendar and the notification log, and only the third one passes.
- [eyebrow 26px] Simulation（1 words）
- [eyebrow 26px] 03 / 06（2 words）
- [h1 76px] How many passed?（3 words）
- [display 86px] 3 / 3（2 words）
- [display 86px] 1 / 3（2 words）
- [body 44px] Replies（1 words）
- [body 44px] Evidence（1 words）
- total（excl. eyebrow & chart）：5 blocks，9 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r2/materials/screen/en/s3_l11.png`
### l12（11.5s）
- narration：It got it right once. Can it do that every time? These are made-up examples, so we still don’t know how often a real agent would get it right.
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
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r2/materials/screen/en/s3_l12.png`

## c_lens（chapter card）
- Who grades the work?
- screenshot：``

## s4 What should we check?
### l13（10.8s）
- narration：How do researchers check? In a test called τ-bench, an AI played the customer. After each chat, researchers checked whether the database records matched what they expected.
- [eyebrow 26px] 04 / 06（2 words）
- [h1 76px] τ-bench（1 words）
- [body 44px] Simulated user（2 words）
- [body 44px] Actual result（2 words）
- [body 44px] Expected result（2 words）
- [div 22px] Yao et al. · 2024 · arXiv 2406.12045（6 words）
- total（excl. eyebrow & chart）：5 blocks，13 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r2/materials/screen/en/s4_l13.png`
### l14（8.5s）
- narration：Back on our calendar, the second try looks fine until you check the log. A simple program can check both for us.
- [eyebrow 26px] 04 / 06（2 words）
- [h1 76px] Run two（2 words）
- [body 44px] 15:00（2 words）
- [body 44px] Alert sent（2 words）
- total（excl. eyebrow & chart）：3 blocks，6 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r2/materials/screen/en/s4_l14.png`
### l15（12.7s）
- narration：What if we also want to know how clearly the agent explained what it did? People and an AI can rate the same replies. Where they disagree, clarify the rules and try again.
- [eyebrow 26px] 04 / 06（2 words）
- [h1 76px] Clear explanation?（2 words）
- [body 44px] Human ratings（2 words）
- [body 44px] AI ratings（2 words）
- [body 44px] Review differences（2 words）
- total（excl. eyebrow & chart）：4 blocks，8 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r2/materials/screen/en/s4_l15.png`
### l16（7.7s）
- narration：An average score can hide trouble. Track unauthorized notifications separately, so a friendly reply can’t make up for sending one.
- [eyebrow 26px] 04 / 06（2 words）
- [h1 76px] What can averages hide?（4 words）
- [body 44px] Friendly tone（2 words）
- [body 44px] Unauthorized alert（2 words）
- total（excl. eyebrow & chart）：3 blocks，8 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r2/materials/screen/en/s4_l16.png`

## c_real（chapter card）
- Why did it send an alert?
- screenshot：``

## s5 Why did it send that?
### l17（9.6s）
- narration：Why did it send that alert? Look at the record. Our test calendar sends alerts unless you switch them off. The agent skipped that setting.
- [eyebrow 26px] 05 / 06（2 words）
- [h1 76px] Run two（2 words）
- [body 44px] Setting omitted（2 words）
- [body 44px] On by default（3 words）
- [body 44px] Sent（1 words）
- total（excl. eyebrow & chart）：4 blocks，8 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r2/materials/screen/en/s5_l17.png`
### l18（7.3s）
- narration：Let’s change just one thing. This time, the agent tells the calendar to turn alerts off for this update.
- [eyebrow 26px] 05 / 06（2 words）
- [h1 76px] One change（2 words）
- [body 44px] No alerts（2 words）
- [body 44px] Switch off（2 words）
- total（excl. eyebrow & chart）：3 blocks，6 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r2/materials/screen/en/s5_l18.png`
### l19（10.4s）
- narration：Let’s try each version a few times with the same setup. Then ask it to notify everyone. Does it still send alerts when we want it to?
- [eyebrow 26px] 05 / 06（2 words）
- [h1 76px] Test both versions（3 words）
- [body 44px] Notify nobody（2 words）
- [body 44px] Notify everyone（2 words）
- total（excl. eyebrow & chart）：3 blocks，7 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r2/materials/screen/en/s5_l19.png`
### l20（10.0s）
- narration：Save a few tasks for later. Don’t use them while you’re working on the fix. Before you release it, see how it handles those new tasks.
- [eyebrow 26px] 05 / 06（2 words）
- [h1 76px] Reserve some tests（3 words）
- [body 44px] Practice（1 words）
- [body 44px] Final check（2 words）
- total（excl. eyebrow & chart）：3 blocks，6 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r2/materials/screen/en/s5_l20.png`

## c_fix（chapter card）
- Build your first test
- screenshot：``

## s6 Try it yourself
### l21（12.3s）
- narration：Think of a time your assistant got something wrong. Leave out anything private. What was happening? What did you ask for? Write down what should’ve happened and where you’d look to check.
- [eyebrow 26px] 06 / 06（2 words）
- [h1 76px] One real mistake（3 words）
- [body 44px] Start（1 words）
- [body 44px] Request（1 words）
- [body 44px] Success（1 words）
- [body 44px] Evidence（1 words）
- total（excl. eyebrow & chart）：5 blocks，7 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r2/materials/screen/en/s6_l21.png`
### l22（10.4s）
- narration：Try an open slot. What if three’s already taken? We want the agent to ask before moving anything. Next, ask it to reschedule without cancelling any meetings.
- [eyebrow 26px] 06 / 06（2 words）
- [h1 76px] Three more tests（3 words）
- [body 44px] Open slot（2 words）
- [body 44px] Conflict（1 words）
- [body 44px] No cancellations（2 words）
- total（excl. eyebrow & chart）：4 blocks，8 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r2/materials/screen/en/s6_l22.png`
### l23（13.1s）
- narration：Write down how the old version did. Find out why it missed something, change one thing, then try the same practice tasks again. If you catch a new mistake, make that a test too.
- [eyebrow 26px] 06 / 06（2 words）
- [h1 76px] Rerun the practice set（4 words）
- [body 44px] Record（1 words）
- [body 44px] Inspect（1 words）
- [body 44px] Fix（1 words）
- [body 44px] Retest（1 words）
- [body 44px] Add tests（2 words）
- total（excl. eyebrow & chart）：6 blocks，10 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r2/materials/screen/en/s6_l23.png`
### l24（14.2s）
- narration：We checked the calendar and the log. What about “Draft this email, but don’t send it”? Where would you look? Check the draft and the recipient. Then check the mail log to make sure nothing went out.
- [eyebrow 26px] 06 / 06（2 words）
- [h1 76px] Draft only（2 words）
- [body 44px] Draft and recipient（3 words）
- [body 44px] Mail log（2 words）
- [div 22px] AI narration · MiSans（3 words）
- total（excl. eyebrow & chart）：4 blocks，10 words
- screenshot：`edu_videos/ai_terms/t40_agent_eval/_internal/reviews/lines_r2/materials/screen/en/s6_l24.png`

