"""Both locked tests of Phase 9 together (60 new notices), and the listening time of the app as it is now, without "At a glance". No GPU. Run: python both.py
The list was taken out because it failed its rule twice; nothing else on the pages changes by that. The times without it were worked out after the tests."""
import json, pathlib, re, statistics as st, subprocess, sys
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H))
cut = lambda h: re.sub(r'<section class="check" aria-labelledby="glance">.*?</section>\s*', "", h, flags=re.S)
def one(which):
    import importlib; Z = importlib.import_module("score9" if which == "1" else "score10"); f = "test" if which == "1" else "test2"; A, B = (json.loads((H / f"{f}_{w}.json").read_text(encoding="utf-8")) for w in ("app", "alone")); P = Z.P; o = {"app": {n: cut(A[n]["html"]) for n in P}, "alone": {n: B[n]["html"] for n in P}}; sv = lambda n: (A[n].get("saved") or [{}])[0]
    O = {"paddle": {n: sv(n)["extra"][-1] if len(sv(n).get("extra") or []) > 1 else "" for n in P}, "tesseract": {n: (sv(n).get("ocr") or ["", ""])[-1] for n in P}}; out = {}
    for k, v, kind in (("app", o["app"], "html"), ("alone", o["alone"], "html"), ("paddle", O["paddle"], "text"), ("tesseract", O["tesseract"], "text")):
        T, D = Z.S.total(v, kind); out[k] = {**{x: T.get(x, 0) for x in ("facts", "facts_right", "rows", "rows_right", "title", "title_right")}, "usable": [n for n in P if Z.usable.usable(D[n])], "text_ok": sum(not D[n]["lost"] and not D[n]["bad"] for n in P), "times": {f"{n} {q}": Z.seconds(v[n], kind, Z.key9.F[n][q]) for n in P for q in Z.Q if Z.key9.F[n].get(q)}}
    out["app"]["s"] = [A[n]["s"] for n in P]; out["alone"]["s"] = [B[n]["s"] for n in P]; print(json.dumps(out))
if __name__ == "__main__":
    if len(sys.argv) > 1: one(sys.argv[1]); sys.exit()
    p = [subprocess.Popen([sys.executable, "-X", "utf8", __file__, w], stdout=subprocess.PIPE, encoding="utf-8", cwd=H) for w in "12"]; R = [json.loads(x.communicate()[0].strip().split("\n")[-1]) for x in p]; from usable import sign_test
    N = {"app": "Our app", "alone": "Patram alone, asked plainly", "paddle": "PaddleOCR text", "tesseract": "Tesseract"}; add = lambda k, f: sum(r[k][f] for r in R)
    print("| 60 new notices | Fully usable | Headings not counted | Facts | Table rows | Titles as headings |\n|---|---|---|---|---|---|")
    for k in N: print(f"| {N[k]} | {sum(len(r[k]['usable']) for r in R)} ({' + '.join(str(len(r[k]['usable'])) for r in R)}) | {add(k, 'text_ok')} | {add(k, 'facts_right')}/{add(k, 'facts')} | {add(k, 'rows_right')}/{add(k, 'rows')} | {add(k, 'title_right')}/{add(k, 'title')} |")
    a = sum(len(set(r["app"]["usable"]) - set(r["alone"]["usable"])) for r in R); b = sum(len(set(r["alone"]["usable"]) - set(r["app"]["usable"])) for r in R); print(f"Only ours usable {a}, only Patram's {b}, sign test p = {sign_test(a, b):.1g}")
    print("Seconds a page, mean:", {N[k]: round(st.mean(s for r in R for s in r[k]["s"])) for k in ("app", "alone")}, "median:", {N[k]: round(st.median(s for r in R for s in r[k]["s"])) for k in ("app", "alone")})
    for name, rs in (("first test", R[:1]), ("second test", R[1:]), ("both", R)):
        q = [(r, x) for r in rs for x in r["app"]["times"]]; e = [(r, x) for r, x in q if r["app"]["times"][x] and r["alone"]["times"][x]]; d = [r["app"]["times"][x] - r["alone"]["times"][x] for r, x in e]; u, v = sum(x < -1 for x in d), sum(x > 1 for x in d)
        print(f"Time until the answer is heard, without the list, {name}: {len(q)} questions, {len(e)} timed on both; median " + ", ".join(f"{N[k]} {st.median(r[k]['times'][x] for r, x in e if r[k]['times'][x]):.0f} s" for k in N) + f"; sooner than Patram alone on {u}, later on {v}, level on {len(d) - u - v}, p = {sign_test(u, v):.1g}")
