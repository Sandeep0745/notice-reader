"""Fully usable notices and listening time with today's engine on every page seen before, from saved readings. Not a test score. Run: python seen.py"""
import os; os.environ.setdefault("NOTICE_HEAR_FIRST", "1")          # the section is off in the app since the test; here it is shown as it was tested
import importlib, json, pathlib, statistics as st, subprocess, sys
H = pathlib.Path(__file__).resolve().parent; R = H.parent; rd = lambda p: json.loads((R / p).read_text(encoding="utf-8"))
def one(w):
    sys.path[:0] = [str(R / x) for x in ("phase13", "phase12", "phase10", "phase9", "phase7", "engine")]; import engine as E, usable; from simple_rule import rule; from measure import seconds
    m, f, k = {"z": ("score9", "phase9/test", "key9"), "r": ("score10", "phase9/test2", "key10"), "q": ("score12", "phase12/test3", "key12")}[w]; Z = importlib.import_module(m); F = importlib.import_module(k).F; A, B = rd(f + "_app.json"), rd(f + "_alone.json"); P = Z.P; now = {}
    for n in P: s = (A[n].get("saved") or [None])[0]; now[n] = E.convert(s["html"], s["ocr"], boxes=s["boxes"], cut=s["cut"], extra=s["extra"], added=s.get("added", ""))["html"] if s else E.convert(B[n]["html"])["html"]
    O = {"today": now, "as tested": {n: A[n]["html"] for n in P}, "rule": {n: rule(B[n]["html"]) for n in P}, "alone": {n: B[n]["html"] for n in P}}; out = {}
    for s, o in O.items():
        T, D = Z.S.total(o, "html"); out[s] = {"usable": sum(usable.usable(D[n]) for n in P), "facts": T["facts_right"], "rows": T["rows_right"], "titles": T["title_right"], "of": T["title"], "missed": [n for n in P if D[n].get("title") and not D[n]["title_right"]], "times": {f"{n} {q}": seconds(o[n], v) for n in P for q, v in F[n].items()}}
    print(json.dumps(out))
if __name__ == "__main__":
    if len(sys.argv) > 1: one(sys.argv[1]); sys.exit()
    Q = {w: subprocess.Popen([sys.executable, "-X", "utf8", __file__, w], stdout=subprocess.PIPE, encoding="utf-8") for w in "zrq"}; D = {w: json.loads(p.communicate()[0].strip().split("\n")[-1]) for w, p in Q.items()}
    for s in ("today", "as tested", "rule", "alone"):
        t = {k: v for w in D for k, v in D[w][s]["times"].items()}; ok = [k for k in t if all(D[w][x]["times"][k] for w in D if k in D[w][s]["times"] for x in D[w])]; print(f"{s:10} usable {[D[w][s]['usable'] for w in D]} = {sum(D[w][s]['usable'] for w in D)}/90 | facts {sum(D[w][s]['facts'] for w in D)} rows {sum(D[w][s]['rows'] for w in D)} titles {sum(D[w][s]['titles'] for w in D)}/{sum(D[w][s]['of'] for w in D)} | answer heard: median {st.median(t[k] for k in ok):.1f} s of {len(ok)}, within 15 s {sum(bool(v) and v <= 15 for v in t.values())}/{len(t)}, within 20 s {sum(bool(v) and v <= 20 for v in t.values())}")
    print("titles missed today:", [n for w in D for n in D[w]["today"]["missed"]])
