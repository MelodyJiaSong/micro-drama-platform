---
worker_id: evoice
stage: 2
role: validator
status: complete
---

## 评分表

- V1 2 证据：l04 puts “test” next to “agent eval.” Only l08’s “fail a perfectly good solution” and l16’s “unauthorized notifications” still sound formal.
- V2 2 证据：l13 asks the research question and l14 explicitly brings us back. l22 takes an extra beat to get back to scheduling.
- V3 1 证据：l17 “Look at the record” risks sending me back to the notification log when I need the agent’s request.
- V4 3 证据：l09 makes the reset explicit. Even the repeated “Every time” has a purpose, setting up three identical answers. No line needs cutting.
- V5 2 证据：l21 now breaks into easy questions. Only the double “it” in l10 gives me pause when I read it aloud in my head.
- V6 3 证据：Five replacements below, ranked by listening difficulty from l17 to l22, l08, l10 and l16.
- R 1 证据：已解决 I16 l01 names the original time first, I17 l03 gives the term a beat, I18 l04 says “test,” I19 l05 anchors the model, I20 l06 separates duration and guests, I21 l08 explains the known ID, I22 l09 makes the simulation explicit, I23 l12 limits inference, I24 l13 names the records, I25 l14 cues the return, I26 l15 frames a hypothetical. 改出新问题 I27 l17 loses the jargon but also loses which record to inspect. 已解决 I28 l18 names the calendar, I29 l19 tests the opposite request, I30 l20 explains why tasks are saved, I31 l21 breaks up the list, I32 l22 names who asks before moving anything, I33 l23 gives a concrete retest, I34 l24 explicitly checks for sending. No declined fixes.

## 问题表

| 位置 | 维度 | 级别 | 原文 | 问题 | 改写 |
|---|---|---|---|---|---|
| l17 | V2 V3 R | 必改 | Why did it send that alert? Look at the record. Our test calendar sends alerts unless you switch them off. The agent skipped that setting. | “The record” could easily mean the notification log. That tells me an alert went out. To know why, I need to check what the agent asked the calendar to do. This chapter opener needs that distinction. | Why did that alert go out on the second try? Look at what the agent asked the calendar to do. Our test calendar sends alerts unless you switch them off. The agent never asked it to. |
| l22 | V2 V3 | 建议 | Try an open slot. What if three’s already taken? We want the agent to ask before moving anything. Next, ask it to reschedule without cancelling any meetings. | After imagining my own mistake, it takes a moment to realize we’re back to scheduling. Name the meeting in the first sentence. | For the calendar, try moving the meeting to an open slot. What if three’s already taken? We want the agent to ask before moving anything. Next, ask it to reschedule without cancelling any meetings. |
| l08 | V1 | 建议 | The agent could search for the meeting. If it already knows the meeting ID, it can use that to make the change. Require a search and you’d fail a perfectly good solution. | The ID example works. Only “Require a search and you’d fail a perfectly good solution” sounds stilted. I’d say we marked it wrong. | The agent could search for the meeting. If it already knows the meeting ID, it can use that to make the change. If we insist on a search, we’d mark that second approach wrong even though it works. |
| l10 | V5 | 建议 | First try, nothing changes. No alerts. Second try, it moves the meeting to three but sends an alert. Third try, it moves it to three without sending anything. | The two instances of “it” in “it moves it” change referent in three words. Give the meeting the stress in the last beat. | First try, nothing changes. No alerts. Second try, it moves the meeting to three but sends an alert. Third try, the meeting moves to three and no alert goes out. |
| l16 | V1 | 建议 | An average score can hide trouble. Track unauthorized notifications separately, so a friendly reply can’t make up for sending one. | “Track unauthorized notifications separately” is quite formal for a narrator who just asked me to imagine three tries. “Count unwanted alerts” is easier to say. | An average score can hide trouble. Count unwanted alerts separately so a friendly reply can’t make up for sending one. |

## 逐句复述

