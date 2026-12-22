# English 16:9 layout review — follow-up 219

Reviewer: `/root/english219_visual`; runtime: Codex; mechanism version: 2.

Decision: **passed for the changed English static layout design**. Blockers: none. This is an independent review of the current design frames and caption layout. It is not an approval of encoded video, motion, sound, timing accuracy, Chinese layout, or a new full editorial review.

## Material actually examined

I visually inspected all fourteen 960×540 design images at 4, 19, 33, 67, 89, 94, 104, 116, 129, 145, 163, 180, 197 and 205 seconds. They represent the 1920×1080 English edition. I read the English ASS style definitions and caption-layout data, the current shot plan's English labels and selected source sequences, event mappings, source-reference inventory, and creative handoff. I did not view an encoded English219 video in this design pass. The input paths and actual SHA-256 values are frozen in the companion record and copied to `frozen_inputs/`.

The review concerns the increase to 64px captions, preference for a single line, 88px bottom margin, and source credits moved to y=34. Existing unchanged script, audio, Chinese design and cut judgments remain outside this local review; this report does not replace them.

## Findings by image

| Time | Observation and conclusion |
|---|---|
| 00:04 | One-line caption is prominent against the dark lower band. Full name and Xingchi remain visible. The top source identity and date headline occupy separate rows. Mountain-road image remains unobscured. |
| 00:19 | Complete `149,900` and limited-time qualifier are readable in the caption; the price headline stays clear of it. Car and trade-show context remain large and identifiable. |
| 00:33 | Two-line caption keeps the ADS future-direction statement intact without cutting words. Assistance headline and lower-left tag remain separate from the caption. |
| 01:07 | Two-line interview attribution has clear line breaks and contrast. The roof sensor and car remain visible; manufacturer-statement headline and top source credit do not collide. |
| 01:29 | `L07 AI LiDAR` is intact in the tag and caption. Both endpoints, `149,900` and `159,900`, fit fully. The two-line caption leaves the vehicle front readable. |
| 01:34 | `S07 AI LiDAR` remains intact. Tag shows `149,900–169,900` in full. The single-line caption is comfortably clear below the vehicle. |
| 01:44 | Two-line upgrade caption remains legible; free-upgrade/no-subscription tag stays above it. Document illustration conveys a contract context; tiny document text is not treated as readable evidence. |
| 01:56 | One-line question fits without splitting words. The scope/services/date headline and document imagery remain distinct. |
| 02:09 | Historical source/date line is separate from the main caption. BYD presentation is visible as a historical source, with its Chinese slide retained; this English layout does not depend on reading every small Chinese item. |
| 02:25 | Single-line BYD sentence is readable; `600 / 300 / 100` tag stays separate and cars remain visible. |
| 02:43 | Two-line caption preserves `AI LiDAR` and both concrete-edition wording and punctuation. Headline and source credit stay above the car image. |
| 03:00 | Two-line free-upgrade statement has sufficient lower clearance. Vehicle body is not covered by it. |
| 03:17 | Forecast headline and tag remain readable; the two-line caption fits below the cars. The composition does not make a forecast look like delivered inventory. |
| 03:25 | Source credit identifies the 2027 forecast as undelivered cars. Closing caption is one line. Large source slide remains visible with English context supplied by the credit and caption. |

The ASS specifies Inter 64px, outline 4px, bottom margin 88px and 1920×1080 resolution. Caption data reports 69 captions, 49 single-line and the remainder at most two lines. The examined long samples show complete words, price digits and AI LiDAR terminology without overflow. At this half-resolution review size, primary captions are easy to read. Source credits are deliberately subordinate and smaller, but identifiable with focused reading; they have their own upper row, rather than competing with the dialogue caption. No source/head/tag/caption overlap or clipped primary text was observed in these fourteen images.

## Scores and scope

| Dimension | Score / 3 | Evidence within this local static-design scope |
|---|---:|---|
| information | 3 | Prices, concrete editions, historical date and forecast qualifications survive the new caption layout. |
| appeal | 2 | Cars, trade-show footage and contextual illustrations stay visually dominant; typography supports the image. |
| continuity | 2 | Consistent source, headline, tag and caption zones across the inspected samples. This is spatial continuity, not observed motion continuity. |
| effects_rhythm | 2 | Planned short labels and one/two-line caption hierarchy avoid a dense text-board appearance. Dynamic rhythm has not been assessed here. |
| readability | 3 | Clear primary captions, complete sampled words/numbers and separate credit row. |

The score is an editorial judgment, not audience-retention evidence. I did not count new source-video/AI/static seconds or measure the longest continuous static passage because the cut is unchanged and this pass inspects a local typography change. Those diagnostic totals and full motion/audio coverage are not newly certified. Actual encoded-frame confirmation must follow on this same review chain; a static-design pass cannot establish that the encoder rendered the intended layout.

I, `/root/english219_visual`, performed the inspection described above and attest only to this scope. No required fixes remain for the changed static design.
