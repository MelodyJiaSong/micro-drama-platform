---
worker_id: screen306
stage: 1
role: validator
level: screen_en
work_unit_id: screen_en__a
status: complete
blockers: []
confidence: high
---

## 评分表
- P1 1 证据：The l06 chart has 12 words and l20 has 10, both over nine. Each slide has two blocks, at most five headline words and at most 17 words overall.
- P2 2 证据：l07 pairs each query with its result while the speaker explains the difference. In l02, “Clearer?” has no clear subject after “Engineers.”
- P3 1 证据：The l01 right card has only a few pixels of padding around “Logic is correct” at 1920×1080. The two l02 cards pair a group of people with a time.
- P4 2 证据：The five chapter titles read naturally, including “What are we testing?” in chapter 02. The article drops in l04 sound clipped.
- P5 3 证据：At 17 words in 9.6 seconds, l06 peaks at 1.77 words/s. The longest chapter card takes about 1.33 of its 2.6 seconds to read. Frames exclude final subtitles.
- P6 3 证据：Removing clock times brings l06 down to six chart words. The l20 replacement keeps the unit test and fixed judge in nine chart words.

## 问题表
| 位置 | 维度 | 级别 | 原文 | 问题 | 改写 |
|---|---|---|---|---|---|
| l06 | P1 | 必改 | Lin, Lin, Zhou · 09:00, 14:00, 16:00 · Same person, Another | Each time is a data value worth two words in the supplied count. The chart totals 3+6+3=12. Grouping already identifies the repeat login. | Keep three cards reading “Lin”, “Lin”, “Zhou” and the group labels “Same person” and “Another”. Drop the times. |
| l20 | P1 | 必改 | Unit test / How many users? · Same judge / Who explained it? | The closing graphic totals 2+3+2+3=10. “Who” also leaves the two versions implicit. | Unit test / How many? · Same judge / Which explains why? |
| l01 | P3 | 必改 | People / Reported · AI review / Logic is correct | The opening comparison needs parallel labels. The last line nearly touches both card borders at full size. | Actual / Reported · AI review / Logic OK |
| l02 | P3 | 必改 | Engineers / Hundreds of reviews · This time / Clearer? | “This time” gives no cue about what improved. Viewers could read this as a question about the engineers’ writing. | Workload / Hundreds to read · Goal / Clearer reviews |
| l04 | P4 | 建议 | Reads ticket / Sees only review | These abbreviated verbs force the viewer to supply the articles. A pair of input labels makes the missing context visible. | Ticket + comment / Comment only |
| l09 | P4 | 建议 | Grading / AI comment · Explain why / Count too high | The right column reads as a broken sentence and switches to an imperative. | Target / AI comment · Question / Why the overcount? |
| l17 | P4 | 建议 | One counted twice, total too high | “One” could refer to a login or a user. Name the person the audience knows. | Lin counted twice → inflated total |

## 整体观察
Counts below use the supplied individual word counts, including all chart labels as one block per slide. Eyebrows, credits, sources and numbering are excluded. Each pair is headline + chart.
l01–l05  4+9, 4+7, 4+3, 2+7, 5+4. l06–l10  5+12, 3+7, 2+5, 5+8, 4+7.
l11–l15  5+5, 2+7, 3+8, 3+5, 5+6. l16–l20  4+6, 3+8, 4+6, 3+6, 3+10.
The intro has four words in 4.2 seconds. Chapters 01–05 have 3, 4, 3, 3 and 3 words respectively, each in 2.6 seconds.
Keep the paired SQL results in l07, the exact quotation as evidence in l14, and the fixed positions of “Keyword” and “Expected” in l15–l17.
