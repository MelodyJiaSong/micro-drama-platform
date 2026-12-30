# Script (English)

### s1 Did the meeting move?（冷开场）
| 句号 | English |
|---|---|
| l01 | You tell your AI assistant, “Move Friday’s project meeting from two to three in the afternoon. Don’t notify anyone.” It says, “Done.” |
| l02 | You show up at three. Everyone?s gone. You open the calendar, and there it is, still at two. |
| l03 | An AI assistant that can use tools like your calendar to get things done is called an agent. |
| l04 | So how do you check its work? That’s an agent eval. You decide what counts as success up front, run the task repeatedly, and check the evidence. |

### s2 What counts as a pass?（章节 problem）
| 句号 | English |
|---|---|
| l05 | We?re testing the model, its instructions and its tools together. We?ll use a test calendar and send alerts only to test accounts. |
| l06 | There’s one project meeting. That same meeting should now start at three, with the same length, guests, and everything else. No extra meeting. |
| l07 | Compare the calendar before and after, then check the notification log. If a notification went out, that’s a fail, even if the agent recalled it. |
| l08 | The agent can look through the meeting list first or go straight to the meeting using its ID. Either way works. |

### s3 Three tries（章节 experiment）
| 句号 | English |
|---|---|
| l09 | Here are three simulated runs, each starting with a fresh copy of the same calendar. The agent always says ?Done.? |
| l10 | First try, nothing changes. Second try, it moves the meeting but sends an alert. Third try, it moves the meeting without notifying anyone. |
| l11 | If we grade the replies, all three pass. Check the calendar and the notification log, and only the third one passes. |
| l12 | We’ve seen it get this right once. Can it do that every time? Three examples can’t tell us how often it’ll succeed in real life. |

### s4 What should we check?（章节 lens）
| 句号 | English |
|---|---|
| l13 | In a real study called ?-bench, researchers simulated users talking to agents, then compared the database after each task with the expected result. |
| l14 | Check just the calendar and the second run slips through. A simple program can check both the calendar and the log. |
| l15 | How clear was the explanation? Have people score a few examples. Compare those scores with an AI grader?s and refine the criteria where they disagree. |
| l16 | An average score can hide trouble. Track unauthorized notifications separately, so a friendly reply can’t make up for sending one. |

### s5 Why did it send that?（章节 real）
| 句号 | English |
|---|---|
| l17 | Why did the second run send an alert? Check the tool request and response. Notifications were on by default, and the agent left that setting blank. |
| l18 | Let’s change just one thing. Have the agent explicitly switch notifications off for this request. |
| l19 | Run both versions repeatedly under identical conditions. Then try “Please notify everyone,” so we’ll catch a fix that just silences every update. |
| l20 | Save some fresh tasks for the final check. They’ll help you decide whether to roll out the update or whether it only works on familiar examples. |

### s6 Try it yourself（章节 fix）
| 句号 | English |
|---|---|
| l21 | Take one real mistake your assistant made and remove any private details. Write down the starting situation, the request, what success looks like, and where you’d check. |
| l22 | Try a routine change, then a conflict. If three is booked, our rule says to ask first. Add a request that forbids cancellations. |
| l23 | Record how the old version does. Investigate a failure, change one thing, and rerun the whole set. Turn each new mistake into a test. |
| l24 | We checked the calendar and the log. How about ?Draft this email, but don?t send it?? What would you check? Look at the draft and the sending log. |
