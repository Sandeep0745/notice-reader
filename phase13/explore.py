"""Offline look on pages seen before (z, r): how soon is the answer heard when whole sentences and table rows are put on top, and who should choose them? No GPU. Nothing here is a test score."""
import os; os.environ.setdefault("NOTICE_HEAR_FIRST", "1")          # the section is off in the app since the test; here it is shown as it was tested
import importlib, json, pathlib, re, statistics as st, sys
H = pathlib.Path(__file__).resolve().parent; R = H.parent; sys.path[:0] = [str(R / x) for x in ("phase10", "phase9", "phase7", "engine")]
import engine as E, listening as L
from simple_rule import rule
import both
def units(blocks):
    """Whole sentences and whole table rows: [(where, start, end, text)]. A row carries its column headings."""
    out = []
    for w, s in E.pieces(blocks):
        b = blocks[w[0]]
        if b.get("hand") or b["t"] in ("h",) and b.get("level") == 1: continue
        if b["t"] == "table" and isinstance(w[1], tuple) and isinstance(w[1][0], int): continue
        out += [(w, x, y, E.squash(s[x:y])) for x, y in E.meaning.sentences(s) if s[x:y].strip()]
    for bi, b in enumerate(blocks):
        if b["t"] != "table": continue
        g = b["grid"]
        for r, row in enumerate(g):
            if b["header"] and r == 0 or r in b["sections"]: continue
            c = [(g[0][j]["text"] if b["header"] else "", x["text"]) for j, x in enumerate(row) if x["text"] and not x.get("cont")]; out.append(((bi, (r, None)), 0, 0, "; ".join(f"{h}: {t}" if h else t for h, t in c)))
    return out
CONT = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+|https?://\S+|www\.\S+|(?<!\d)(?:\+?\d[\d\s/-]{7,}\d)(?!\d)", re.I)
def kinds(t):
    k = {k for _, _, k, _ in E.values(t) if k in ("date", "time", "amount")}; return k | ({"contact"} if CONT.search(t) and not (k and not re.search("@|www|http", t)) else set())
def by_rule(U):
    """The rival without Patram: sentences with deadline words first, then those with times, amounts and contacts, in page order."""
    X = [(0 if E.CUE.search(t) and "date" in kinds(t) else 1 if kinds(t) & {"time", "amount"} else 2 if "date" in kinds(t) else 3, i, t) for i, (_, _, _, t) in enumerate(U) if kinds(t)]; return [t for *_, t in sorted(X)]
def by_patram(U, items):
    """The units that hold the values Patram named, in Patram's order."""
    out = []
    for v in items:
        f = L.flat(v)
        for *_, t in U:
            if f and f in L.flat(t): out.append(t) if t not in out else None; break
    return out
def heard(title, L_, want, most=8, longest=70):
    t = L.cost(title + " heading level 1 ") + L.cost("Most important heading level 2") + L.cost(f"list with {min(most, len(L_))} items"); want = [L.flat(w) for w in want]
    for x in L_[:most]:
        x = " ".join(x.split()[:longest])
        if any(w in L.flat(x) for w in want): return t + next(L.cost(x[:k]) for k in range(1, len(x) + 1) if any(w in L.flat(x[:k]) for w in want))
        t += L.cost(x)
    return None
if __name__ == "__main__":
    T = {}
    for m, f in (("score9", "test"), ("score10", "test2")):
        Z = importlib.import_module(m); A, B = (json.loads((R / f"phase9/{f}_{w}.json").read_text(encoding="utf-8")) for w in ("app", "alone"))
        for n in Z.P:
            s = (A[n].get("saved") or [{}])[0]
            if not s: continue
            r = E.convert(s["html"], s["ocr"], boxes=s["boxes"], cut=s["cut"], extra=s["extra"], added=s.get("added", "")); U = units(r["blocks"]); title = E.page_name(r["blocks"])[0]; G = [g["value"] for g in A[n]["report"].get("glance", [])]; RU, PA = by_rule(U), by_patram(U, G); MIX = PA + [t for t in RU if t not in PA]
            for q in Z.Q:
                w = Z.key9.F[n].get(q)
                if not w: continue
                base = {"Patram alone": Z.seconds(B[n]["html"], "html", w), "simple heading rule": Z.seconds(rule(B[n]["html"]), "html", w), "app today": Z.seconds(r["html"], "html", w)}
                for k, l in (("list by keywords", RU), ("list by Patram", PA), ("Patram, then keywords", MIX)): h = heard(title, l, w); base[k] = min(x for x in (h, base["app today"]) if x) if (h or base["app today"]) else None
                T[n, q] = base
    K = list(next(iter(T.values()))); ok = [k for k, v in T.items() if all(v.values())]; print(len(T), "questions,", len(ok), "answered on all")
    for k in K: v = [T[x][k] for x in ok]; print(f"{k:24} median {st.median(v):5.1f}  mean {st.mean(v):5.1f}  within 15 s {sum(bool(T[x][k]) and T[x][k] <= 15 for x in T)}/{len(T)}  within 20 s {sum(bool(T[x][k]) and T[x][k] <= 20 for x in T)}")
    for q in ("last_date", "time", "fee_or_amount", "contact"): print(q, {k: round(st.median(T[x][k] for x in ok if x[1] == q), 1) for k in K})
