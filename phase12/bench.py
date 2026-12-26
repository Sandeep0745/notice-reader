"""PubTabNet again with today's app: the same 100 tables as in Phase 5 (seed 6060, enlarged to 200 dpi, white border). On a GPU: python bench.py app|alone OUT.  Score, no GPU: python bench.py score APP ALONE"""
import io, json, pathlib, random, sys, time
R = pathlib.Path(__file__).resolve().parent.parent; sys.path[:0] = [str(R / "app"), str(R / "engine")]
URL = "https://huggingface.co/datasets/apoidea/pubtabnet-html/resolve/main/data/validation-00000-of-00001.parquet"
def tables():
    import pandas as pd; from PIL import Image
    df = pd.read_parquet(URL).drop_duplicates("imgid").sort_values("imgid").reset_index(drop=True)
    for k, i in enumerate(random.Random(6060).sample(range(len(df)), 100)):
        r = df.iloc[i]; im = Image.open(io.BytesIO(r["image"]["bytes"])).convert("RGB"); z = 200 / 72; im = im.resize((round(im.width * z), round(im.height * z)), Image.LANCZOS); p = Image.new("RGB", (im.width + 240, im.height + 240), "white"); p.paste(im, (120, 120)); yield f"b{k:02d}", int(r["imgid"]), r["html_table"], p
def run(who, out):
    import reader
    M = reader.Patram(); D = {}
    for n, i, truth, im in tables():
        t = time.time()
        try: h = M.read(im, careful=True)[0] if who == "alone" else reader.read_document([im], M)["html"]; e = None
        except Exception as x: h, e = "", f"{type(x).__name__}: {x}"
        D[n] = {"imgid": i, "truth": truth, "html": h, "error": e, "s": round(time.time() - t, 1)}; pathlib.Path(out).write_text(json.dumps(D, ensure_ascii=False), encoding="utf-8"); print(who, n, D[n]["s"], e or "", flush=True)
    print("BENCH DONE", who, flush=True)
def job(a):
    n, who, h, t = a; sys.path.insert(0, str(R / "phase5")); import functools, teds as T
    if not hasattr(T.lev, "cache_info"): T.lev = functools.lru_cache(None)(T.lev)          # same numbers, only faster
    return n, who, T.teds(h, t), T.teds(h, t, True)
def score(app, alone):
    """The same TEDS as in phase5/score_phase5.py: strict, and with merged cells repeated in every place they cover."""
    import statistics as st; from concurrent.futures import ProcessPoolExecutor
    X = {w: json.loads(pathlib.Path(f).read_text(encoding="utf-8")) for w, f in (("Our app", app), ("Patram alone", alone))}; P = sorted(set(X["Our app"]) & set(X["Patram alone"])); assert all(X["Our app"][n]["truth"] == X["Patram alone"][n]["truth"] for n in P)
    with ProcessPoolExecutor() as ex: Q = list(ex.map(job, [(n, w, X[w][n]["html"], X[w][n]["truth"]) for w in X for n in P]))
    print(f"PUBTABNET, {len(P)} tables, today's app. TEDS, 1 = perfect"); V = {(n, w): (a, b) for n, w, a, b in Q}; rng = random.Random(1)
    for w in X: s = [X[w][n].get("s") or 0 for n in P]; print(f"  {w:13} strict {st.mean(V[n, w][0] for n in P):.3f}  merged cells repeated {st.mean(V[n, w][1] for n in P):.3f}  seconds a table: mean {st.mean(s):.1f}, median {st.median(s):.1f}  failed {sum(bool(X[w][n].get('error')) for n in P)}")
    d = [V[n, "Our app"][1] - V[n, "Patram alone"][1] for n in P]; b = sorted(st.mean(rng.choices(d, k=len(d))) for _ in range(4000)); print(f"  our app minus Patram alone {st.mean(d):+.3f} (95% range {b[100]:+.3f} to {b[3900]:+.3f}); better on {sum(x > .001 for x in d)}, worse on {sum(x < -.001 for x in d)}")
if __name__ == "__main__":
    if sys.argv[1] == "score": score(*sys.argv[2:4])
    else: run(sys.argv[1], sys.argv[2])
