"""Lists every doubtful word or value our page marks on pages seen before, with the words around it, for practice.py. No GPU. Run: python doubts.py"""
import json, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; R = H.parent; sys.path[:0] = [str(R / "engine")]
import engine as E
def doubts(res):
    T = dict(E.pieces(res["blocks"])); c = res["report"]; out = []
    for name in ("unclear", "meaning"):
        for f in c[name]:
            s = T.get(f["where"])
            if s is None: continue
            a, b = f["start"], f["end"]; out.append({"kind": name, "ours": s[a:b], "other": f.get("other") or "", "before": " ".join(s[:a].split()[-7:]), "after": " ".join(s[b:].split()[:7])})
    for k, v in c["missing"]: out.append({"kind": "missing", "ours": "", "other": E.show(k, v), "before": "", "after": ""})
    return out
def saved():
    for f in ("phase9/test_app.json", "phase9/test2_app.json", "phase12/test3_app.json"):
        for n, d in json.loads((R / f).read_text(encoding="utf-8")).items():
            if d.get("saved"): yield n, d["saved"][0]
if __name__ == "__main__":
    D = {}
    for n, s in saved():
        r = E.convert(s["html"], s["ocr"], boxes=s["boxes"], cut=s["cut"], extra=s["extra"], added=s.get("added", "")); d = doubts(r)
        if d: D[n] = d
    (H / "doubts.json").write_text(json.dumps(D, ensure_ascii=False, indent=0), encoding="utf-8"); X = [x for v in D.values() for x in v]; print(len(D), "pages,", len(X), "doubts:", {k: sum(x["kind"] == k for x in X) for k in ("unclear", "meaning", "missing")}, "| with another reading:", sum(bool(x["ours"] and x["other"]) for x in X))
    for n, v in D.items():
        for i, x in enumerate(v): print(f"{n}.{i} {x['kind'][:7]:7} | {x['before']} [{x['ours']}] {x['after']} | other: {x['other']}"[:210])
