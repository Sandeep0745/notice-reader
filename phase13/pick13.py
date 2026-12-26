"""Collects scanned notices for the Phase 13 test. The method of phase9/pick.py, with more sites, more files a site and another shuffle. Leaves out every file used or only looked at before. Run: python pick13.py OUT PART PARTS"""
import collections, hashlib, io, json, pathlib, random, re, sys, time
H = pathlib.Path(__file__).resolve().parent; R = H.parent; OUT = pathlib.Path(sys.argv[1]); part, parts = int(sys.argv[2]), int(sys.argv[3]); sys.argv = ["pick.py", str(OUT)]; sys.path.insert(0, str(R / "phase9"))
import pick; from concurrent.futures import ThreadPoolExecutor
MORE = """nios.ac.in www.nta.ac.in www.du.ac.in www.uoh.ac.in cup.edu.in www.cuk.ac.in www.cukerala.ac.in cuap.ac.in www.cutm.ac.in ctuap.ac.in www.pondiuni.edu.in www.visvabharati.ac.in nehu.ac.in www.aus.ac.in www.igntu.ac.in www.svnit.ac.in www.nitt.edu www.nitw.ac.in www.nitrkl.ac.in www.mnnit.ac.in www.manit.ac.in nitc.ac.in www.nitk.ac.in www.annauniv.edu www.unom.ac.in mkuniversity.ac.in www.bdu.ac.in www.b-u.ac.in www.periyaruniversity.ac.in www.msuniv.ac.in kuk.ac.in mdu.ac.in www.gjust.ac.in cdlu.ac.in www.hpuniv.ac.in www.uok.edu.in www.kashmiruniversity.net www.jammuuniversity.ac.in www.lkouniv.ac.in www.dbrau.ac.in www.ccsuniversity.ac.in www.ddugu.ac.in www.uprtou.ac.in www.uou.ac.in www.kumaununiversity.ac.in patnauniversity.ac.in www.ppup.ac.in lnmu.ac.in ranchiuniversity.ac.in www.vbu.ac.in www.utkaluniversity.ac.in www.suniv.ac.in buodisha.edu.in www.klyuniv.ac.in www.buruniv.ac.in www.vidyasagar.ac.in nbu.ac.in www.wbnsou.ac.in dibru.ac.in www.assamuniversity.ac.in www.bhu.ac.in www.rmlau.ac.in www.barkatullahuniversity.ac.in www.davvonline.ac.in www.jiwaji.edu www.rdunijbpin.org www.prsu.ac.in www.unishivaji.ac.in www.bamu.ac.in nmu.ac.in www.sgbau.ac.in www.nagpuruniversity.ac.in www.srtmun.ac.in www.gujaratuniversity.ac.in www.msubaroda.ac.in www.vnsgu.ac.in www.spuvvn.edu www.uni-mysore.ac.in bangaloreuniversity.ac.in www.kud.ac.in www.mangaloreuniversity.ac.in www.gulbargauniversity.ac.in uoc.ac.in www.mgu.ac.in kannuruniversity.ac.in www.kakatiya.ac.in svuniversity.edu.in www.nagarjunauniversity.ac.in www.skuniversity.ac.in www.unigoa.ac.in ssc.gov.in upsc.gov.in www.ugc.gov.in www.aicte-india.org ncte.gov.in www.nmc.org.in depwd.gov.in thenationaltrust.gov.in nivh.gov.in www.nchmct.org navodaya.gov.in kvsangathan.nic.in""".split()
SITES = list(dict.fromkeys(pick.SITES + MORE))[part::parts]; SEEN = set(pick.used) | {x[k] for f in (R / "phase9").glob("new*/list.json") for x in json.loads(f.read_text(encoding="utf-8")) for k in ("url", "sha256")}
def site(s):
    end = time.time() + 40; L = pick.links(f"https://{s}/") or pick.links(f"http://{s}/"); pdf = [u for u, _ in L if ".pdf" in u.lower()]; more = [u for u, x in dict(L).items() if ".pdf" not in u.lower() and re.search(r"notice|circular|notification|announce|news|exam|order|tender|admission", u + x, re.I) and s.replace("www.", "") in u][:8]
    for u in more:
        if time.time() > end: break
        pdf += [v for v, _ in pick.links(u) if ".pdf" in v.lower()]
    pdf = [u for u in dict.fromkeys(pdf) if u not in SEEN]; random.Random("p13" + s).shuffle(pdf); return s, pdf[:16]
def fetch(a):
    s, u = a
    try: b = pick.get(u, 20); h = hashlib.sha256(b).hexdigest(); return (s, u, h, b) if b[:1024].lstrip()[:4] == b"%PDF" and h not in SEEN and len(b) < 15_000_000 else None
    except Exception: return None
import pypdfium2 as P
with ThreadPoolExecutor(16) as ex: S = list(ex.map(site, SITES))
with ThreadPoolExecutor(16) as ex: F = [x for x in ex.map(fetch, [(s, u) for s, p in S for u in p]) if x]
out, seen, n = [], set(), collections.Counter()
for s, u, h, b in F:
    if h in seen or n[s] >= 6: continue
    seen.add(h)
    try: d = P.PdfDocument(b); t = d[0].get_textpage().get_text_range()
    except Exception: continue
    if len(re.sub(r"\s", "", t)) >= 50 or len(d) > 20: continue
    n[s] += 1; i = f"{part}{len(out):03d}"; im = d[0].render(scale=60 / 72).to_pil().convert("RGB"); im.thumbnail((620, 800)); im.save(OUT / f"{i}.jpg", quality=60); (OUT / f"{i}.pdf").write_bytes(b); out.append({"id": i, "site": s, "url": u, "sha256": h, "of": len(d)})
(OUT / f"list_{part}.json").write_text(json.dumps(out, indent=0), encoding="utf-8"); print(part, sum(bool(p) for _, p in S), "of", len(SITES), "sites with PDFs,", len(F), "PDFs,", len(out), "scanned:", dict(n), flush=True)
