# Rules of the Phase 9 test (written 25 December 2026, before the code was locked and before any tool had read the new pages)

**Pages.** Scanned notices in English from public websites of Indian school boards, universities and districts, none used before (checked by address and checksum), at most 2 from one issuer; first pages only. All fitting pages are listed in `choose.py`, and 30 are drawn from them at random with a fixed seed. Left out: application forms, cover pages, law texts, result lists with names of private people, pages mostly in another language, pages that show mobile numbers of private people or are mainly about named students, and pages whose print cannot be read by eye. The choice is made on small thumbnails by these rules, before any tool reads the pages. Real phone photos of printed notices form a separate group with its own table.

**What was seen before the lock.** Thumbnails of the pages were seen by us while choosing, before the code was locked. No text of them was used for the code.

**Order.** 1. Lock the code (checksums). 2. Open the pages, write the key. 3. Lock key and scorer. 4. Run once. 5. Report whatever comes out.

**Compared.** Our app and Patram 1.5 alone (asked plainly, same 4-bit weights, same GPU type), also PaddleOCR text and Tesseract.

**Main measure: fully usable notices.** Every scored fact and table row right, and the title marked as a heading (`usable.py`). It was chosen after two earlier tests, where the gain came from headings only; so the same count without headings is always given beside it. Compared with an exact sign test on the notices where the two differ.

**Second measure: time until the answer.** Questions: last date, time, fee, contact. Calculated listening time as in `phase7/listening.py`. An answer in "At a glance" counts only when the entry says rightly what the value is for.

**Third: At a glance.** Each entry is judged right or wrong (value and purpose). **It stays in the app only if at least 95% of the entries are right and no date is wrongly called a deadline.** Otherwise it is taken out, and that is reported.

**Also reported.** Facts, rows, titles, wrong facts without a warning, pages where a tool got stuck, seconds a page.

**A failed run** (a crash of the machine or our set-up, before results were looked at) may be repeated and is reported. Nothing is repaired between the lock and the score.

## Added on 26 December, still before the code was locked and before any test page was opened
- **At a glance now quotes.** An entry shows Patram's purpose only when the page proves it, otherwise the notice's own words around the value, or just the kind of contact. An entry is **wrong** if its value is misread, if a purpose does not belong to the value, or if the quoted words are misread so that the meaning changes or belong to another value. An entry that is true but of little use is counted separately as "of little use".
- **Crossed-out words** are asked for each third of the page. The question stays in the app only if it makes a false claim on at most 1 of the 30 pages. (Practice: words named on 36 of 46 pages with a drawn line, 1 false claim on 46 untouched pages.)
- **The closer look is out**: on small enlarged strips Patram invented text in the practice run.
- The scorer `score9.py` is locked together with the key. PP-StructureV3 is not run this time.
