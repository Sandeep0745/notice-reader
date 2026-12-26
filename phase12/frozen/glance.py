"""NOT USED BY THE APP. "At a glance" failed its rule in two locked tests (phase9/RESULTS.md, sections 5 and 6) and was taken out. Kept so that those tests can be recomputed.

At a glance: Patram names the dates, times, fees and contacts of a notice and says what each is for. Plain code keeps an entry only when it can prove it:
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
    k = kind(start, end); same = [(a, e) for a, e, q, _ in E.values(s) if q == k] if k != "contact" else [(m.start(), m.end()) for m in CONTACT.finditer(s) if not is_value(m[0], E)]          # another date between the words and this date: the words belong to that one. What follows this date can belong to the next one
    if s[:x].rstrip().endswith(":"): x = max([i for i, _ in E.meaning.sentences(s) if i < x] or [0])          # "Saturday : (9:30 AM ...": the words before the colon belong to this value
    x = max([x] + [e for a, e in same if e <= start]); y = end if any(a >= end for a, e in same) else y; near = s[x:max(y, end)]
    before = next((q["text"] for q in reversed(blocks[:bi]) if q["t"] in ("h", "p") and q["text"].strip()), "") if len(content(near)) < 4 else ""
    return near + " " + before
is_value = lambda s, E: any(k in ("date", "time", "amount") for _, _, k, _ in E.values(s))
def places(blocks, value, E):
    """Where the value stands on our page: [(where, start, end, kind)]."""
    V = [(k, x) for _, _, k, x in E.values(value) if k in ("date", "time", "amount")]; out = []
    c = CONTACT.fullmatch(value.strip()) and not V
    for w, s in E.pieces(blocks):
        if blocks[w[0]].get("hand"): continue
        if c: out += [(w, m.start(), m.end(), "contact") for m in CONTACT.finditer(s) if (flat(m[0]) == flat(value) or len(flat(value)) > 5 and flat(value).isdigit() and flat(value) in flat(m[0])) and not is_value(m[0], E)]
        elif len(V) == 1 or len({k for k, _ in V}) == 1 and V: out += [(w, a, e, k) for a, e, k, x in E.values(s) if (k, x) == V[0] or k == V[0][0] == "date" and E.same(k, x, V[0][1])]
    return out
def seen(value, readings, E):
    if CONTACT.fullmatch(value.strip()) and not is_value(value, E): return any(flat(value) in flat(t) for t in readings)
    V = [(k, x) for _, _, k, x in E.values(value) if k in ("date", "time", "amount")]
    return bool(V) and all(any(E._match(k, x, k2, y) for t in readings for k2, y, _ in E._occ(t)) for k, x in V)
MOST, CONTACTS = 8, 3
OWN = re.compile(r"\b(issued?|dated|(?:notice|notification|circular|advertisement|press release) date|date of (?:the |this |earlier |reference |office )*(?:notice|notification|circular|letter|order|press release|advertisement|office order)|letter|reminder)\b", re.I)
TO = re.compile(r"\s*(?:-|\u2013|\u2014|to|till|and)\s*", re.I)
def widen(s, start, end, kind, E):
    """9:30 AM - 5:00 PM is one answer, not two: a value that opens a printed range is shown with its end."""
    V = [(a, e) for a, e, k, _ in E.values(s) if k == kind]
    if kind == "amount":          # 500+55=555/-: the sum is the answer, not its first part
        m = re.compile(r"(?:\s*/-)?\s*(?:\+\s*[\d,]+\s*(?:/-)?\s*)+=\s*(?:rs\.?\s*)?[\d,]*\d(?:\s*/-)?", re.I).match(s, end); return (start, m.end()) if m else (start, end)
    if kind == "contact":
        if s[end:end + 1].isalpha(): end = start + len(re.sub(r"[\s/,-]*\d*$", "", s[start:end]))          # 23130000/ 2313XXXX: the second number is not one
        if ")" in s[start:end] and "(" not in s[start:end] and s[max(0, start - 1):start] == "(": start -= 1
        return start, end
    if kind not in ("date", "time"): return start, end
    m = TO.match(s, end); nxt = next((e for a, e in V if m and a == m.end()), None)
    if nxt is None and kind == "time" and m and (h := re.compile(r"\d{1,2}(?:[:.]\d\d)?\s*[ap]\.?\s?m\b\.?|noon", re.I).match(s, m.end())): nxt = h.end()          # 10:00 am to 1 pm
    if nxt: return start, nxt
    prev = next((a for a, e in V if (b := TO.match(s, e)) and b.end() == start), None)
    if prev is None and kind == "date" and (d := re.search(r"(?<![\d./-])\d{1,2}\s*(?:st|nd|rd|th)?\s*(?:-|\u2013|\u2014|to|and|&)\s*$", s[:start], re.I)): prev = d.start()          # 05th to 14th Aug, 2024
    return (start if prev is None else prev), end
def quote(blocks, where, start, end, E):
    """The page's own words around a value: (before, after), or None when they do not say what it is for."""
    bi, i = where; b = blocks[bi]
    if b["t"] == "table" and isinstance(i, tuple) and isinstance(i[0], int):
        g, (r, c) = b["grid"], i; row = " ".join(x["text"] for j, x in enumerate(g[r]) if j != c and not x.get("cont") and not any(k in ("date", "time") for _, _, k, _ in E.values(x["text"])) and content(x["text"])); H = [] if not (b["header"] and r) else [g[0][c]["text"]] + [g[q][c]["text"] for q in range(1, min(r, 3)) if g[q][c].get("text") and all(x.get("repeat") or not x["text"] or not any(k in ("date", "time") for _, _, k, _ in E.values(x["text"])) for x in g[q]) and any(x.get("cont") for x in g[0]) and any(x.get("repeat") for x in g[q])]; head = ", ".join(dict.fromkeys(H))          # a heading over several columns has a second line: "Last date", "with a late fee of Rs. 50"
        t = E.squash(": ".join(x for x in (row, head) if x)); return (" ".join(t.split()[:40]) + ": ", "") if len(content(t)) >= 1 and row else None
    s = dict(E.pieces(blocks))[where]; x, y = next(((x, y) for x, y in E.meaning.sentences(s) if x <= start < y), (0, len(s))); before, after = s[x:start].split(), s[end:max(y, end)].split()
    if len(content(s[x:start] + " " + s[end:max(y, end)])) < 3 or re.search(r"\b(?:dated?|dt|on)\.?\s*[:.-]*\s*$", s[x:start], re.I) and (len(before) < 3 or re.search(r"\b(?:dated|dt)\.?\s*[:.-]*\s*$", s[x:start], re.I)): return None          # the date of a letter says nothing the reader must do
    return ("... " if len(before) > 14 else "") + " ".join(before[-14:]) + " ", ("" if s[end:end + 1] in ",.;:)" else " ") + " ".join(after[:8]) + (" ..." if len(after) > 8 else "")
