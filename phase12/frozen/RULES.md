# Rules of the third locked test (written 26 December 2026, before the code was locked and before any of its pages was opened)

**Why.** In the two tests of 26 December one simple heading rule on Patram's own output did as well as our app (38 against 37 of 60). We then repaired our headings on those same pages. This test asks whether the repaired app beats Patram alone **and** Patram alone with that rule, on notices nobody used for the repairs.

**Pages.** 30 of the 33 fitting notices that the two earlier draws left over, drawn at random with a fixed seed (`choose3.py`), at most 4 from one issuer. We had seen all of them as thumbnails while collecting, none of them larger. Many issuers also appear in the earlier tests. First pages only.

**Order.** 1. Lock the code. 2. Draw and open the pages, write the key. 3. The GPU run may start before the key is ready, because it does not use the key. **Its output is not downloaded or opened before the key and the scorer are locked.** 4. Score once. 5. Report whatever comes out.

**Compared.** Our app; Patram 1.5 alone, asked plainly; Patram alone + the simple rule of `phase10/simple_rule.py`, unchanged; PaddleOCR text; Tesseract. Same 4-bit weights and GPU type.

**Main measure:** fully usable notices (`phase9/usable.py`), our app against **Patram alone + the rule**, with an exact sign test on the notices where they differ. The count without headings is always given beside it.

**What we will say.** "Better than the simple rule" only if p < 0.05. If our app is ahead but p is larger: "ahead, but this can be chance". If it is level or behind, we say that. With 30 notices only a large lead can reach p < 0.05.

**Also reported.** Facts, rows, titles, calculated time until the answer is heard, seconds a page, pages where a tool got stuck or failed, and pages with a missed fact and no warning.

**Changes to the key** after the lock are allowed only for a mistake against the scan, for every tool alike, and each one is listed.

**A failed run** (machine or set-up, before results were looked at) may be repeated and is reported.
