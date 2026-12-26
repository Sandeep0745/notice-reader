"""A closer look: Patram reads again, enlarged, only the printed lines around a doubtful value. Its answer is a third opinion."""
import re
from PIL import Image
CLOSE = "Copy all text in this picture exactly as printed. Plain text only."
low = lambda s: re.findall(r"[a-z0-9]+", s.lower())
def find(boxes, before, value, after):
    """The boxes of the printed words that best fit the words around a value: (left, top, right, bottom, share of words found), or None."""
    want = low(before)[-6:] + low(value) + low(after)[:6]; best = None
    if len(want) < 2: return None
    for B in boxes:
        T = [low(b[0]) for b in B]; n = max(2, len(before.split()[-6:]) + len(value.split()) + len(after.split()[:6]))
        for i in range(max(1, len(B) - n + 1)):
            got = [w for t in T[i:i + n] for w in t]; left = list(got); hit = 0
            for w in want:
                if w in left: left.remove(w); hit += 1
            if best is None or hit / len(want) > best[0]: best = (hit / len(want), B[i:i + n])
    if not best or best[0] < .5: return None
    b = best[1]; return min(x[1] for x in b), min(x[2] for x in b), max(x[1] + x[3] for x in b), max(x[2] + x[4] for x in b), round(best[0], 2)
def crop(im, box):
    """Whole lines, with a little air above and below, enlarged so that the print is easy to read."""
    l, t, r, b = box[:4]; pad = max(18, min(60, (b - t) // 2)); c = im.crop((0, max(0, t - pad), im.width, min(im.height, b + pad)))
    k = min(2.0, 2400 / c.width); return c.resize((round(c.width * k), round(c.height * k)), Image.LANCZOS)
def around(text, start, end): return text[:start], text[start:end], text[end:]
def verdict(ours, other, seen):
    """ours, other or neither: which of the two wordings does the closer look show?"""
    f = lambda s: " ".join(low(s)); s = f" {f(seen)} "; a, b = f(ours) and f" {f(ours)} " in s, bool(other) and f(other) and f" {f(other)} " in s
    return "both" if a and b else "ours" if a else "other" if b else "neither"
