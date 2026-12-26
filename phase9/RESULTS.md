# Phase 9: usable notices, answers at the top, crossed-out words (25-26 December 2026)

`python phase9/usable.py`, `python phase9/score_practice.py` and `python phase9/score9.py` recompute everything here from saved outputs, without a GPU.

## 1. How many notices come out fully usable?
A notice counts when every scored fact and every table row is right **and** its title is marked as a heading, so that a screen-reader user can jump to it.

| | Final test of Phase 7 (30 notices) | Phase 4 (40 notices, earlier app) |
|---|---|---|
| **Our app** | **17** | **31** |
| Patram 1.5 alone, asked plainly | 3 | 17 |
| PaddleOCR text | 0 | 12 |
| Tesseract | 0 | 12 |
| Without counting headings: our app / Patram alone | 21 / 21 | 31 / 33 |

- Only ours usable against only Patram's: 16 to 2 and 14 to 0 (sign test p = 0.0013 and 0.00012).
- **The whole gain comes from headings.** Without them we are level or slightly behind.
- **We chose this measure after seeing these two results.** That is why it was fixed in writing (`RULES.md`) before the new test in section 5.

## 2. At a glance: Patram says what each date is for
In Phase 8 we asked Patram for "the last date" and 7 of 15 answers were wrong: real dates with the wrong meaning. Now Patram lists the dates, times, fees and contacts and says what each is for, and plain code checks every entry:
- the value must stand on our page and in a second reading;
- Patram's words for it are shown only if they are printed beside that value, with no other date in between;
- otherwise the entry quotes the notice's own words around the value.

On the 30 pages of the Phase 7 test (**seen before, and the rules were made on them**), 10 of the 11 notices with a deadline have it in the list. Before the quotes were added it was 3 of 11, because Patram copied the example from our question ("last date to submit the form") and the check rejected it. The question takes 12.8 s a page (median).

## 3. Crossed-out words, asked in three strips
| | Whole page (Phase 8) | Three strips |
|---|---|---|
| Pages with a drawn pen line where Patram named the words | 13 of 19 | **36 of 46** |
| False claims on untouched pages | 1 of 46 | 1 of 46 |

These are the same pages with new lines, drawn by a program, so not real pen marks. The rule fixed in Phase 8 (at least 70% named, at most 1 false claim) is met, and the question is now in the app. The page tells the reader that a pen line may run through the words; it removes nothing.

## 4. A closer look at doubtful values: rejected
We cut out the lines around 16 doubtful places, enlarged them and asked Patram to copy them. **On such small strips it made things up**: a "Registered Office: 123 Main Street, Anytown, USA", an Australian website, wrong years. Out of 16 places it settled one wrong word rightly ("silt"), and it confirmed another misreading ("except" for the printed "expect"). So it is not in the app. Anyone who wants to use Patram on small crops should know this.

## 5. The locked test: 30 new notices from 19 issuers (26 December 2026)
Code locked at 09:33, key and scorer at 09:36, then one run on Kaggle (version 22, one T4 for each reader, 4-bit). 367 facts, 92 table rows, 27 titles, 48 questions. `python phase9/score9.py --misses --entries`.

| | Fully usable (of 30) | Without counting headings | Facts | Table rows | Titles as headings | Seconds a page (mean / median) |
|---|---|---|---|---|---|---|
| **Our app** | **17** | 22 | 350 | 85 | **18** | 111 / 94 |
| Patram 1.5 alone, asked plainly | 3 | 23 | **363** | **89** | 1 | 121 / 120 |
| PaddleOCR text | 0 | 11 | 337 | 62 | 0 | - |
| Tesseract | 1 | 6 | 312 | 39 | 0 | - |

- **Fully usable: 17 against 3.** On 14 notices only ours was usable, on none only Patram's (sign test p = 0.00012). This time the measure was fixed beforehand. The gain again comes from headings; without them we are level (22 and 23).
- **On facts and rows we are behind Patram alone.** 12 of our 17 missed facts are on z15, which our program could not read at all: `RecursionError`, a fault of ours. Patram alone read that page.
- **Time until the answer is heard** (calculated, 46 questions answered on both): median **16 s against 47 s**. Sooner on 40, later on 5, level on 1. Heard within 15 seconds: 20 of 48 against 6. The answer is on our page for 46 of the 48 questions, and on Patram's for all 48.

