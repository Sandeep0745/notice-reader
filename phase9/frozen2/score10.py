"""Scores the second locked Phase 9 test from its saved outputs. No GPU. Run: python score10.py [--misses] [--entries]
Facts, rows and titles: the rules of phase4/score.py. Usable notices and sign test: usable.py. Listening time: phase7/listening.py, plus one more way for our page:
from the top to the entry in "At a glance" that holds the answer. Patram alone, PaddleOCR and Tesseract come from the same run."""
import json, pathlib, statistics as st, sys
H = pathlib.Path(__file__).resolve().parent; R = H.parent; sys.path[:0] = [str(H), str(R / "phase7"), str(R / "engine")]
import key10 as key9; sys.modules["key"] = key9; sys.path.append(str(R / "phase4"))
import score as S, usable, listening as L
from bs4 import BeautifulSoup, NavigableString
P = list(key9.K); Q = {"last_date": "Last date", "time": "Time", "fee_or_amount": "Fee or amount", "contact": "Contact"}
def by_glance(out, want):
    s = BeautifulSoup(out, "html.parser"); box = s.select_one("section[aria-labelledby=glance]")
    if not box: return None
    before = 0
    for x in s.find("main").descendants:
        if x is box: break
        if type(x) is NavigableString and x.strip(): before += L.cost(x)
    heads = sum(L.cost(h.get_text(" ") + " heading level 1") for h in box.find_all_previous(["h1", "h2", "h3"])); t = min(before, heads) + L.cost("At a glance heading level 2") + L.cost(f"list with {len(box.find_all('li'))} items")
    for li in box.find_all("li"):
        t += L.cost(li.get_text(" ") + " link")
        if any(L.flat(w) in L.flat(li.get_text(" ")) for w in want): return t
    return None
def seconds(out, kind, want):
    t = L.times(L.speech(out, kind), want)
    if not t: return None
    more = [x for x in (by_glance(out, want), L.by_list(out, want)) if x] if kind == "html" else []; return min([t[1]] + more)
if __name__ == "__main__":
    A, B = (json.loads((H / f"test2_{w}.json").read_text(encoding="utf-8")) for w in ("app", "alone")); sv = lambda n: (A[n].get("saved") or [{}])[0]
    SYS = [("Our app", {n: A[n]["html"] for n in P}, "html"), ("Patram alone, asked plainly", {n: B[n]["html"] for n in P}, "html"), ("PaddleOCR text", {n: sv(n)["extra"][-1] if len(sv(n).get("extra") or []) > 1 else "" for n in P}, "text"), ("Tesseract", {n: (sv(n).get("ocr") or ["", ""])[-1] for n in P}, "text")]
    print("errors:", {n: v["error"] for D in (A, B) for n, v in D.items() if v.get("error")}, "| Patram alone stuck on:", [n for n in P if B[n].get("cut")])
    D = {}; print(f"\n| {len(P)} new notices | Facts | Table rows | Titles as headings | Seconds a page (mean / median) |\n|---|---|---|---|---|")
    for s, o, k in SYS:
        T, D[s] = S.total(o, k); sec = [x[n]["s"] for x in [A if s == "Our app" else B] for n in P]; print(f"| {s} | {T['facts_right']}/{T['facts']} | {T['rows_right']}/{T['rows']} | {T.get('title_right', 0)}/{T.get('title', 0)} | " + (f"{st.mean(sec):.0f} / {st.median(sec):.0f} |" if "Tess" not in s and "Paddle" not in s else "- |"))
        if "--misses" in sys.argv: [print("     ", n, kk, x) for n, r in D[s].items() for kk in ("lost", "bad") for x in r[kk]]
    usable.table("Fully usable notices", S, SYS, P)
    ks = [(n, q) for n in P for q in Q if key9.F[n].get(q)]; X = {s: {k: seconds(o[k[0]], kind, key9.F[k[0]][k[1]]) for k in ks} for s, o, kind in SYS}; every = [k for k in ks if all(X[s][k] for s in ("Our app", "Patram alone, asked plainly"))]
    print(f"\nTime until the answer is heard, calculated, {len(ks)} questions, {len(every)} timed on both\n| | Answer on the page | Median seconds | Mean | Heard within 15 s (of all questions) |\n|---|---|---|---|---|")
    for s in X: v = [X[s][k] for k in every if X[s][k]]; print(f"| {s} | {sum(bool(x) for x in X[s].values())} | {st.median(v):.0f} | {st.mean(v):.0f} | {sum(bool(x) and x <= 15 for x in X[s].values())} |")
    for q, l in Q.items(): z = [k for k in every if k[1] == q]; z and print(f"  {l} ({len(z)}): " + ", ".join(f"{s.split(',')[0]} {st.median([X[s][k] for k in z if X[s][k]] or [0]):.0f} s" for s in X))
    d = [X["Our app"][k] - X["Patram alone, asked plainly"][k] for k in every]; a, b = sum(x < -1 for x in d), sum(x > 1 for x in d); print(f"  sooner than Patram alone on {a}, later on {b}, level on {len(d) - a - b}; sign test p = {usable.sign_test(a, b):.2g}")
    G = [(n, g) for n in P for g in (A[n].get("report") or {}).get("glance", [])]; print(f"\nAt a glance: {len(G)} entries on {len({n for n, _ in G})} pages. Crossed-out claims: ", {n: A[n]["report"]["maybe_crossed"] for n in P if (A[n].get("report") or {}).get("maybe_crossed")})
    J = H / "glance2_judged.json"
    if J.exists(): j = json.loads(J.read_text(encoding="utf-8")); c = {x: sum(v == x for v in j.values()) for x in ("right", "little", "wrong")}; assert len(j) == len(G); print("  judged by eye against the scan:", c)
    if "--entries" in sys.argv: [print("  ", f"{n}.{i}", g["for"] + " = " + g["value"] if g["for"] else g["before"] + "[" + g["value"] + "]" + g["after"]) for i, (n, g) in enumerate(G)]
