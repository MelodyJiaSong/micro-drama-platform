---
worker_id: evoice
stage: 2
role: validator
status: complete
---

## 评分表

- V1 3 证据：l04 starts with the listener’s question and calls the exercise a test before naming it. l16 uses the everyday phrase “Count unwanted alerts.”
- V2 3 证据：l12 asks about repeatability, l13 brings in researchers and l14 returns to our calendar. l22 explicitly takes us back from a personal example to the meeting.
- V3 3 证据：l07 checks whether an alert went out. l17 asks specifically what the agent asked the calendar to do. I can now tell which evidence answers which question.
- V4 3 证据：l17 and l18 repeat the action of turning alerts off with a purpose. First we hear what was missing, then what changes. No whole line can be dropped.
- V5 3 证据：l10 gives each try its own beat. Even l17’s 15 seconds divide into four short, speakable thoughts. l24 leaves room to guess before giving the answer.
- V6 3 证据：No line needs a rewrite. The five most demanding reads in order are l08 (two paths), l17 (cause and effect), l23 (three actions), l15 (nested question) and l24 (quoted request). All have natural breaks.
- R 3 证据：已解决 I2 l08 now says “mark that second approach wrong.” 已解决 I3 l10 names the meeting in the third try. 已解决 I4 l16 uses “unwanted alerts.” 已解决 I5 l17 explicitly points to the agent’s request on the second try. 已解决 I6 l22 names the calendar and the meeting before asking about three. All five edits work. No declined fixes or new issues.

## 问题表

结论：无问题

## 逐句复述

