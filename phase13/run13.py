"""The Phase 13 test on a GPU. Usage: run13.py app|alone OUT PAGES. Like phase9/run9.py, and it keeps Patram's pointers."""
import json, pathlib, sys, time
R = pathlib.Path(__file__).resolve().parent.parent; sys.path[:0] = [str(R / "app"), str(R / "engine")]
import reader
def main(who, out, pages, M):
    D = {}
    for f in sorted(pathlib.Path(pages).glob("c[0-9][0-9].jpg")):
        t = time.time()
        try:
            im = reader.open_pages(f.read_bytes())[0]
            if who == "alone": h, cut = M.read(im, careful=True); d = {"html": h, "cut": cut}
            else: r = reader.read_document([im], M); p = r["pages"][0]; d = {"html": r["html"], "saved": list(r["saved"].values()), "report": {k: v for k, v in p.get("report", {}).items() if k in ("unclear", "missing", "left_out", "gaps", "repeats", "meaning", "rows", "labels", "todo", "who")}, "error": p.get("error")}
        except Exception as e: d = {"html": "", "error": f"{type(e).__name__}: {e}"}
        D[f.stem] = {**d, "s": round(time.time() - t, 1)}; pathlib.Path(out).write_text(json.dumps(D, ensure_ascii=False, default=str), encoding="utf-8"); print(who, f.stem, D[f.stem]["s"], d.get("error") or "", flush=True)
    print("RUN13 DONE", who, flush=True)
if __name__ == "__main__": main(*sys.argv[1:4], reader.Patram())
