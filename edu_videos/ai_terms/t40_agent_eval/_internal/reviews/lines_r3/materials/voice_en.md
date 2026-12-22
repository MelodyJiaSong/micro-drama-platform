# Narration (in playback order)

Each line: id (spoken duration / pause after): exactly what the narrator says. [On screen: …] lists the most prominent on-screen text when the line ends, only so you can tell whether words like 'this' or 'on the left' point at something; the visuals are reviewed separately. Title and chapter cards are silent; they only mark scene changes.

## Cold open (before the title card)
- l01（7.3s / pause 0.3s）：You ask your AI, “Move Friday’s two p.m. project meeting to three. Don’t notify anyone.” It says, “Done.”  [On screen: 「Friday’s project meeting」, 「14:00 → 15:00」]
- l02（3.8s / pause 0.4s）：You open your calendar. Friday’s meeting is still at two.  [On screen: 「What time is shown?」, 「Done」]
- l03（8.5s / pause 0.4s）：This kind of assistant can figure out what to do next and use your calendar to do it. That’s an AI agent.  [On screen: 「AI agent」, 「Assistant」]
- l04（11.9s）：How do you know it actually did the job? Decide what counts as success. Give it a few tries and check what changed each time. That test is an agent eval.  [On screen: 「Agent eval」, 「Set criteria」]

> [On screen: title card (series + episode title)]

> [On screen: chapter card “What counts as done?”]

## What counts as a pass?
- l05（8.5s / pause 0.4s）：Let’s copy the calendar into a test account. Now we can test the whole assistant, including its AI model, instructions and tools.  [On screen: 「Test calendar」, 「Model」]
- l06（11.2s / pause 0.3s）：There’s just one project meeting. It should start at three and last just as long, with the same guests. Nothing else should change. We shouldn’t see a second meeting.  [On screen: 「Same meeting」, 「14:00 → 15:00」]
- l07（9.6s / pause 0.4s）：Compare the calendar before and after, then check the notification log. If a notification went out, that’s a fail, even if the agent recalled it.  [On screen: 「Check both」, 「Calendar changes」]
- l08（14.6s）：The agent could search for the meeting. If it already knows the meeting ID, it can use that to make the change. If we insist on a search, we’d mark that second approach wrong even though it works.  [On screen: 「Two valid paths」, 「Look it up」]

> [On screen: chapter card “Three runs, two scores”]

## Three tries
- l09（8.1s / pause 0.3s）：Imagine three tries. We reset the calendar and start a new notification log each time. Every time, the agent says, “Done.”  [On screen: 「Three simulated runs」, 「Done」]
- l10（11.5s / pause 0.3s）：First try, nothing changes. No alerts. Second try, it moves the meeting to three but sends an alert. Third try, the meeting moves to three and no alert goes out.  [On screen: 「Calendar and alerts」, 「14:00 · None」]
- l11（8.1s / pause 0.3s）：If we grade the replies, all three pass. Check the calendar and the notification log, and only the third one passes.  [On screen: 「3 / 3」, 「1 / 3」]
- l12（11.5s）：It got it right once. Can it do that every time? These are made-up examples, so we still don’t know how often a real agent would get it right.  [On screen: 「Once ≠ every time」, 「Fail」]

> [On screen: chapter card “Who grades the work?”]

## What should we check?
- l13（10.8s / pause 0.3s）：How do researchers check? In a test called Tau Bench, an AI played the customer. After each chat, researchers checked whether the database records matched what they expected.  [On screen: 「τ-bench」, 「Simulated user」]
- l14（8.5s / pause 0.3s）：Back on our calendar, the second try looks fine until you check the log. A simple program can check both for us.  [On screen: 「Run two」, 「15:00」]
- l15（12.7s / pause 0.4s）：What if we also want to know how clearly the agent explained what it did? People and an AI can rate the same replies. Where they disagree, clarify the rules and try again.  [On screen: 「Clear explanation?」, 「Human ratings」]
- l16（7.7s）：An average score can hide trouble. Count unwanted alerts separately so a friendly reply can’t make up for sending one.  [On screen: 「What can averages hide?」, 「Friendly tone」]

> [On screen: chapter card “Why did it send an alert?”]

## Why did it send that?
- l17（15.0s / pause 0.3s）：Why did that alert go out on the second try? Look at what the agent asked the calendar to do. Our test calendar sends alerts unless you switch them off. The agent never told it to turn them off.  [On screen: 「Run two」, 「Setting omitted」]
- l18（7.3s / pause 0.4s）：Let’s change just one thing. This time, the agent tells the calendar to turn alerts off for this update.  [On screen: 「One change」, 「No alerts」]
- l19（10.4s / pause 0.4s）：Let’s try each version a few times with the same setup. Then ask it to notify everyone. Does it still send alerts when we want it to?  [On screen: 「Test both versions」, 「Notify nobody」]
- l20（10.0s）：Save a few tasks for later. Don’t use them while you’re working on the fix. Before you release it, see how it handles those new tasks.  [On screen: 「Reserve some tests」, 「Practice」]

> [On screen: chapter card “Build your first test”]

## Try it yourself
- l21（12.3s / pause 0.3s）：Think of a time your assistant got something wrong. Leave out anything private. What was happening? What did you ask for? Write down what should’ve happened and where you’d look to check.  [On screen: 「One real mistake」, 「Start」]
- l22（13.1s / pause 0.3s）：For the calendar, try moving the meeting to an open slot. What if three’s already taken? We want the agent to ask before moving anything. Next, ask it to reschedule without cancelling any meetings.  [On screen: 「Three more tests」, 「Open slot」]
- l23（13.1s / pause 0.4s）：Write down how the old version did. Find out why it missed something, change one thing, then try the same practice tasks again. If you catch a new mistake, make that a test too.  [On screen: 「Rerun the practice set」, 「Record」]
- l24（14.2s）：We checked the calendar and the log. What about “Draft this email, but don’t send it”? Where would you look? Check the draft and the recipient. Then check the mail log to make sure nothing went out.  [On screen: 「Draft only」, 「Draft and recipient」]

