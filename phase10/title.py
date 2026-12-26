"""Can Patram name the title of a notice? On a GPU: python title.py run OUT PART PARTS PAGES_FOLDER...   Scoring, no GPU: python title.py score FILE...
All pages were seen before. The rule was fixed before the run (RULES_TITLE.md)."""
import json, pathlib, re, sys, time
H = pathlib.Path(__file__).resolve().parent; R = H.parent; sys.path[:0] = [str(R / "app"), str(R / "engine")]
Q = "What is the title of this notice? Copy it exactly as printed: the words that say what kind of notice it is, or its subject line. Do not give the name of the institution. If the page has no title, answer: No title."
def run(out, part, parts, dirs):
    import reader
    M = reader.Patram(); D = {}; F = sorted((f for d in dirs for f in pathlib.Path(d).glob("[xzr][0-9][0-9].jpg") if f.stem != "x03"), key=lambda f: f.stem); print(len(F), "pages", flush=True)
    for f in F[part::parts]:
        im = reader.open_pages(f.read_bytes())[0]; t = time.time()
        try: D[f.stem] = {"title": M._run(im, Q, 120)[0]}
        except Exception as e: D[f.stem] = {"title": "", "error": f"{type(e).__name__}: {e}"}
        D[f.stem]["s"] = round(time.time() - t, 1); print(f.stem, D[f.stem], flush=True); pathlib.Path(out).write_text(json.dumps(D, ensure_ascii=False), encoding="utf-8")
    for f in F:          # the page that crashed the first test of Phase 9, read by today's app
        if f.stem == "z15" and part == 0: t = time.time(); r = reader.read_document([reader.open_pages(f.read_bytes())[0]], M); D["z15 app"] = {"html": r["html"], "s": round(time.time() - t, 1), "saved": list(r["saved"].values())}; pathlib.Path(out).write_text(json.dumps(D, ensure_ascii=False, default=str), encoding="utf-8"); print("z15 read by the app", D["z15 app"]["s"], flush=True)
    print("TITLE DONE", flush=True)
words = lambda s: re.findall(r"[^\W_]+", s.lower())
def inside(a, b): a, b = words(a), words(b); return bool(a) and any(b[i:i + len(a)] == a for i in range(len(b)))
def key(p):
    import importlib; sys.path[:0] = [str(R / "phase9"), str(R / "phase7")]; return importlib.import_module(p).K
def score(files):
    import engine
    A = {}; [A.update(json.loads(pathlib.Path(f).read_text(encoding="utf-8"))) for f in files]; K = {**key("key7"), **key("key9"), **key("key10")}; ours = {}
    for f in ("test_app", "test2_app"):
        for n, d in json.loads((R / f"phase9/{f}.json").read_text(encoding="utf-8")).items():
            if d.get("saved"): s = d["saved"][0]; ours[n] = engine.convert(s["html"], s["ocr"], boxes=s["boxes"], cut=s["cut"], extra=s["extra"])
    for g in (0, 1):
        d = json.loads((R / f"phase7/test_{g}.json").read_text(encoding="utf-8")); V = list(d["saved"].values()); i = 0
        for n, a in d["app"].items():
            if any("error" in r for r in a["reports"]): continue
            s = V[i]; i += len(a["reports"]); ours[n] = engine.convert(s["html"], s["ocr"], boxes=s["boxes"], cut=s["cut"], extra=s["extra"])
    if "z15 app" in A: s = A["z15 app"]["saved"][0]; ours["z15"] = engine.convert(s["html"], s["ocr"], boxes=s["boxes"], cut=s["cut"], extra=s["extra"])
    right = wrong = false = new = 0; T = [n for n in sorted(ours) if n in A and n in K and K[n]["title"]]; F = [n for n in sorted(ours) if n in A and n in K and not K[n]["title"]]
    for n in T + F:
        a = A[n]["title"]; page = " ".join(t for _, t in engine.pieces(ours[n]["blocks"])); proved = not re.match(r"\W*no title", a, re.I) and any(inside(l, page) for l in a.split("\n") if l.strip()); t = K[n]["title"]; had = t and any(b["t"] == "h" and inside(t, b["text"]) for b in ours[n]["blocks"])
        ok = bool(t) and proved and inside(t, a); right += ok; false += proved and not t; new += ok and not had
        if t and not ok or proved and not t or t and not had: print(f"  {n} key {t!r} | Patram {a[:110]!r} | proved {proved} | our rules have it {bool(had)}")
    print(f"right and proved {right} of {len(T)} ({100 * right / max(1, len(T)):.0f}%, needs 95) | false titles {false} of {len(F)} (at most 1) | new against our rules {new} (at least 2) | seconds each: median {sorted(A[n]['s'] for n in T)[len(T) // 2]}")
if __name__ == "__main__": run(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5:]) if sys.argv[1] == "run" else score(sys.argv[2:])
