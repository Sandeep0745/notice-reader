"""Which reading should the app start from? Four ways from saved readings, on all 140 notices of our last four tests. Pages seen before, so not a test score. No GPU. Run: python ways.py"""
import importlib, json, pathlib, re, statistics as st, subprocess, sys
H = pathlib.Path(__file__).resolve().parent; R = H.parent; rd = lambda p: json.loads((R / p).read_text(encoding="utf-8")); SETS = {"z": ("key9", "phase9/test"), "r": ("key10", "phase9/test2"), "q": ("key12", "phase12/test3"), "c": ("key13", "phase13/test4")}
def one(w):
    sys.path[:0] = [str(R / x) for x in ("phase13", "phase12", "phase10", "phase9", "phase7", "engine")]; k = importlib.import_module(SETS[w][0]); sys.modules["key"] = k; sys.path.append(str(R / "phase4")); import engine as E, score as S, usable; from simple_rule import rule
    A, B = rd(SETS[w][1] + "_app.json"), rd(SETS[w][1] + "_alone.json"); O = {x: {} for x in ("now", "plain first", "plain when a value is missing", "rule")}; again = 0
    for n in k.K:
        s = (A[n].get("saved") or [None])[0]; con = lambda h, cut, added="": E.convert(h, s["ocr"], boxes=s["boxes"], cut=cut, extra=s["extra"], added=added); O["rule"][n] = rule(B[n]["html"])
        if not s: O["now"][n] = O["plain first"][n] = O["plain when a value is missing"][n] = E.convert(B[n]["html"])["html"]; continue
        a, b = con(s["html"], s["cut"], s.get("added", "")), con(B[n]["html"], B[n].get("cut")); bad = lambda r: len(r["report"]["missing"]) + len(r["report"]["left_out"]); O["now"][n] = a["html"]; stuck = B[n].get("cut") or bad(b) > bad(a); O["plain first"][n] = a["html"] if stuck else b["html"]; m = bool(a["report"]["missing"]); again += m; O["plain when a value is missing"][n] = b["html"] if m and bad(b) < bad(a) and not B[n].get("cut") else a["html"]
    out = {"again": again}
    for x, o in O.items(): T, D = S.total(o, "html"); out[x] = [sum(usable.usable(D[n]) for n in k.K), T["facts_right"], T["facts"], T["rows_right"], T["rows"], T["title_right"], T["title"], len(k.K)]
    print(json.dumps(out))
if __name__ == "__main__":
    if len(sys.argv) > 1: one(sys.argv[1]); sys.exit()
    Q = {w: subprocess.Popen([sys.executable, "-X", "utf8", __file__, w], stdout=subprocess.PIPE, encoding="utf-8") for w in SETS}; D = {w: json.loads(p.communicate()[0].strip().split("\n")[-1]) for w, p in Q.items()}
    for x in ("now", "plain first", "plain when a value is missing", "rule"): v = [sum(D[w][x][i] for w in D) for i in range(8)]; print(f"{x:30} usable {[D[w][x][0] for w in D]} = {v[0]}/{v[7]} | facts {[D[w][x][1] for w in D]} = {v[1]}/{v[2]} | rows {v[3]}/{v[4]} | titles {v[5]}/{v[6]}")
    print("pages read twice because a value is missing:", {w: D[w]["again"] for w in D})
