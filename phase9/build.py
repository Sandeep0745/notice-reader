"""Builds phase9/practice.ipynb, the private GPU practice run, and with "test" phase9/test.ipynb and the page zips for the private dataset. Run: python build.py [test]. Reuses the set-up cells of phase8/build.py."""
import base64, io, pathlib, sys, zipfile
H = pathlib.Path(__file__).resolve().parent; R = H.parent; sys.path.insert(0, str(R / "phase8"))
import importlib.util
sp = importlib.util.spec_from_file_location("build8", R / "phase8/build.py"); B = importlib.util.module_from_spec(sp); sp.loader.exec_module(B)
FILES = B.NEWER + ["app/ppocr_worker.py", "engine/glance.py", "phase8/live_4bit.json", "phase9/practice.py"]
def packed():
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z: [z.write(R / f, f) for f in FILES]
    return base64.b64encode(b.getvalue()).decode()
RUN = """P = [go(f"python phase9/practice.py {W}/practice_{g}.json {g} 2 phase7/pages phase8/pages", str(g), f"practice_{g}.log") for g in (0, 1)]
while any(p.poll() is None for p in P): time.sleep(10)
print("exit codes", [p.returncode for p in P], round(time.time() - T0))
for f in W.glob("*.log"): print("=" * 20, f); print(f.read_text()[-2500:])
shutil.rmtree(A, ignore_errors=True); print("BATCH DONE")"""
TEST = """# the locked test: our app on one GPU, Patram alone on the other. The code must be the locked code
import hashlib
for l in (A / "phase9/frozen/CODE_SHA256.txt").read_text().split("\\n"):
    if l.strip(): h, f = l.split(maxsplit=1); assert hashlib.sha256((A / f).read_bytes()).hexdigest() == h, f
Z = A / "phase9/pages"; Z.mkdir(parents=True, exist_ok=True); [shutil.copy(f, Z) for f in pathlib.Path("/kaggle/input").rglob("z[0-9][0-9].jpg")]
for z in pathlib.Path("/kaggle/input").rglob("phase9_pages_*.zip"): zipfile.ZipFile(z).extractall(Z)
S = json.loads((A / "phase9/pages/page_sha256.json").read_text()); assert len(S) == 30 and all(hashlib.sha256((Z / f"{n}.jpg").read_bytes()).hexdigest() == h for n, h in S.items()); print("code and 30 pages are the locked ones")
P = [go(f"python phase9/run9.py {w} {W}/test_{w}.json phase9/pages", str(g), f"test_{w}.log") for g, w in enumerate(("app", "alone"))]
while any(p.poll() is None for p in P): time.sleep(10)
print("exit codes", [p.returncode for p in P], round(time.time() - T0))
for f in W.glob("*.log"): print("=" * 20, f.name); print(f.read_text()[-2500:])
shutil.rmtree(A, ignore_errors=True); print("BATCH DONE")"""
if "test2" in sys.argv: sys.argv.append("test")
N = 2 if "test2" in sys.argv else 1; PG, FZ, ZIP, L0 = ("pages2", "frozen2", "phase9_pagesB_", "r") if N == 2 else ("pages", "frozen", "phase9_pages_", "z")
if N == 2: TEST = TEST.replace("phase9/frozen/", "phase9/frozen2/").replace("phase9/pages", "phase9/pages2").replace("z[0-9]", "r[0-9]").replace("phase9_pages_*", "phase9_pagesB_*").replace("/test_{w}.json", "/test2_{w}.json").replace("test_{w}.log", "test2_{w}.log")
if "test" in sys.argv:
    import hashlib, json
    pages = sorted((H / PG).glob(L0 + "*.jpg")); (H / PG / "page_sha256.json").write_text(json.dumps({f.stem: hashlib.sha256(f.read_bytes()).hexdigest() for f in pages}, indent=0)); (H / "upload").mkdir(exist_ok=True); part, size, n = [], 0, 1
    for f in pages + [None]:          # zips under 9 MB each, because one upload may hold 10 MB
        if f is None or size + f.stat().st_size > 9_000_000:
            with zipfile.ZipFile(H / f"upload/{ZIP}{n}.zip", "w") as z: [z.write(g, g.name) for g in part]
            part, size, n = [], 0, n + 1
        if f: part.append(f); size += f.stat().st_size
    print(n - 1, "zips")
    if (H / FZ / "CODE_SHA256.txt").exists(): FILES = [f for f in FILES if "live_4bit" not in f] + ["phase9/run9.py", f"phase9/{FZ}/CODE_SHA256.txt", f"phase9/{PG}/page_sha256.json"]; B.write(H / ("test2.ipynb" if N == 2 else "test.ipynb"), [("code", B.B0.replace("NEWER_FILES", packed())), ("code", B.B1.split("\nP = [go(")[0]), ("code", "import json\n" + TEST)])
else: B.write(H / "practice.ipynb", [("code", B.B0.replace("NEWER_FILES", packed())), ("code", B.B1.split("\nP = [go(")[0]), ("code", RUN)])
