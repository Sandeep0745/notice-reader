"""Seconds until an answer has been spoken: the ways of phase7/listening.py, plus one more for a page with a top section "Hear this first": listen from the top to the entry that holds the answer. The same function for every tool."""
import listening as L
from bs4 import BeautifulSoup, NavigableString
def by_first(out, want):
    s = BeautifulSoup(out, "html.parser"); box = s.select_one("section[aria-labelledby=first]")
    if not box: return None
    t = 0
    for x in s.find("main").descendants:
        if x is box: break
        if type(x) is NavigableString and x.strip(): t += L.cost(x)
    li = box.find_all("li"); t += L.cost("heading level 1") + L.cost("Hear this first heading level 2") + L.cost(f"list with {len(li)} items"); want = [L.flat(w) for w in want]
    for x in li:
        x = " ".join(x.get_text(" ").split())
        if any(w in L.flat(x) for w in want): return t + next(L.cost(x[:k]) for k in range(1, len(x) + 1) if any(w in L.flat(x[:k]) for w in want))
        t += L.cost(x)
    return None
def seconds(out, want, kind="html"):
    t = L.times(L.speech(out, kind), want); return min([t[1]] + [x for x in ((by_first(out, want), L.by_list(out, want)) if kind == "html" else ()) if x]) if t else None
