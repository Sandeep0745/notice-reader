"""Builds phase12/test.ipynb and the page zips for the private dataset. The locked test runs first; then two things on material seen before: the title question (phase10) and PubTabNet. Run: python build.py"""
import base64, importlib.util, io, json, pathlib, zipfile
H = pathlib.Path(__file__).resolve().parent; R = H.parent; sp = importlib.util.spec_from_file_location("build8", R / "phase8/build.py"); B = importlib.util.module_from_spec(sp); sp.loader.exec_module(B)
LOCK = [l.split(maxsplit=1)[1] for l in (H / "frozen/CODE_SHA256.txt").read_text().split("\n") if l.strip()]; FILES = LOCK + ["phase12/frozen/CODE_SHA256.txt", "phase12/pages/page_sha256.json", "phase12/bench.py", "phase10/title.py", "requirements.txt", "requirements-gpu.txt", "requirements-paddle.txt"]
(H / "upload").mkdir(exist_ok=True); part, size, n = [], 0, 1
for f in sorted((H / "pages").glob("q*.jpg")) + [None]:          # zips under 9 MB, because one upload may hold 10 MB
    if f is None or size + f.stat().st_size > 9_000_000:
        with zipfile.ZipFile(H / f"upload/phase12_pages_{n}.zip", "w") as z: [z.write(g, g.name) for g in part]
        part, size, n = [], 0, n + 1
    if f: part.append(f); size += f.stat().st_size
b = io.BytesIO()
with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z: [z.write(R / f, f) for f in FILES]
RUN = '''import hashlib, json, torch
for l in (A / "phase12/frozen/CODE_SHA256.txt").read_text().split("\\n"):
    if l.strip(): h, f = l.split(maxsplit=1); assert hashlib.sha256((A / f).read_bytes()).hexdigest() == h, f
Z = A / "phase12/pages"; O = A / "all"; O.mkdir(exist_ok=True)
for f in pathlib.Path("/kaggle/input").rglob("*.jpg"):
    if len(f.stem) == 3 and f.stem[0] in "qxzr": shutil.copy(f, Z if f.stem[0] == "q" else O)
for z in pathlib.Path("/kaggle/input").rglob("phase12_pages*.zip"): zipfile.ZipFile(z).extractall(Z)
for z in pathlib.Path("/kaggle/input").rglob("phase9_pages*.zip"): zipfile.ZipFile(z).extractall(O)
S = json.loads((Z / "page_sha256.json").read_text()); assert len(S) == 30 and all(hashlib.sha256((Z / f"{n}.jpg").read_bytes()).hexdigest() == h for n, h in S.items()); print("code and 30 pages are the locked ones;", len(list(O.glob("*.jpg"))), "seen pages; GPUs", torch.cuda.device_count())
def both(name, a, b):          # one job on each GPU, or one after the other when there is only one
    G = torch.cuda.device_count(); P = []
    for g, (c, log) in enumerate((a, b)):
        P.append(go(c, str(g % G), log))
        if G == 1: P[-1].wait()
    while any(p.poll() is None for p in P): time.sleep(10)
    print(name, "exit codes", [p.returncode for p in P], round(time.time() - T0), "s", flush=True)
both("LOCKED TEST", (f"python phase9/run9.py app {W}/test3_app.json phase12/pages", "test3_app.log"), (f"python phase9/run9.py alone {W}/test3_alone.json phase12/pages", "test3_alone.log"))
both("TITLE", *[(f"python phase10/title.py run {W}/title_{g}.json {g} 2 all", f"title_{g}.log") for g in (0, 1)])
both("PUBTABNET", (f"python phase12/bench.py app {W}/bench_app.json", "bench_app.log"), (f"python phase12/bench.py alone {W}/bench_alone.json", "bench_alone.log"))
shutil.rmtree(A, ignore_errors=True); print("BATCH DONE")'''
SETUP = B.B1.split("\ndef go(")[0] + "\ndef go(" + B.B1.split("\ndef go(")[1].split("\n")[0]
if __name__ == "__main__": print(n - 1, "zips"); B.write(H / "test.ipynb", [("code", B.B0.replace("NEWER_FILES", base64.b64encode(b.getvalue()).decode())), ("code", SETUP), ("code", RUN)])
