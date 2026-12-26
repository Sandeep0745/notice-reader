"""python evaluate.py: recomputes our test results from the saved outputs of each tool. No GPU, no internet, one to two minutes.
python evaluate.py --misses also lists each miss. To read the pages again on your own GPU, see phase5/live.py."""
import os, pathlib, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding="utf-8", errors="replace")          # so that sending the output to a file also works on Windows
R = pathlib.Path(__file__).resolve().parent; env = dict(os.environ, PYTHONUTF8="1"); more = "--misses" in sys.argv[1:]
PARTS = (("1. FINAL TEST: 30 new notices from 15 issuers, code and key locked first (Phase 7)", "phase7", ["score_test.py"]),
         ("2. The same 30 pages after two repairs. Pages already seen, so not a test score", "phase7", ["score_recheck.py"]),
         ("3. The earlier test: 40 new notices, code and key frozen first (Phase 4)", "phase4", ["report.py"]), ("4. The same 40 pages after two fixes. Pages already seen, so not a fair test", "phase5", ["after_fixes.py"]),
         ("5. The fair baseline: Patram 1.5 alone on the 40 notices, asked plainly (Phase 7)", "phase7", ["score_baseline.py"]),
         ("6. Mistakes put in on purpose: does the page mark them?", "phase5", ["planted.py"]), ("7. 12 fresh notices and the public PubTabNet benchmark (Phase 5)", "phase5", ["score_phase5.py"]),
         ("8. Did the warnings catch real mistakes in the PubTabNet tables?", "phase5", ["table_errors.py"]), ("9. The README followed on a clean machine, five new documents and one Hindi page (Phase 6)", "phase6", ["score_phase6.py"]),
         ("10. Both big tests by kind of fact: dates, amounts, contacts, numbers, names", "phase7", ["by_field.py"]), ("11. How long until a listener hears the answer? A calculation, no people (Phase 8)", "phase7", ["listening.py"]),
         ("12. Lost or added small words such as 'not', and sentences the notice does not have, put in on purpose (Phase 8)", "phase7", ["planted_meaning.py"]), ("13. Patram's JSON fields on 17 new notices, painted-over values, worse pictures, and today's app (Phase 8)", "phase8", ["score8.py"]), ("14. One dense page read again after a repair. Page already seen (Phase 8)", "phase8", ["score_again.py"]), ("15. Single words changed on purpose, such as 'may' for 'must' (Phase 8)", "phase8", ["planted_words.py"]), ("16. Words crossed out by hand: does Patram see them? (Phase 8)", "phase8", ["score_crossed.py", "--show"]),
         ("17. How many notices come out fully usable? The two earlier tests (Phase 9)", "phase9", ["usable.py"]), ("18. FIRST LOCKED TEST OF PHASE 9: 30 new notices from 19 issuers", "phase9", ["score9.py"]), ("19. SECOND LOCKED TEST OF PHASE 9: 30 other new notices", "phase9", ["score10.py"]), ("20. BOTH LOCKED TESTS TOGETHER: 60 new notices, for the app as it is now", "phase9", ["both.py"]), ("21. ONE SIMPLE HEADING RULE on Patram's own output, against our app; and our engine today (pages seen)", "phase10", ["simple_rule.py"]), ("22. LATEST LOCKED TEST: 30 new notices, the repaired app against Patram alone + the simple rule (Phase 12)", "phase12", ["score12.py"]), ("23. Can Patram name the title? Pages seen (Phase 10)", "phase10", ["title.py", "score", "title_0.json", "title_1.json"]))
ARG = {"score_test.py": ["misses"], "report.py": ["--misses"], "score_phase5.py": ["--misses"], "score9.py": ["--misses", "--entries"], "score10.py": ["--misses", "--entries"], "score12.py": ["--misses"]}
def run(p): return subprocess.run([sys.executable, *p[2], *(ARG.get(p[2][0], []) if more else [])], cwd=R / p[1], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8")
bad = 0
with ThreadPoolExecutor(3) as ex:          # the parts do not depend on each other
    for p, r in zip(PARTS, ex.map(run, PARTS)): print(f"\n{'=' * 100}\n{p[0]}\n{'=' * 100}\n{r.stdout}", flush=True); bad += r.returncode != 0
print("All parts ran." if not bad else f"{bad} PART(S) FAILED"); sys.exit(1 if bad else 0)
