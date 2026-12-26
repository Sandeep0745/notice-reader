# Phase 13: the fourth locked test, 50 new notices (27 December 2026)

We went back to our failed experiments, looked for their causes, built a new section "Hear this first" for the top of the page, repaired more headings, and tested both on notices nobody had used. **Both main measures missed their goal, and the new section failed its own rule, so it is switched off.** The heading repairs held up.

50 scanned notices from 37 websites, drawn in a random order fixed beforehand. Rules: [RULES.md](RULES.md). Code locked at 00:06, then the pages were opened; key and scorer locked at 00:24; output opened and scored once at 03:10 ([log](frozen/LOCKED.txt)). The first GPU session was closed by Kaggle after an hour and its output was lost unseen; the same locked run was started again. 542 facts, 174 table rows, 45 titles, 112 questions. `python phase13/score13.py --misses` prints everything below.

| 50 new notices | Fully usable | Facts | Table rows | Titles as headings | Answer heard, median | Seconds a page (mean / median) |
|---|---|---|---|---|---|---|
| **Our app, as tested** | **36** | 524 | 172 | **41** | **28 s** | 115 / 83 |
| **Patram 1.5 alone + the simple rule** | **36** | 537 | 172 | 36 | 35 s | 124 / 119 |
| Patram 1.5 alone, asked plainly | 8 | 537 | 172 | 4 | 49 s | 124 / 119 |
| PaddleOCR text | 1 | 522 | 83 | 0 | 42 s | - |
| Tesseract | 0 | 482 | 65 | 0 | 46 s | - |

## The two main measures, against Patram + the simple rule (each needed p < 0.025)
1. **Fully usable notices: a tie, 36 to 36.** Six are usable only with our app, six only with the rule (p = 1).
2. **Seconds until the answer is heard: not proven.** Ours is sooner by 6.9 s on average (95% range from 4.1 s later to 17.2 s sooner; p = 0.22), sooner on 29 notices and later on 13.

Against Patram asked plainly both are clear: 36 to 8 usable (29 only ours, 1 only Patram's, p < 0.000001) and 20.4 s sooner (95% range 10.7 to 30.1, p = 0.00004). The seconds are a calculation, not a test with people.

## "Hear this first": 87% right, 95% needed, so it is off
Every entry was compared with the scan by the AI assistant ([verdicts.py](verdicts.py)): 124 of 142 were right. The causes of the 18 others:

| Cause | Entries |
|---|---|
| A value Patram had misread, mostly an e-mail or web address, repeated at the top | 9 |
| The label "What to do" on a sentence that asks for nothing | 4 |
| A sentence cut at a wrong full stop, once losing the deadline (c13) | 3 |
| A file number shown as a contact, a signature shown as a date | 2 |

Patram pointed at a sentence to do on 35 notices: 31 times at a right one, and 28 of these entries had no other fault. On pages seen before it had been 16 of 18, with 1 false one on 12 notices that ask nothing ([RULES_POINT.md](RULES_POINT.md)); a keyword list got 15 of 18 and 3. In the test the pointer made the page no quicker: median 28 s with it, 27 s without. The code stays in `engine/first.py`, switched off; `NOTICE_HEAR_FIRST=1` shows it for experiments.

## What each part adds (same readings, 50 notices)
| | Fully usable | Titles (of 45) | Answer heard, median | Within 20 s (of 112) |
|---|---|---|---|---|
| App as tested | 36 | 41 | 28 s | 34 |
| Without "Hear this first" (**the app as it is now**) | 36 | 41 | 34 s | 22 |
| Without Patram's pointer | 36 | 41 | 27 s | 37 |
| Without the second readings | 34 | 39 | 33 s | 21 |
| Engine of Phase 9, before the heading repairs | 30 | 32 | 35 s | 20 |

**The heading repairs of Phases 10 and 13 work on new notices:** titles 32 to 41 (9 gained, none lost, p = 0.004), usable notices 30 to 36 (6 gained, none lost, p = 0.03). This comparison was planned, but it was not a main measure. `python phase13/old_new.py`.

## Our app read less than Patram asked plainly
524 against 537 facts. Twelve of our 18 missed facts were left out of letterheads and signatures. To save time we forbid Patram to write layout tags, and then it now and then leaves out such text (c25: 7 facts, c09: 3, c26: 2). On c25 the page carried a warning, on c26 it did not. We tried two remedies on all 140 notices of our last four tests, from saved readings (`ways.py`; pages seen by then):

| | Fully usable (of 140) | Facts (of 1,534) | Titles (of 120) |
|---|---|---|---|
| As it is | 109 | 1,501 | 114 |
| Start from Patram's plain reading | 104 | 1,512 | 107 |
| Plain reading only when a value is missing | 109 | 1,508 | 114 |
| Patram + the simple rule | 95 | 1,505 | 94 |

Neither made more notices usable, so we changed nothing. In the 140 notices as tested at the time, our app had 94 usable and the rule 95.

## Warnings
7 of 10 pages with a missed fact or row carry one, and so do 22 of the 40 pages without. No warning on c03, c26 and c27.

## Public benchmark: a correction, and what guiding Patram does
**The correction.** Our earlier documents gave "Patram alone" a TEDS of 0.944 on 100 PubTabNet tables. That was the first answer inside our own app, whose opening words we had written for Patram. It was not Patram asked plainly. We asked it plainly on the same 100 tables (`phase12/bench.py`), and once more with 9,000 instead of 3,000 tokens on the 11 tables where the shorter limit might have cut the answer (`bench_long.py`). `python phase13/bench_ban.py`:

| 100 tables, TEDS (1 = perfect) | Strict | Merged cells repeated | No usable table |
|---|---|---|---|
| Patram asked plainly, 3,000 tokens | 0.879 | 0.899 | 3 |
| **Patram asked plainly, long limit** | 0.893 | 0.912 | 3 |
| First answer with its opening written by us (Phase 5) | 0.925 | 0.944 | 0 |
| **Our app today** (layout tags forbidden) | 0.908 | **0.942** | 0 |

Our app is ahead of plain Patram by 0.030, but the 95% range goes from -0.001 to +0.068, so **the lead is not proven**. It is better on 28 tables and worse on 23. Nearly all of the lead comes from three tables that Patram, asked plainly, wrote as loose boxes and not as a table. With layout tags forbidden that did not happen once in 100 tables. That is what guiding Patram does for a listener: a table stays a table.

## Limits
- **No person has checked the answer key or the verdicts.** Both are by an AI assistant, which read the pages before any output was opened.
- Many issuers also appear in earlier tests. First pages only, English only (some with Hindi parts).
- The public copy hides one mobile number (c16) and one private e-mail address (c32), so `key13.py` no longer matches its checksum. The scores are the same.
