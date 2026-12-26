"""Every entry of "Hear this first" in the fourth locked test, judged against the scans by the AI assistant on 27 Dec 2026 by the rule in RULES.md. Entries not listed here were found right. Run: python verdicts.py"""
import json, pathlib
from entries import entries
MISREAD, CUT, LABEL, OTHER = "a value is misread", "not the whole printed sentence", "the label 'What to do' is wrong", "not a printed fact of the notice"
WRONG = {("c01", 2): OTHER + ": '688 /2026-27' is a file number, not a contact", ("c03", 1): LABEL, ("c08", 2): MISREAD + ": jitendratipathi", ("c13", 1): CUT + ": the deadline 18.03.2026 is missing", ("c14", 1): LABEL, ("c18", 1): CUT + " (split after 'Sri..')", ("c24", 2): LABEL, ("c27", 1): MISREAD + ": nbuxams", ("c27", 2): MISREAD, ("c27", 3): MISREAD, ("c27", 4): MISREAD,
         ("c32", 1): MISREAD + ": 1 for l in an e-mail address", ("c32", 2): MISREAD, ("c34", 1): CUT + " (split after 'Amp.')", ("c39", 5): MISREAD + ": course code with one B too many", ("c39", 6): OTHER + ": a signature", ("c43", 2): MISREAD + ": feepportal, bovshostel", ("c49", 1): LABEL}
if __name__ == "__main__":
    A = json.loads((pathlib.Path(__file__).resolve().parent / "test4_app.json").read_text(encoding="utf-8")); N = {n: entries(d["html"]) for n, d in A.items()}; T = sum(map(len, N.values())); assert all(i <= len(N[n]) for n, i in WRONG)
    print(f"{T - len(WRONG)} of {T} entries right = {(T - len(WRONG)) / T:.0%}; the rule asked for 95%"); lab = [(n, i) for n in N for i, e in enumerate(N[n], 1) if e.startswith("What to do:")]; print(f"  with Patram's label 'What to do': {sum(x not in WRONG for x in lab)} of {len(lab)}; the others: {T - len(lab) - sum(x not in lab for x in WRONG)} of {T - len(lab)}")
    [print("  wrong:", *k, "|", v) for k, v in WRONG.items()]
