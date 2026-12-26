# Phase 10: a harder baseline, and repairs (26 December 2026)

`python phase10/simple_rule.py` recomputes sections 1 and 2 from saved outputs, without a GPU.

## 1. One simple rule does as well as the tested app
In Phase 9 our app had 37 of 60 notices fully usable, against 9 for Patram 1.5 alone. The gain was headings. So we asked how hard that gain is to get.

We took Patram's own plain output and turned a line into a heading if it starts with "Subject", "Sub" or "Re", or holds a word such as notice, circular, office order, time table or schedule (up to 250 characters). The rule was written once, after all these tests and before it was scored, and it was not tuned.

| Fully usable notices | Our app, as tested | Patram alone | Patram alone + the rule |
|---|---|---|---|
| Phase 9, first test (30) | 17 | 3 | 18 |
| Phase 9, second test (30) | 20 | 6 | 20 |
| **Both (60)** | **37** | **9** | **38** |
| Phase 7 test (30) | 17 | 3 | 16 |
| Phase 4 test (40) | 31 | 17 | 31 |

- On the 60 notices, 8 were usable only with our app and 9 only with the rule.
- Facts 643 against 647 of 664, table rows 176 each, titles as headings 35 against 40 of 50.
- Median time until the answer is heard (a calculation): 31 s with our app, 34 s with the rule, 47 s for Patram alone.
- **So the tested app was no better than this rule on our main measure.** What it adds beyond the rule are warnings, a second try when Patram gets stuck, and somewhat shorter reading time.

## 2. Repairs made after seeing these pages
- The kind of notice ("CIRCULAR", "Circular-37/2021") and a second title above the subject line stay headings. Before, everything above the subject lost its heading.
- A date line or "Venue: ..." is no longer taken for the title.
- A title inside a table, or in text without tags, is found.
- The page no longer claims "no title on this page". It says "no title found".

| Same saved readings, today's engine | As tested | Today |
|---|---|---|
| Phase 9, both tests: fully usable (of 60) | 37 | **48** |
| Phase 9, both tests: titles as headings (of 50) | 35 | 49 |
| Phase 7: fully usable (of 30) | 17 | 20 |
| Phase 4: fully usable (of 40) | 31 | 31 |

- **None of this is a test score.** The repairs were made on the Phase 9 pages. The Phase 7 and Phase 4 pages were scored only after the first repairs, with the same 20 and 31. Afterwards we stopped letterheads on the Phase 7 pages from becoming headings, which left both counts unchanged.
- On the 60 pages the repaired app has 12 usable notices that the rule does not have, and the rule has 2 that the app does not have. On new notices most of that lead was gone (section 5).
- Facts and table rows did not change.

## 3. Other repairs
| Fault | Now |
|---|---|
| A TIFF with several pages was accepted, but only its first page was read, without a word | All pages are read, up to 20 |
| A PNG with a see-through background became a black page | The background becomes white |
| "12-May-2025" was not known as a date | It is checked and listed like other dates |
| Patram was asked three times a page for crossed-out words, found nothing on 60 real notices and missed the one real case | No longer asked. The time saved has not been measured yet |

Each repair of the first three rows, and each heading repair, has its own check in `engine/test_engine.py` or `app/test_file_text.py`.

## 4. Asking Patram for the title: failed its rule
`title.py` asked Patram for the title of 89 pages seen before. 70 of 79 were right (89%, the rule in `RULES_TITLE.md` asked for 95%), and it named a false title on 7 of 10 pages without one. The question stays out of the app.

## 5. Afterwards: a new test
On 30 new notices the repaired app and the simple rule came out level, 21 against 21 ([phase12/RESULTS.md](../phase12/RESULTS.md)). Most of the lead in section 2 did not carry over.
