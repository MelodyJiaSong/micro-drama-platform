---
worker_id: screen305
stage: 1
role: validator
level: screen
work_unit_id: order_r1
status: complete
blockers: []
confidence: high
---

## 评分表
- P1 3 证据：l04 has 4 headline words and 8 in the diagram, the largest total at 12. The longest headline is 5 words in l13–14. Every diagram stays within 9 words.
- P2 1 证据：l16 still shows “Order canceled / Fail” as the narrator explains why a pending request should pass. l20 still shows “Already voided” during the sampling advice.
- P3 1 证据：The five chapter numbers run in order, but c_experiment asks about “the nine” before l07 introduces a score. l18–20 never show the testing steps promised in chapter 05.
- P4 1 证据：In c_problem, “Watch a human review” sounds cut off. At l01 the opening question leaves “10,000” without a unit.
- P5 3 证据：l04 needs about 4 of 12.7 seconds at 3 words per second. l06 needs about 3.3 of 9.2. The 6-word chapter 05 title takes about 2 of 2.6 seconds.
- P6 3 证据：The l14 rewrite pairs two short, exact excerpts with their sources. The l16 and l17 replacements show both code behavior and the expected outcome within the chart limit.

## 问题表

| 位置 | 维度 | 级别 | 原文 | 问题 | 改写 |
|---|---|---|---|---|---|
| l16 | P2 | 必改 | Order canceled / Fail | This draft says confirmation is pending. The old verdict makes the code’s false alarm look correct. | A false alarm / Cancellation pending / Code blocks / Should pass |
| l17 | P2 | 必改 | Order canceled / Fail | The test relies on the absence of “cancel.” The displayed draft still contains it and omits the code’s miss. | A missed promise / Already voided / Code allows / Should fail |
| l20 | P2 | 必改 | A promise without “cancel” | The closing example remains on screen instead of the two review paths for 10,000 replies. | Reviewing 10,000 replies / Flagged → Human review / Passed → Spot checks |
| l18 | P2 | 必改 | Already voided / Keyword ✓ / Expected ✕ | The old example crosses into chapter 05. “Keyword ✓” also looks like a match when the substring was absent. | Test on fresh examples / Unused replies / Same records / Independent reviews |
| l19 | P2 | 必改 | Already voided / Keyword / Expected | The example gives no visual distinction between the two errors being counted. | Resolve disagreements first / Missed promises / Good replies blocked |
| l14 | P2 | 必改 | What counts as a pass? | The rubric persists during the verdict walkthrough. Viewers need to see which words came from which text. | Verdict / Record “Waiting” / Draft “has been canceled” / Fail |
| l15 | P2 | 必改 | Verdict / Waiting for confirmation / Order canceled / Fail | The prior example first appears here. The transition to a literal substring check needs a visible rule. | The keyword test / Contains “cancel” → Block |
| c_experiment | P3 | 必改 | What did the nine miss? | No score has appeared yet. “The nine” sounds like a group of people. | Is a high score enough? |
| c_problem | P4 | 必改 | Watch a human review | “Review” reads as a verb waiting for an object. The noun reading sounds clinical. | How reviewers decide |
| l01 | P4 | 必改 | Who can review 10,000? | The cold open withholds the unit. The icons alone could be orders, tickets or replies. | 10,000 replies a day |
| l04 | P4 | 建议 | What to check / Why flag it | An infinitive and an unpunctuated question compete in matching boxes. | What did they check? / Why flag it? |
| l06 | P2 | 建议 | Please cancel my order. / Order already canceled | The customer gets a direct quote and the agent gets a summary that adds “already.” Use parallel excerpts, since exact wording matters later. | “cancel my order” / “has been canceled” |
| c_lens | P3 | 建议 | Write the rubric | First-time viewers have heard “criteria” in l04. “Rubric” only gets explained in l12. | Set the criteria |
| l11 | P2 | 建议 | Give both reviewers context | The immediate task is supplying the model with what the person already knows. | Context for the model |
| l13 | P4 | 建议 | Still pending / Claims cancellation | The first box describes a state, the second describes an assertion. “Claims cancellation” is stiff and does not clearly imply completion. | “Requested, awaiting confirmation” / “Already canceled” |

## 整体观察
I checked 20 line-end frames, the intro and five chapter cards. Including chart text and excluding eyebrows and sources, l01–10 have 6, 6, 6, 12, 6, 10, 8, 10, 10, 5 words. l11–20 have 8, 5, 11, 11, 7, 7, 7, 8, 8, 8.
The intro and chapter cards have 4, 4, 5, 3, 4, 6 words. Each body slide has a title and one graphic. The term on l02 matches the title card.
Keep the repeated queue in l01–02, the highlighted pending state in l08–09 and the two explicit questions in l12.
Check frame selection before changing l14–20. These findings apply to the supplied stills and line durations. The final subtitle overlay and animation timing are outside this evidence.
