# Script (English)

### s1 The API call succeeded. Why did the test fail?（冷开场）
| 句号 | English |
|---|---|
| l01 | The calendar API returned success. The database shows the right time. And yet our test failed. |
| l02 | You asked your assistant to move Friday’s project meeting from two to three without notifying anyone. Now everyone’s phone is buzzing. |
| l03 | The assistant picks which tool to call and what arguments to send. That makes it an AI agent. A unit test for the calendar API won’t tell you what the agent will choose. |
| l04 | So how do you test those decisions? Define success up front. Give the agent a task in a test environment, run it several times, and grade each attempt. That’s an agent eval. |

### s2 Turn requirements into assertions（章节 problem）
| 句号 | English |
|---|---|
| l05 | Start with a fake calendar service. Notifications go to a test log. Before each run, restore the same calendar snapshot and start with an empty log. |
| l06 | For the first assertion, copy the original calendar. Change just the start time for meeting seventeen. Compare the whole result against that copy. Even an extra meeting will fail this check. |
| l07 | Second assertion. The send log must be empty. Send an alert and then retract it, and the log will still catch it, even if the calendar looks perfect. |
| l08 | The agent could look up the meeting first, or update it directly by ID. Require the lookup, and you’d fail a perfectly good solution. |

### s3 Three scores for the same runs（章节 experiment）
| 句号 | English |
|---|---|
| l09 | Let’s test the grader itself. We’ll simulate three runs and plant two bugs. All three replies say “Done.” |
| l10 | On the first run, nothing changes. On the second, the time changes, but an alert goes out. On the third, the time changes and nobody gets an alert. |
| l11 | Check the replies alone and all three pass. Check the calendar and two pass. Add the send log and only the third run passes. |
| l12 | We went from three out of three to one out of three just by changing the grader. To see how reliable a real agent is, you need repeated runs of the same task. |

### s4 Trace the failure（章节 lens）
| 句号 | English |
|---|---|
| l13 | How do researchers check? In a test called τ-bench, an AI played the customer. After each chat, researchers checked whether the database records matched what they expected. |
| l14 | But the database alone can’t tell us why the second run sent an alert. Link the user’s request, the tool call, and its result. That record is called a trace. |
| l15 | Look at the arguments. The agent supplied a meeting ID and a new time. It left out the notification setting. Our fake API sends alerts by default. |
| l16 | What if the agent explicitly turned alerts off and one still went out? Test the tool in isolation with those same arguments before you touch the prompt. |

### s5 Did the fix work?（章节 real）
| 句号 | English |
|---|---|
| l17 | Here’s a tempting fix. Always switch alerts off before calling the API. Replay the case that sent the unwanted alert and it passes. |
| l18 | Now ask it to notify everyone. The old version passes. Our fix fails. Each version passes one of the two cases. The overall score hides the regression. |
| l19 | In both cases the user told us exactly what to do. Pass that choice through to the API. Run the tests again and both pass. |
| l20 | That only tests how we pass arguments. To evaluate the whole agent, let the model pick tools and supply arguments. Run both versions repeatedly under the same conditions and compare each task. |

### s6 Start with one failure（章节 fix）
| 句号 | English |
|---|---|
| l21 | Start with one failure. Remove personal data. Capture the starting state, the request, and the checks. Test your grader with one good result and one bad one. |
| l22 | Track unwanted alerts separately. For something subjective, like clarity, have people and an AI grade the same replies. Use disagreements to refine the scoring rules. |
| l23 | Add past failures to your automated tests so each code change gets checked. Save some fresh tasks for a final evaluation before release. Keep those out of your tuning loop. |
| l24 | We checked the calendar and the log. What about “Draft this email, but don’t send it”? Where would you look? Check the draft and the recipient, then check the mail log to make sure nothing went out. |
