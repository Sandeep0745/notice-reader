"""How many notices come out fully usable? A notice counts when every scored fact and every table row is right and its title is marked as a heading
(a notice without a title of its own needs only the first two). Facts, rows and titles are scored as before; nothing new is judged.
This measure was chosen on 25 December 2026, AFTER the results of these two tests were known. For the next test it is fixed beforehand (RULES.md).
Run: python usable.py. No GPU, a few seconds."""
import json, math, pathlib, subprocess, sys
H = pathlib.Path(__file__).resolve().parent; R = H.parent
rd = lambda p: json.loads((R / p).read_text(encoding="utf-8"))
def usable(d): return not d["lost"] and not d["bad"] and (not d.get("title") or bool(d["title_right"]))
def sign_test(a, b):
    """Two-sided exact sign test on the notices where only one of the two tools is usable."""
    n = a + b; return min(1.0, 2 * sum(math.comb(n, k) for k in range(max(a, b), n + 1)) / 2 ** n) if n else 1.0
def table(name, S, SYS, pages):
    D = {s: S.total(o, k)[1] for s, o, k in SYS}; U = {s: {n for n in pages if usable(d[n])} for s, d in D.items()}; W = {s: {n for n in pages if not d[n]["lost"] and not d[n]["bad"]} for s, d in D.items()}
    print(f"\n{name}\n| | Fully usable (of {len(pages)}) | All facts and rows right, headings not counted | Only ours usable / only the other | Sign test |\n|---|---|---|---|---|"); first = SYS[0][0]
    for s in U: a, b = len(U[first] - U[s]), len(U[s] - U[first]); print(f"| {s} | {len(U[s])} | {len(W[s])} | " + ("- | - |" if s == first else f"{a} / {b} | p = {sign_test(a, b):.2g} |"))
if __name__ == "__main__":
    if len(sys.argv) == 1:
        P = [subprocess.Popen([sys.executable, __file__, a], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8") for a in ("final", "forty")]; [print(p.communicate()[0].strip()) for p in P]; sys.exit(max(p.returncode for p in P))
    if sys.argv[1] == "final":
        sys.path.insert(0, str(R / "phase7")); import score_test as T; table("Final test, 30 notices, outputs of the locked test", T.S, [(s, o, k) for s, o, k, _ in T.SYS], T.P)
    else:
        sys.path[:0] = [str(R / "phase4"), str(R / "engine")]; import key, score as S; r = rd("phase4/phase4_results.json"); b = rd("phase7/baseline_plain.json")
        table("Phase 4, 40 notices, earlier version of the app", S, [("Our app", {n: d["html"] for n, d in r["ours"].items()}, "html"), ("Patram alone, asked plainly", {n: (v if isinstance(v, str) else v["html"]) for n, v in b["pages"].items()}, "html"), ("PaddleOCR text", rd("phase4/phase4_ppocr.json")["pages"], "text"), ("Tesseract", {n: d["raw"]["ocr"][1] for n, d in r["ours"].items()}, "text")], list(key.K))
