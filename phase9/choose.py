"""Draws the test pages. ELIGIBLE: every collected scan that fits RULES.md, judged on thumbnails. Then a fixed random draw: 30 notices, at most 2 from one issuer. Run once: python choose.py"""
import collections, json, pathlib, random, sys
H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H.parent / "app"), str(H.parent / "engine")]
ELIGIBLE = {"new": "028 029 031 032 034 035 036 039 040 042 043", "new_1": "008 009 010 013 024 027 029 030 031 033 035 036 037 053 057 058 059 060 062 063 064",
 "new_2": "001 003 004 005 008 010 011 012 013 016 017 018 019 020 021 022 023 024 025 026 027 031 032 033 034 035 036 037", "new_3": "000 003 005 006 007 008 009 010 011 012 013 014 015 016 022 023 025 026 028 029 031 033 034 035 036 037 038 039 040 041 043 044 048"}
if __name__ == "__main__":
    import reader
    A = [dict(x, folder=d) for d, ids in ELIGIBLE.items() for x in json.loads((H / d / "list.json").read_text(encoding="utf-8")) if x["id"] in ids.split()]; assert len(A) == sum(len(v.split()) for v in ELIGIBLE.values())
    random.Random(9).shuffle(A); n = collections.Counter(); T = []
    for x in A:
        if n[x["site"]] < 2 and len(T) < 30: n[x["site"]] += 1; T.append(x)
    P = H / "pages"; P.mkdir(exist_ok=True); S = {}; assert not list(P.glob("*.jpg")), "already drawn"
    for i, x in enumerate(T, 1): im = reader.open_pages((H / x["folder"] / f"{x['id']}.pdf").read_bytes())[0] if x["of"] <= reader.MAX_PAGES else None; k = f"z{i:02d}"; S[k] = {"url": x["url"], "page": 1, "of": x["of"], "sha256": x["sha256"]}; im is None and sys.exit("too long " + x["id"]); im.convert("RGB").save(P / f"{k}.jpg", quality=95)
    (P / "sources.json").write_text(json.dumps(S, indent=1), encoding="utf-8"); print(len(A), "eligible from", len({x["site"] for x in A}), "issuers; drawn", len(T), "from", len(n)); print(dict(n))