| 句号 | 原句 | 跟朋友会怎么说 | 判 |
|---|---|---|---|
| l01 | You ask your AI, “Move Friday’s two p.m. project meeting to three. Don’t notify anyone.” It says, “Done.” | You ask your AI, “Move Friday’s two p.m. project meeting to three. Don’t notify anyone.” It says, “Done.” | natural |
| l02 | You open your calendar. Friday’s meeting is still at two. | You open your calendar. Friday’s meeting’s still at two. | natural |
| l03 | This kind of assistant can figure out what to do next and use your calendar to do it. That’s an AI agent. | This kind of assistant can figure out what to do next and use your calendar to do it. That’s an AI agent. | natural |
| l04 | How do you know it actually did the job? Decide what counts as success. Give it a few tries and check what changed each time. That test is an agent eval. | How can you tell if it actually did the job? Decide what counts as success. Give it a few tries and see what changed each time. That test’s called an agent eval. | natural |
| l05 | Let’s copy the calendar into a test account. Now we can test the whole assistant, including its AI model, instructions and tools. | Let’s copy your calendar into a test account. Now we can test the whole assistant, including its AI model, instructions and tools. | natural |
| l06 | There’s just one project meeting. It should start at three and last just as long, with the same guests. Nothing else should change. We shouldn’t see a second meeting. | There’s only one project meeting. It should start at three and last just as long, with the same guests. Nothing else should change. We shouldn’t see a second meeting. | natural |
| l07 | Compare the calendar before and after, then check the notification log. If a notification went out, that’s a fail, even if the agent recalled it. | Compare the calendar before and after, then check the notification log. If an alert went out, that’s a fail, even if the agent recalled it. | natural |
| l08 | The agent could search for the meeting. If it already knows the meeting ID, it can use that to make the change. Require a search and you’d fail a perfectly good solution. | The agent could search for the meeting. If it already knows the meeting ID, it can use that to make the change. If we insist on a search, we’d mark that second approach wrong even though it works. | a bit off |
| l09 | Imagine three tries. We reset the calendar and start a new notification log each time. Every time, the agent says, “Done.” | Imagine three tries. We reset the calendar and start a new notification log each time. Every time, the agent says, “Done.” | natural |
| l10 | First try, nothing changes. No alerts. Second try, it moves the meeting to three but sends an alert. Third try, it moves it to three without sending anything. | First try, nothing changes. No alerts. Second try, it moves the meeting to three but sends an alert. Third try, the meeting moves to three and no alert goes out. | a bit off |
| l11 | If we grade the replies, all three pass. Check the calendar and the notification log, and only the third one passes. | If we go by the replies, all three pass. Check the calendar and the notification log, and only the third one passes. | natural |
| l12 | It got it right once. Can it do that every time? These are made-up examples, so we still don’t know how often a real agent would get it right. | It got it right once. Can it do that every time? These are made-up examples, so we still don’t know how often a real agent would get it right. | natural |
| l13 | How do researchers check? In a test called Tau Bench, an AI played the customer. After each chat, researchers checked whether the database records matched what they expected. | How do researchers check? In a test called Tau Bench, an AI played the customer. After each chat, researchers checked whether the records in the database matched what they expected. | natural |
| l14 | Back on our calendar, the second try looks fine until you check the log. A simple program can check both for us. | Back on our calendar, the second try looks fine until you check the log. A simple program can check both for us. | natural |
| l15 | What if we also want to know how clearly the agent explained what it did? People and an AI can rate the same replies. Where they disagree, clarify the rules and try again. | What if we also want to know how clearly the agent explained what it did? People and an AI can rate the same replies. If they disagree, make the rules clearer and try again. | natural |
| l16 | An average score can hide trouble. Track unauthorized notifications separately, so a friendly reply can’t make up for sending one. | An average score can hide trouble. Count unwanted alerts separately so a friendly reply can’t make up for sending one. | a bit off |
| l17 | Why did it send that alert? Look at the record. Our test calendar sends alerts unless you switch them off. The agent skipped that setting. | Why did that alert go out on the second try? Look at what the agent asked the calendar to do. Our test calendar sends alerts unless you switch them off. The agent never asked it to. | a bit off |
| l18 | Let’s change just one thing. This time, the agent tells the calendar to turn alerts off for this update. | Let’s change just one thing. This time the agent tells the calendar to turn alerts off for this update. | natural |
| l19 | Let’s try each version a few times with the same setup. Then ask it to notify everyone. Does it still send alerts when we want it to? | Let’s try each version a few times with the same setup. Then ask it to notify everyone. Does it still send alerts when we want it to? | natural |
| l20 | Save a few tasks for later. Don’t use them while you’re working on the fix. Before you release it, see how it handles those new tasks. | Save a few tasks for later. Don’t use them while you’re working on the fix. Before you release it, see how it handles those new tasks. | natural |
| l21 | Think of a time your assistant got something wrong. Leave out anything private. What was happening? What did you ask for? Write down what should’ve happened and where you’d look to check. | Think of a time your assistant got something wrong. Leave out anything private. What was going on? What did you ask for? Write down what should’ve happened and where you’d look to check. | natural |
| l22 | Try an open slot. What if three’s already taken? We want the agent to ask before moving anything. Next, ask it to reschedule without cancelling any meetings. | For the calendar, try moving the meeting to an open slot. What if three’s already taken? We want the agent to ask before moving anything. Next, ask it to reschedule without cancelling any meetings. | a bit off |
| l23 | Write down how the old version did. Find out why it missed something, change one thing, then try the same practice tasks again. If you catch a new mistake, make that a test too. | Write down how the old version did. Find out why it missed something, change one thing, then try the same practice tasks again. If you catch a new mistake, make that a test too. | natural |
| l24 | We checked the calendar and the log. What about “Draft this email, but don’t send it”? Where would you look? Check the draft and the recipient. Then check the mail log to make sure nothing went out. | We checked the calendar and the log. What about “Draft this email, but don’t send it”? Where would you look? Check the draft and who it’s addressed to. Then check the mail log to make sure nothing went out. | natural |

## 整体观察

Keep the two-to-three reveal in l01–l02, the score reversal in l11, and the final check for an unsent email in l24.
All five silent chapter titles read naturally. “Why did it send an alert?” sets up the distinction l17 needs to deliver.
This is a text-only read for the ear. The longer alternatives may need fresh timing.
