# Notice Reader: scanned notices for people who cannot see them

*BharatGen Patram Innovision Hackathon 2026, Track 4 (Built for Bharat)*

## Problem
A blind student opens an exam circular and the screen reader says nothing, because the PDF is a photograph of paper. We counted: of 150 CBSE notices drawn at random from 2023 to 2026, 62 were only pictures; of 70 PDFs from district government sites, 26. (Our own survey, `evidence/`.) Plain OCR gives the words back but loses headings and tables. It also never says when it is unsure, and a blind reader cannot glance at the paper to check.

## Approach
Notice Reader turns a scan into one web page with real headings and tables, and marks what is doubtful.

1. **Patram 1.5 reads the page** into simple HTML, in 4-bit on one 16 GB GPU. It may not write layout tags, which saves time.
2. **Second readers check it.** Tesseract reads the page twice on its own; a cleaned picture and PaddleOCR may confirm a value, but never mark one as doubtful.
3. **Plain code compares:** every date, time, amount, number and e-mail address, whether each value stands beside the right row, and whether a word such as "not" or "must" was lost or changed.
4. **Patram looks again** when words are missing or when it got stuck. If much is missing, it reads the page in two halves.
5. **Nothing is corrected silently.** A doubtful value is marked, with the other reading beside it. Readers can ask Patram about the page; asked for values we had painted over, it said "Not stated" in 25 of 30 cases.

## Results
**Latest test: 50 new notices from 37 websites of Indian education bodies.** We locked rules, code, answer key and scoring before opening any result. *Fully usable* means that every fact and table row we check is right and the title is a heading a screen-reader user can jump to.

| | Fully usable (of 50) | Facts (542) | Table rows (174) | Titles as headings (45) | Seconds a page, mean / median |
|---|---|---|---|---|---|
| **Notice Reader** | **36** | 524 | 172 | **41** | 115 / 83 |
| Patram alone + one simple rule | **36** | 537 | 172 | 36 | 124 / 119 |
| Patram 1.5 alone | 8 | 537 | 172 | 4 | 124 / 119 |
| PaddleOCR, plain text | 1 | 522 | 83 | 0 | about 1.5 |
| Tesseract | 0 | 482 | 65 | 0 | about 2 |

- **Headings turn Patram's reading into a usable page:** 36 notices against 8 (sign test, p < 0.000001); 94 against 22 of 140 in our last four tests.
- **One simple rule does as well as our code.** It makes a heading of each line that starts with "Subject" or holds a word such as "notice". We found it ourselves and made it the main rival of our last two tests: 21 to 21, then 36 to 36.
- **Our heading repairs work on new notices:** with the engine from before them, 30 would be usable instead of 36, and 32 titles marked instead of 41 (p = 0.004).
- **What it costs:** forbidding layout tags saves time, but Patram then sometimes skips a letterhead. We missed 18 facts, Patram asked plainly 5.

**By kind of fact** (our 30-notice test of 25 December; the four missed amounts are on a page that crashed):

| | Dates, times (65) | Amounts (13) | Phone, e-mail, web (47) | Other numbers (106) | Names, text (151) |
|---|---|---|---|---|---|
| Notice Reader | 64 | 9 | 43 | 99 | 142 |
| Patram 1.5 alone | 64 | 13 | 43 | 100 | 141 |

**Public benchmark: 100 random PubTabNet tables** (we found no public benchmark of Indian notices). TEDS: ours 0.942, Patram asked plainly 0.912, PP-StructureV3 0.867. The lead over Patram is not proven (95% range -0.001 to +0.068). It comes mostly from 3 tables that plain Patram did not write as tables; with layout tags forbidden that never happened. (We first published 0.944 for Patram alone; that was the first answer inside our app.)

**Speed, cost, quantisation.** One Tesla T4: about 0.6 pages a minute, about $10 per 1,000 pages for the GPU alone (list price $0.35 an hour). Patram uses up to 8.6 GB, PaddleOCR up to 5.6 GB. On 30 pages seen before, 4-bit on one T4 and half precision on two read equally well: 371 and 373 of 382 facts, 35 of 38 rows each, 105 and 112 s a page.

## Failures
- **Answers at the top, tried twice.** First Patram listed each date with its purpose: 92% and 94% of the entries were right. Then we used only whole printed sentences, and Patram pointed to the one that says what to do. Answers came 6.9 seconds sooner than with the simple rule, by our calculation, which may be chance (p = 0.22), and only 87% of the entries were right; half of the wrong ones repeated a misread address or code. Our rule asked for 95%, so neither is in the app.
- **A closer look.** When we enlarged small strips for Patram to read again, it invented text, once a street address in the USA. Rejected.
- **Warnings are weak evidence.** In the latest test 7 of 10 pages with a mistake carried one, but so did 22 of 40 pages without.
- **Silent mistakes.** Most missed facts are a misread letter or word, often without a warning. On poor pictures it is worse: of 84 number cells that Patram got wrong in PubTabNet, only 32 were marked.
- **Crossed-out words.** Patram found 36 of 46 pen lines we drew, but nothing on 60 real notices, and it missed the one real case. We dropped the question.
- **Slow:** about 60 times slower than plain OCR; a few dense pages take up to 7 minutes. Hindi is not double-checked, handwriting is not read reliably.
- The answer keys were written with an AI assistant, the latest by it alone; nobody else has checked them.
- **No blind person has tested it yet.** The automatic accessibility check finds no violations, but that does not prove it is usable. The test plan is ready (`user_test/`).

## Next steps
Sessions with screen-reader users first. Then no more lost letterheads, a second check for Hindi, and faster reading.

## Reproduce
Demo: https://Sandeep0745.github.io/notice-reader/. Code: https://github.com/Sandeep0745/notice-reader. `python evaluate.py` recomputes all results from saved outputs in one to two minutes, without a GPU; `phase5/live.py` reads the pages again on a GPU. Scans are linked, not copied. Code and Patram 1.5: Apache 2.0.
