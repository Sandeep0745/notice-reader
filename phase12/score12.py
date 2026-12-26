"""Scores the third locked test from its saved outputs. No GPU. Run: python score12.py [--misses]     Rules: RULES.md. Facts, rows, titles: phase4/score.py. Usable notices and sign test: phase9/usable.py. Listening time: phase7/listening.py.
"Patram alone + one simple rule": Patram's plain output from the same run, with the rule of phase10/simple_rule.py. It is the main rival."""
import json, pathlib, statistics as st, sys
H = pathlib.Path(__file__).resolve().parent; R = H.parent; sys.path[:0] = [str(H), str(R / "phase10"), str(R / "phase9"), str(R / "phase7"), str(R / "engine")]
import key12; sys.modules["key"] = key12; sys.path.append(str(R / "phase4"))
import score as S, usable, listening as L; from simple_rule import rule
P = list(key12.K); Q = {"last_date": "Last date", "time": "Time", "fee_or_amount": "Fee or amount", "contact": "Contact"}; OURS, RULE = "Our app", "Patram alone + one simple rule"
def seconds(out, kind, want):
    t = L.times(L.speech(out, kind), want); more = [x for x in (L.by_list(out, want),) if x] if kind == "html" else []; return min([t[1]] + more) if t else None
def tables(A, B):
    sv = lambda n: (A[n].get("saved") or [{}])[0]
    return [(OURS, {n: A[n]["html"] for n in P}, "html"), (RULE, {n: rule(B[n]["html"]) for n in P}, "html"), ("Patram alone, asked plainly", {n: B[n]["html"] for n in P}, "html"),
            ("PaddleOCR text", {n: sv(n)["extra"][-1] if len(sv(n).get("extra") or []) > 1 else "" for n in P}, "text"), ("Tesseract", {n: (sv(n).get("ocr") or ["", ""])[-1] for n in P}, "text")]
if __name__ == "__main__":
    A, B = (json.loads((H / f"test3_{w}.json").read_text(encoding="utf-8")) for w in ("app", "alone")); assert set(A) == set(B) == set(P); SYS = tables(A, B); D = {}
    print("errors:", {n: v["error"] for X in (A, B) for n, v in X.items() if v.get("error")}, "| Patram alone stuck on:", [n for n in P if B[n].get("cut")])
    print(f"\n| {len(P)} new notices | Facts | Table rows | Titles as headings | Seconds a page (mean / median) |\n|---|---|---|---|---|")
    for s, o, k in SYS:
        T, D[s] = S.total(o, k); sec = [(A if s == OURS else B)[n]["s"] for n in P]; print(f"| {s} | {T['facts_right']}/{T['facts']} | {T['rows_right']}/{T['rows']} | {T.get('title_right', 0)}/{T.get('title', 0)} | " + (f"{st.mean(sec):.0f} / {st.median(sec):.0f} |" if k == "html" else "- |"))
        if "--misses" in sys.argv: [print("     ", n, kk, x) for n, r in D[s].items() for kk in ("lost", "bad") for x in r[kk]]; print("      titles missed:", [n for n in P if D[s][n].get("title") and not D[s][n]["title_right"]])
    usable.table("Fully usable notices", S, SYS, P)
    ks = [(n, q) for n in P for q in Q if key12.F[n].get(q)]; X = {s: {k: seconds(o[k[0]], kind, key12.F[k[0]][k[1]]) for k in ks} for s, o, kind in SYS}; every = [k for k in ks if all(X[s][k] for s, _, kind in SYS if kind == "html")]
    print(f"\nTime until the answer is heard, calculated, {len(ks)} questions, {len(every)} timed on all three pages: " + ", ".join(f"{s} {st.median([X[s][k] for k in every if X[s][k]] or [0]):.0f} s" for s in X))
    for o in (RULE, "Patram alone, asked plainly"): d = [X[OURS][k] - X[o][k] for k in every]; a, b = sum(x < -1 for x in d), sum(x > 1 for x in d); print(f"  sooner than {o} on {a}, later on {b}, level on {len(d) - a - b}; sign test p = {usable.sign_test(a, b):.2g}")
    W = lambda n: sum(len((A[n].get("report") or {}).get(k) or []) for k in ("unclear", "missing", "left_out", "gaps", "repeats", "meaning", "rows", "labels")); E = [n for n in P if D[OURS][n]["lost"] or D[OURS][n]["bad"]]
    print(f"\nWarnings: {sum(W(n) > 0 for n in E)} of {len(E)} pages with a missed fact or row carry one, and {sum(W(n) > 0 for n in P if n not in E)} of {len(P) - len(E)} pages without. No warning at all on:", [n for n in E if not W(n)])
