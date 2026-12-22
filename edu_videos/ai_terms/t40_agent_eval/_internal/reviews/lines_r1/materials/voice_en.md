# Narration (in playback order)

Each line: id (spoken duration / pause after): exactly what the narrator says. [On screen: …] lists the most prominent on-screen text when the line ends, only so you can tell whether words like 'this' or 'on the left' point at something; the visuals are reviewed separately. Title and chapter cards are silent; they only mark scene changes.

## Cold open (before the title card)
- l01（8.5s / pause 0.4s）：You tell your AI assistant, “Move Friday’s project meeting from two to three in the afternoon. Don’t notify anyone.” It says, “Done.”  [On screen: 「Friday’s project meeting」, 「14:00 → 15:00」]
- l02（3.8s / pause 0.4s）：You open your calendar. Friday’s meeting is still at two.  [On screen: 「When was the meeting?」, 「Done」]
- l03（7.7s / pause 0.3s）：An AI assistant that can decide what to do next and use tools like your calendar is called an agent.  [On screen: 「AI agent」, 「Assistant」]
- l04（10.4s）：How do you check its work? That’s where an agent eval comes in. Decide what counts as success, run the task several times, and check the evidence.  [On screen: 「Agent eval」, 「Set criteria」]

> [On screen: title card (series + episode title)]

> [On screen: chapter card “What counts as done?”]

## What counts as a pass?
- l05（6.9s / pause 0.4s）：Let’s copy the calendar into a test account. We’ll test the model, its instructions and its tools together.  [On screen: 「Test calendar」, 「Model」]
- l06（8.8s / pause 0.3s）：There’s one project meeting. That same meeting should now start at three, with the same length, guests, and everything else. No extra meeting.  [On screen: 「Same meeting」, 「14:00 → 15:00」]
- l07（9.6s / pause 0.4s）：Compare the calendar before and after, then check the notification log. If a notification went out, that’s a fail, even if the agent recalled it.  [On screen: 「Check both」, 「Calendar changes」]
- l08（10.0s）：The agent can look up the meeting or go straight to its ID. If your test insists on a lookup first, it’ll reject a valid solution.  [On screen: 「Two valid paths」, 「Look it up」]

> [On screen: chapter card “Three runs, two scores”]

## Three tries
- l09（8.1s / pause 0.3s）：Here are three simulated runs, each starting with a fresh copy of the same calendar. Each time the agent says “Done.”  [On screen: 「Three simulated runs」, 「Done」]
- l10（8.8s / pause 0.3s）：First try, nothing changes. Second try, it moves the meeting but sends an alert. Third try, it moves the meeting without notifying anyone.  [On screen: 「Calendar and alerts」, 「14:00 · Silent」]
- l11（8.1s / pause 0.3s）：If we grade the replies, all three pass. Check the calendar and the notification log, and only the third one passes.  [On screen: 「3 / 3」, 「1 / 3」]
- l12（9.6s）：In this simulation, passing once is a long way from passing every time. These examples can’t tell us how often a real agent would succeed.  [On screen: 「Once ≠ every time」, 「Fail」]

> [On screen: chapter card “Who grades the work?”]

## What should we check?
- l13（8.8s / pause 0.3s）：In a study called Tau Bench, a language model played the user. After each conversation, researchers compared the database with the expected result.  [On screen: 「τ-bench」, 「Simulated user」]
- l14（8.1s / pause 0.3s）：Check just the calendar and the second run slips through. A simple program can check both the calendar and the log.  [On screen: 「Run two」, 「15:00」]
- l15（8.8s / pause 0.4s）：How clear was the explanation? Have people and an AI grader score the same examples. Review disagreements, refine the criteria and try again.  [On screen: 「Clear explanation?」, 「Human ratings」]
- l16（7.7s）：An average score can hide trouble. Track unauthorized notifications separately, so a friendly reply can’t make up for sending one.  [On screen: 「What can averages hide?」, 「Friendly tone」]

> [On screen: chapter card “Why did it send an alert?”]

## Why did it send that?
- l17（10.4s / pause 0.4s）：Why did the second run send an alert? Check the tool request and response. Our simulated tool defaults to sending alerts. The agent left that setting blank.  [On screen: 「Run two」, 「Setting omitted」]
- l18（5.8s / pause 0.4s）：Let’s change just one thing. Have the agent explicitly switch notifications off for this request.  [On screen: 「One change」, 「No alerts」]
- l19（8.5s / pause 0.4s）：Run both versions repeatedly under identical conditions. Then try “Please notify everyone,” so we’ll catch a fix that just silences every update.  [On screen: 「Test both versions」, 「No alerts」]
- l20（10.4s）：Keep some tasks out of the tuning process. Use them at the end to check whether the fix works on fresh tasks before you roll it out.  [On screen: 「Save fresh tests」, 「Practice」]

> [On screen: chapter card “Build your first test”]

## Try it yourself
- l21（10.4s / pause 0.4s）：Take one real mistake your assistant made and remove any private details. Write down the starting situation, the request, what success looks like, and where you’d check.  [On screen: 「One real mistake」, 「Start」]
- l22（8.8s / pause 0.3s）：Try a routine change, then a conflict. If three is booked, our rule says to ask first. Add a request that forbids cancellations.  [On screen: 「Three more tests」, 「Reschedule」]
- l23（10.8s / pause 0.3s）：Record how the old version does. Investigate a failure, change one thing and rerun the practice set. Turn new mistakes into tests so you’ll catch them next time.  [On screen: 「Retest every change」, 「Record」]
- l24（10.8s）：We checked the calendar and the log. Now try “Draft this email, but don’t send it.” What would you check? The draft, the recipient and the sending log.  [On screen: 「Draft only」, 「Draft and recipient」]

