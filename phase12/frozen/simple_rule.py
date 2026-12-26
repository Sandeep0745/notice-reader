"""How much of our gain does one simple rule reach? Patram's own plain output, plus: a line that starts with "Subject", or holds a word such as "notice" or
"circular", becomes a heading. The rule was written once, on 26 December 2026, after all these tests and before it was scored; it was not tuned.
"Today's engine" makes the pages again from the same saved readings; its heading repairs were made AFTER seeing these pages, so that line is not a test score.
Run: python simple_rule.py. No GPU, under a minute."""
import importlib, json, math, pathlib, re, statistics as st, subprocess, sys
H = pathlib.Path(__file__).resolve().parent; R = H.parent; rd = lambda p: json.loads((R / p).read_text(encoding="utf-8"))
WORD = re.compile(r"\b(notice|notification|circular|office order|corrigendum|advertisement|press release|date ?sheet|time ?table|schedule|tender|addendum)\b", re.I); SUBJ = re.compile(r"(sub(ject)?|re)\b\s*[:.\-]", re.I)
def rule(h):
    from bs4 import BeautifulSoup
    s = BeautifulSoup(h, "html.parser")
    for p in s.find_all(["p", "div"]):
        t = p.get_text(" ", strip=True)
        if 3 < len(t) <= 250 and (SUBJ.match(t) or WORD.search(t)): p.name = "h2"
    return str(s)
def one(w):
    sys.path[:0] = [str(R / x) for x in ("phase9", "phase7", "engine")]; import usable; secs = None
    if w in "12":
        import both; Z = importlib.import_module("score9" if w == "1" else "score10"); f = "test" if w == "1" else "test2"; X, B = rd(f"phase9/{f}_app.json"), rd(f"phase9/{f}_alone.json"); P, S = Z.P, Z.S
        app, al, sv = {n: both.cut(X[n]["html"]) for n in P}, {n: B[n]["html"] for n in P}, {n: (X[n].get("saved") or [{}])[0] for n in P}; secs = lambda o: {(n, q): Z.seconds(o[n], "html", Z.key9.F[n][q]) for n in P for q in Z.Q if Z.key9.F[n].get(q)}
    elif w == "7": import score_test as T; P, S = T.P, T.S; d = {s: o for s, o, k, _ in T.SYS}; app, al = d["Our app"], next(o for s, o in d.items() if "alone" in s); X = {**rd("phase7/test_0.json"), **rd("phase7/test_1.json")}; sv = {}
    else: sys.path.insert(0, str(R / "phase4")); import key, score as S; P = list(key.K); app = {n: d["html"] for n, d in rd("phase4/phase4_results.json")["ours"].items()}; al = {n: v if isinstance(v, str) else v["html"] for n, v in rd("phase7/baseline_plain.json")["pages"].items()}; sv = {}
    O = {"app": app, "alone": al, "rule": {n: rule(al[n]) for n in P}}
    if sv: import engine; O["now"] = {n: engine.convert(s["html"], s["ocr"], boxes=s["boxes"], cut=s["cut"], extra=s["extra"], added=s.get("added", ""))["html"] if s else app[n] for n, s in sv.items()}
    out = {}
    for k, o in O.items():
        T, D = S.total({n: o[n] for n in P}, "html"); hs = [h.get_text(" ", strip=True) for n in P for h in S.soup_of(o[n]).find_all(re.compile("^h[1-6]$"))]
        out[k] = {"pages": len(P), "usable": [n for n in P if usable.usable(D[n])], "facts": [T["facts_right"], T["facts"]], "rows": [T["rows_right"], T["rows"]], "titles": [T["title_right"], T["title"]], "headings": len(hs), "missed": [n for n in P if D[n].get("title") and not D[n]["title_right"]], "times": {f"{n} {q}": v for (n, q), v in secs(o).items()} if secs else {}}
    print(json.dumps(out))
if __name__ == "__main__":
    if len(sys.argv) > 1: one(sys.argv[1]); sys.exit()
    P = {w: subprocess.Popen([sys.executable, "-X", "utf8", __file__, w], stdout=subprocess.PIPE, encoding="utf-8", cwd=H) for w in "1274"}; D = {w: json.loads(p.communicate()[0].strip().split("\n")[-1]) for w, p in P.items()}
    N = {"app": "Our app, as tested", "alone": "Patram alone, asked plainly", "rule": "Patram alone + one simple rule", "now": "Our engine today, same readings (pages seen, not a test score)"}
    for name, ws in (("The two locked tests of Phase 9 together", "12"), ("Phase 9, first test", "1"), ("Phase 9, second test", "2"), ("Phase 7 test", "7"), ("Phase 4 test", "4")):
        add = lambda k, f: "/".join(str(sum(D[w][k][f][i] for w in ws)) for i in (0, 1)); print(f"\n{name}\n| | Fully usable | Facts | Table rows | Titles as headings | Headings in all |\n|---|---|---|---|---|---|")
        for k in N:
            if all(k in D[w] for w in ws): print(f"| {N[k]} | {sum(len(D[w][k]['usable']) for w in ws)} of {sum(D[w][k]['pages'] for w in ws)} | {add(k, 'facts')} | {add(k, 'rows')} | {add(k, 'titles')} | {sum(D[w][k]['headings'] for w in ws)} |")
        for k in ("app", "now"):
            if all(k in D[w] for w in ws): a = sum(len(set(D[w][k]["usable"]) - set(D[w]["rule"]["usable"])) for w in ws); b = sum(len(set(D[w]["rule"]["usable"]) - set(D[w][k]["usable"])) for w in ws); print(f"{N[k]} against the rule: only ours usable {a}, only the rule's {b}")
        if ws in ("12", "1", "2"):
            q = [(w, x) for w in ws for x in D[w]["app"]["times"] if all(D[w][k]["times"][x] for k in N)]; print(f"Median time until the answer is heard, {len(q)} questions, calculated: " + ", ".join(f"{N[k]} {st.median(D[w][k]['times'][x] for w, x in q):.0f} s" for k in N))
            print("Titles still missed by our engine today:", " ".join(n for w in ws for n in D[w]["now"]["missed"]))
