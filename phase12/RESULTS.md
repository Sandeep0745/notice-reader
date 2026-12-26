# Phase 12: the third locked test (26 December 2026)

30 new notices from 17 issuers, none used for the repairs of Phase 10. Rules: [RULES.md](RULES.md), written first. Code locked at 17:26, then the pages were drawn and opened, the draft key locked at 17:32, the final key at 22:11. The GPU run started about 19:05 and its output stayed unopened on Kaggle until the key was final. 328 facts, 72 table rows, 25 titles, 37 questions. `python phase12/score12.py --misses` recomputes everything.

| 30 new notices | Fully usable | Without counting headings | Facts | Table rows | Titles as headings | Seconds a page (mean / median) |
|---|---|---|---|---|---|---|
| **Our app, repaired** | **21** | 26 | 322 | 71 | 19 | **97 / 68** |
| **Patram 1.5 alone + one simple rule** | **21** | 27 | 321 | 71 | 18 | 128 / 119 |
| Patram 1.5 alone, asked plainly | 5 | 27 | 321 | 71 | 0 | 128 / 119 |
| PaddleOCR text | 3 | 14 | 310 | 56 | 0 | - |
| Tesseract | 2 | 7 | 279 | 17 | 0 | - |

**The repaired app does not beat the simple rule.** Three notices are usable only with our app, three only with the rule (sign test p = 1). On the pages we had seen, the same comparison was 48 against 38 of 60. Most of that lead did not carry over to new notices.

- **Against Patram asked plainly:** 21 against 5, on 16 notices only ours is usable, on none only Patram's (p = 0.00003). As before, all of it is headings.
- **Reading:** level. Facts 322 against 321 of 328, table rows 71 each.
- **Getting stuck:** Patram alone got stuck on q21 and lost the last date, the time and the contact address there. Our app read them. This is one page.
- **Time:** our app needs about a quarter less time a page on average (97 against 128 s; median 68 against 119 s).
- **Time until the answer is heard** (a calculation, 32 questions): 33 s with our app, 30 s with the simple rule, 45 s for Patram alone. The rule is sooner on 21 questions, ours on 8 (p = 0.024).
- **Warnings:** 3 of the 4 pages with a missed fact or row carry a warning, but so do 14 of the 26 pages without one. On q16 the address, telephone number and website were lost without any warning.
- **Six titles were missed** by our app: q01, q03, q15, q16, q19 and q24.

## Asking Patram for the title: failed its rule
On 89 pages seen before (`phase10/title.py`, rule fixed first in `phase10/RULES_TITLE.md`): 70 of 79 titles right (89%, 95% needed), 7 false titles on 10 pages without one (at most 1 allowed), and 1 title that our rules had missed (2 needed). The question stays out of the app.

## PubTabNet
This run also read 100 public tables again with that day's app and with Patram asked plainly. The results are in [phase13/RESULTS.md](../phase13/RESULTS.md).

## Limits
- **No person has checked the answer key.** It was written by an AI assistant from the scans. The same assistant compared the tables of 9 notices with the scans a second time and changed nothing.
- 30 notices are few: only a large lead could have shown up as more than chance.
- We had seen the pages as thumbnails while collecting them. Many issuers also appear in the earlier tests. First pages only, English only.
- The run took place in an interactive Kaggle session, because a background run waited 90 minutes for a GPU. The background run started later and was cancelled unread, as decided before any result was known.
- The public copy hides a university's bank account number printed on q22.
