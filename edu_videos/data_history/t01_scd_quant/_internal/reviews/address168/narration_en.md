---
worker_id: address_narration_en
stage: 3
role: creator
status: complete
---

## s1

- l01: {SCD1|S C D one} overwrites an old value. {SCD2|S C D two} keeps it in an earlier version and adds a new version. Each version records when its values were valid.
- l02: SCD stands for Slowly Changing Dimension. When a descriptive field changes, we decide whether to replace its previous value or keep that value with dates showing when it applied.
- l03: With {SCD1|S C D one}, we update the existing record. With {SCD2|S C D two}, we update the old version's end time, then insert a new version. Those two steps belong in one transaction, so they succeed together.

## s2

- l04: Let's try one fictional customer, Lin, with customer ID C zero zero one. Lin's registered city is Beijing from January first, twenty twenty-six. On February first, Lin moves to Shanghai. The customer ID stays the same.
- l05: With {SCD1|S C D one}, we find Lin's existing row and update the city from Beijing to Shanghai. We keep that row and its customer ID. We don't add a second row for the change.
- l06: Read that row now, and you get Shanghai. But that row alone can't tell you Lin's registered city in January. That's the result of choosing to replace the city value instead of preserving its history.

## s3

- l07: With {SCD2|S C D two}, we keep the Beijing version and give it an end date of February first. Then we add Shanghai, starting February first, with no end date yet. Each city now has its own valid range.
- l08: For January twentieth, the matching version says Beijing. For February first, it says Shanghai. Each range includes its start and excludes its end, so February first belongs only to the new version.
- l09: Both rows still carry customer ID C zero zero one. Version IDs one hundred one and one hundred two distinguish the rows, not different people. To see the current city, select the version still open.

## s4

- l10: Now suppose Lin moves to Hangzhou on March first. How would each method record that change? Afterward, could you still find the city for January twentieth? Think through what happens to the existing rows. [pause 2]
- l11: {SCD1|S C D one} replaces Shanghai with Hangzhou. {SCD2|S C D two} closes Shanghai's range and adds version one hundred three for Hangzhou. January twentieth still gives Beijing. The current version gives Hangzhou. Type two can have more than two versions.
- l12: Choose separately for each field. If keeping the latest value is enough, you can overwrite it. If you need to recover earlier values, keep versions with effective dates, so you can find the value valid at a particular time.
