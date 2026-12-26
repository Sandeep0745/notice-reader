"""Builds space/build, the folder to upload as a Hugging Face Space. Uploads nothing. Run: python make_space.py"""
import pathlib, shutil
H = pathlib.Path(__file__).resolve().parent; R = H.parent; B = H / "build"
if B.exists(): shutil.rmtree(B)
for f in ("app/reader.py", "app/ppocr_worker.py", "engine/engine.py", "engine/first.py", "engine/gaps.py", "engine/glance.py", "engine/meaning.py", "LICENSE"): (B / f).parent.mkdir(parents=True, exist_ok=True); shutil.copy(R / f, B / f)
shutil.copy(H / "app.py", B / "app.py"); (B / "packages.txt").write_text("tesseract-ocr\n")
base = [l for l in (R / "requirements.txt").read_text(encoding="utf-8").split("\n") if l.strip() and not l.startswith("#") and "flask" not in l.lower()]; gpu = [l for l in (R / "requirements-gpu.txt").read_text(encoding="utf-8").split("\n") if l.strip() and not l.startswith(("#", "-r")) and "bitsandbytes" not in l]
(B / "requirements.txt").write_text("\n".join(base + gpu + ["torchvision"]) + "\n", encoding="utf-8")
(B / "README.md").write_text("---\ntitle: Notice Reader\nsdk: gradio\napp_file: app.py\nlicense: apache-2.0\nshort_description: Scanned notices as pages a screen reader can use\nmodels:\n- bharatgenai/Patram1.5-7B\n---\nTurns a scanned notice into an accessible page with Patram 1.5. Needs ZeroGPU hardware and a secret `HF_TOKEN` of an account that has accepted Patram's terms.\n", encoding="utf-8")
print(*sorted(p.relative_to(B).as_posix() for p in B.rglob("*") if p.is_file()), sep="\n"); print((B / "requirements.txt").read_text())
