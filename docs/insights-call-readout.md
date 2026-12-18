# Monthly readout: which Insights pages brought calls

A one-page sheet John fills by hand from Calendly once a month. It answers one
question: which pages on metisag.com sent a leader to book the free call, and
what that means for next month's drafting. Nothing here is a result; every
count comes from John's own Calendly account.

## 0. Before the first readout: are the links tagged yet?

A booking only shows up under a page if the "Book a free call" link on that
page carries `utm_source=metisag&utm_content=<page slug>`.

- **Insights pages.** `site_builder.booking_url(slug)` (this repo, merged in
  PR #15) adds the tag to every page it renders. Pages already on the site
  were rendered before that: on metis-website `main` (commit `ce9795b`,
  checked 2026-12-18) no published `insights/*.html` page carries the tag.
  A page starts counting once it is promoted or re-rendered from current
  `main`.
- **Hand-written pages** (home, services, businesses, individuals, approach,
  contact, insights index, self-check). metis-website PR #24, which tagged
  them, was closed without merging on 2026-12-15, so these send untagged
  bookings.

Untagged bookings still arrive; they just cannot be tied to a page. Count them
in the "untagged" row below so the total stays honest.

## 1. Reading the month in Calendly

Steps from Calendly's help article "How to track conversions with UTM
parameters" (available on all plans):

1. Go to the **Calendar** page.
2. Select **Filter**.
3. Under **Tracking IDs**, choose **All IDs**.
4. Enter the UTM code to track: `metisag` for every tagged booking from the
   site, then each page slug from the table below (the `utm_content` value).
5. Export the filtered list as a CSV file and keep only the meetings booked
   in the month you are reading.

Count only the free-call event. A slug with no matching meetings gets a 0,
not a blank.

## 2. The table

Month: ________

Page slug is the `slug` field, pillar key the `topic` field and format the
`format` field of each entry in metis-website `content/insights-data.json`
(listed from `main` at `ce9795b`). Add a row for every piece published since.

| Page slug (`utm_content`) | Pillar key (`topic`) | Format | Bookings | Notes |
|---|---|---|---:|---|
| where-the-disagreement-went | teams | essay | | |
| the-psychology-of-the-partial-exit | self-mastery | essay | | |
| the-cognitive-cost-of-the-unflappable-leader | self-mastery | essay | | |
| the-unaddressed-top-performer-sets-the-standard | teams | field_note | | |
| the-offsite-that-changed-nothing | teams | field_note | | |
| choosing-a-successor-is-choosing-a-strategy | strategy | field_note | | |
| the-hallway-version-of-the-decision | communication | field_note | | |
| what-a-second-reorg-teaches-the-organization | change | field_note | | |
| self-check | (none: covers all five) | self-check page | | |
| home and other site pages | (none) | site page | | |
| untagged (no Tracking ID) | (unknown) | (unknown) | | |
| **Total free-call bookings this month** | | | | |

The total is every free-call booking in the month, tagged or not; the rows
above it should add up to it.

## 3. Four questions to answer from the table

1. **Which pillar's pages brought calls?** Add the bookings by pillar key.
   Which keys have any?
2. **Did the self-check bring calls, or did the essays and field notes?**
   Compare the `self-check` row with the Insights rows, by format.
3. **Which pages got none?** List the slugs at 0. A page at 0 for three
   months running is a candidate to leave alone, not to rewrite.
4. **What should be drafted next month?** One line: the pillar and format to
   favour, and why, based on answers 1 to 3.

Answer 4 feeds the topic calendar: when picking next month's slot in
[`docs/insights-calendar.md`](insights-calendar.md) (sections 3 and 4), move
the pillar named in answer 4 forward, and record the change in that
calendar's section 5 ("Re-count before each quarter").

A month with a handful of bookings says little on its own; read the trend
across several sheets before moving the calendar far.
