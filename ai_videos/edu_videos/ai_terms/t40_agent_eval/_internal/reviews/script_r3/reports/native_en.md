---
worker_id: evoice
stage: 2
role: validator
status: complete
---

# English native ear

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l01 | en | 记录 | natural. The old start time precedes the meeting name. I hear two distinct times. | You ask your AI, “Move Friday’s two p.m. project meeting to three. Don’t notify anyone.” It says, “Done.” |
| l02 | en | 记录 | natural. The second sentence lands cleanly on “two.” | You open your calendar. Friday’s meeting is still at two. |
| l03 | en | 记录 | natural. The term gets its own short sentence after the example. | This kind of assistant can figure out what to do next and use your calendar to do it. That’s an AI agent. |
| l04 | en | 记录 | natural. “Test” immediately gives “eval” a familiar meaning. | How do you know it actually did the job? Decide what counts as success. Give it a few tries and check what changed each time. That test is an agent eval. |
| l05 | en | 记录 | natural. The three items belong to an assistant we know. | Let’s copy the calendar into a test account. Now we can test the whole assistant, including its AI model, instructions and tools. |
| l06 | en | 记录 | natural. “Just as long” and “same guests” are easy to track. | There’s just one project meeting. It should start at three and last just as long, with the same guests. Nothing else should change. We shouldn’t see a second meeting. |
| l07 | en | 记录 | natural. “Even if” makes the recall condition clear. | Compare the calendar before and after, then check the notification log. If a notification went out, that’s a fail, even if the agent recalled it. |
| l08 | en | 建议 | a bit off. The ID example works. Only “Require a search and you’d fail a perfectly good solution” sounds stilted. I’d say we marked it wrong. | The agent could search for the meeting. If it already knows the meeting ID, it can use that to make the change. If we insist on a search, we’d mark that second approach wrong even though it works. |
| l09 | en | 记录 | natural. “Imagine” signals an illustration, and “every time” puts stress on the answer. | Imagine three tries. We reset the calendar and start a new notification log each time. Every time, the agent says, “Done.” |
| l10 | en | 建议 | a bit off. The two instances of “it” in “it moves it” change referent in three words. Give the meeting the stress in the last beat. | First try, nothing changes. No alerts. Second try, it moves the meeting to three but sends an alert. Third try, the meeting moves to three and no alert goes out. |
| l11 | en | 记录 | natural. “All three” and “only the third” make good contrasting stresses. | If we grade the replies, all three pass. Check the calendar and the notification log, and only the third one passes. |
| l12 | en | 记录 | natural. One short question leads into a clear caution. | It got it right once. Can it do that every time? These are made-up examples, so we still don’t know how often a real agent would get it right. |
| l13 | en | 记录 | natural. The question sets up a specific check. Say τ-bench as “Tau Bench.” | How do researchers check? In a test called τ-bench, an AI played the customer. After each chat, researchers checked whether the database records matched what they expected. |
| l14 | en | 记录 | natural. “Back on our calendar” makes both checks easy to identify. | Back on our calendar, the second try looks fine until you check the log. A simple program can check both for us. |
| l15 | en | 记录 | natural. “What if” signals a new question about an explanation. | What if we also want to know how clearly the agent explained what it did? People and an AI can rate the same replies. Where they disagree, clarify the rules and try again. |
| l16 | en | 建议 | a bit off. “Track unauthorized notifications separately” is quite formal for a narrator who just asked me to imagine three tries. “Count unwanted alerts” is easier to say. | An average score can hide trouble. Count unwanted alerts separately so a friendly reply can’t make up for sending one. |
| l17 | en | 必改 | a bit off. “The record” could easily mean the notification log. That tells me an alert went out. To know why, I need to check what the agent asked the calendar to do. This chapter opener needs that distinction. | Why did that alert go out on the second try? Look at what the agent asked the calendar to do. Our test calendar sends alerts unless you switch them off. The agent never told it to turn them off. |
| l18 | en | 记录 | natural. The sentence identifies the agent, the calendar and the update. | Let’s change just one thing. This time, the agent tells the calendar to turn alerts off for this update. |
| l19 | en | 记录 | natural. The final question explains the point of testing the opposite request. | Let’s try each version a few times with the same setup. Then ask it to notify everyone. Does it still send alerts when we want it to? |
| l20 | en | 记录 | natural. The timing of the last test comes through in everyday language. | Save a few tasks for later. Don’t use them while you’re working on the fix. Before you release it, see how it handles those new tasks. |
| l21 | en | 记录 | natural. Two short questions give listeners room to think. | Think of a time your assistant got something wrong. Leave out anything private. What was happening? What did you ask for? Write down what should’ve happened and where you’d look to check. |
| l22 | en | 建议 | a bit off. After imagining my own mistake, it takes a moment to realize we’re back to scheduling. Name the meeting in the first sentence. | For the calendar, try moving the meeting to an open slot. What if three’s already taken? We want the agent to ask before moving anything. Next, ask it to reschedule without cancelling any meetings. |
| l23 | en | 记录 | natural. Take a breath after “did” and another after “again.” | Write down how the old version did. Find out why it missed something, change one thing, then try the same practice tasks again. If you catch a new mistake, make that a test too. |
| l24 | en | 记录 | natural. The last sentence tells me exactly what to verify. | We checked the calendar and the log. What about “Draft this email, but don’t send it”? Where would you look? Check the draft and the recipient. Then check the mail log to make sure nothing went out. |

## 听感排序

1. l17 leaves the source of the evidence unnamed.
2. l22 changes examples a beat before I can follow.
3. l08 ends in stiff grading language.
4. l10 repeats a pronoun with two different meanings.
5. l16 has the most formal phrase to say in one breath.

## 最重要的 3 条

- l17. Point listeners to the request to the calendar. This is the only change essential to understanding.
- l22. Put the meeting in the opening sentence to bring us back from our own example.
- l08. Say which valid approach the test would mark wrong.

## 做得好的、别改掉的

- l01–l02. The unchanged meeting time immediately exposes the mistake.
- l11. The numbers are easy to hear and remember.
- l24. The listener gets a chance to guess before the narrator answers.

## 口播核对

This is a reading of the supplied English text. No recorded delivery was reviewed. I heard no literal translation, agenda readout or tongue-twister in the wording. The longer lines divide into speakable phrases, especially the questions in l21.
