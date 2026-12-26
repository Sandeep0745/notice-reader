"""Scores the fourth locked test from its saved outputs. No GPU. Run: python score13.py [--misses]     Rules: RULES.md. python score13.py rehearse runs it on the pages of Phase 12 (seen before, not a result).
Facts, rows, titles: phase4/score.py. Usable notices and sign test: phase9/usable.py. Listening time: measure.py. "Patram alone + the simple rule" (phase10/simple_rule.py) is the main rival."""
import os; os.environ.setdefault("NOTICE_HEAR_FIRST", "1")          # the section is off in the app since the test; here it is shown as it was tested
import collections, importlib.util, json, pathlib, random, re, statistics as st, sys
H = pathlib.Path(__file__).resolve().parent; R = H.parent; sys.path[:0] = [str(H), str(R / "phase12"), str(R / "phase10"), str(R / "phase9"), str(R / "phase7"), str(R / "engine")]
OLD = "rehearse" in sys.argv; import importlib; key = importlib.import_module("key12" if OLD else "key13"); sys.modules["key"] = key; sys.path.append(str(R / "phase4"))
import score as S, usable; from measure import seconds; from simple_rule import rule
P = list(key.K); QS = ("do", "last_date", "time", "fee_or_amount", "contact"); OURS, RULE, ALONE = "Our app", "Patram alone + the simple rule", "Patram alone, asked plainly"; MISSING = 120.0
def flip(d, N=100_000, seed=13):
    """Two-sided sign-flip test on the mean of the notice differences."""
    import numpy as np
    d = np.array([x for x in d if abs(x) > 1e-9]); obs = abs(d.sum()); r = np.random.default_rng(seed); hit = 0
    for _ in range(N // 10_000): hit += int((np.abs((r.integers(0, 2, (10_000, len(d))) * 2 - 1) @ d) >= obs - 1e-9).sum())
    return (hit + 1) / (N + 1)
def interval(d, N=10_000, seed=13):
    import numpy as np
    d = np.array(d); r = np.random.default_rng(seed); m = np.sort(d[r.integers(0, len(d), (N, len(d)))].mean(1)); return m[int(.025 * N)], m[int(.975 * N)]
def engine_at(path, name):
    """An engine from a frozen folder, with its own helper files next to it."""
    keep = {m: sys.modules.pop(m, None) for m in ("gaps", "glance", "meaning", "first")}; sys.path.insert(0, str(path.parent)); s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); sys.path.pop(0); [sys.modules.pop(k, None) for k in keep]; sys.modules.update({k: v for k, v in keep.items() if v}); return m
def parts(A):
    """The app again from the same readings, each time without one part."""
    import engine as E; before = engine_at(R / "phase9/frozen/engine.py", "engine_phase9"); sv = lambda n: (A[n].get("saved") or [None])[0]
    def full(n, **k): s = sv(n); return E.convert(s["html"], **{**dict(ocr=s["ocr"], boxes=s["boxes"], cut=s["cut"], extra=s["extra"], added=s.get("added", ""), todo=s.get("todo", "")), **k})["html"] if s else ""
    no_first = lambda h: re.sub(r'<section[^>]*aria-labelledby="?first"?[^>]*>.*?</section>', "", h, flags=re.S)
    def nine(n): s = sv(n); return before.convert(s["html"], s["ocr"], boxes=s["boxes"], cut=s["cut"], extra=s["extra"], added=s.get("added", ""))["html"] if s else ""
    return [("the app, converted again", {n: full(n) for n in P}), ("without \"Hear this first\"", {n: no_first(full(n)) for n in P}), ("without Patram's pointer", {n: full(n, todo="") for n in P}), ("without the second readings", {n: full(n, ocr=[], boxes=(), extra=()) for n in P}), ("engine of Phase 9 (no heading repairs, no \"Hear this first\")", {n: nine(n) for n in P})]
