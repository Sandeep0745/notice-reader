"""Seen q pages: listening time with and without Patram's pointer, including the question "what to do". Run: python order.py"""
import os; os.environ.setdefault("NOTICE_HEAR_FIRST", "1")          # the section is off in the app since the test; here it is shown as it was tested
import json, pathlib, re, statistics as st, sys
H = pathlib.Path(__file__).resolve().parent; R = H.parent; sys.path[:0] = [str(H), str(R / "phase12"), str(R / "phase10"), str(R / "phase7"), str(R / "engine")]
import engine as E, key12, judge; from measure import seconds; from simple_rule import rule
A = {**json.loads((H / "p13_0.json").read_text(encoding="utf-8")), **json.loads((H / "p13_1.json").read_text(encoding="utf-8"))}; X, B = (json.loads((R / f"phase12/test3_{w}.json").read_text(encoding="utf-8")) for w in ("app", "alone")); T = {}
for n in key12.K:
    s = X[n]["saved"][0]; m = re.search(r'"to_do"\s*:\s*"((?:[^"\\]|\\.)*)"', A[n]["json"]["a"]); todo = json.loads(f'"{m[1]}"', strict=False) if m else ""; c = lambda t: E.convert(s["html"], s["ocr"], boxes=s["boxes"], cut=s["cut"], extra=s["extra"], todo=t)["html"]; P = {"with": c(todo), "without": c(""), "rule": rule(B[n]["html"]), "alone": B[n]["html"]}; F = {**key12.F[n], **({"do": judge.DO[n]} if judge.DO[n] else {})}
    for q, w in F.items(): T[n, q] = {k: seconds(p, w) for k, p in P.items()}
for q in ("do", "last_date", "time", "fee_or_amount", "contact", None):
    v = {k: [t[k] for (n, x), t in T.items() if x == q or q is None] for k in ("with", "without", "rule", "alone")}; print(f"{q or 'all':14} n {len(v['with']):3}", {k: f"median {st.median([x for x in y if x] or [0]):.0f}, within 20 s {sum(bool(x) and x <= 20 for x in y)}, missing {sum(not x for x in y)}" for k, y in v.items()})
