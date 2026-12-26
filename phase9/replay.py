"""At a glance on saved readings, with today's code and no GPU: the 30 pages of the Phase 7 test (x) and the 30 of the first Phase 9 test (z). All seen before. Run: python replay.py [x|z]"""
import json, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; R = H.parent; sys.path[:0] = [str(R / "engine")]
import engine
def lines(G): return [(k["for"] + " = " + k["value"] if k["for"] else k["before"] + "[" + k["value"] + "]" + k["after"]) + ("  (please confirm)" if k["doubt"] else "") for k in G]
def pages(which):
    if which == "z":
        for n, d in json.loads((H / "test_app.json").read_text(encoding="utf-8")).items():
            for s in d["saved"]: yield n, s, s.get("glance", ""), s.get("crossed", [])
    else:
        live = json.loads((R / "phase8/live_4bit.json").read_text(encoding="utf-8")); P = {k: v for g in (0, 1) for k, v in json.loads((H / f"practice_{g}.json").read_text(encoding="utf-8"))["glance"].items()}
        for n, d in live.items():
            for s in d["saved"]: yield n, s, P[n]["answer"], []
if __name__ == "__main__":
    for w in sys.argv[1:] or ("x", "z"):
        for n, s, a, c in pages(w): r = engine.convert(s["html"], s["ocr"], boxes=s.get("boxes", ()), cut=s["cut"], extra=s["extra"], added=s.get("added", ""), glance_answer=a, crossed_answers=c)["report"]; print(n); [print("   ", l) for l in lines(r["glance"])]
