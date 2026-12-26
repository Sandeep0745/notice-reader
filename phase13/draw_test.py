"""Opens the test pages: the first 50 candidates of ELIGIBLE.txt become c01-c50. Run once, after the code is locked: python draw_test.py"""
import hashlib, json, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; R = H.parent; sys.path[:0] = [str(H), str(R / "app"), str(R / "engine")]
import draw, reader
assert (H / "frozen/CODE_SHA256.txt").exists(), "lock the code first"
_, T = draw.order(); I = [int(x) for x in (H / "ELIGIBLE.txt").read_text(encoding="utf-8").strip().split("\n")[-1].split()][:50]; P = H / "pages"; P.mkdir(exist_ok=True); assert not list(P.glob("*.jpg")), "already drawn"; S = {}
for i, k in enumerate(I, 1): x = T[k]; reader.open_pages((H / f"new/{x['id']}.pdf").read_bytes())[0].convert("RGB").save(P / f"c{i:02d}.jpg", quality=92); S[f"c{i:02d}"] = {"url": x["url"], "page": 1, "of": x["of"], "sha256": x["sha256"]}
(P / "sources.json").write_text(json.dumps(S, indent=1), encoding="utf-8"); (P / "page_sha256.json").write_text(json.dumps({f.stem: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(P.glob("c*.jpg"))}, indent=0)); print(len(S), "pages from", len({T[k]['site'] for k in I}), "sites")
