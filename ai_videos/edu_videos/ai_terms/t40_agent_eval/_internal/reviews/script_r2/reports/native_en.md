---
worker_id: evoice
stage: 2
role: validator
status: complete
---

# English native ear

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l01 | en | 建议 | a bit off. “From two to three in the afternoon” can sound like a one-hour slot. Give the original meeting a time before naming its new start. | You ask your AI, “Move Friday’s two o’clock project meeting to three. Don’t tell anyone.” It says, “Done.” |
| l02 | en | 记录 | natural. Two short sentences let the listener register the failure. | You open your calendar. Friday’s meeting is still at two. |
| l03 | en | 建议 | a bit off. The definition keeps the listener waiting through two verbs and a calendar example before the main verb. Give the name its own beat. | This kind of assistant can figure out what to do next and use your calendar to do it. That’s an AI agent. |
| l04 | en | 必改 | clearly off. The hook turns into three instructions. I need the everyday word “test” when I first hear “eval,” and a reason to keep listening. | So how can you tell if it actually did the job? Give it a test. That’s an agent eval. We’ll decide what counts, try it a few times and see what changed. |
| l05 | en | 建议 | a bit off. “The model” is new. Anchor it in the assistant we already know. | Let’s use a copy of your calendar in a test account. We’ll test the whole assistant, including the AI model, the instructions it gets and the tools it uses. |
| l06 | en | 建议 | a bit off. “With the same length, guests, and everything else” forces length and people into one awkward list. | There’s just one project meeting. It should start at three and last just as long, with the same guests. Nothing else should change. We shouldn’t see a second meeting. |
| l07 | en | 记录 | natural. The conditional spells out what counts as a failure. Pause at “that’s a fail.” | Compare the calendar before and after, then check the notification log. If a notification went out, that’s a fail, even if the agent recalled it. |
| l08 | en | 必改 | clearly off. “Go straight to its ID” leaves me wondering where the ID comes from and what the agent does with it. “A lookup” then names an action I haven’t heard described that way. | The agent could search for the meeting. Or maybe it already knows the meeting ID and can use that to make the change. If we require a search, we’d fail it for skipping a step it didn’t need. |
| l09 | en | 建议 | a bit off. “Here are three simulated runs, each starting ... Each time” sounds like a slide caption at a chapter change. “Imagine” keeps the example hypothetical. | Let’s imagine three tries. Each time, we start with a fresh copy of the same calendar. And every time, the agent says, “Done.” |
| l10 | en | 记录 | natural. Three parallel beats make three different outcomes easy to remember. | First try, nothing changes. Second try, it moves the meeting but sends an alert. Third try, it moves the meeting without notifying anyone. |
| l11 | en | 记录 | natural. The switch from “all three” to “only the third” is easy to hear. | If we grade the replies, all three pass. Check the calendar and the notification log, and only the third one passes. |
| l12 | en | 建议 | a bit off. “In this simulation” repeats the setup and “a long way from” spends a breath on what we just saw. Keep the limit on what we can infer. | It got it right once. Can it do that every time? These are made-up examples, so we still don’t know how often a real agent would get it right. |
| l13 | en | 建议 | a bit off. The new chapter starts with a study name before I know what question it answers. “Compared the database” obscures the actual check on the records. | How do researchers check the result? In a test called Tau Bench, an AI model played the user. After each chat, the researchers checked whether the records in the database matched what they expected. |
| l14 | en | 建议 | a bit off. After the study, “the second run” briefly sounds like a run of Tau Bench. Signal the return to our own example. | Back on our calendar, the second try looks fine until you check the log. A simple program can check both for us. |
| l15 | en | 必改 | clearly off. What explanation? We’ve only heard “Done.” A new grading question arrives with no setup, followed by a compressed checklist. | What if we want to know how clearly the agent explained what it did? We can ask people and an AI to rate the same replies. Where they disagree, we can make the rules clearer and try again. |
| l16 | en | 记录 | natural. “Sending one” points straight back to an unwanted notification. | An average score can hide trouble. Track unauthorized notifications separately, so a friendly reply can’t make up for sending one. |
| l17 | en | 建议 | a bit off. “Request and response” and “defaults” stack technical terms at the transition. Leaving a box blank can also sound different from never specifying an option. | So why did the agent send that alert on the second try? Look at what it asked the calendar to do and what came back. Our test calendar sends alerts unless you tell it otherwise. The agent never did. |
| l18 | en | 建议 | a bit off. “Explicitly switch notifications off for this request” is heavy on the tongue. Name who tells the calendar to do it. | Let’s change just one thing. This time, the agent tells the calendar to turn alerts off for this update. |
| l19 | en | 建议 | a bit off. “Repeatedly under identical conditions” reads like a lab protocol. A direct question makes the opposite test easier to picture. | Let’s try each version a few times with the same setup. Then ask it to notify everyone. Does it still send alerts when we want it to? |
| l20 | en | 建议 | a bit off. “Tuning process” is unexplained. The repeated “tasks” hides why we save some for later. | Save a few tasks for later. Don’t use them while you’re working on the fix. Before you release it, see how it handles those new tasks. |
| l21 | en | 建议 | a bit off. The chapter opener ends with four unlike items in one breath. “Where you’d check” leaves the final thought hanging. | Think of a time your assistant got something wrong. Leave out anything private. What was happening? What did you ask for? Write down what should’ve happened and where you’d look to check. |
| l22 | en | 必改 | clearly off. “A conflict” and “our rule” arrive as labels. Who should ask before doing what? The third test runs into the second. | Try moving a meeting to an open slot. Then try a time that’s taken. If three’s booked, we want the agent to ask before it moves anything. For a third test, add “Don’t cancel any meetings.” |
| l23 | en | 建议 | a bit off. “Investigate a failure” and “rerun the practice set” sound like checklist headings when put back to back. | Write down how the old version did. Find out why it missed something, change one thing, then try the same practice tasks again. If you catch a new mistake, make that a test too. |
| l24 | en | 建议 | a bit off. The closing answer is a list of nouns. “Sending log” sounds awkward and the listener has to supply the decisive check, whether anything went out. | We checked the calendar and the log. What if you say, “Draft this email, but don’t send it”? Where would you look? I’d check the draft, see who it’s addressed to, then check the mail log to make sure nothing went out. |

## 听感排序

1. l15 — “the explanation” presupposes an explanation we’ve never heard.
2. l08 — the missing step between knowing an ID and using it hides the point of the two paths.
3. l04 — the first definition of “eval” leaves out the familiar word “test.”
4. l22 — the rule about asking first needs an actor and a decision.
5. l24 — a list of objects leaves the last question partly unanswered.

## 最重要的 3 条

- l15. Mark the move from checking actions to rating an explanation as a hypothetical.
- l08. Make the second path conditional on already knowing the meeting ID.
- l04. Explain the term as a test before giving listeners instructions.

## 做得好的、别改掉的

- l02 gives the broken promise a concrete payoff in just two short sentences.
- l10–l11 give the narrator clean stresses on “first,” “second,” “third” and “only.”
- l16 ties a score back to something the listener specifically asked the assistant to avoid.

## 口播核对

I read through the English text for speech. No recording was supplied. I found no outright tongue-twister. The consonants in “explicitly switch” (l18) and the four-part list in l21 are the main breath and pacing risks. For l13, the spoken script can spell τ-bench as “Tau Bench.”
