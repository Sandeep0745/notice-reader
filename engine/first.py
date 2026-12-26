"""What to hear first. The notice's own sentences and table rows that hold a deadline, a time, an amount or a contact, put at the top, whole and word for word.
Whole on purpose: the earlier list "At a glance" cut quotes short, and nearly all of its wrong entries came from that: a period shown as one day, "without a late fee" cut to "a late fee", the first of two sessions (phase13/RESULTS.md).
Which of them come first is decided by plain rules, not by Patram, because on pages seen before that was sooner. Patram is asked what rules cannot tell: what the reader has to do and whom the notice is for; its answer is used only to find the printed sentence."""
import os, re
def on(): return os.environ.get("NOTICE_HEAR_FIRST") == "1"          # OFF: in the fourth locked test only 87% of the entries were right, and our rule asked for 95% (phase13/RESULTS.md). NOTICE_HEAR_FIRST=1 shows it, for experiments only
MOST, ROWS, LONG = 6, 2, 70
CONT = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+|https?://[^\s,;<>()]+|www\.[^\s,;<>()]+|(?<![\d/.-])\+?\d[\d\s()/-]{6,}\d(?![\d/.-])", re.I)
OWN = re.compile(r"^\W*(?:(?:f|ref|letter|memo|rc|no)\b[^a-z]*[\w./()&\s-]{0,60})?(?:date|dated|dt)\b[\s.:-]*[\w\s.,/-]{0,24}$", re.I)          # only the notice's own date or number
ABBR = re.compile(r"(?:\b[A-Za-z]|\b(?:nos?|sc|ph|dr|prof|smt|shri|sri|mr|mrs|ms|rs|st|viz|dt|sl|sr|vol|tech|com|ed|phil|govt|dept|deptt|univ|estt|ref|regd|asstt|jt|addl|hon|etc|para|cl|sec|art|fig|w\.e\.f|i\.e|e\.g)|(?<!\d)\d{1,2})\.\s*$", re.I)          # a full stop that ends no sentence: "M.Sc. Chemistry", "Notice No. 12", "2. Univ. Circular"
STRONG = re.compile(r"last date|due date|deadline|closing|latest by|not later than|on or before|without late fee|positively", re.I); PAST = re.compile(r"\b(originally|earlier|previous(?:ly)?|already|had been|instead of|postponed from)\b", re.I); REFER = re.compile(r"\b(?:dated|dt)\.?\s*[:.-]*\s*$", re.I)
def sentences(s, E):
    out = []
    for x, y in E.meaning.sentences(s):
        if out and ABBR.search(s[out[-1][0]:out[-1][1]].rstrip()) and len(s[out[-1][0]:out[-1][1]].split()) > 0: out[-1] = (out[-1][0], y)
        else: out.append((x, y))
    return out
COPY = re.compile(r"^\W*(cop(?:y|ies)\b.{0,60}\b(?:to|forwarded|following|information)\b|distribution\b|c\.?c\.?\s*[:-]|encl)", re.I)          # from here on the notice lists who gets a copy
def body(blocks):
    """The blocks before the list of people who get a copy. Tables further down still count."""
    end = next((i for i, b in enumerate(blocks) if i and b["t"] in ("p", "h") and COPY.match(b["text"])), len(blocks)); return [b if i < end or b["t"] == "table" else dict(b, hand=True) for i, b in enumerate(blocks)]
def units(blocks, E):
    """[(where, start, end, text, table number or 0, row)]: whole sentences outside tables and whole rows with their column headings."""
    out, nt = [], 0
    for bi, b in enumerate(body(blocks)):
        if b.get("hand"): continue
        if b["t"] == "table":
            nt += 1; g = b["grid"]
            for r, row in enumerate(g):
                if b["header"] and r == 0 or r in b["sections"]: continue
                sec = next((g[q][0]["text"] for q in range(r, -1, -1) if q in b["sections"]), "")
                c = [(g[0][j]["text"] if b["header"] else "", x["text"]) for j, x in enumerate(row) if x["text"] and not (x.get("cont") and not x.get("repeat"))]; out.append(((bi, (r, 0)), 0, 0, E.squash("; ".join(([sec] if sec else []) + [f"{h}: {t}" if h and h != t else t for h, t in c])), nt, r))
            continue
        if b["t"] == "h" and b.get("level") == 1: continue
        S = [((bi, None), b["text"])] if "text" in b else [((bi, i), x) for i, x in enumerate(b.get("items", []))]
        for w, s in S: out += [(w, x, y, E.squash(s[x:y]), 0, 0) for x, y in sentences(s, E) if s[x:y].strip()]
    return out
