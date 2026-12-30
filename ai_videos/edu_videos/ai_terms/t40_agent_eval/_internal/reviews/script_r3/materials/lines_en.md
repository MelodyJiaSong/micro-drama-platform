# Script (English)

### s1 Did the meeting move?（冷开场）
| 句号 | English |
|---|---|
| l01 | You ask your AI, “Move Friday’s two p.m. project meeting to three. Don’t notify anyone.” It says, “Done.” |
| l02 | You open your calendar. Friday’s meeting is still at two. |
| l03 | This kind of assistant can figure out what to do next and use your calendar to do it. That’s an AI agent. |
| l04 | How do you know it actually did the job? Decide what counts as success. Give it a few tries and check what changed each time. That test is an agent eval. |

### s2 What counts as a pass?（章节 problem）
| 句号 | English |
|---|---|
| l05 | Let’s copy the calendar into a test account. Now we can test the whole assistant, including its AI model, instructions and tools. |
| l06 | There’s just one project meeting. It should start at three and last just as long, with the same guests. Nothing else should change. We shouldn’t see a second meeting. |
| l07 | Compare the calendar before and after, then check the notification log. If a notification went out, that’s a fail, even if the agent recalled it. |
| l08 | The agent could search for the meeting. If it already knows the meeting ID, it can use that to make the change. Require a search and you’d fail a perfectly good solution. |

### s3 Three tries（章节 experiment）
| 句号 | English |
|---|---|
| l09 | Imagine three tries. We reset the calendar and start a new notification log each time. Every time, the agent says, “Done.” |
| l10 | First try, nothing changes. No alerts. Second try, it moves the meeting to three but sends an alert. Third try, it moves it to three without sending anything. |
| l11 | If we grade the replies, all three pass. Check the calendar and the notification log, and only the third one passes. |
| l12 | It got it right once. Can it do that every time? These are made-up examples, so we still don’t know how often a real agent would get it right. |

### s4 What should we check?（章节 lens）
| 句号 | English |
|---|---|
| l13 | How do researchers check? In a test called τ-bench, an AI played the customer. After each chat, researchers checked whether the database records matched what they expected. |
| l14 | Back on our calendar, the second try looks fine until you check the log. A simple program can check both for us. |
| l15 | What if we also want to know how clearly the agent explained what it did? People and an AI can rate the same replies. Where they disagree, clarify the rules and try again. |
| l16 | An average score can hide trouble. Track unauthorized notifications separately, so a friendly reply can’t make up for sending one. |

### s5 Why did it send that?（章节 real）
| 句号 | English |
|---|---|
| l17 | Why did it send that alert? Look at the record. Our test calendar sends alerts unless you switch them off. The agent skipped that setting. |
| l18 | Let’s change just one thing. This time, the agent tells the calendar to turn alerts off for this update. |
| l19 | Let’s try each version a few times with the same setup. Then ask it to notify everyone. Does it still send alerts when we want it to? |
| l20 | Save a few tasks for later. Don’t use them while you’re working on the fix. Before you release it, see how it handles those new tasks. |

### s6 Try it yourself（章节 fix）
| 句号 | English |
|---|---|
| l21 | Think of a time your assistant got something wrong. Leave out anything private. What was happening? What did you ask for? Write down what should’ve happened and where you’d look to check. |
| l22 | Try an open slot. What if three’s already taken? We want the agent to ask before moving anything. Next, ask it to reschedule without cancelling any meetings. |
| l23 | Write down how the old version did. Find out why it missed something, change one thing, then try the same practice tasks again. If you catch a new mistake, make that a test too. |
| l24 | We checked the calendar and the log. What about “Draft this email, but don’t send it”? Where would you look? Check the draft and the recipient. Then check the mail log to make sure nothing went out. |
