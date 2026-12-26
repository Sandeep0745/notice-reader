"""Judges the practice answers on the q pages by RULES_POINT.md. No GPU. Run: python judge.py FILE... [--show]"""
import os; os.environ.setdefault("NOTICE_HEAR_FIRST", "1")          # the section is off in the app since the test; here it is shown as it was tested
import json, pathlib, re, sys
H = pathlib.Path(__file__).resolve().parent; R = H.parent; sys.path[:0] = [str(R / "engine")]
import engine as E, first
# accepted beginnings or pieces of the right sentence; [] = the notice asks nothing of its readers
DO = {"q01": [], "q02": ["hereby requested to attend"], "q03": ["should report 30 minutes"], "q04": ["shall be received by Speed Post"], "q05": [], "q06": [], "q07": ["requested to submit the filled in application"], "q08": ["filled application form should be submitted", "should be paid"], "q09": ["Please submit the following documents"], "q10": ["requested to kindly ensure", "requested to kindly instruct", "requested to kindly advise", "shall choose one course"],
      "q11": ["requested to ensure compliance", "shall submit marks", "shall be mandatory"], "q12": [], "q13": ["shall \"Sign Up\"", "shall “Sign Up”"], "q14": [], "q15": [], "q16": [], "q17": ["requested to take a note"], "q18": [], "q19": [], "q20": ["mandatory for all Ph.D. students to write", "should check and follow"], "q21": ["register yourself", "Visit https"], "q22": ["requested to remit", "informed to remit"], "q23": ["shall pay the Backlog", "allowed to submit the Supplementary"],
      "q24": ["should submit their applications"], "q25": ["should apply through ONLINE"], "q26": ["should submit application to the concerned Head"], "q27": [], "q28": ["required to report to the department", "must confirmed the same"], "q29": [], "q30": []}
WHO = {"q01": ["B.Sc. HONOURS", "ADMITTED BATCH"], "q02": ["all Deans of Faculties"], "q03": ["CDOE STUDENTS"], "q04": ["approved and eligible contractors"], "q05": ["Prof. Arun Kumar Bhagat"], "q06": [], "q07": ["The Heads", "eligible students"], "q08": ["candidates"], "q09": ["Dear Student", "students with non"], "q10": ["Heads/Coordinators"], "q11": ["Heads/Directors/Coordinators", "Principals of Constituent"], "q12": ["Dean of University Instruction"], "q13": ["passed students", "students who have passed"], "q14": ["Hostel Boarders"], "q15": ["B.Sc. HONOURS", "ADMITTED BATCH"], "q16": [], "q17": ["All stakeholders"],
       "q18": ["students enrolled in PG"], "q19": [], "q20": ["Ph.D. students"], "q21": ["All faculty members"], "q22": ["Principals of Campus", "Deans of Faculties"], "q23": ["students of M.Sc. Chemistry"], "q24": ["eligible regular faculty members"], "q25": ["candidates"], "q26": ["each employee", "employee(s)"], "q27": ["All concerned members"], "q28": ["Mumbai University", "Other University"], "q29": ["BBA 1"], "q30": ["B.A. LL.B"]}
flat = lambda s: re.sub(r"[\W_]+", "", s.lower())
ASK = re.compile(r"\b(requested|should|shall|must|required to|please|kindly|advised|mandatory|are to|have to|directed to)\b", re.I); WHOM = re.compile(r"\b(all|students?|candidates?|colleges|heads|faculty)\b", re.I)
if __name__ == "__main__":
    A = {}; [A.update(json.loads(pathlib.Path(f).read_text(encoding="utf-8"))) for f in sys.argv[1:] if f.endswith(".json")]; S = json.loads((R / "phase12/test3_app.json").read_text(encoding="utf-8")); B = {n: E.convert(d["saved"][0]["html"], d["saved"][0]["ocr"], boxes=d["saved"][0]["boxes"], extra=d["saved"][0]["extra"])["blocks"] for n, d in S.items()}
    def js(n, k):
        m = re.search(r"\{.*\}", A[n]["json"]["a"], re.S)
        try: return str(json.loads(m[0]).get(k) or "")
        except Exception: return ""
    text = {n: first.units(b, E) for n, b in B.items()}
    for key, K, ways in (("What to do", DO, {"asked alone": lambda n: first.find(B[n], A[n]["do"]["a"], E), "one JSON": lambda n: first.find(B[n], js(n, "to_do"), E), "keyword rival": lambda n: next((u[3] for u in text[n] if ASK.search(u[3])), "")}),
                         ("For", WHO, {"asked alone": lambda n: first.find(B[n], A[n]["who"]["a"], E), "one JSON": lambda n: first.find(B[n], js(n, "for"), E), "keyword rival": lambda n: next((u[3] for u in text[n] if WHOM.search(u[3])), "")})):
        for w, f in ways.items():
            r, bad, none, false = 0, [], 0, []
            for n in sorted(K):
                if n not in A: continue
                t = f(n)
                if K[n]: ok = any(flat(k) in flat(t) for k in K[n]); r += ok; None if ok else bad.append((n, t[:90]))
                elif t: false.append((n, t[:90]))
            tot = sum(bool(K[n]) for n in K if n in A); print(f"{key:10} {w:14} right {r} of {tot} ({100 * r / max(tot, 1):.0f}%) | shown where nothing is right: {len(false)} of {sum(not K[n] for n in K if n in A)}")
            if "--show" in sys.argv: [print("      wrong", *x) for x in bad]; [print("      false", *x) for x in false]
    for k in ("do", "news", "who", "json"): v = sorted(d[k]["s"] for d in A.values()); print(k, "seconds: median", v[len(v) // 2], "mean", round(sum(v) / len(v), 1))
