"""Which part of the app makes the difference on PubTabNet? Four ways to read the same 100 tables. No GPU. Run: python bench_ban.py
Phase 5 kept each separate answer of Patram. Its first one was started for it, see PREFILL in phase5/frozen/reader.py; today layout tags are forbidden instead. Phase 12 asked Patram plainly, and phase13/bench_long.py asked again without the 3000-token limit where it could matter."""
import json, pathlib, random, statistics as st, sys
from concurrent.futures import ProcessPoolExecutor
H = pathlib.Path(__file__).resolve().parent; R = H.parent; sys.path[:0] = [str(R / "phase12")]; rd = lambda p: json.loads((R / p).read_text(encoding="utf-8"))
import bench
if __name__ == "__main__":
    app, plain, old = rd("phase12/bench_app.json"), rd("phase12/bench_alone.json"), rd("phase5/phase5_results.json")["bench"]; P = sorted(app); long = {}
    for f in H.glob("bench_long_*.json"): long.update(json.loads(f.read_text(encoding="utf-8")))
    X = {"Patram asked plainly, 3000 tokens": {n: plain[n]["html"] for n in P}, f"the same, up to 9000 tokens on {len(long)} long ones": {n: (long.get(n) or plain[n])["html"] for n in P}, "first answer only, its opening written by us (Phase 5 run)": {n: old[n]["reads"][0]["html"] for n in P}, "whole app today": {n: app[n]["html"] for n in P}}; assert all(app[n]["truth"] == plain[n]["truth"] == old[n]["truth"] for n in P)
    with ProcessPoolExecutor() as ex: V = {(n, w): (a, b) for n, w, a, b in ex.map(bench.job, [(n, w, h[n], app[n]["truth"]) for w, h in X.items() for n in P])}
    r = random.Random(1); W = list(X); base = W[1]
    for w in W:
        d = [V[n, w][1] - V[n, base][1] for n in P]; b = sorted(st.mean(r.choices(d, k=100)) for _ in range(4000)); print(f"{w:58} TEDS strict {st.mean(V[n, w][0] for n in P):.3f}, merged cells repeated {st.mean(V[n, w][1] for n in P):.3f} | no usable table {sum(V[n, w][1] < .05 for n in P)} | against line 2: {st.mean(d):+.3f} (95% {b[100]:+.3f} to {b[3900]:+.3f}), better {sum(x > .001 for x in d)}, worse {sum(x < -.001 for x in d)}")
