"""GPU practice on pages seen before (x: final test, y: Phase 8). Nothing here is a test score. Usage: practice.py OUT PART PARTS PAGES...
glance: Patram's list of what each value is for. crossed: the question of Phase 8, asked for three strips of the page instead of the whole page, on untouched pages and on pages with a drawn pen line.
zoom: every doubtful place of today's saved readings (phase8/live_4bit.json), read again enlarged."""
import json, pathlib, random, sys, time
R = pathlib.Path(__file__).resolve().parent.parent; sys.path[:0] = [str(R / "app"), str(R / "engine"), str(R / "phase8")]
import crossed, reader, zoom
def strips(im, k=3, over=.04):
    h = im.height; return [im.crop((0, max(0, int(h * (i / k - over))), im.width, min(h, int(h * ((i + 1) / k + over))))) for i in range(k)]
def doubts(res):
    """(kind, our words, other words, text before, text after) for each place the app marks on a page."""
    T = dict(reader.engine.pieces(res["blocks"])); c = res["report"]
    for name in ("unclear", "meaning"):
        for f in c[name]: a, v, z = zoom.around(T[f["where"]], f["start"], f["end"]); yield name, v, f.get("other") or "", a, z
    for k, v in c["missing"]: yield "missing", "", reader.engine.show(k, v), "", ""
def main(out, part, parts, dirs, M):
    F = sorted((f for d in dirs for f in pathlib.Path(d).glob("*.jpg") if f.stem != "x03"), key=lambda f: f.stem)[part::parts]; L = {"glance": {}, "crossed": {}, "drawn": {}, "zoom": {}}; live = json.loads((R / "phase8/live_4bit.json").read_text(encoding="utf-8"))
    save = lambda: pathlib.Path(out).write_text(json.dumps(L, ensure_ascii=False), encoding="utf-8")
    for f in F:
        n = f.stem; im = reader.open_pages(f.read_bytes())[0]; o = reader.ocr(im); t = time.time()
        try:
            L["glance"][n] = {"answer": M.glance(im), "s": round(time.time() - t, 1), "readings": o[0] + o[2]}; save(); print(n, "glance", L["glance"][n]["s"], flush=True)
            L["crossed"][n] = [M._run(s, crossed.Q, 120)[0] for s in strips(im)]; d, w = crossed.draw(im, random.Random("strip" + n))
            if w: L["drawn"][n] = {"words": w, "answers": [M._run(s, crossed.Q, 120)[0] for s in strips(d)]}
            save(); print(n, "crossed", L["crossed"][n], L["drawn"].get(n), flush=True)
            for s in live.get(n, {}).get("saved", []):
                res = reader.engine.convert(s["html"], s["ocr"], boxes=o[1], cut=s["cut"], extra=s["extra"], added=s.get("added", "")); L["zoom"][n] = []
                for kind, v, other, a, z in doubts(res):
                    b = zoom.find(o[1], a, v or other, z); x = {"kind": kind, "ours": v, "other": other, "box": b}
                    if b: x["seen"] = M._run(zoom.crop(im, b), zoom.CLOSE, 300)[0]; x["verdict"] = zoom.verdict(v, other, x["seen"])
                    L["zoom"][n].append(x); save(); print(n, "zoom", x, flush=True)
        except Exception as e: print(n, "FAILED", type(e).__name__, e, flush=True)
    save(); print("PRACTICE DONE", flush=True)
if __name__ == "__main__": main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:], reader.Patram())
