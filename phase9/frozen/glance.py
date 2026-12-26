"""At a glance: Patram names the dates, times, fees and contacts of a notice and says what each is for. Plain code keeps an entry only when it can prove it:
the value is printed on our page AND in a second reading, and the words that say what it is for stand beside that value (same sentence, same table row or column heading).
Patram is never asked to choose "the last date": that choice was wrong 7 times in 15 (phase8/RESULTS.md, section 4)."""
import json, re
PROMPT = ('List the dates, times, fees and contacts printed in this notice as JSON: {"items": [{"value": "", "for": ""}]}. '
          '"value" is one date, time, amount of money, phone number, e-mail address or website, copied exactly as printed. '
          '"for" says in at most 8 words, taken from the notice itself, what that value is for, for example "last date to submit the form", "examination begins", "late fee", "help desk". '
          "Put deadlines first. At most 10 items. Leave out a value when the notice does not say what it is for. Never guess. Reply with the JSON only.")
STOP = set("the and for from with this that will are was has have been its their your our you all any per not into onto upon than then they them which who whom whose shall may can must date dates dated time number no".split())
CONTACT = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+|(?:https?://|www\.)[^\s,;<>()]+|(?<!\d)\+?\d[\d\s/()-]{6,}\d(?!\d)", re.I)
flat = lambda s: re.sub(r"[\W_]+", "", s.lower())
stem = lambda w: w[:5] if len(w) > 5 else w.rstrip("s")
content = lambda s: {stem(w) for w in re.findall(r"[a-z]{3,}", s.lower()) if w not in STOP}
def parse(a):
    """Every complete {"value", "for"} object of the answer, also when the answer was cut off."""
    out = []
    for m in re.finditer(r"\{[^{}]*\}", a or ""):
        try: d = json.loads(m[0])
        except ValueError: continue
        v, f = d.get("value"), d.get("for")
        if isinstance(v, (str, int, float)) and isinstance(f, str) and str(v).strip() and f.strip() and (str(v).strip(), f.strip()) not in out: out.append((str(v).strip(), f.strip()))
    return out[:10]
def context(blocks, where, start, end, E):
    """The words that belong to a value: its sentence and the heading above it, or its table row, column heading, section and caption."""
    bi, i = where; b = blocks[bi]
    if b["t"] == "table" and isinstance(i, tuple) and isinstance(i[0], int):
        g, (r, c) = b["grid"], i; sec = next((g[q][0]["text"] for q in range(r, -1, -1) if q in b["sections"]), "")
        return " ".join([x["text"] for x in g[r]] + ([g[0][c]["text"]] if b["header"] else []) + [sec, b.get("caption") or ""])
    s = dict(E.pieces(blocks))[where]; x, y = next(((x, y) for x, y in E.meaning.sentences(s) if x <= start < y), (0, len(s))); kind = lambda a, e: next((k for a2, _, k, _ in E.values(s) if a2 == a and k in ("date", "time", "amount")), "contact")
    k = kind(start, end); same = [(a, e) for a, e, q, _ in E.values(s) if q == k] if k != "contact" else [(m.start(), m.end()) for m in CONTACT.finditer(s) if not is_value(m[0], E)]          # another date between the words and this date: the words belong to that one
    x = max([x] + [e for a, e in same if e <= start]); y = min([y] + [a for a, e in same if a >= end]); near = s[x:max(y, end)]
    before = next((q["text"] for q in reversed(blocks[:bi]) if q["t"] in ("h", "p") and q["text"].strip()), "") if len(content(near)) < 4 else ""
    return near + " " + before
is_value = lambda s, E: any(k in ("date", "time", "amount") for _, _, k, _ in E.values(s))
def places(blocks, value, E):
    """Where the value stands on our page: [(where, start, end, kind)]."""
    V = [(k, x) for _, _, k, x in E.values(value) if k in ("date", "time", "amount")]; out = []
    c = CONTACT.fullmatch(value.strip()) and not V
    for w, s in E.pieces(blocks):
        if blocks[w[0]].get("hand"): continue
        if c: out += [(w, m.start(), m.end(), "contact") for m in CONTACT.finditer(s) if flat(m[0]) == flat(value) and not is_value(m[0], E)]
        elif len(V) == 1 or len({k for k, _ in V}) == 1 and V: out += [(w, a, e, k) for a, e, k, x in E.values(s) if (k, x) == V[0] or k == V[0][0] == "date" and E.same(k, x, V[0][1])]
    return out
def seen(value, readings, E):
    if CONTACT.fullmatch(value.strip()) and not is_value(value, E): return any(flat(value) in flat(t) for t in readings)
    V = [(k, x) for _, _, k, x in E.values(value) if k in ("date", "time", "amount")]
    return bool(V) and all(any(E._match(k, x, k2, y) for t in readings for k2, y, _ in E._occ(t)) for k, x in V)
MOST, CONTACTS = 8, 3
OWN = re.compile(r"\b(issued?|dated|(?:notice|notification|circular|advertisement|press release) date|date of (?:the |this |earlier |reference |office )*(?:notice|notification|circular|letter|order|press release|advertisement|office order))\b", re.I)
TO = re.compile(r"\s*(?:-|\u2013|\u2014|to|till|and)\s*", re.I)
def widen(s, start, end, kind, E):
    """9:30 AM - 5:00 PM is one answer, not two: a value that opens a printed range is shown with its end."""
    V = E.values(s); m = TO.match(s, end); nxt = next(((a, e) for a, e, k, _ in V if m and a == m.end() and k == kind), None); return (start, nxt[1]) if nxt and kind in ("date", "time") else (start, end)
def quote(blocks, where, start, end, E):
    """The page's own words around a value: (before, after), or None when they do not say what it is for."""
    bi, i = where; b = blocks[bi]
    if b["t"] == "table" and isinstance(i, tuple) and isinstance(i[0], int):
        g, (r, c) = b["grid"], i; row = " ".join(x["text"] for j, x in enumerate(g[r]) if j != c and not x.get("cont") and not any(k in ("date", "time") for _, _, k, _ in E.values(x["text"])) and content(x["text"])); head = g[0][c]["text"] if b["header"] and r else ""
        t = E.squash(": ".join(x for x in (row, head) if x)); return (" ".join(t.split()[:22]) + ": ", "") if len(content(t)) >= 1 and row else None
    s = dict(E.pieces(blocks))[where]; x, y = next(((x, y) for x, y in E.meaning.sentences(s) if x <= start < y), (0, len(s))); before, after = s[x:start].split(), s[end:max(y, end)].split()
    if len(content(s[x:start] + " " + s[end:max(y, end)])) < 3 or re.search(r"\b(?:dated?|dt|on)\.?\s*[:.-]*\s*$", s[x:start], re.I) and (len(before) < 3 or re.search(r"\b(?:dated|dt)\.?\s*[:.-]*\s*$", s[x:start], re.I)): return None          # the date of a letter says nothing the reader must do
    return ("... " if len(before) > 14 else "") + " ".join(before[-14:]) + " ", ("" if s[end:end + 1] in ",.;:)" else " ") + " ".join(after[:8]) + (" ..." if len(after) > 8 else "")
def bare(value):
    """The contact itself, without a printed label in front of it such as "Phone:"."""
    m = CONTACT.findall(value); return [x.rstrip(".") for x in m] if m else []
def check(blocks, answer, readings, E):
    """([{for, value, before, after, where, start, end, kind}], [dropped, with the reason]). "for" is Patram's wording, shown only when the page proves it.
    Otherwise the entry quotes the page's own words around the value, so that nothing is claimed that the page does not say."""
    keep, drop, full, T = [], [], content(" ".join(s for _, s in E.pieces(blocks))), dict(E.pieces(blocks))
    for value, what in parse(answer):
        for value in ([value] if any(k in ("date", "time", "amount") for _, _, k, _ in E.values(value)) else bare(value) or [value]):
            P = places(blocks, value, E); w = content(what)
            if not P: drop.append((value, what, "not on our page")); continue
            if not seen(value, readings, E): drop.append((value, what, "not in a second reading")); continue
            best = max(P, key=lambda p: (len(w & content(context(blocks, *p[:3], E))), -p[0][0])); near = len(w & content(context(blocks, *best[:3], E))) / len(w) if w else 0; where, a, e, kind = best; s = T[where]
            if any(m.start() <= a < m.end() for m in E.CROSSED.finditer(s)): drop.append((value, what, "crossed out")); continue
            if kind != "contact" and OWN.search(what): drop.append((value, what, "the notice's own date, or that of another paper")); continue
            proved = bool(w) and w <= full and near >= .6; a, e = widen(s, a, e, kind, E); k = {"value": s[a:e].strip().rstrip("."), "for": "", "before": "", "after": "", "where": where, "start": a, "end": e, "kind": kind}
            if any(x["where"] == where and x["start"] <= a < x["end"] for x in keep): continue          # each printed value once
            if kind == "contact" and re.search(r"\b(account|code|ifsc|ref|reference|pin|number of)\b", what, re.I): drop.append((value, what, "not a contact")); continue
            if kind == "contact": k["for"] = what[0].upper() + what[1:].rstrip(" :.-") if proved else "E-mail" if "@" in value else "Website" if re.search("www|http", value, re.I) else "Telephone or fax"
            elif proved and not any(same_label(x["for"], what) for x in keep) and sum(same_label(what, f) for _, f in parse(answer)) == 1: k["for"] = what[0].upper() + what[1:].rstrip(" :.-")
            else:
                q = quote(blocks, where, a, e, E)
                if not q: drop.append((value, what, "the page does not say what it is for")); continue
                k["before"], k["after"] = q
            keep.append(k)
    rank = lambda k: 3 if k["kind"] == "contact" else 0 if k["kind"] == "date" and E.CUE.search(k["for"] or k["before"] + k["after"]) else 1 if k["kind"] == "date" else 2
    keep.sort(key=rank); c = [k for k in keep if k["kind"] == "contact"][:CONTACTS]; return ([k for k in keep if k["kind"] != "contact"][:MOST - len(c)] + c), drop
same_label = lambda a, b: bool(a) and flat(a) == flat(b)
