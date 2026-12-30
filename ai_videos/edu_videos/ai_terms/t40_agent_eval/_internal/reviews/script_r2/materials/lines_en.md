# Script (English)

### s1 Did the meeting move?（冷开场）
| 句号 | English |
|---|---|
| l01 | You tell your AI assistant, “Move Friday’s project meeting from two to three in the afternoon. Don’t notify anyone.” It says, “Done.” |
| l02 | You open your calendar. Friday’s meeting is still at two. |
| l03 | An AI assistant that can decide what to do next and use tools like your calendar is called an agent. |
| l04 | How do you check its work? That’s where an agent eval comes in. Decide what counts as success, run the task several times, and check the evidence. |

### s2 What counts as a pass?（章节 problem）
| 句号 | English |
|---|---|
| l05 | Let’s copy the calendar into a test account. We’ll test the model, its instructions and its tools together. |
| l06 | There’s one project meeting. That same meeting should now start at three, with the same length, guests, and everything else. No extra meeting. |
| l07 | Compare the calendar before and after, then check the notification log. If a notification went out, that’s a fail, even if the agent recalled it. |
| l08 | The agent can look up the meeting or go straight to its ID. If your test insists on a lookup first, it’ll reject a valid solution. |

### s3 Three tries（章节 experiment）
| 句号 | English |
|---|---|
| l09 | Here are three simulated runs, each starting with a fresh copy of the same calendar. Each time the agent says “Done.” |
| l10 | First try, nothing changes. Second try, it moves the meeting but sends an alert. Third try, it moves the meeting without notifying anyone. |
| l11 | If we grade the replies, all three pass. Check the calendar and the notification log, and only the third one passes. |
| l12 | In this simulation, passing once is a long way from passing every time. These examples can’t tell us how often a real agent would succeed. |

### s4 What should we check?（章节 lens）
| 句号 | English |
|---|---|
| l13 | In a study called τ-bench, a language model played the user. After each conversation, researchers compared the database with the expected result. |
| l14 | Check just the calendar and the second run slips through. A simple program can check both the calendar and the log. |
| l15 | How clear was the explanation? Have people and an AI grader score the same examples. Review disagreements, refine the criteria and try again. |
| l16 | An average score can hide trouble. Track unauthorized notifications separately, so a friendly reply can’t make up for sending one. |

### s5 Why did it send that?（章节 real）
| 句号 | English |
|---|---|
| l17 | Why did the second run send an alert? Check the tool request and response. Our simulated tool defaults to sending alerts. The agent left that setting blank. |
| l18 | Let’s change just one thing. Have the agent explicitly switch notifications off for this request. |
| l19 | Run both versions repeatedly under identical conditions. Then try “Please notify everyone,” so we’ll catch a fix that just silences every update. |
| l20 | Keep some tasks out of the tuning process. Use them at the end to check whether the fix works on fresh tasks before you roll it out. |

### s6 Try it yourself（章节 fix）
| 句号 | English |
|---|---|
| l21 | Take one real mistake your assistant made and remove any private details. Write down the starting situation, the request, what success looks like, and where you’d check. |
| l22 | Try a routine change, then a conflict. If three is booked, our rule says to ask first. Add a request that forbids cancellations. |
| l23 | Record how the old version does. Investigate a failure, change one thing and rerun the practice set. Turn new mistakes into tests so you’ll catch them next time. |
| l24 | We checked the calendar and the log. Now try “Draft this email, but don’t send it.” What would you check? The draft, the recipient and the sending log. |
