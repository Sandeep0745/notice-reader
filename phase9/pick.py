"""Collects scanned notices for the Phase 9 test from boards and universities. Run: python pick.py FOLDER. Every PDF is public; no reading tool sees it here.
Takes the PDF links on each site's start page and notice pages, keeps the files whose first page is only a picture, and drops every file used before."""
import collections, hashlib, html, json, pathlib, random, re, ssl, sys, time, urllib.parse as U, urllib.request
from concurrent.futures import ThreadPoolExecutor
R = pathlib.Path(__file__).resolve().parent.parent; D = pathlib.Path(sys.argv[1]); D.mkdir(parents=True, exist_ok=True)
SITES = """bseh.org.in www.pseb.ac.in upmsp.edu.in jac.jharkhand.gov.in cgbse.nic.in www.gseb.org kseab.karnataka.gov.in dge.tn.gov.in bse.ap.gov.in bseodisha.ac.in wbbse.wb.gov.in wbchse.wb.gov.in tbse.tripura.gov.in www.mbose.in www.bosem.in nbsenl.edu.in mbse.edu.in gbshse.in jkbose.nic.in ubse.uk.gov.in cisce.org rajeduboard.rajasthan.gov.in chseodisha.nic.in sscner.org.in
mu.ac.in www.unipune.ac.in uohyd.ac.in www.jnu.ac.in www.bhu.ac.in www.allduniv.ac.in www.tezu.ernet.in curaj.ac.in cusat.ac.in www.keralauniversity.ac.in cutn.ac.in cuh.ac.in www.cukashmir.ac.in www.cujammu.ac.in gndu.ac.in puchd.ac.in www.ggu.ac.in jmi.ac.in www.amu.ac.in www.ignou.ac.in cuo.ac.in www.cusb.ac.in mgcub.ac.in rgu.ac.in www.manipuruniv.ac.in www.tripurauniv.ac.in nagalanduniversity.ac.in mzu.edu.in cus.ac.in www.hnbgu.ac.in dhsgsu.edu.in www.bbau.ac.in gauhati.ac.in www.caluniv.ac.in jadavpuruniversity.in www.osmania.ac.in andhrauniversity.edu.in""".split()
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE          # some of these sites have expired certificates; the files are only looked at
def get(u, t, n=15_000_000): return urllib.request.urlopen(urllib.request.Request(U.quote(u, safe="/:%?=&+,;@()~!$'*"), headers={"User-Agent": "Mozilla/5.0"}), timeout=t, context=ctx).read(n)
def links(u):
    try: t = get(u, 12, 3_000_000).decode("utf-8", "ignore")
    except Exception: return []
    return [(U.urljoin(u, html.unescape(h.strip())), re.sub(r"<[^>]*>|\s+", " ", x)) for h, x in re.findall(r'<a\b[^>]*?href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', t, re.I | re.S)]
def site(s):
    end = time.time() + 45; L = links(f"https://{s}/") or links(f"http://{s}/"); pdf = [u for u, _ in L if ".pdf" in u.lower()]
    more = [u for u, x in dict(L).items() if ".pdf" not in u.lower() and re.search(r"notice|circular|notification|announce|news|exam", u + x, re.I) and s.replace("www.", "") in u][:6]
    for u in more:
        if time.time() > end: break
        pdf += [v for v, _ in links(u) if ".pdf" in v.lower()]
    pdf = list(dict.fromkeys(pdf)); random.Random(s).shuffle(pdf); return s, pdf[:14]
used = {}; [used.update({s.get("url"): 1, s.get("sha256"): 1}) for f in R.glob("*/**/sources.json") if "release" not in f.parts for s in json.loads(f.read_text(encoding="utf-8")).values() if isinstance(s, dict)]
def fetch(a):
    s, u = a
    if u in used: return None
    try:
        b = get(u, 20)
        h = hashlib.sha256(b).hexdigest()
        return (s, u, h, b) if b[:1024].lstrip()[:4] == b"%PDF" and h not in used and len(b) < 15_000_000 else None
    except Exception: return None
if __name__ == "__main__":
    import csv, pypdfium2 as P
    only = sys.argv[2:]          # some sites only, or "survey": the scans our survey found and no test used
    if only == ["survey"]: S = [(r["site"], [r["url"]]) for r in csv.DictReader(open(R / "evidence/notice_survey.csv", encoding="utf-8")) if r["result"] == "image" and r["url"] not in used and "cbse" not in r["site"]]
    else:
        with ThreadPoolExecutor(10) as ex: S = list(ex.map(site, only or SITES))
    with ThreadPoolExecutor(10) as ex: F = [x for x in ex.map(fetch, [(s, u) for s, p in S for u in p]) if x]
    out, seen = [], set()
    for s, u, h, b in F:          # the PDF library is used from one thread only
        if h in seen: continue
        seen.add(h)
        try: d = P.PdfDocument(b); t = d[0].get_textpage().get_text_range()
        except Exception: continue
        if len(re.sub(r"\s", "", t)) >= 50: continue
        i = f"{len(out):03d}"; im = d[0].render(scale=60 / 72).to_pil().convert("RGB"); im.thumbnail((620, 800)); im.save(D / f"{i}.jpg", quality=60); (D / f"{i}.pdf").write_bytes(b); out.append({"id": i, "site": s, "url": u, "sha256": h, "of": len(d)})
    (D / "list.json").write_text(json.dumps(out, indent=0), encoding="utf-8"); print(sum(bool(p) for _, p in S), "sites with PDFs,", len(F), "PDFs,", len(out), "scanned:", dict(collections.Counter(x["site"] for x in out)))