def show(name, SYS, A, B):
    D = {}; print(f"\n| {name} | Fully usable | Facts | Table rows | Titles as headings | Answer heard: median | within 20 s | not on the page |\n|---|---|---|---|---|---|---|---|"); X = {}
    for s, o, k in SYS:
        T, D[s] = S.total(o, k); X[s] = {(n, q): seconds(o[n], w, k) for n in P for q, w in key.F[n].items()}; v = list(X[s].values())
        print(f"| {s} | {sum(usable.usable(D[s][n]) for n in P)}/{len(P)} | {T['facts_right']}/{T['facts']} | {T['rows_right']}/{T['rows']} | {T.get('title_right', 0)}/{T.get('title', 0)} | {st.median(x or MISSING for x in v):.0f} s | {sum(bool(x) and x <= 20 for x in v)}/{len(v)} | {sum(not x for x in v)} |")
    return D, X
if __name__ == "__main__":
    A, B = (json.loads(((R / f"phase12/test3_{w}.json") if OLD else (H / f"test4_{w}.json")).read_text(encoding="utf-8")) for w in ("app", "alone")); assert set(A) == set(B) == set(P); sv = lambda n: (A[n].get("saved") or [{}])[0]
    print("errors:", {n: v["error"] for X in (A, B) for n, v in X.items() if v.get("error")}, "| Patram alone stuck or cut on:", [n for n in P if B[n].get("cut")])
    SYS = [(OURS, {n: A[n]["html"] for n in P}, "html"), (RULE, {n: rule(B[n]["html"]) for n in P}, "html"), (ALONE, {n: B[n]["html"] for n in P}, "html"), ("PaddleOCR text", {n: sv(n)["extra"][-1] if len(sv(n).get("extra") or []) > 1 else "" for n in P}, "text"), ("Tesseract", {n: (sv(n).get("ocr") or ["", ""])[-1] for n in P}, "text")]
    D, X = show(f"{len(P)} new notices", SYS, A, B)
    if "--misses" in sys.argv:
        for s in (OURS, RULE): [print("     ", s[:7], n, kk, x) for n, r in D[s].items() for kk in ("lost", "bad") for x in r[kk]]; print("      titles missed:", s, [n for n in P if D[s][n].get("title") and not D[s][n]["title_right"]])
    print("\nMain measure 1, fully usable notices, needs p < 0.025"); U = {s: {n for n in P if usable.usable(D[s][n])} for s in D}
    for o in (RULE, ALONE): a, b = len(U[OURS] - U[o]), len(U[o] - U[OURS]); print(f"  against {o}: only ours {a} {sorted(U[OURS] - U[o])}, only the other {b} {sorted(U[o] - U[OURS])}, sign test p = {usable.sign_test(a, b):.2g}")
    print(f"\nMain measure 2, seconds until the answer is heard, missing = {MISSING:.0f}, needs p < 0.025")
    for o in (RULE, ALONE):
        g = collections.defaultdict(list); [g[n].append((X[o][n, q] or MISSING) - (X[OURS][n, q] or MISSING)) for n, q in X[OURS]]; d = [st.mean(v) for v in g.values()]; lo, hi = interval(d); print(f"  against {o}: ours sooner by {st.mean(d):.1f} s on average (95% {lo:.1f} to {hi:.1f}), {len(d)} notices, sooner on {sum(x > 1 for x in d)}, later on {sum(x < -1 for x in d)}, sign-flip p = {flip(d):.2g}")
    for q in QS:
        k = [x for x in X[OURS] if x[1] == q]
        if k: print(f"    {q:14} {len(k):3} questions, median: " + ", ".join(f"{s[:22]} {st.median(X[s][x] or MISSING for x in k):.0f} s" for s in (OURS, RULE, ALONE)))
    print("\nSeconds a page (mean / median): " + ", ".join(f"{s} {st.mean(Z[n]['s'] for n in P):.0f} / {st.median(Z[n]['s'] for n in P):.0f}" for s, Z in ((OURS, A), (ALONE, B))))
    W = lambda n: sum(len((A[n].get("report") or {}).get(k) or []) for k in ("unclear", "missing", "left_out", "gaps", "repeats", "meaning", "rows", "labels")); E = [n for n in P if D[OURS][n]["lost"] or D[OURS][n]["bad"]]
    print(f"Warnings: {sum(W(n) > 0 for n in E)} of {len(E)} pages with a missed fact or row carry one, and {sum(W(n) > 0 for n in P if n not in E)} of {len(P) - len(E)} pages without. No warning at all on:", [n for n in E if not W(n)])
    show("What each part adds (same readings)", [(n, o, "html") for n, o in parts(A)], A, B)
