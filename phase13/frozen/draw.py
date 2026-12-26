"""The candidates of the Phase 13 test in a fixed random order, at most 2 from one site, on contact sheets to screen by eye. Run: python draw.py OUT_FOLDER"""
import collections, json, pathlib, random, sys
from PIL import Image, ImageDraw
H = pathlib.Path(__file__).resolve().parent; N = H / "new"
def order():
    A = [x for p in (0, 1, 2) for x in json.loads((N / f"list_{p}.json").read_text(encoding="utf-8"))]; random.Random(13).shuffle(A); n, T, seen = collections.Counter(), [], set()
    for x in A:
        if n[x["site"]] < 2 and x["sha256"] not in seen: n[x["site"]] += 1; seen.add(x["sha256"]); T.append(x)
    return A, T
if __name__ == "__main__":
    A, T = order(); O = pathlib.Path(sys.argv[1]); O.mkdir(parents=True, exist_ok=True); print(len(A), "scans,", len(T), "candidates from", len({x["site"] for x in T}), "sites")
    for k in range(0, min(len(T), 126), 18):
        W = Image.new("RGB", (6 * 330, 3 * 470), "white"); d = ImageDraw.Draw(W)
        for j, x in enumerate(T[k:k + 18]): im = Image.open(N / f"{x['id']}.jpg"); im.thumbnail((322, 446)); W.paste(im, (j % 6 * 330 + 2, j // 6 * 470 + 20)); d.text((j % 6 * 330 + 4, j // 6 * 470 + 4), f"#{k + j}  {x['site']}  {x['of']}p", fill="red")
        W.save(O / f"s{k // 18}.jpg", quality=85)
