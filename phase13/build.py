"""Builds phase13/practice.ipynb, the private GPU practice run. Run: python build.py"""
import base64, importlib.util, io, pathlib, zipfile
H = pathlib.Path(__file__).resolve().parent; R = H.parent; sp = importlib.util.spec_from_file_location("build8", R / "phase8/build.py"); B = importlib.util.module_from_spec(sp); sp.loader.exec_module(B)
FILES = [f"engine/{x}.py" for x in ("engine", "first", "gaps", "glance", "meaning")] + ["app/reader.py", "app/ppocr_worker.py", "requirements.txt", "requirements-gpu.txt", "requirements-paddle.txt"]
def packed(files):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z: [z.write(R / f, f) for f in files]
    return base64.b64encode(b.getvalue()).decode()
RUN = '''O = A / "all"; O.mkdir(exist_ok=True)
for f in pathlib.Path("/kaggle/input").rglob("*.jpg"):
    if len(f.stem) == 3 and f.stem[0] in "xzrq": shutil.copy(f, O)
for z in [*pathlib.Path("/kaggle/input").rglob("phase9_pages*.zip"), *pathlib.Path("/kaggle/input").rglob("phase12_pages*.zip")]: zipfile.ZipFile(z).extractall(O)
import torch; G = torch.cuda.device_count(); print(len(list(O.glob("*.jpg"))), "pages, GPUs", G)
P = [subprocess.Popen(f"python phase13/practice.py {W}/p13_{g}.json {g} {G} all", shell=True, cwd=A, env=dict(os.environ, CUDA_VISIBLE_DEVICES=str(g), PYTHONUNBUFFERED="1"), stdout=open(W / f"p13_{g}.log", "w"), stderr=subprocess.STDOUT) for g in range(G)]
while any(p.poll() is None for p in P): time.sleep(10)
print("PRACTICE exit codes", [p.returncode for p in P], round(time.time() - T0), "s")'''
SETUP = 'subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-r", str(A / "requirements-gpu.txt")], check=True); shutil.which("tesseract") or subprocess.run("apt-get -qq update && apt-get -qq install -y tesseract-ocr", shell=True); print("ready")'
TEST = '''import hashlib, json, torch
for l in (A / "phase13/frozen/CODE_SHA256.txt").read_text().split("\\n"):
    if l.strip(): h, f = l.split(maxsplit=1); assert hashlib.sha256((A / f).read_bytes()).hexdigest() == h, f
Z = A / "phase13/pages"
for f in pathlib.Path("/kaggle/input").rglob("c[0-9][0-9].jpg"): shutil.copy(f, Z)
for z in pathlib.Path("/kaggle/input").rglob("phase13_pages*.zip"): zipfile.ZipFile(z).extractall(Z)
S = json.loads((Z / "page_sha256.json").read_text()); assert len(S) == 50 and all(hashlib.sha256((Z / f"{n}.jpg").read_bytes()).hexdigest() == h for n, h in S.items()); G = torch.cuda.device_count(); print("code and 50 pages are the locked ones; GPUs", G, flush=True)
def both(name, a, b):
    P = []
    for g, (c, log) in enumerate((a, b)):
        P.append(go(c, str(g % G), log))
        if G == 1: P[-1].wait()
    while any(p.poll() is None for p in P): time.sleep(10)
    print(name, "exit codes", [p.returncode for p in P], round(time.time() - T0), "s", flush=True)
both("LOCKED TEST 4", (f"python phase13/run13.py app {W}/test4_app.json phase13/pages", "test4_app.log"), (f"python phase13/run13.py alone {W}/test4_alone.json phase13/pages", "test4_alone.log"))
both("PUBTABNET LONG", *[(f"python phase13/bench_long.py {W}/bench_long_{g}.json {g} 2", f"bench_long_{g}.log") for g in (0, 1)])
print("BATCH DONE")'''
def test():
    (H / "upload").mkdir(exist_ok=True); part, size, n = [], 0, 1
    for f in sorted((H / "pages").glob("c*.jpg")) + [None]:          # zips under 9 MB, because one upload may hold 10 MB
        if f is None or size + f.stat().st_size > 9_000_000:
            with zipfile.ZipFile(H / f"upload/phase13_pages_{n}.zip", "w") as z: [z.write(g, g.name) for g in part]
            part, size, n = [], 0, n + 1
        if f: part.append(f); size += f.stat().st_size
    LOCK = [l.split(maxsplit=1)[1] for l in (H / "frozen/CODE_SHA256.txt").read_text().split("\n") if l.strip()]; SET = B.B1.split("\ndef go(")[0] + "\ndef go(" + B.B1.split("\ndef go(")[1].split("\n")[0]
    B.write(H / "test.ipynb", [("code", B.B0.replace("NEWER_FILES", packed(sorted(set(FILES + LOCK + ["phase13/frozen/CODE_SHA256.txt", "phase13/pages/page_sha256.json", "phase13/bench_long.py", "phase12/bench.py"]))))), ("code", SET), ("code", TEST)]); print(n - 1, "zips")
if __name__ == "__main__":
    import sys
    if "test" in sys.argv: test(); sys.exit()
    B.write(H / "practice.ipynb", [("code", B.B0.replace("NEWER_FILES", packed(FILES + ["phase13/practice.py"]))), ("code", SETUP), ("code", RUN)])
