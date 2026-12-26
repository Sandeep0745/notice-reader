"""Lists every entry of "Hear this first" in the test output, for judging against the scans. Run: python entries.py"""
import json, pathlib
from bs4 import BeautifulSoup
H = pathlib.Path(__file__).resolve().parent
def entries(html): return [" ".join(x.get_text(" ").split()) for x in BeautifulSoup(html, "html.parser").select("section[aria-labelledby=first] li")]
if __name__ == "__main__":
    A = json.loads((H / "test4_app.json").read_text(encoding="utf-8"))
    for n, d in A.items():
        E = entries(d["html"]); print(n, "" if E else "(no section)", "| pointer:", (d["saved"][0].get("todo") or "-")[:60] if d.get("saved") else ""); [print(f"  {i}. {e}") for i, e in enumerate(E, 1)]
