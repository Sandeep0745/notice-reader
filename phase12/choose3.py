"""Draws the pages of the third locked test: 30 of the 33 fitting notices left over from the two draws of Phase 9, at most 4 from one issuer. Run once: python choose3.py"""
import collections, hashlib, json, pathlib, random, sys
H = pathlib.Path(__file__).resolve().parent; N = H.parent / "phase9"; sys.path[:0] = [str(N), str(H.parent / "app"), str(H.parent / "engine")]
import choose, reader
used = {s["sha256"] for p in ("pages", "pages2") for s in json.loads((N / p / "sources.json").read_text(encoding="utf-8")).values()}
A = [dict(x, folder=d) for d, ids in choose.ELIGIBLE.items() for x in json.loads((N / d / "list.json").read_text(encoding="utf-8")) if x["id"] in ids.split() and x["sha256"] not in used]
random.Random(12).shuffle(A); n = collections.Counter(); T = []
for x in A:
    if n[x["site"]] < 4 and len(T) < 30 and x["of"] <= reader.MAX_PAGES: n[x["site"]] += 1; T.append(x)
P = H / "pages"; P.mkdir(exist_ok=True); assert not list(P.glob("*.jpg")), "already drawn"; S = {}
for i, x in enumerate(T, 1): reader.open_pages((N / x["folder"] / f"{x['id']}.pdf").read_bytes())[0].convert("RGB").save(P / f"q{i:02d}.jpg", quality=95); S[f"q{i:02d}"] = {"url": x["url"], "page": 1, "of": x["of"], "sha256": x["sha256"]}
(P / "sources.json").write_text(json.dumps(S, indent=1), encoding="utf-8"); (P / "page_sha256.json").write_text(json.dumps({f.stem: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(P.glob("q*.jpg"))}, indent=0))
print(len(A), "left over; drawn", len(T), "from", len(n), "issuers:", dict(n))
