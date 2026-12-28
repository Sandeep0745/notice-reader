# Notice Reader

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Model: Patram 1.5](https://img.shields.io/badge/Model-Patram_1.5-555555)

> **A scanned notice goes in. A page a screen reader can use comes out**, and it says which dates, times and amounts it is not sure about.

Many Indian education notices are published as pictures of paper. A screen reader finds nothing in them. Plain OCR gives back the words, but not the table or the headings, so a blind student hears a date sheet as a stream of numbers. Notice Reader gives back one web page with real headings, real tables, and a "Reading check" at the top.

> **A mistake can go unnoticed**, so check important dates with whoever sent the notice. **No blind or low-vision person has tested it yet**; the plan is in [user_test/](user_test/README.md).

Built on [Patram 1.5](https://huggingface.co/bharatgenai/Patram1.5-7B) for the **BharatGen Patram Innovision Hackathon 2026**, Track 4 (Built for Bharat).

**Contents:** [Demo](#demo) · [Quickstart](#try-it-without-a-gpu) · [Features](#features) · [Architecture](#how-it-works) · [Results](#results) · [Tests](#tests) · [Limits](#limits) · [Track requirements](#where-to-find-what-the-track-asks-for)

## Demo

| What | Where | Needs |
|---|---|---|
| [Demo page](https://sandeep0745.github.io/notice-reader/) | Three real notices, read earlier (it does not read new files) | A browser |
| Web app, replaying saved readings | [Try it without a GPU](#try-it-without-a-gpu) | Python 3.11 or later |
| Your own document, on Kaggle | [notice_reader.ipynb](notice_reader.ipynb) | A free Kaggle GPU and a Hugging Face account |
| Write-up, two pages | [WRITEUP.pdf](WRITEUP.pdf) | |

## Try it without a GPU
Three real CBSE circulars are replayed from saved Patram readings. Fetching them needs the internet.

```bash
pip install -r requirements.txt
python fetch_pages.py samples
cd app
python web.py --saved samples/readings.json
```

Then:
1. Open http://127.0.0.1:7860 and upload `app/samples/date_sheet.pdf`.
2. Read the "Reading check" at the top of the result.
3. Move through the page by heading and by table, as a screen-reader user would.

In this mode a new document is refused, never guessed. On Windows, set `PYTHONUTF8=1` first (PowerShell: `$env:PYTHONUTF8=1`). The command-line reader can replay the same file:

```bash
python reader.py samples/date_sheet.pdf --saved samples/readings.json -o notice.html
```

## Read a new notice
Needs one GPU with 16 GB of memory (we used a Tesla T4), [Tesseract](https://tesseract-ocr.github.io/tessdoc/Installation.html), and a free Hugging Face account that has accepted Patram's terms on its model page.

```bash
pip install -r requirements-gpu.txt
hf auth login
cd app
python web.py                                  # the web app, http://127.0.0.1:7860
python reader.py notice.pdf -o notice.html     # or one file
```
The model revision is fixed in the code. Patram runs in 4-bit and used up to 8.6 GB. With the setting `NOTICE_FULL=1` it runs in half precision instead, which needs about 18 GB on two GPUs. In our last runs loading took about 3 minutes, download included.

**Optional second checker, PaddleOCR.** It removes most false alarms (102 marks became 16 on 40 test pages, which we had already seen by then). It needs its own environment and up to 5.6 GB on the same GPU; on a laptop processor it was too slow, and the app then carries on without it. On Linux, in the repository folder:
```bash
pip install uv
uv venv --python 3.11 app/paddle-env
uv pip install --python app/paddle-env/bin/python -r requirements-paddle.txt
uv pip install --python app/paddle-env/bin/python paddlepaddle-gpu==3.3.1 --index-url https://www.paddlepaddle.org.cn/packages/stable/cu126/
```

**On Kaggle (free GPU, nothing to install):** upload [notice_reader.ipynb](notice_reader.ipynb), choose *GPU T4 x2*, turn the internet on, add your Hugging Face token as a secret called `HF_TOKEN`, and run all. It reads a sample with today's app; put your own file or a web address in cell 3. The last cell can repeat the Phase 7 test. The notebook also has steps for Colab, which we have not tried.

## Features
- **A structured page, not a block of text:** headings and tables that a screen reader can navigate, in one self-contained HTML page.
- **A second opinion on values:** dates, times, amounts, numbers and e-mail addresses are compared with Tesseract's own readings (and PaddleOCR's, if installed). Doubtful ones are marked, never silently corrected.
- **Meaning checks:** warns when a word such as *not*, *unless*, *only*, *before* or *after* is lost, added or changed, or when a weekday does not fit its date.
- **Recovery:** a missing piece is asked for again; a page on which the model gets stuck is read again in another way.
- **Questions about the page:** answers are checked against the second readings, or the app says the page does not say.
- **Web app and command line:** PDF, JPG, PNG or TIFF; the web app takes up to 20 pages and 20 MB per file.

## How it works
```mermaid
flowchart TD
    A[Scanned notice] --> B[Page picture, 200 dpi]
    B --> C[Patram 1.5<br/>simple HTML]
    B --> D[Tesseract, two readings<br/>PaddleOCR if installed]
    C --> E[Engine<br/>compares values, rows and wording]
    D --> E
    E --> F{Words or lines missing,<br/>or model stuck?}
    F -- yes --> G[Read the piece or page again]
    G --> E
    F -- no --> H[Accessible HTML page<br/>with a Reading check]
```

1. **Patram 1.5** reads the page picture (200 dpi) into simple HTML. It is not allowed to write layout tags, which saves time.
2. **Tesseract** reads the page twice, on its own. A third reading of a cleaned picture, and PaddleOCR if installed, may confirm a value but never mark one as doubtful. They also help to notice missing words.
3. **The engine** (`engine/engine.py`, plain Python) compares every date, time, amount, number and e-mail address, checks that each table value stands beside the right row, and looks for merged labels that do not fit their row. It also warns when a small word that turns the meaning around (not, no, unless, only, before, after) is lost, added or changed, when the second readings agree on another word than ours, when a weekday does not fit its date, and when a sentence is found in none of the second readings. Words that Patram itself marks as crossed out are announced, not removed. If a PDF has real text inside, that text is used as one more reading.
4. **Second try.** If words are missing, Patram is asked for that piece again, and it is shown at the end of the page. If printed lines or a column are missing, or Patram got stuck repeating itself, the whole page is read again with all tags allowed. If much is still missing, Patram gets a slightly smaller picture, and then the page in two halves. The most complete reading is kept.
5. **One accessible page.** One short line at the top says how many values matched and links to what needs confirming. A list at the end quotes the dates, times and amounts with the words around them, deadlines first, each linked to its place. The engine never corrects a value silently. A doubtful one is marked, with the other reading beside it when there is one. Readers can also ask Patram a question about the page.

## Technology stack
| Layer | Technology |
|---|---|
| Reading model | Patram 1.5 7B (BharatGen), 4-bit, through Transformers and bitsandbytes |
| Second readers | Tesseract; PaddleOCR (optional, separate environment) |
| Comparison engine | Python (`engine/`), BeautifulSoup, pyspellchecker |
| Web app | Flask; a Gradio version for Hugging Face Spaces in `space/` |
| Page rendering | pypdfium2, Pillow |
| Testing | Test scripts run by `run_tests.py`; Playwright and axe-core |

## Modes and configuration
| Mode | Command (in `app/`) | Needs |
|---|---|---|
| Replay | `python web.py --saved samples/readings.json` | No GPU |
| Live, 4-bit (default) | `python web.py` | One 16 GB GPU, `hf auth login` |
| Live, half precision | `NOTICE_FULL=1` set, then `python web.py` | About 18 GB on two GPUs |

| Setting | Purpose | Default |
|---|---|---|
| `--port` | Port of the web app | `7860` |
| `HF_TOKEN` | Hugging Face token; on Kaggle, a secret with this name | unset |
| `NOTICE_FULL` | `1` runs Patram in half precision | unset (4-bit) |
| `NOTICE_PADDLE_PYTHON` | Python that has PaddleOCR installed | `app/paddle-env` |
| `NOTICE_HEAR_FIRST` | `1` turns on the "Hear this first" section, which [did not pass our test](phase13/RESULTS.md) | off |

## What Patram 1.5 does here
| Task | How | How well |
|---|---|---|
| Reads the page into simple HTML | Layout tags are forbidden while it writes: this saves time, keeps tables as tables, and sometimes costs a letterhead | 524 of 542 facts, against 537 when asked plainly; on public tables see [Results](#results) |
| Reads a missing piece again | Asked for "the block that contains the word ..." | Won back 5 facts in the Phase 7 test |
| Reads a page again when it got stuck or skipped lines | All tags allowed, then a smaller picture, then two halves | Patram alone got stuck on 3 of the 140 pages of our last four tests; ours read all three |
| Answers questions about the page, or says that the page does not say | The answer is checked against the second readings | Said "Not stated" for 25 of 30 values we had painted over |

**Tried and rejected, each by a rule fixed beforehand:** six fields as JSON (7 of 15 last dates wrong); a list of dates with their purpose at the top (92% and 94% right, 95% needed); reading small enlarged strips again (Patram invented text, once a street address in the USA). Asking for the title (89% right, 95% needed). A section "Hear this first", for which Patram pointed at the sentence that says what to do (87% of its entries right, 95% needed). **Dropped to save time:** asking for words crossed out by pen. Patram named 36 of 46 lines that we drew, but found nothing on 60 real notices and missed the one real case.

## Results
**What we measured.** Our latest test, 27 December 2026: 50 new notices from 37 websites of Indian universities, school boards and education bodies. Rules and code were locked before the pages were opened, the answer key and scoring before any result was opened, and the test was scored once.

| | Fully usable notices (of 50) | Facts right (of 542) | Table rows right (of 174) | Titles as headings (of 45) | Seconds a page, mean / median |
|---|---|---|---|---|---|
| **Notice Reader** | **36** | 524 | 172 | **41** | 115 / 83 |
| Patram 1.5 alone + one simple rule | **36** | 537 | 172 | 36 | 124 / 119 |
| Patram 1.5 alone | 8 | 537 | 172 | 4 | 124 / 119 |
| PaddleOCR, plain text | 1 | 522 | 83 | 0 | about 1.5 |
| Tesseract | 0 | 482 | 65 | 0 | about 2 |

*Fully usable* means: every fact and table row we check is right, and the title is a heading that a screen-reader user can jump to. The seconds of the two OCR tools are from our Phase 7 test. The app was tested with a section that has since been switched off (see below); that changes none of the first five columns and saves about 12 seconds a page.

**What this says, and what it does not.**
- **Headings make the difference:** 36 usable notices against 8 with Patram's plain output (sign test, p < 0.000001). In our last four tests together, as tested each time: 94 of 140 against 22.
- **One simple rule does as well as our code.** It turns each line of Patram's output that starts with "Subject" or holds a word such as "notice" into a heading. We found this ourselves, made the rule the main rival of our last two tests, and got a tie both times: 21 to 21 and 36 to 36 (together with the two tests before, 94 to 95 of 140).
- **We tried to pull ahead and did not.** A new section at the top, "Hear this first", read out deadlines, times, fees and what to do. By our calculation it brought answers 6.9 seconds sooner than the rule, which may be chance (p = 0.22), and only 87% of its entries were right. Our rule, fixed beforehand, asked for 95%, so it is switched off ([details](phase13/RESULTS.md)).
- **What did improve on new notices:** our heading repairs. The engine from before them would have made 30 of the 50 notices usable, today's makes 36, and it marks 41 titles as headings instead of 32 (p = 0.004).
- **Where we are worse:** our app missed 18 facts, Patram asked plainly 5. To save time we forbid Patram to write layout tags, and then it now and then leaves out a letterhead or a signature.
- **What else our code adds:** a second try when Patram gets stuck (3 of 140 pages), and warnings on doubtful values. The warnings are far from perfect: 22 of 40 pages without a scored mistake carry one too.
- **No person has checked the answer key** of this test; it was written from the scans by an AI assistant.

**No blind or low-vision person has tested it yet.** The plan is in [user_test/](user_test/README.md).

### Detailed reports
| What | Where |
|---|---|
| 40 new notices against five other tools; speed, memory, cost, 4-bit | [phase4/RESULTS.md](phase4/RESULTS.md) |
| Fixes after that test, planted mistakes, 12 fresh notices, PubTabNet | [phase5/RESULTS.md](phase5/RESULTS.md) |
| Our own README on a clean machine, five new documents, one Hindi page | [phase6/RESULTS.md](phase6/RESULTS.md) |
| Phase 7 test on 30 new notices, the fair test of Patram alone, a correction, missing text, and the last repairs | [phase7/RESULTS.md](phase7/RESULTS.md) |
| The latest version: new warnings, listening time, changed and crossed-out words, JSON fields on 17 new notices, painted-over values, worse pictures, half precision | [phase8/RESULTS.md](phase8/RESULTS.md) |
| Two earlier tests, 60 new notices; answers at the top (rejected), crossed-out words in strips, a closer look at doubtful values (rejected) | [phase9/RESULTS.md](phase9/RESULTS.md) |
| **The latest test, 50 new notices**; "Hear this first" (rejected); what each part adds; a correction of our PubTabNet figure | [phase13/RESULTS.md](phase13/RESULTS.md) |
| The test before, 30 new notices, against the simple rule; asking Patram for the title (rejected) | [phase12/RESULTS.md](phase12/RESULTS.md) |
| The simple rule, and the repairs of 26 December | [phase10/RESULTS.md](phase10/RESULTS.md) |
| How it was built | [phase1](phase1/RESULTS.md), [engine](engine/RESULTS.md), [app](app/RESULTS.md) |
| How many notices are only pictures | [evidence/](evidence/notice_survey.csv) |

### All tests of new notices
Fully usable, with the app as it was at the time:

| | Our app | Patram alone + the rule | Patram alone |
|---|---|---|---|
| **Latest test (50)** | 36 | 36 | 8 |
| The test before (30) | 21 | 21 | 5 |
| The two before that (60) | 37 | 38 | 9 |
| Phase 7 (30) | 17 | 16 | 3 |
| Phase 4 (40) | 31 | 31 | 17 |

### By kind of fact
**By kind of fact** (Phase 7 test, 30 notices, sorted after the test; our four missed amounts are on one page that crashed, since repaired):

| | Dates, times (65) | Amounts (13) | Phone, e-mail, web (47) | Reference and other numbers (106) | Names, other text (151) |
|---|---|---|---|---|---|
| Notice Reader | 64 | 9 | 43 | 99 | 142 |
| Patram 1.5 alone | 64 | 13 | 43 | 100 | 141 |
| PaddleOCR, plain text | 55 | 12 | 45 | 100 | 140 |

### Public benchmark, speed and cost
**Public benchmark:** on 100 PubTabNet tables our app reaches TEDS 0.942, Patram 1.5 asked plainly 0.912 and PP-StructureV3 0.867. The lead over Patram is not proven (95% range -0.001 to +0.068). It comes mostly from 3 tables that Patram, asked plainly, did not write as tables; with layout tags forbidden that never happened. Earlier versions of this page gave Patram alone 0.944; that was the first answer inside our app, not Patram asked plainly ([correction](phase13/RESULTS.md)).

**Speed and cost** (one Tesla T4, 4-bit): a mean of 115 s and a median of 83 s a page in the latest test (103 s without the question that has since been dropped), about 0.6 pages a minute. About $10 per 1,000 pages, counting only the GPU at [Google's list price](https://cloud.google.com/products/compute/gpus-pricing) of $0.35 an hour (read on 24 December 2026). Patram used up to 8.6 GB and PaddleOCR up to 5.6 GB.

**What quantisation does** (30 pages seen before, so not a test score):

| | Half precision, two T4 | 4-bit, one T4 |
|---|---|---|
| Facts right (of 382) | 373 | 371 |
| Table rows right (of 38) | 35 | 35 |
| Seconds a page, mean / median | 112 / 78 | 105 / 68 |

**Accessibility check** (axe-core, WCAG 2.1 A and AA): no violations on the pages of the 40-notice test or the app. That does not prove the pages are usable.

More numbers, from every test and version: [ALL_RESULTS.md](ALL_RESULTS.md).

## Reproduce the results
`evaluate.py` also needs `numpy`, which `requirements.txt` does not list yet.

```bash
pip install -r requirements.txt numpy
python evaluate.py              # recomputes all our test results from saved outputs: no GPU, no internet, one to two minutes
python evaluate.py --misses     # and every single miss
```
The older parts rescored to the same numbers on Windows (Python 3.13) and Linux (Python 3.14). On 25 December we followed this README from `git clone` on a clean Kaggle machine and repaired the one thing that broke ([phase7/RESULTS.md](phase7/RESULTS.md)); an earlier version had gone through the same check ([phase6/RESULTS.md](phase6/RESULTS.md)). To make the readings again instead of trusting ours, on a GPU:
```bash
python fetch_pages.py phase4 phase5      # downloads the original public notices
python phase5/live.py --set new          # 12 pages
python phase5/live.py --set phase4       # 40 pages
python fetch_pages.py phase7 && python phase5/live.py --set phase7       # the 30 pages of the Phase 7 test
python fetch_pages.py phase13 && python phase5/live.py --set phase13     # the 50 pages of the latest test (add --alone for Patram without our code)
python fetch_pages.py phase12 && python phase5/live.py --set phase12     # the 30 pages of the test before
python fetch_pages.py phase9 && python phase5/live.py --set phase9       # 30 of the tests before that
python fetch_pages.py phase9b && python phase5/live.py --set phase9b     # the other 30
```
These use today's app, so they will not give exactly the Phase 4 and 5 numbers; another GPU or library version can also change a few words. The `frozen` folders in `phase4/`, `phase5/`, `phase6/`, `phase7/`, `phase9/`, `phase12/` and `phase13/` hold the code and keys as they were before each run, most of them with checksums. In one key each of Phases 7, 9 and 13 some phone numbers and e-mail addresses are hidden, so these files no longer match their checksums ([why](phase7/RESULTS.md)). `python fetch_pages.py phase7` downloads the notices of the Phase 7 test (it works from our computer; on Kaggle several of the sites do not answer).

## Tests
```bash
pip install -r requirements-dev.txt
python -m playwright install chromium     # on a new Linux machine add --with-deps
python fetch_pages.py
python run_tests.py                       # no GPU needed; 15 of 15 passed on Windows, Python 3.13, 28 December 2026
```
Tesseract must be installed. If a site does not send one of the scans (on Kaggle, ugc.gov.in did not), the tests still run.

## Limits
Known limitations, from our own tests.

- **Mistakes can go unnoticed.** In the Phase 7 test, 12 facts were missed on pages that were read and had no fault of ours. A warning named only one of them; a check added later marks two more. Most are a misread letter or a missing line; none is a wrong date or amount. In the 40-page test, 5 of 11 misses had no warning. On the small, blurry PubTabNet pictures it was worse: of 84 number cells with changed digits, 52 had no warning, and none of the 95 with a missing or misplaced number had one. No warning does not mean no mistake. Check important dates with whoever sent the notice.
- **A changed word is not always noticed.** When we changed single words ourselves ("may" for "must", another weekday), 75% were marked on the final-test pages, but only 4 of 44 Roman numerals ([details](phase8/RESULTS.md)).
- **Crossed-out words** can be missed. Patram found 36 of 46 lines that we drew by program, but not the one word that was really crossed out in 60 real notices. The app no longer asks for them, and an earlier version showed a crossed-out exam centre as valid.
- **Headings are not always found.** In the latest test 4 of 45 titles were not marked as headings.
- **Text can still be left out.** In the latest test 12 facts in the letterheads and signatures of three notices were missing; one of the three pages had no warning. When we removed pieces of text ourselves, the app noticed 96% or more of those with 20 words or more, but only 22% of lines with up to 3 words and 14% of single table cells. Those pages had been seen before. In the Phase 7 test the check won back 5 facts, but missed most of a lost table column and part of a letterhead.
- **Dense posters are the hardest.** On one conference poster (x02) a tiny change in the picture made Patram read only the headings, and 18 of 27 facts were lost, with a warning. The app now reads such a page again in two halves and got all 27, but it takes almost 7 minutes, and we have seen this repair work on one poster only ([details](phase8/RESULTS.md)).
- **Some pages are very slow.** One dense fee table takes about 7 minutes, because Patram gets stuck on it before the second try succeeds.
- English and mixed-English pages. Hindi words are not double-checked. On the one Hindi page we scored, all 11 facts were right, but one ordinary word was misread twice. Handwriting is not read reliably.
- The answer keys were written with an AI assistant, the latest one by it alone, and nobody else has checked them.
- Slow, and needs a GPU with 16 GB.
- Do not upload identity cards, bank papers or medical records. Uploaded files stay in the memory of the computer that runs the app and are deleted about an hour after they are read. The app has no login; do not put it on the open internet as it is.

## Repository layout
```
app/          web app, command-line reader, saved samples, tests
engine/       comparison engine, checks and tests
space/        Hugging Face Space version
docs/         static demo page
phase1/ ...   each test round: rules, pages, keys, outputs, results (phase1 to phase13)
evidence/     survey of how many notices are only pictures
user_test/    plan for testing with screen-reader users
evaluate.py   recomputes the test results from saved outputs
run_tests.py  runs the tests that need no GPU
```

## Data and licences
- Our code: Apache 2.0 ([LICENSE](LICENSE)).
- Patram 1.5: Apache 2.0, by BharatGen; downloaded from its own page, not included here.
- The notices are public documents of the bodies that issued them. We found no reuse licence, so the scans are not included. `sources.json` files hold the links and `fetch_pages.py` downloads them. The saved outputs do contain their text.
- [PubTabNet](https://github.com/ibm-aur-nlp/PubTabNet) annotations: CDLA-Permissive-1.0. 100 of its answers are inside `phase5/phase5_results.json`.
- Only public documents were used, and no benchmark data was used for training or tuning.

## Where to find what the track asks for
| Asked for | Where |
|---|---|
| A working product | [Demo page](https://sandeep0745.github.io/notice-reader/) with saved readings, [Try it without a GPU](#try-it-without-a-gpu), or [notice_reader.ipynb](notice_reader.ipynb) on a free Kaggle GPU for your own document |
| One script that prints the results | `python evaluate.py` |
| At least 30 target documents, accuracy per field | 50 in the latest test, 90 in the three before, 30 in Phase 7, 40 in Phase 4: [by kind of fact](#by-kind-of-fact) |
| Public benchmark | PubTabNet, 100 tables: [Results](#results) |
| Pages a minute, response time, cost, memory, quantisation | [Results](#results) |
| Failures | [Limits](#limits) |
| Write-up, two pages | [WRITEUP.pdf](WRITEUP.pdf) |