**At a glance did not pass its rule.** The rule asked for at least 95% right entries. Judged strictly against the scans, 7 of 86 are wrong (92% right):
- z29: the years "2018-2021" shown as a telephone number;
- z22 and z19: the interview dates and the exam dates shown as one day instead of a period;
- z30: two dates shown as "last date" without saying that a late fee is due by then;
- z19: a fee of Rs. 500 where the notice says 500+55=555; z04: a phone number with a cut-off second number.

With a mild reading of the rule (only the four plain errors) it would be 95.3%. We take the strict one. It also missed the most important date on z20, the last day to challenge the answer key. **Without the list our page is still sooner than Patram alone: median 29 s against 47 s on the same questions**, through headings and the list of dates at the end (worked out after the test).

The judging was done by the builder with an AI assistant, not by an independent person.

**Crossed-out words:** no false claim on 30 pages, so the question stays. But the one word that is really crossed out by pen ("IPS" on z29) was not noticed.

## 6. The second locked test: 30 other new notices (26 December 2026)
The crash and the faults of the list were repaired. Then 30 of the 63 notices left over from the first draw were drawn at random, the code was locked at 11:48, the key and the scorer at 11:50, and the test was run once (Kaggle version 23). Rules: `RULES2.md`. 297 facts, 94 table rows, 23 titles, 30 questions. `python phase9/score10.py --misses --entries`.

| | Fully usable (of 30) | Without counting headings | Facts | Table rows | Titles as headings | Seconds a page (mean / median) |
|---|---|---|---|---|---|---|
| **Our app** | **20** | **26** | **293** | **91** | **17** | 91 / 80 |
| Patram 1.5 alone, asked plainly | 6 | 24 | 284 | 87 | 2 | 126 / 118 |
| PaddleOCR text | 3 | 16 | 282 | 80 | 0 | - |
| Tesseract | 1 | 8 | 258 | 47 | 0 | - |

- On 14 notices only ours was usable, on none only Patram's (p = 0.00012). No page crashed.
- Patram alone got stuck on two pages (r03, r25). Ours read both, and that explains the lead in facts.

**At a glance failed again, narrowly.** 5 of 78 entries are wrong (93.6% right; the rule asked for 95%):
- r17: two sports times show only the afternoon session, not the morning one;
- r30: one entry cuts "without a late fee" down to "a late fee"; a second one is cut in the same way;
- r18: "continued till 18.11.2026" is shown as the single day.

The last two are arguable, and with both counted as right the list would have passed. We had promised ourselves the strict reading, and the judge is the builder, so doubts count against us. The list also missed the deadline on r28, because our code does not know dates written like "12-May-2025". **So the list is out of the app.** `engine/glance.py` stays only to recompute these tests.

**Crossed-out words:** again no false claim on 30 pages. None of these pages has a printed word crossed out by pen.

## 7. Both locked tests together, for the app as it is now
`python phase9/both.py`. Taking the list out changes nothing else on the pages. The listening times without it were worked out after the tests.

| 60 new notices | Fully usable | Without counting headings | Facts | Table rows | Titles as headings | Median time until the answer is heard |
|---|---|---|---|---|---|---|
| **Our app** | **37** | 48 | 643/664 | 176/186 | **35/50** | **31 s** |
| Patram 1.5 alone, asked plainly | 9 | 47 | 647/664 | 176/186 | 3/50 | 47 s |
| PaddleOCR text | 3 | 27 | 619/664 | 142/186 | 0/50 | 43 s |
| Tesseract | 2 | 14 | 570/664 | 86/186 | 0/50 | 40 s |

- Only ours usable: 28 notices. Only Patram's: none (sign test p = 0.000000007).
- **In reading we are level with Patram alone.** The gain is headings, and through them the shorter way to an answer.
- Time until the answer is heard is a calculation at 180 words a minute on 74 questions, not a test with people. Sooner than Patram alone on 56, later on 13, level on 5.

## Limits
- The app of the first test crashed on z15; today's app has not read that page again.
- Notice z21 prints three officials' e-mail addresses. In the public repository they are replaced by placeholders, the same in the key and in all outputs, so `key9.py` there does not match its checksum in `frozen/KEY_SHA256.txt`.
- The key, the scoring rules and the judging of the list are by one person with an AI assistant. The issuers of the two tests overlap.
- We had seen all pages as thumbnails while collecting them. English pages only, first pages only.
- On 15 of the 50 notices with a title, our page does not mark it as a heading either.
