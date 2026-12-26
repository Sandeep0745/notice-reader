"""Fairness check for PubTabNet: Patram alone again with 9000 instead of 3000 tokens, on every table where its plain answer took 190 seconds or more, so may have been cut off. Usage: bench_long.py OUT PART PARTS"""
import json, pathlib, sys, time
R = pathlib.Path(__file__).resolve().parent.parent; sys.path[:0] = [str(R / x) for x in ("phase12", "app", "engine")]
import bench
LONG = "b08 b10 b14 b15 b24 b37 b46 b62 b68 b86 b92".split()
def main(out, part, parts):
    import reader
    M = reader.Patram(); D = {}; W = set(LONG[int(part)::int(parts)])
    for n, i, truth, im in bench.tables():
        if n not in W: continue
        t = time.time()
        try: h, cut = M._run(im, reader.PROMPT, 9000); e = None
        except Exception as x: h, cut, e = "", None, f"{type(x).__name__}: {x}"
        D[n] = {"imgid": i, "truth": truth, "html": h, "cut": cut, "error": e, "s": round(time.time() - t, 1)}; pathlib.Path(out).write_text(json.dumps(D, ensure_ascii=False), encoding="utf-8"); print(n, D[n]["s"], cut, e or "", flush=True)
    print("LONG DONE", flush=True)
if __name__ == "__main__": main(*sys.argv[1:4])
