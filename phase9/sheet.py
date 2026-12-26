"""Contact sheets of the collected scans, to choose by eye. Run: python sheet.py FOLDER OUT"""
import json, pathlib, sys
from PIL import Image, ImageDraw
D, O = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); L = json.loads((D / "list.json").read_text(encoding="utf-8")); O.mkdir(parents=True, exist_ok=True)
for k in range(0, len(L), 12):
    S = Image.new("RGB", (6 * 330, 2 * 470), "white"); d = ImageDraw.Draw(S)
    for j, x in enumerate(L[k:k + 12]): im = Image.open(D / f"{x['id']}.jpg"); im.thumbnail((320, 440)); S.paste(im, (j % 6 * 330, j // 6 * 470 + 20)); d.text((j % 6 * 330 + 4, j // 6 * 470 + 4), f"{D.name} {x['id']} {x['site']} {x['of']}p", fill="red")
    S.save(O / f"{D.name}_{k // 12}.jpg", quality=80)
print(len(L))
