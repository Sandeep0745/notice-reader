"""Where does our lead on PubTabNet come from? Run: python bench_why.py"""
import json, pathlib, re, statistics as st, sys
from concurrent.futures import ProcessPoolExecutor
H = pathlib.Path(__file__).resolve().parent; R = H.parent; sys.path[:0] = [str(R / "phase12")]
import bench
if __name__ == "__main__":
    X = {w: json.loads((R / f"phase12/bench_{w}.json").read_text(encoding="utf-8")) for w in ("app", "alone")}; P = sorted(X["app"])
    with ProcessPoolExecutor() as ex: V = {(n, w): d for n, w, _, d in ex.map(bench.job, [(n, w, X[w][n]["html"], X[w][n]["truth"]) for w in X for n in P])}
    d = sorted((V[n, "app"] - V[n, "alone"], n) for n in P); big = [x for x in d if abs(x[0]) > .1]; print("differences above 0.1:", [(n, round(v, 2), f"app {V[n, 'app']:.2f} alone {V[n, 'alone']:.2f}", f"{X['alone'][n]['s']:.0f}s", len(X["alone"][n]["html"])) for v, n in big])
    rest = [n for v, n in d if abs(v) <= .1]; print(f"{len(big)} tables with a big difference; on the other {len(rest)} the mean is app {st.mean(V[n, 'app'] for n in rest):.3f}, alone {st.mean(V[n, 'alone'] for n in rest):.3f}")
    for w in X: print(w, "no usable table:", sum(V[n, w] < .05 for n in P), "| longest answers (characters):", sorted((len(X[w][n]["html"]) for n in P), reverse=True)[:5])
    for v, n in big[-3:]: h = X["alone"][n]["html"]; print("--", n, "alone ends with:", re.sub(r"\s+", " ", h[-160:]))
