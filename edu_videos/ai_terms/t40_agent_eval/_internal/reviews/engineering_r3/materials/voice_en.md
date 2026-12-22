# Narration (in playback order)

Each line: id (spoken duration / pause after): exactly what the narrator says. [On screen: …] lists the most prominent on-screen text when the line ends, only so you can tell whether words like 'this' or 'on the left' point at something; the visuals are reviewed separately. Title and chapter cards are silent; they only mark scene changes.

## Cold open (before the title card)
- l01（6.2s / pause 0.4s）：The calendar API returned success. The database shows the right time. And yet our test failed.  [On screen: 「Why did it fail?」, 「API success」]
- l02（8.1s / pause 0.4s）：You asked your assistant to move Friday’s project meeting from two to three without notifying anyone. Now everyone’s phone is buzzing.  [On screen: 「No notifications」, 「14:00 → 15:00」]
- l03（9.2s / pause 0.4s）：This AI assistant picks tools and fills in arguments. That makes it an agent. Testing the API alone won’t tell you what it chooses.  [On screen: 「AI agent」, 「Pick a tool」]
- l04（15.4s）：How do we test the agent? First we agree on what counts as success. Then we give it the same task a few times in a test environment and judge each run by the same rules. That’s an agent eval.  [On screen: 「Agent eval」, 「Define success」]

> [On screen: title card (series + episode title)]

> [On screen: chapter card “Write the assertions”]

## Turn requirements into assertions
- l05（8.5s / pause 0.4s）：Let’s use a fake calendar. It only logs alerts. Before each run, restore the same calendar and start with an empty log.  [On screen: 「Reset each run」, 「Calendar snapshot」]
- l06（11.5s / pause 0.4s）：What should the calendar look like? Copy the original and move meeting seventeen to three in that copy. The agent’s final calendar must match it. Even one extra meeting fails.  [On screen: 「Compare the whole calendar」, 「ID 17 → 15:00」]
- l07（10.0s / pause 0.3s）：And did it send any alerts? This run’s send log must be empty. We only add entries, so even a retracted alert would leave a record.  [On screen: 「Check side effects」, 「Send log」]
- l08（11.9s）：The agent already has the meeting ID. It can update the meeting directly or look it up first. If we insist on that lookup, we’ll mark a perfectly good solution wrong.  [On screen: 「Two valid paths」, 「Look up first」]

> [On screen: chapter card “Same runs, three scores”]

## Three scores for the same runs
- l09（6.2s / pause 0.4s）：Can our grader tell the difference? Let’s simulate three runs where the agent always says “Done.”  [On screen: 「Test the grader」, 「Done」]
- l10（10.8s / pause 0.3s）：First run, the meeting stays at two. No alerts. Second run, it moves to three, but alerts go out. Third run, it moves to three with no alerts.  [On screen: 「Time and alerts」, 「14:00 · None」]
- l11（9.2s / pause 0.3s）：Check the replies alone and all three pass. Check the calendar and two pass. Add the send log and only the third run passes.  [On screen: 「3 / 3」, 「2 / 3」]
- l12（6.5s）：Same records, different grading rules. To measure reliability, have the real agent try the same task repeatedly.  [On screen: 「Is one success enough?」, 「Repeat the task」]

> [On screen: chapter card “Check results and trace failures”]

## Check results and trace failures
- l13（11.5s / pause 0.3s）：What do you check after each run? In a test called Tau Bench, another AI plays the customer. After the chat, one check compares the database with the expected result.  [On screen: 「τ-bench」, 「Simulated user」]
- l14（10.4s / pause 0.3s）：Back to the calendar. Why did the second run send alerts? Link the user’s request, the tool call and its result. That record is called a trace.  [On screen: 「Execution trace」, 「Request」]
- l15（8.5s / pause 0.3s）：The API got a meeting ID and a new time. The notification setting was missing. Our fake API sends alerts by default.  [On screen: 「Run 02」, 「id=17, hour=15」]
- l16（10.4s）：What if the agent explicitly turned alerts off and one still went out? Test the tool in isolation with those same arguments before you touch the prompt.  [On screen: 「What if?」, 「notify=False」]

> [On screen: chapter card “Did the fix work?”]

## Did the fix work?
- l17（11.5s / pause 0.3s）：Let’s test just the code that fills in the arguments. What if we turn alerts off for every request? Rerun the case where nobody should get an alert. It passes.  [On screen: 「Force alerts off」, 「notify=False」]
- l18（13.1s / pause 0.3s）：Now ask it to notify both attendees. The send log should show one alert each. The old version gets that right, but the new one sends nothing. They both score one out of two.  [On screen: 「Both pass 1 of 2」, 「Alerts」]
- l19（7.3s / pause 0.4s）：Both requests specify whether to send alerts. Pass that choice to the API. Rerun the tests and both pass.  [On screen: 「User choice passes both tests」, 「Alerts」]
- l20（13.8s）：So far we’ve only tested the code that fills in the arguments. Now let the model choose tools and arguments. Run both versions of the agent several times under identical conditions. Compare them task by task.  [On screen: 「Test the whole agent」, 「Let the model choose」]

> [On screen: chapter card “Start with one failure”]

## Start with one failure
- l21（13.1s / pause 0.3s）：Got a run that went wrong? Remove personal data. Write down how things started, what the user wanted and what counts as success. Can your grader tell a good result from a bad one?  [On screen: 「Anonymize one failed run」, 「Initial state」]
- l22（10.8s / pause 0.4s）：Count unwanted alerts separately. What about clarity? Have people and an AI grade the same replies. Where they disagree, see which part of the grading rules needs work.  [On screen: 「Separate checks」, 「Unwanted alerts」]
- l23（12.3s / pause 0.4s）：Turn past failures into tests that run whenever you change the code. Save a few typical tasks for the final check before you ship. Leave those out while you’re tuning the agent.  [On screen: 「When to test」, 「Every change · Regression tests」]
- l24（14.2s）：We checked the calendar and the log. What about “Draft this email, but don’t send it”? Where would you look? Check the draft and the recipient, then check the mail log to make sure nothing went out.  [On screen: 「Draft only」, 「Draft and recipient」]

