# Narration (in playback order)

Each line: id (spoken duration / pause after): exactly what the narrator says. [On screen: …] lists the most prominent on-screen text when the line ends, only so you can tell whether words like 'this' or 'on the left' point at something; the visuals are reviewed separately. Title and chapter cards are silent; they only mark scene changes.

## Cold open (before the title card)
- l01（6.2s / pause 0.4s）：The calendar API returned success. The database shows the right time. And yet our test failed.  [On screen: 「Why did it fail?」, 「HTTP 200」]
- l02（8.1s / pause 0.4s）：You asked your assistant to move Friday’s project meeting from two to three without notifying anyone. Now everyone’s phone is buzzing.  [On screen: 「No notifications」, 「14:00 → 15:00」]
- l03（9.2s / pause 0.4s）：This AI assistant picks tools and fills in arguments. That makes it an agent. Testing the API alone won’t tell you what it chooses.  [On screen: 「AI agent」, 「Pick a tool」]
- l04（10.4s）：Decide what counts as success. Give the agent the same task several times in a test environment. Check each attempt against those criteria. That’s an agent eval.  [On screen: 「Agent eval」, 「Define success」]

> [On screen: title card (series + episode title)]

> [On screen: chapter card “Write the assertions”]

## Turn requirements into assertions
- l05（10.0s / pause 0.3s）：Start with a fake calendar service. Notifications go to a test log. Before each run, restore the same calendar snapshot and start with an empty log.  [On screen: 「Reset each run」, 「Calendar snapshot」]
- l06（10.8s / pause 0.3s）：First assertion. Copy the starting calendar. Set meeting seventeen to start at three. Compare the entire final calendar with that copy. Even one extra meeting fails the test.  [On screen: 「Compare the whole calendar」, 「ID 17 → 15:00」]
- l07（9.2s / pause 0.3s）：Second assertion. This run’s send log must be empty. We only append to the log, so even a retracted alert would leave a record.  [On screen: 「Check side effects」, 「Send log」]
- l08（9.6s）：With the meeting ID available, the agent can update it directly or look it up first. Require the lookup and you’d reject a valid solution.  [On screen: 「Two valid paths」, 「Look it up」]

> [On screen: chapter card “Same runs, three scores”]

## Three scores for the same runs
- l09（6.9s / pause 0.4s）：Let’s test the grader. We’ll simulate three runs. Two fail the task, but all three replies say “Done.”  [On screen: 「Test the grader」, 「Done」]
- l10（10.8s / pause 0.4s）：First run, the meeting stays at two. No alerts. Second run, it moves to three, but alerts go out. Third run, it moves to three with no alerts.  [On screen: 「Check each run」, 「14:00 · None」]
- l11（9.2s / pause 0.4s）：Check the replies alone and all three pass. Check the calendar and two pass. Add the send log and only the third run passes.  [On screen: 「3 / 3」, 「2 / 3」]
- l12（6.5s）：Same records, different grading rules. To measure reliability, have the real agent try the same task repeatedly.  [On screen: 「Is one success enough?」, 「Same task」]

> [On screen: chapter card “Trace the failure”]

## Trace the failure
- l13（9.6s / pause 0.3s）：Researchers check databases too. In Tau Bench, another AI plays the customer. After the conversation, one check compares the database state with the expected result.  [On screen: 「τ-bench」, 「Simulated user」]
- l14（10.4s / pause 0.4s）：Back to the calendar. Why did the second run send alerts? Link the user’s request, the tool call and its result. That record is called a trace.  [On screen: 「Execution trace」, 「Request」]
- l15（8.5s / pause 0.4s）：The API got a meeting ID and a new time. The notification setting was missing. Our fake API sends alerts by default.  [On screen: 「Second call」, 「id=17, hour=15」]
- l16（10.4s）：What if the agent explicitly turned alerts off and one still went out? Test the tool in isolation with those same arguments before you touch the prompt.  [On screen: 「What if?」, 「notify=False」]

> [On screen: chapter card “Did the fix work?”]

## Did the fix work?
- l17（8.8s / pause 0.3s）：Now let’s test just the code that sets the arguments. Try switching alerts off for every request. Rerun the silent case. It passes.  [On screen: 「Force alerts off」, 「notify=False」]
- l18（10.4s / pause 0.3s）：Now require exactly one alert per attendee. The old version passes. Our fix fails. Each passes one of the two tests. The overall score hides the regression.  [On screen: 「Same score」, 「Request」]
- l19（7.3s / pause 0.3s）：Both requests specify whether to send alerts. Pass that choice to the API. Rerun the tests and both pass.  [On screen: 「Pass the user’s choice」, 「Request」]
- l20（10.4s）：That only tests the argument handling. Now let the model choose tools and arguments. Run both agents repeatedly under the same conditions. Compare them task by task.  [On screen: 「Test the whole agent」, 「Model decisions」]

> [On screen: chapter card “Start with one failure”]

## Start with one failure
- l21（10.4s / pause 0.4s）：Start with one failure. Remove personal data. Capture the starting state, the request, and the checks. Test your grader with one good result and one bad one.  [On screen: 「One anonymized failure」, 「Initial state」]
- l22（9.6s / pause 0.4s）：Track unwanted alerts separately. For something subjective, like clarity, have people and an AI grade the same replies. Use disagreements to refine the scoring rules.  [On screen: 「Separate checks」, 「Unwanted sends」]
- l23（10.4s / pause 0.3s）：Add past failures to automated tests. Run them on every code change. Hold back some representative tasks for release testing. Keep them out of the tuning loop.  [On screen: 「Before release」, 「Regression tests」]
- l24（14.2s）：We checked the calendar and the log. What about “Draft this email, but don’t send it”? Where would you look? Check the draft and the recipient, then check the mail log to make sure nothing went out.  [On screen: 「Draft only」, 「Draft and recipient」]

