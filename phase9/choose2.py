"""Draws the pages of the second test: 30 of the 63 fitting notices that the first draw left over, same seed rule, at most 3 from one issuer. Run once: python choose2.py"""
import collections, json, pathlib, random, sys
H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H.parent / "app"), str(H.parent / "engine")]
import choose, reader
used = {s["sha256"] for s in json.loads((H / "pages/sources.json").read_text(encoding="utf-8")).values()}
A = [dict(x, folder=d) for d, ids in choose.ELIGIBLE.items() for x in json.loads((H / d / "list.json").read_text(encoding="utf-8")) if x["id"] in ids.split() and x["sha256"] not in used]
random.Random(10).shuffle(A); n = collections.Counter(); T = []
for x in A:
    if n[x["site"]] < 3 and len(T) < 30 and x["of"] <= reader.MAX_PAGES: n[x["site"]] += 1; T.append(x)
P = H / "pages2"; P.mkdir(exist_ok=True); assert not list(P.glob("*.jpg")), "already drawn"; S = {}
for i, x in enumerate(T, 1): reader.open_pages((H / x["folder"] / f"{x['id']}.pdf").read_bytes())[0].convert("RGB").save(P / f"r{i:02d}.jpg", quality=95); S[f"r{i:02d}"] = {"url": x["url"], "page": 1, "of": x["of"], "sha256": x["sha256"]}
(P / "sources.json").write_text(json.dumps(S, indent=1), encoding="utf-8"); print(len(A), "left over; drawn", len(T), "from", len(n), "issuers:", dict(n))
