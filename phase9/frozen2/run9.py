"""The Phase 9 test on a GPU. Usage: run9.py app|alone OUT PAGES. Each writes its own file and can be run on a GPU of its own."""
import json, pathlib, sys, time
R = pathlib.Path(__file__).resolve().parent.parent; sys.path[:0] = [str(R / "app"), str(R / "engine")]
import reader
def main(who, out, pages, M):
    D = {}
    for f in sorted(pathlib.Path(pages).glob("*.jpg")):
        t = time.time()
        try:
            im = reader.open_pages(f.read_bytes())[0]
            if who == "alone": h, cut = M.read(im, careful=True); d = {"html": h, "cut": cut}          # the plain request, without our shortcut and without our code
            else: r = reader.read_document([im], M); d = {"html": r["html"], "saved": list(r["saved"].values()), "report": {k: v for k, v in r["pages"][0].get("report", {}).items() if k in ("glance", "glance_dropped", "unclear", "missing", "left_out", "gaps", "repeats", "meaning", "rows", "labels", "crossed", "maybe_crossed")}, "error": r["pages"][0].get("error")}
        except Exception as e: d = {"html": "", "error": f"{type(e).__name__}: {e}"}
        D[f.stem] = {**d, "s": round(time.time() - t, 1)}; pathlib.Path(out).write_text(json.dumps(D, ensure_ascii=False, default=str), encoding="utf-8"); print(who, f.stem, D[f.stem]["s"], d.get("error") or "", flush=True)
    print("RUN9 DONE", who, flush=True)
if __name__ == "__main__": main(*sys.argv[1:4], reader.Patram())