def bare(value):
    """The contact itself, without a printed label in front of it such as "Phone:"."""
    m = CONTACT.findall(value); return [x.rstrip(".") for x in m] if m else []
def parts(value, E):
    """"03/11/2026 upto 11.59.59 PM" is a date and a time: each is looked for on its own. Two dates or two times stay one value."""
    V = [(a, e, k) for a, e, k, _ in E.values(value) if k in ("date", "time", "amount")]; return [value] if len({k for *_, k in V}) == 1 else [value[a:e] for i, (a, e, k) in enumerate(V) if k not in [q for *_, q in V[:i]]]
def check(blocks, answer, readings, E):
    """([{for, value, before, after, where, start, end, kind}], [dropped, with the reason]). "for" is Patram's wording, shown only when the page proves it.
    Otherwise the entry quotes the page's own words around the value, so that nothing is claimed that the page does not say."""
    keep, drop, full, T = [], [], content(" ".join(s for _, s in E.pieces(blocks))), dict(E.pieces(blocks))
    for value, what in parse(answer):
        for value in (parts(value, E) or bare(value) or [value]):
            P = places(blocks, value, E); w = content(what)
            if not P: drop.append((value, what, "not on our page")); continue
            if not seen(value, readings, E): drop.append((value, what, "not in a second reading")); continue
            P = [(p[0], *widen(T[p[0]], p[1], p[2], p[3], E), p[3]) for p in P]; best = max(P, key=lambda p: (len(w & content(context(blocks, *p[:3], E))), len(E.values(T[p[0]][p[1]:p[2]])), -p[0][0])); near = len(w & content(context(blocks, *best[:3], E))) / len(w) if w else 0; where, a, e, kind = best; s = T[where]
            if any(m.start() <= a < m.end() for m in E.CROSSED.finditer(s)): drop.append((value, what, "crossed out")); continue
            if kind != "contact" and OWN.search(what): drop.append((value, what, "the notice's own date, or that of another paper")); continue
            proved = bool(w) and w <= full and near >= .6 and not (kind in ("date", "time") and re.search(r"\b(from|between)\s*(?:[\d./-]+\s*)?$", s[:a], re.I) and not TO.search(s[a:e]));          # "from 10 October ..." is only the start of a period: the quote says so
            if proved and kind != "contact" and blocks[where[0]]["t"] == "table" and any(o != where and o[0] == where[0] and any(q == kind for _, _, q, _ in E.values(t)) and len(w & content(context(blocks, o, 0, 0, E))) / len(w) >= near for o, t in T.items() if isinstance(o[1], tuple) and isinstance(o[1][0], int)): proved = False          # "last date" fits several columns: quote the row and the heading instead
            k = {"value": s[a:e].strip().rstrip("."), "for": "", "before": "", "after": "", "where": where, "start": a, "end": e, "kind": kind}
            if any(x["where"] == where and x["start"] < e and a < x["end"] for x in keep): continue          # each printed value once
            if kind == "contact" and re.fullmatch(r"(?:19|20)\d\d\s*[-/]\s*(?:19|20)?\d\d", s[a:e].strip()): drop.append((value, what, "years, not a contact")); continue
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