def choose(blocks, E):
    """([unit], {table number: rows not listed}, [contact]). Deadlines first, then times and amounts, then other dates; page order inside each."""
    X, more, C = [], {}, []
    for i, u in enumerate(units(blocks, E)):
        t = u[3]; k = {k for _, _, k, _ in E.values(t) if k in ("date", "time", "amount")}
        for m in CONT.finditer(t):
            v = m[0].strip(" .-/"); d = re.sub(r"\D", "", v)
            if (("@" in v or re.search("www|http", v, re.I)) or 8 <= len(d) <= 24 and not any(q in ("date", "time", "amount") for _, _, q, _ in E.values(v)) and re.search(r"ph|tel|mob|fax|call|contact|☎|phone|दूरभाष|फोन", t[:m.start()], re.I) and not re.search(r"account|a/c|code|ifsc", t[:m.start()][-40:], re.I)) and E.squash(v) not in C: C.append(E.squash(v))
        if not k or OWN.match(t) or len(t.split()) > LONG + 40: continue
        words = len(re.findall(r"[^\W\d_]{3,}", re.sub(E._M, " ", t, flags=re.I)))
        if words < 2: continue
        D = [a for a, _, q, _ in E.values(t) if q == "date"]; cue = bool(E.CUE.search(t))
        if k == {"date"} and not u[4] and not cue and all(REFER.search(t[:a]) for a in D): continue          # only the dates of other papers
        if k == {"date"} and not u[4] and len(t.split()) <= 8 and re.search(r"\w/\w", t[:D[0]]): continue          # "CUTN-11(17)/2017 08.10.2025": the notice's own number and date
        past = bool(PAST.search(t)); X.append((2.5 if past else 0 if "date" in k and STRONG.search(t) else .5 if "date" in k and cue else 1 if k & {"time", "amount"} else 2, i, u))
    X.sort(key=lambda x: (x[0], 1 if x[0] and x[2][4] else 0, x[1] if x[2][4] or not x[0] else len(x[2][3].split()), x[1])); out, n = [], {}          # deadlines stay in the order of the page, so that "without late fee" comes before "with late fee". Other equally important lines: the short ones first, because then the average wait is shortest
    for _, _, u in X:
        if u[4]:
            n[u[4]] = n.get(u[4], 0) + 1
            if n[u[4]] > ROWS: more[u[4]] = more.get(u[4], 0) + 1; continue
        if len(out) < MOST and u[3] not in [x[3] for x in out]: out.append(u)
    return out, more, C[:4]
norm = lambda s: re.findall(r"[^\W_]+", s.lower())
def find(blocks, answer, E):
    """The printed sentence Patram pointed to, whole, or "" when the page does not hold its words in this order. Nothing Patram wrote itself is ever shown."""
    a = norm(re.sub(r"<[^>]*>", " ", answer or ""))
    if len(a) < 2 or re.match(r"\W*(nothing|none|not stated|no\b)", answer or "", re.I): return ""
    U = units(blocks, E); best = ("", 0)
    for u in U:
        w = norm(u[3])
        if any(w[i:i + len(a)] == a for i in range(len(w))): return u[3]
        k = 0          # the longest run of words in common, for an answer that holds several sentences or drops a word
        for i in range(len(w)):
            for j in range(len(a)):
                q = 0
                while i + q < len(w) and j + q < len(a) and w[i + q] == a[j + q]: q += 1
                k = max(k, q)
        if k > best[1]: best = (u[3], k)
    return best[0] if best[1] >= max(5, .6 * min(len(a), len(norm(best[0])))) else ""
def box(blocks, doubts, E, pre="", todo="", who=""):
    """(HTML list items, number of values). doubts: places marked as doubtful, {(where): [(start, end)]}."""
    esc, li = E.esc, []; L, more, C = choose(blocks, E); shown = []
    for lab, a in (("What to do", todo), ("For", who)):
        t = find(blocks, a, E)
        if t and t not in shown and len(t.split()) <= LONG: shown.append((lab, t))
    P, shown = shown, []; firm = [u for u in L if not PAST.search(u[3]) and STRONG.search(u[3]) and any(k == "date" for _, _, k, _ in E.values(u[3]))]          # a firm deadline comes before what to do; when both are one sentence it is said once, with its label
    order = [(None, u) for u in firm if u[3] not in [t for _, t in P]] + [(lab, t) for lab, t in P] + [(None, u) for u in L if u not in firm]
    if P and any(u[3] == P[0][1] for u in firm): order.sort(key=lambda o: 0 if o[0] else 1)
    told = not C
    for lab, u in order:
        if not told and not lab and u not in firm: li.append("<li>Contacts: " + esc(", ".join(C)) + "</li>"); told = True          # short, so it does not have to wait for the long lines
        if lab: li.append(f"<li>{lab}: {esc(E.plain(u))}</li>"); shown.append(u); continue
        w, x, y, t, tab, r = u
        if t in shown: continue
        d = any(k[0] == w[0] and (k[1][0] == r if tab and isinstance(k[1], tuple) else k == w and any(a < y and x < b for a, b in v)) for k, v in doubts.items()); li.append(f"<li>{esc(E.plain(t))}{' (please confirm)' if d else ''}</li>")
    li += [f'<li><a href="#{pre}table-{n}">Table {n}</a> has {k} more row{"s" if k > 1 else ""} with dates, times or amounts.</li>' for n, k in more.items()]
    if not told: li.append("<li>Contacts: " + esc(", ".join(C)) + "</li>")
    return li
