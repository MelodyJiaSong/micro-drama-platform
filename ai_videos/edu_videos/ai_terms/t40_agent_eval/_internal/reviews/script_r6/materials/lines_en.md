# Script (English)

### s1 The API call succeeded. Why did the test fail?（冷开场）
| 句号 | English |
|---|---|
| l01 | The calendar API returned success. The database shows the right time. And yet our test failed. |
| l02 | You asked your assistant to move Friday’s project meeting from two to three without notifying anyone. Now everyone’s phone is buzzing. |
| l03 | This AI assistant picks tools and fills in arguments. That makes it an agent. Testing the API alone won’t tell you what it chooses. |
| l04 | How do we test the agent? Define success first. Give it the same task a few times in a test environment. Check each run against those rules. That’s an agent eval. |

### s2 Turn requirements into assertions（章节 problem）
| 句号 | English |
|---|---|
| l05 | Let’s use a fake calendar. It only logs alerts. Before each run, restore the same calendar and start with an empty log. |
| l06 | What should the calendar look like? Copy the original and move meeting seventeen to three in that copy. The agent’s final calendar must match it. Even one extra meeting fails. |
| l07 | And did it send any alerts? This run’s send log must be empty. We only add entries, so even a retracted alert would leave a record. |
| l08 | The agent already has the meeting ID. It can update the meeting directly or look it up first. Insist on the lookup and we’d reject a valid solution. |

### s3 Three scores for the same runs（章节 experiment）
| 句号 | English |
|---|---|
| l09 | Can our grader tell the difference? Let’s simulate three runs where the agent always says “Done.” |
| l10 | First run, the meeting stays at two. No alerts. Second run, it moves to three, but alerts go out. Third run, it moves to three with no alerts. |
| l11 | Check the replies alone and all three pass. Check the calendar and two pass. Add the send log and only the third run passes. |
| l12 | Same records, different grading rules. To measure reliability, have the real agent try the same task repeatedly. |

### s4 Check results and trace failures（章节 lens）
| 句号 | English |
|---|---|
| l13 | What do you check after each run? In a test called τ-bench, another AI plays the customer. After the chat, one check compares the database with the expected result. |
| l14 | Back to the calendar. Why did the second run send alerts? Link the user’s request, the tool call and its result. That record is called a trace. |
| l15 | The API got a meeting ID and a new time. The notification setting was missing. Our fake API sends alerts by default. |
| l16 | What if the agent explicitly turned alerts off and one still went out? Test the tool in isolation with those same arguments before you touch the prompt. |

### s5 Did the fix work?（章节 real）
| 句号 | English |
|---|---|
| l17 | Let’s test just the code that fills in the arguments. What if we turn alerts off for every request? Rerun the case where nobody should get an alert. It passes. |
| l18 | Now ask it to notify both attendees. The send log should show one alert each. The old version passes. The new one sends none. Both score one out of two. |
| l19 | Both requests specify whether to send alerts. Pass that choice to the API. Rerun the tests and both pass. |
| l20 | So far we’ve only tested the code that fills in the arguments. Now let the model choose tools and arguments. Run both versions of the agent several times under identical conditions. Compare them task by task. |

### s6 Start with one failure（章节 fix）
| 句号 | English |
|---|---|
| l21 | Got a run that went wrong? Remove personal data. Write down how things started, what the user wanted and what counts as success. Can your grader tell a good result from a bad one? |
| l22 | Count unwanted alerts separately. What about clarity? Have people and an AI grade the same replies. Where they disagree, see which part of the grading rules needs work. |
| l23 | Turn past failures into tests that run whenever you change the code. Save a few typical tasks for the final check before you ship. Leave those out while you’re tuning the agent. |
| l24 | We checked the calendar and the log. What about “Draft this email, but don’t send it”? Where would you look? Check the draft and the recipient, then check the mail log to make sure nothing went out. |
