# Script (English)

### s1 The API call succeeded. Why did the test fail?（冷开场）
| 句号 | English |
|---|---|
| l01 | The calendar API returned success. The database shows the right time. And yet our test failed. |
| l02 | You asked your assistant to move Friday’s project meeting from two to three without notifying anyone. Now everyone’s phone is buzzing. |
| l03 | This AI assistant picks tools and fills in arguments. That makes it an agent. Testing the API alone won’t tell you what it chooses. |
| l04 | Decide what counts as success. Give the agent the same task several times in a test environment. Check each attempt against those criteria. That’s an agent eval. |

### s2 Turn requirements into assertions（章节 problem）
| 句号 | English |
|---|---|
| l05 | Start with a fake calendar service. Notifications go to a test log. Before each run, restore the same calendar snapshot and start with an empty log. |
| l06 | First assertion. Copy the starting calendar. Set meeting seventeen to start at three. Compare the entire final calendar with that copy. Even one extra meeting fails the test. |
| l07 | Second assertion. This run’s send log must be empty. We only append to the log, so even a retracted alert would leave a record. |
| l08 | With the meeting ID available, the agent can update it directly or look it up first. Require the lookup and you’d reject a valid solution. |

### s3 Three scores for the same runs（章节 experiment）
| 句号 | English |
|---|---|
| l09 | Let’s test the grader. We’ll simulate three runs. Two fail the task, but all three replies say “Done.” |
| l10 | First run, the meeting stays at two. No alerts. Second run, it moves to three, but alerts go out. Third run, it moves to three with no alerts. |
| l11 | Check the replies alone and all three pass. Check the calendar and two pass. Add the send log and only the third run passes. |
| l12 | Same records, different grading rules. To measure reliability, have the real agent try the same task repeatedly. |

### s4 Trace the failure（章节 lens）
| 句号 | English |
|---|---|
| l13 | Researchers check databases too. In τ-bench, another AI plays the customer. After the conversation, one check compares the database state with the expected result. |
| l14 | Back to the calendar. Why did the second run send alerts? Link the user’s request, the tool call and its result. That record is called a trace. |
| l15 | The API got a meeting ID and a new time. The notification setting was missing. Our fake API sends alerts by default. |
| l16 | What if the agent explicitly turned alerts off and one still went out? Test the tool in isolation with those same arguments before you touch the prompt. |

### s5 Did the fix work?（章节 real）
| 句号 | English |
|---|---|
| l17 | Now let’s test just the code that sets the arguments. Try switching alerts off for every request. Rerun the silent case. It passes. |
| l18 | Now require exactly one alert per attendee. The old version passes. Our fix fails. Each passes one of the two tests. The overall score hides the regression. |
| l19 | Both requests specify whether to send alerts. Pass that choice to the API. Rerun the tests and both pass. |
| l20 | That only tests the argument handling. Now let the model choose tools and arguments. Run both agents repeatedly under the same conditions. Compare them task by task. |

### s6 Start with one failure（章节 fix）
| 句号 | English |
|---|---|
| l21 | Start with one failure. Remove personal data. Capture the starting state, the request, and the checks. Test your grader with one good result and one bad one. |
| l22 | Track unwanted alerts separately. For something subjective, like clarity, have people and an AI grade the same replies. Use disagreements to refine the scoring rules. |
| l23 | Add past failures to automated tests. Run them on every code change. Hold back some representative tasks for release testing. Keep them out of the tuning loop. |
| l24 | We checked the calendar and the log. What about “Draft this email, but don’t send it”? Where would you look? Check the draft and the recipient, then check the mail log to make sure nothing went out. |
