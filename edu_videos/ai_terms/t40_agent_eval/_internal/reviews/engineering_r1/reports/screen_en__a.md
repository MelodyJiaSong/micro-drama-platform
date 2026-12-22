---
worker_id: reviewboard
stage: 1
role: validator
level: screen_en
work_unit_id: screen_en__a
status: complete
blockers: []
confidence: high
---

## 评分表
- P1 1 证据：Net words for l01–l24 are 10, 11, 10, 8 / 7, 10, 6, 9 / 6, 12, 14, 10 / 7, 6, 8, 9 / 8, 14, 19, 12 / 7, 7, 6, 7. Grouped blocks on l11, l18 and l19 have 11, 12 and 15 words respectively. Each exceeds nine. All screen totals, title lengths and block counts pass.
- P2 1 证据：l14 asks about the second run. The heading on l15 would send a developer looking for a second call within a run. The l23 heading also obscures when regression tests run.
- P3 2 证据：l09–l10 keep the three run IDs aligned and l11 uses size to separate scores from labels. On l22 the third card presents a scoring method as a peer of two metrics.
- P4 1 证据：“Repeat both versions” on l20 uses the wrong verb for running software. On l21 a failure record can be anonymized, but “One anonymized failure” sounds unnatural. The five chapter titles use 3, 4, 3, 4 and 4 words.
- P5 2 证据：l19 peaks at 19 words in 7.3 seconds. At three words per second that leaves under a second to scan six marks and follow subtitles. l11 gives 9.2 seconds for 14 words. All 24 end frames fit. No chapter stills, chapter durations or burned-in subtitles were supplied.
- P6 3 证据：The l11 rewrite uses nine words across three score cards. The l18 and l19 tables drop to six and eight words, retaining the one-alert-per-person condition.

## 问题表

| 位置 | 维度 | 级别 | 原文 | 问题 | 改写 |
|---|---|---|---|---|---|
| l15 | P2 | 必改 | Second call | Run 02 is the second attempt. Calls are events inside an attempt. | Run 02 |
| l11 | P1 | 必改 | Reply / Calendar / Calendar and log | Six numbers and five label words put the grouped row at 11. Name both checks in the heading so the final label is unambiguous. | Title “Calendar and log checks”. Cards “3 / 3 Reply”, “2 / 3 Calendar”, “1 / 3 Both” |
| l18 | P1 | 必改 | Request / Default / Muted / No alerts / Alert all / Passed / 1 / 2 / 1 / 2 | The table uses 12 words. “Alert all” misses exactly one per attendee. Move the shared score to the title. | Title “Both pass 1 of 2”. Headers “Alerts”, “Default”, “Off”. Rows “None”, “One each”. Keep the marks and remove the totals row |
| l19 | P1 | 必改 | Pass the user’s choice / Forwarded | The table uses 15 words. “Forwarded” could mean the alerts were forwarded. The last column represents the user's preference. | Title “User choice passes both tests”. Headers “Alerts”, “Default”, “Off”, “User choice”. Rows “None”, “One each”. Keep the marks and remove the totals row |
| l23 | P2 | 必改 | Before release / Regression tests / Held-out tasks | One timing label covers both groups. The first should run on every change. | Title “When to test”. Cards “Every change · Regression tests”, “Before release · Held-out tasks” |
| l01 | P2 | 必改 | HTTP 200 / 15:00 | The database icon labels an HTTP status, and the calendar icon carries the value stored in the database. A developer has to reverse the pairing in the opening shot. | “API success” with the calendar icon and “Database · 15:00” with the database icon |
| c_lens | P4 | 必改 | Trace the failure | This promises an immediate trace, but l13 compares database states. The trace begins on l14. | Check results and trace failures |
| l12 | P4 | 必改 | Same task / Repeat runs / Track variation | This transition mixes a noun phrase with two commands. “Repeat runs” leaves the task implicit. | Repeat the task / Compare outcomes |
| l20 | P4 | 必改 | Model decisions / Repeat both versions / Compare by task | Developers rerun software. The first card should also use a verb. | Let the model choose / Rerun both / Compare by task |
| l21 | P4 | 必改 | One anonymized failure | The record holds the identifying data. The failure itself is an event. | Anonymize one failed run |
| l08 | P2 | 建议 | Look it up / Use the ID | Both paths can use the ID. What differs is the lookup. | Look up first / Update directly |
| l10 | P4 | 建议 | None / Sent / None | “None” lacks a referent beside a timestamp. Make the heading identify what was sent. | Title “Time and alerts”. Keep the three values |
| l22 | P3 | 建议 | Unwanted sends / Clarity / Human calibration | The first label sounds like analytics jargon. The third obscures the human–AI comparison involved in grading clarity. | Unwanted alerts / Clarity · Compare human and AI ratings |

## 整体观察
- Keep the short executable checks on l06–l07 and the three identical replies on l09.
- Keep the l24 draft example and its two inspection points. They let viewers apply the check to a different task.
- Counts follow the supplied numeric tokenization and exclude eyebrows, sources and credits. Headers count inside each table. Chapter wording was reviewed from text only.
