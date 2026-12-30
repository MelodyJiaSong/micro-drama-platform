## s1 Start with append-only

- l01: An append-only table adds every new change as a new row instead of updating or deleting the rows already there.
- l02: The old rows never change, so you can see every change as it came in, not just the latest result.
- l03: To reproduce an audit or report exactly, keep the inputs, rules, and event order the same so replay gives you the same result.
- l04: You can trace why a report changed and replay the original events instead of guessing from an overwritten current row.
- l05: This five-row employee event table stays with us throughout, with three initial snapshots followed by two later changes.
- l06: Every row has event_time for when the change became effective and system_time for when our system recorded it.

## s2 Two changes hit the same table

- l07: On January twentieth, Chen moves from Beijing to Shenzhen, and the event table records that change at nine that morning.
- l08: Lin moves from Sales in Beijing to Engineering in Shanghai, and the move takes effect on February first but isn't recorded until ten on February fifth.
- l09: Lin's PATCH is a partial update containing only department and city, so our update rule leaves the omitted name and status unchanged.
- l10: The table now holds three initial snapshots and two changes, with the employee and both timestamps visible on every row.
- l11: But events keep piling up, so replaying everything gets slower and we need rules for handling duplicates, ordering, and late arrivals.
- l12: So we use that same history to build views for three jobs, checking current values, checking what was effective on a past date, and recreating earlier reports.

## s3 SCD1 keeps only current state

- l13: {SCD1|S C D one} overwrites old descriptive values and keeps just one current row per employee.
- l14: The current table has three rows, so a directory can read everyone's latest department, city, and status directly.
- l15: Current lookups are easy, but when we look at past work hours, which department should get them?
- l16: Now take three eight-hour work records that stay unchanged, Lin's on January tenth and February third, and Chen's on February third.
- l17: If we match those records to {SCD1|S C D one}, even Lin's January tenth hours get labeled Engineering in Shanghai because the old values were overwritten.
- l18: So the current row isn't enough to assign hours by work date, but the saved events let us rebuild which values were effective on each date.

## s4 SCD2 keeps effective history

- l19: {SCD2|S C D two} keeps a full row for every effective version, with valid-from and valid-to dates, instead of overwriting the previous row.
- l20: Lin has two versions, Sales in Beijing and then Engineering in Shanghai starting February first, and each range includes its start date but excludes its end date.
- l21: Chen also has versions before and after the move, while Wang has only the initial version.
- l22: Going by work date, Lin's January tenth hours belong to Sales in Beijing, and his February third hours belong to Engineering in Shanghai.
- l23: After matching all three work records by date, Chen's hours land in Sales in Shenzhen and every entry uses the department and city effective on its work date.
- l24: The downside is more rows and joins across date ranges, and a late change may also require fixing the effective-date ranges.

## s5 Bitemporal history keeps earlier records

- l25: {SCD2|S C D two} now describes effective history correctly, but it cannot show what the table said when the February third report ran.
- l26: Lin's transfer was not yet recorded, so those hours went to Sales in Beijing before the fifth and Engineering in Shanghai afterward.
- l27: Bitemporal history stores two times, when something applied in the business and when the table recorded that view.
- l28: That takes four fields, valid-from and valid-to for the business interval, and system-from and system-to for the recording interval.
- l29: Lin's original row still says Sales in Beijing and its valid interval remains open, but its system interval ends at ten on February fifth.
- l30: In one transaction, we close that system interval and insert corrected Sales and Engineering versions while keeping the earlier answer.

## s6 Reproduce reports using two timelines

- l31: To recreate the February third report, look up Lin's February third work as the system stood at eleven that night and you get Sales in Beijing.
- l32: Keep the work date fixed and move the system cutoff to nine on February sixth, and the same eight hours move to Engineering in Shanghai.
- l33: Chen has no late correction, so both reports keep those hours in Sales in Shenzhen, and only Lin's attribution changes.
- l34: The three work records never changed, but the information recorded in the employee table did, and preserving that history lets us recreate the earlier report.
- l35: You need extra rows, two sets of intervals, and two query cutoffs, so reads and writes are more complex than with a single timeline.
- l36: The bitemporal view changes a system end time, but the append-only events underneath stay untouched.

## s7 Three questions, three read views

- l37: Use {SCD1|S C D one} when you need the latest directory, and {SCD2|S C D two} when you need to assign work by its work date.
- l38: To recreate an earlier report, use bitemporal history and filter by both the work date and the system cutoff.
- l39: All three views are built from the same events, and you can't get them by upgrading an {SCD1|S C D one} row whose old values are already gone.
- l40: With the same events, business rules, ordering, and code version, replay reproduces the same three read views exactly.
- l41: Exact replay covers only what the source recorded, so any change missing from that input stays missing.
- l42: If all you get are periodic snapshots, the source needs to tell you when each change took effect because the time you received a snapshot isn't necessarily when it happened.

## s8 Choose the right view for each question

- l43: Back to the company report, a February third cutoff puts Lin's hours in Sales in Beijing, a February sixth cutoff puts them in Engineering in Shanghai, and Chen's stay unchanged.
- l44: We've used one example to walk through four tools: immutable events, current state, effective history, and bitemporal history.
- l45: If the source gives only January first and February fifth snapshots without an effective date, can we claim Lin transferred on February first? [pause 2]
- l46: No, the same snapshots fit a transfer on February first or February fourth, and neither append-only storage nor bitemporal history can invent the missing record.
- l47: Before choosing, ask whether you need current values, values effective on a past date, or what the table recorded back then.
- l48: Store every change in an append-only log and build the view each question needs, so you can trace the history and reproduce the answers.
