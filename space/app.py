"""Notice Reader as a Hugging Face Space (ZeroGPU): a visitor uploads a scan and gets the accessible page. Same engine and same questions to Patram as app/web.py, in half precision.
Try the page without a GPU: python app.py --saved ../app/samples/readings.json"""
import html, os, pathlib, sys, tempfile, time
H = pathlib.Path(__file__).resolve().parent; os.environ["NOTICE_FULL"] = "1"
sys.path[:0] = [str(p) for r in (H, H.parent) for p in (r / "app", r / "engine") if p.exists()]
try: import spaces          # must come before torch
except ImportError: spaces = None
import gradio as gr, reader
PAGES, SECONDS = 2, 90          # a visitor without an account has about two minutes of GPU a day
class Patram(reader.Patram):
    """Loaded once at the start. The second readings are made before the GPU is taken, so that GPU time is spent on Patram only."""
    def __init__(self):
        import torch; from transformers import AutoModelForImageTextToText, AutoProcessor
        kw = dict(revision=reader.REV, trust_remote_code=True); self.torch, self.seconds = torch, {}
        self.proc = AutoProcessor.from_pretrained(reader.REPO, **kw); self.model = AutoModelForImageTextToText.from_pretrained(reader.REPO, torch_dtype=torch.float16, **kw).eval().to("cuda")
        self.ban = [list(b) for b in sorted({tuple(self.proc.tokenizer(p + w, add_special_tokens=False)["input_ids"]) for p in ("", "\n", ">", " ") for w in reader.BAN}) if b]
    def second(self, im): return self.seconds[reader.page_key(im)]
saved = sys.argv[sys.argv.index("--saved") + 1] if "--saved" in sys.argv else None
MODEL = reader.Saved(saved) if saved else Patram()
def on_gpu(images, seconds): MODEL.seconds = seconds; return {k: v for k, v in reader.read_document(images, MODEL).items() if k in ("html", "ok", "pages")}
if spaces: on_gpu = spaces.GPU(duration=SECONDS)(on_gpu)
def read(path):
    if not path: return "Choose a file first.", "", None
    t = time.time()
    try: ims = reader.open_pages(pathlib.Path(path).read_bytes())
    except reader.BadFile as e: return str(e), "", None
    more = f" Only the first {PAGES} of {len(ims)} pages were read, because this demo has little GPU time." if len(ims) > PAGES else ""; ims = ims[:PAGES]
    r = on_gpu(ims, {} if saved else {reader.page_key(x): reader.ocr(x) for x in ims})
    if not r["ok"]: return r["pages"][0].get("error", "This notice could not be read."), "", None
    f = pathlib.Path(tempfile.mkdtemp()) / "notice.html"; f.write_text(r["html"], encoding="utf-8")
    return f"Your notice is ready, after {time.time() - t:.0f} seconds.{more} A mistake can go unnoticed, so check important dates with whoever sent the notice.", f'<iframe title="The notice as an accessible page" sandbox style="width:100%;height:720px;border:1px solid #555;background:#fff" srcdoc="{html.escape(r["html"], quote=True)}"></iframe>', str(f)
with gr.Blocks(title="Notice Reader") as demo:
    gr.Markdown("# Notice Reader\nTurns a scanned notice into a page that a screen reader can use, with headings and tables. Dates, times and amounts are read twice, and doubtful ones are marked. Patram 1.5 by BharatGen does the reading.\n\nBest with printed English notices. **Do not upload identity cards, bank papers or medical records.** This is a shared demo with little GPU time a day; if it is used up, try again tomorrow or sign in to Hugging Face.")
    f = gr.File(label="Scanned notice: PDF, JPG, PNG or TIFF", file_types=[".pdf", ".jpg", ".jpeg", ".png", ".tif", ".tiff"], type="filepath"); b = gr.Button("Read this notice", variant="primary")
    s = gr.Textbox(label="Status", interactive=False, lines=2); d = gr.File(label="Download the page, to open it with your screen reader"); o = gr.HTML(label="The notice")
    b.click(read, f, [s, o, d], api_name="read")
if __name__ == "__main__": demo.queue(max_size=10).launch(server_name="127.0.0.1" if saved else "0.0.0.0", server_port=int(os.environ.get("PORT", 7860)))
