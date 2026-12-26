"""Practice results of Phase 9, recomputed from practice_0.json and practice_1.json. All pages were seen before: no test score. Run: python score_practice.py [--show]"""
import json, pathlib, re, sys
H = pathlib.Path(__file__).resolve().parent; R = H.parent; sys.path[:0] = [str(R / "engine"), str(R / "phase8")]
import engine, glance, fields, key8
sys.path.append(str(R / "phase7/frozen")); import key7_before_run as key7
show = "--show" in sys.argv; L = {"glance": {}, "crossed": {}, "drawn": {}, "zoom": {}}
for g in (0, 1): [L[k].update(v) for k, v in json.loads((H / f"practice_{g}.json").read_text(encoding="utf-8")).items()]
live = json.loads((R / "phase8/live_4bit.json").read_text(encoding="utf-8"))
F = {n: {"last_date": f.get("last_date", []), "time": f.get("time", []), "fee": f.get("fee_or_amount", []), "contact": f.get("contact", [])} for n, f in key7.F.items()}
print(f"At a glance: {len(L['glance'])} pages, checked on the {sum(n in live for n in L['glance'])} with a saved reading"); kept = dropped = 0; why = {}; there = {q: [0, 0] for q in ("last_date", "time", "fee", "contact")}; false = []
for n, d in sorted(L["glance"].items()):
    if n not in live: continue
    G, D = [], []
    for s in live[n]["saved"]: r = engine.convert(s["html"], s["ocr"], cut=s["cut"], extra=s["extra"], added=s.get("added", ""), glance_answer=d["answer"])["report"]; G += r["glance"]; D += r["glance_dropped"]
    kept += len(G); dropped += len(D)
    for x in D: why[x[2]] = why.get(x[2], 0) + 1
    for q, want in F.get(n, {}).items():
        if want: there[q][1] += 1; there[q][0] += any(fields.flat(w) in fields.flat(k["value"]) or fields.flat(k["value"]) in fields.flat(w) for w in want for k in G)
    ends = [k for k in G if k["kind"] == "date" and re.search(r"last date|deadline|apply|submi|due|closing", k["for"] or k["before"] + k["after"], re.I)]
    false += [(n, k["value"], k["for"] or k["before"] + k["after"], F[n]["last_date"]) for k in ends if not any(fields.flat(w) in fields.flat(k["value"]) or fields.flat(k["value"]) in fields.flat(w) for w in F[n]["last_date"])]
    if show: print(f"\n{n} (deadline in the key: {F[n]['last_date'][:2]})"); [print("   KEPT   ", (k["for"] + " = " + k["value"]) if k["for"] else "QUOTE " + k["before"] + "[" + k["value"] + "]" + k["after"], "(doubt)" if k["doubt"] else "") for k in G]; [print("   dropped", x[1], "=", x[0], "|", x[2]) for x in D]
print(f"entries kept {kept}, dropped {dropped}: {why}\nthe key's answer is among the entries: " + ", ".join(f"{q} {a} of {b}" for q, (a, b) in there.items())); print("called a deadline, but not in the key (look at each):", *false, sep="\n   ")
w = lambda s: re.findall(r"[a-z]{3,}", re.sub(r"<[^>]*>", " ", s).lower()); no = lambda a: bool(re.match(r"\W*(none|no\b|there are no)", re.sub(r"<[^>]*>", " ", a).strip(), re.I)) or not w(a)
claim = {n: [a for a in A if not no(a)] for n, A in L["crossed"].items()}; found = {n: sum(x.lower() in w(" ".join(a for a in d["answers"] if not no(a))) for x in d["words"]) * 2 >= len(d["words"]) for n, d in L["drawn"].items()}
print(f"\nCrossed-out words, by strips: named on {sum(found.values())} of {len(found)} drawn pages; claims on {sum(bool(v) for n, v in claim.items() if n != 'x24')} of {len(claim) - ('x24' in claim)} untouched pages; x24: {claim.get('x24')}")
if show: [print("   claim", n, v) for n, v in claim.items() if v]; [print("   missed", n, L["drawn"][n]) for n, f in found.items() if not f]
Z = [(n, z) for n, v in L["zoom"].items() for z in v]; print(f"\nCloser look: {len(Z)} doubtful places, {sum(bool(z['box']) for _, z in Z)} found on the scan"); [print("   ", n, z["kind"], "| ours:", z["ours"], "| other:", z["other"], "|", z.get("verdict", "not found"), "| seen:", z.get("seen", "")[:160].replace("\n", " / ")) for n, z in Z]