| 句号 | 原句 | 跟朋友会怎么说 | 判 |
|---|---|---|---|
| l01 | You ask your AI, “Move Friday’s two p.m. project meeting to three. Don’t notify anyone.” It says, “Done.” | You ask your AI, “Move Friday’s two p.m. project meeting to three. Don’t notify anyone.” It says, “Done.” | natural |
| l02 | You open your calendar. Friday’s meeting is still at two. | You open your calendar. Friday’s meeting’s still at two. | natural |
| l03 | This kind of assistant can figure out what to do next and use your calendar to do it. That’s an AI agent. | This kind of assistant can figure out what to do next and use your calendar to do it. That’s an AI agent. | natural |
| l04 | How do you know it actually did the job? Decide what counts as success. Give it a few tries and check what changed each time. That test is an agent eval. | How can you tell if it really did the job? Decide what counts as success. Give it a few tries and see what changed each time. That test’s called an agent eval. | natural |
| l05 | Let’s copy the calendar into a test account. Now we can test the whole assistant, including its AI model, instructions and tools. | Let’s copy your calendar into a test account. Now we can test the whole assistant, including its AI model, instructions and tools. | natural |
| l06 | There’s just one project meeting. It should start at three and last just as long, with the same guests. Nothing else should change. We shouldn’t see a second meeting. | There’s only one project meeting. It should start at three and last just as long, with the same guests. Nothing else should change. We shouldn’t see a second meeting. | natural |
| l07 | Compare the calendar before and after, then check the notification log. If a notification went out, that’s a fail, even if the agent recalled it. | Compare the calendar before and after, then check the notification log. If an alert went out, that’s a fail, even if the agent recalled it. | natural |
| l08 | The agent could search for the meeting. If it already knows the meeting ID, it can use that to make the change. If we insist on a search, we’d mark that second approach wrong even though it works. | The agent could search for the meeting. If it already knows the meeting ID, it could use that to make the change. If we insist on a search, we’d mark that second approach wrong even though it works. | natural |
| l09 | Imagine three tries. We reset the calendar and start a new notification log each time. Every time, the agent says, “Done.” | Imagine three tries. We reset the calendar and start a new notification log each time. Every time, the agent says, “Done.” | natural |
| l10 | First try, nothing changes. No alerts. Second try, it moves the meeting to three but sends an alert. Third try, the meeting moves to three and no alert goes out. | First try, nothing happens. No alerts. Second try, it moves the meeting to three but sends an alert. Third try, the meeting moves to three and no alert goes out. | natural |
| l11 | If we grade the replies, all three pass. Check the calendar and the notification log, and only the third one passes. | If we go by the replies, all three pass. Check the calendar and the notification log, and only the third one passes. | natural |
| l12 | It got it right once. Can it do that every time? These are made-up examples, so we still don’t know how often a real agent would get it right. | It got it right once. Can it do that every time? These are made-up examples, so we still don’t know how often a real agent would get it right. | natural |
| l13 | How do researchers check? In a test called Tau Bench, an AI played the customer. After each chat, researchers checked whether the database records matched what they expected. | How do researchers check? In a test called Tau Bench, an AI played the customer. After each chat, researchers checked whether the records in the database matched what they expected. | natural |
| l14 | Back on our calendar, the second try looks fine until you check the log. A simple program can check both for us. | Back on our calendar, the second try looks fine until you check the log. A simple program can check both for us. | natural |
| l15 | What if we also want to know how clearly the agent explained what it did? People and an AI can rate the same replies. Where they disagree, clarify the rules and try again. | What if we also want to know how clearly the agent explained what it did? People and an AI can rate the same replies. If they disagree, make the rules clearer and try again. | natural |
| l16 | An average score can hide trouble. Count unwanted alerts separately so a friendly reply can’t make up for sending one. | An average score can hide a problem. Count unwanted alerts separately so a friendly reply can’t make up for sending one. | natural |
| l17 | Why did that alert go out on the second try? Look at what the agent asked the calendar to do. Our test calendar sends alerts unless you switch them off. The agent never told it to turn them off. | Why did that alert go out on the second try? Look at what the agent asked the calendar to do. Our test calendar sends alerts unless you switch them off. The agent never told it to turn them off. | natural |
| l18 | Let’s change just one thing. This time, the agent tells the calendar to turn alerts off for this update. | Let’s change just one thing. This time the agent tells the calendar to turn alerts off for this update. | natural |
| l19 | Let’s try each version a few times with the same setup. Then ask it to notify everyone. Does it still send alerts when we want it to? | Let’s try each version a few times with the same setup. Then ask it to notify everyone. Does it still send alerts when we want it to? | natural |
| l20 | Save a few tasks for later. Don’t use them while you’re working on the fix. Before you release it, see how it handles those new tasks. | Save a few tasks for later. Don’t use them while you’re working on the fix. Before you release it, see how it handles those new tasks. | natural |
| l21 | Think of a time your assistant got something wrong. Leave out anything private. What was happening? What did you ask for? Write down what should’ve happened and where you’d look to check. | Think of a time your assistant got something wrong. Leave out anything private. What was going on? What did you ask for? Write down what should’ve happened and where you’d look to check. | natural |
| l22 | For the calendar, try moving the meeting to an open slot. What if three’s already taken? We want the agent to ask before moving anything. Next, ask it to reschedule without cancelling any meetings. | For the calendar, try moving the meeting to an open slot. What if three’s already taken? We want the agent to ask before moving anything. Next, ask it to reschedule without cancelling any meetings. | natural |
| l23 | Write down how the old version did. Find out why it missed something, change one thing, then try the same practice tasks again. If you catch a new mistake, make that a test too. | Write down how the old version did. Find out why it missed something, change one thing, then try the same practice tasks again. If you catch a new mistake, make that a test too. | natural |
| l24 | We checked the calendar and the log. What about “Draft this email, but don’t send it”? Where would you look? Check the draft and the recipient. Then check the mail log to make sure nothing went out. | We checked the calendar and the log. What about “Draft this email, but don’t send it”? Where would you look? Check the draft and who it’s addressed to. Then check the mail log to make sure nothing went out. | natural |

## 整体观察

Keep the quick reveal in l01–l02, the contrast between the two scores in l11 and the specific check for outgoing mail in l24.
All five silent chapter titles read naturally. “Why did it send an alert?” now leads straight to the question about the second try.
This is a read of the supplied words for spoken delivery. No audio recording was reviewed.
