# Rules of the fourth locked test (written 26-27 December 2026, before the code was locked and before any test page was opened)

**Question.** Does the app with "Hear this first" and the repaired headings help a listener more than Patram's own output with a simple heading rule, on notices nobody used while building it?

**Pages.** 50 scanned English notices from public websites. 414 new scans were collected (`pick13.py`), put in a fixed random order with at most 2 from one site (`draw.py`), and screened on thumbnails by the written reasons in `ELIGIBLE.txt`. The first 50 that fit are the test. First pages only. None was used or looked at in an earlier phase; some issuers were.

**Order.** 1. Lock the code. 2. Open the pages, write the key. 3. The GPU run may start before the key is ready, but its output is not downloaded or opened before key and scorer are locked. 4. Score once. 5. Report whatever comes out.

**Compared.** Our app; Patram 1.5 alone, asked plainly; Patram alone + the simple heading rule (`phase10/simple_rule.py`, unchanged). Same 4-bit weights and GPU type. Also PaddleOCR text and Tesseract.

**Two main measures, our app against Patram alone + the rule.** Each needs p < 0.025, because there are two.
1. **Fully usable notices**: every scored fact and table row right, and the title marked as a heading. Exact sign test on the notices where the two differ.
2. **Seconds until the answer is heard**, over the questions what to do, last date, time, fee or amount, and contact, by the calculation of `measure.py`: 180 words a minute, always the shortest way through the page, and 120 seconds for every tool when the right answer is not on its page. Compared notice by notice with a sign-flip test on the mean difference (100,000 draws), because questions on one notice belong together. We chose seconds and not "heard within 20 seconds" after trying both on pages seen before, where seconds told the tools apart more clearly; the share within 20 seconds is reported too.

**Checked by eye.** Every entry of "Hear this first" is judged against the scan. It is wrong if a value is misread, if it is not the whole printed sentence or row, or if a label ("What to do", "For") is wrong. **If fewer than 95% are right, the section leaves the app.**

**What each part adds** (from the same readings, no new GPU run): the app without "Hear this first"; without the heading repairs of Phases 10 and 13; without Patram's pointers; and without the second readings.

**Also reported.** Facts, rows, titles, median time, seconds a page, pages where a tool got stuck or failed, pages with a mistake and no warning.

**Not shown by this test.** The times are a calculation, not a test with people. The key is written by an AI assistant. Unless a person checks it, that is said.

**What is different from "At a glance".** That list failed twice and was to stay out for good. This is another design: it never cuts a quote and never words anything itself. Its builder was asked to study the failed experiments again, and this test decides whether it stays.
