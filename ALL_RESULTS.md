# All results, by test and version

The main results are in the [README](README.md). This page keeps the older and smaller ones. Each comes from the folder named beside it.

- **The two tests of Phase 9 (60 notices, none from CBSE)**, fully usable: 17 against 3, then 20 against 6 for Patram alone.
- **The same measure on our earlier tests:** 17 against 3 of 30 (Phase 7) and 31 against 17 of 40 (Phase 4). We chose the measure after seeing those two, which is why the latest tests were needed.
- **Phase 7 test (30 notices from 15 issuers), with the version of 25 December:**

| | Facts right (of 382) | Table rows right (of 38) | Titles as headings (of 30) | Seconds a page |
|---|---|---|---|---|
| Notice Reader | 357 | 26 | 23 | 92.8 |
| Patram 1.5 alone | 361 | 35 | 5 | 123.8 |
| PaddleOCR, plain text | 352 | 21 | 0 | 1.5 |
| Tesseract | 332 | 23 | 0 | 2.0 |
| PaddleOCR document mode (PP-StructureV3) | 253 | 26 | 21 | 2.7 |

  Two faults of ours caused the lost rows: one page crashed because the GPU was full, and one table lost a column. Both were repaired afterwards.

| Phase 7 test, right by kind of fact | Dates, times (65) | Amounts (13) | Phone, e-mail, web (47) | Reference and other numbers (106) | Names, other text (151) |
|---|---|---|---|---|---|
| Notice Reader | 64 | 9 | 43 | 99 | 142 |
| Patram 1.5 alone | 64 | 13 | 43 | 100 | 141 |
| PaddleOCR, plain text | 55 | 12 | 45 | 100 | 140 |
| Tesseract | 57 | 12 | 41 | 92 | 130 |
| PP-StructureV3 | 46 | 9 | 23 | 69 | 106 |

  Our four missed amounts are all on the page that crashed (x22). The kinds were sorted after the test. Phase 4 by kind: `python phase7/by_field.py`.
- **Main test in Phase 4 (40 notices, 34 from CBSE), with an earlier version of the app:**

| | Facts (315) | Table rows (88) | Titles as headings (22) | Seconds a page |
|---|---|---|---|---|
| Notice Reader, earlier version | 307 | 85 | 21 | 94.6 |
| Patram 1.5 alone | 308 | 84 | 2 | 118.6 |
| PaddleOCR, plain text | 303 | 73 | 0 | 1.4 |
| Tesseract, best of two modes | 302 | 20 | 0 | 2.5 |
| PP-StructureV3 | 262 | 46 | 7 | 2.3 |
| Docling + EasyOCR | 231 | 29 | 5 | 4.7 |

  An earlier version of this table gave Patram alone 292 facts. That run was held back by a shortcut of ours, which the app no longer uses ([correction](phase7/RESULTS.md)).
- **How soon does a listener hear the answer, on the Phase 7 pages?** The same calculation. For the 24 questions about a date, time or fee, by the shortest way through each page, the median is 33 s with our page, 49 s with Patram alone, 47 s with PaddleOCR text and 31 s with PP-StructureV3, which however lacks 14 of all 75 answers (ours lacks one). For contacts and places there is little or no gain over Patram alone, and hearing our whole page takes longer (172 s against 113 s). The layout was improved because of this measurement, so these pages were not new to it ([details](phase8/RESULTS.md)).
- **Smaller tests of earlier versions:** 12 fresh CBSE notices, 73 of 73 facts and 19 of 19 rows, a small and easy set. Five new documents from other bodies, 41 of 46 facts.
- **Public benchmark, 100 PubTabNet tables, also with an earlier version:** TEDS 0.942, against 0.944 for Patram alone and 0.867 for PP-StructureV3. "Patram alone" here still used our old shortcut, which helped it: asked plainly, it gets 0.912 ([correction](phase13/RESULTS.md)).
- **Speed and memory** (Phase 7 test, one Tesla T4 for each copy of the app, 4-bit): mean 92.8 s a page, median 84.5 s, about 0.65 pages a minute. In the latest tests the mean was 101 s and the median 86 s, with one more question to Patram that has since been dropped. Patram used up to 8.6 GB and PaddleOCR up to 5.6 GB.
- **What quantisation does** (Patram alone on the 40 notices of Phase 4, with our old shortcut):

| | Half precision, two T4 | 4-bit (nf4), one T4 |
|---|---|---|
| GPU memory | 17.5 GB | 8.6 GB |
| Got stuck repeating itself | 2 of 40 pages | 11 of 40 pages |
| Facts right, all 40 pages (of 315) | 292 | 229 |
| Facts right, the 29 pages where neither got stuck (of 238) | 230 | 229 |
| Table rows right, the same 29 pages (of 82) | 77 | 77 |
| Seconds a page, the same 29 pages | 57 | 47 |

  So 4-bit reads as accurately and a little faster, but got stuck far more often. The app has since dropped that shortcut and runs in 4-bit; on the 30 final-test pages it got stuck on one (x22), and the second try then read it. 
- **Today's app in 4-bit, and a slightly earlier version in half precision**, on the same 30 pages of the Phase 7 test (seen before, so not a test score):

| | Half precision, two T4 | 4-bit, one T4 |
|---|---|---|
| Facts right (of 382) | 373 | 371 |
| Table rows right (of 38) | 35 | 35 |
| Titles as headings (of 30) | 21 | 24 |
| Seconds a page, mean / median | 112.2 / 77.8 | 104.7 / 68.4 |

  The accuracy is level, and 4-bit needs one GPU instead of two. Before its last repair, 4-bit had 353 facts: the 18 others are all on one dense poster, which half precision read at once ([details](phase8/RESULTS.md)).
- **Cost:** about $9 per 1,000 pages, counting only the GPU at [Google's list price](https://cloud.google.com/products/compute/gpus-pricing) of $0.35 an hour per T4 (read on 24 December 2026).
- **Automatic accessibility check** (axe-core, WCAG 2.1 A and AA): no violations on the pages of the 40-notice test or the app. That does not prove the pages are usable.
- **Does Patram say so when a value is not on the page?** We painted over 30 dates, times and fees and asked for them. In 25 cases it answered "Not stated", in 3 it gave another value from the page, and in 2 it still gave the printed one.
- **Tried and left out: JSON fields** (issue date, last date, time, fee, phone, website). On 17 new CBSE notices all 54 values shown were right, but on the 30 varied notices of the Phase 7 test 7 of 15 last dates were wrong. A wrong deadline is too harmful ([details](phase8/RESULTS.md)).
- **Tried and removed (Phase 7):** a list of key facts (last date, fee, contact and so on) at the top of each page. In the Phase 7 test 19 of the 157 answers shown as certain were wrong, so we took it out.

