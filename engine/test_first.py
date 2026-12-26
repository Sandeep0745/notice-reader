"""The top section "Hear this first": whole sentences and rows, never a cut quote, never a word of Patram's own. Run: python test_first.py"""
import os, re, sys
os.environ["NOTICE_HEAR_FIRST"] = "1"          # the section is off in the app
import engine as E, first
from bs4 import BeautifulSoup
same = lambda h: [re.sub(r"<[^>]*>", " ", h.replace("</p>", "\n").replace("</tr>", "\n"))] * 2          # a second reading that agrees
def top(h, ocr=None, **k): r = E.convert(h, same(h) if ocr is None else list(ocr), **k); s = BeautifulSoup(r["html"], "html.parser").select_one("section[aria-labelledby=first]"); return [li.get_text(" ", strip=True) for li in s.select("li")] if s else []
P = "<p>NOTICE</p><p>{}</p>"
# the cases that made the old list wrong (phase13/RESULTS.md)
t = top(P.format("Accordingly, the deadline for online applications without a late fee has been extended to the period from June 17, 2026, to June 26, 2026.")); assert t == ["Accordingly, the deadline for online applications without a late fee has been extended to the period from June 17, 2026, to June 26, 2026."], t
t = top("<table><tr><th>Date</th><th>Timing</th><th>Events</th></tr><tr><td>24/10/26 to 25/10/26</td><td>06.00 A.M to 9.00 AM 3.30 P.M to 6.00 P.M</td><td>Volleyball</td></tr></table>"); assert "06.00 A.M to 9.00 AM 3.30 P.M to 6.00 P.M" in t[0] and "24/10/26 to 25/10/26" in t[0], t
t = top("<table><tr><th>Activity</th><th>Schedule</th></tr><tr><td>Teaching</td><td>Continued till 18.11.2026</td></tr></table>"); assert t == ["Activity: Teaching; Schedule: Continued till 18.11.2026"], t
# order: a deadline before a time, an outdated deadline last
t = top("<p>NOTICE</p><p>The meeting starts at 10:30 AM in the hall.</p><p>The last date was originally fixed as 02.06.2026 for all students.</p><p>Submit the form on or before 20.06.2026 without fail.</p>"); assert [x[:10] for x in t] == ["Submit the", "The meetin", "The last d"], t
t = top("<p>NOTICE</p><p>The deadline for the online application form without a late fee is extended for all to 26.06.2026.</p><p>The deadline with a late fee is 30.06.2026.</p><p>The hall opens at 9:00 AM for all of the candidates who come with their parents.</p><p>Papers start at 10:00 AM.</p>"); assert [x[:12] for x in t] == ["The deadline", "The deadline", "Papers start", "The hall ope"] and "without" in t[0], t
# a full stop in "M.Sc." or "Notice No. 12" ends no sentence
t = top(P.format("In continuation of Notice No. 12, the students of M.Sc. Chemistry may submit the form from 14.08.2026 to 17.08.2026.")); assert t == ["In continuation of Notice No. 12, the students of M.Sc. Chemistry may submit the form from 14.08.2026 to 17.08.2026."], t
# the notice's own number and date, and the dates of other papers, say nothing the reader must know first
assert top(P.format("CUTN-11(17)/2017-SS&H/Part File 08.10.2025")) == [] and top(P.format("Ref: Univ. Orders No. MR-158/22/2023, Dated 23rd August, 2023.")) == []
# contacts: with a label or an @, never an account number or a period of years
t = top("<p>NOTICE</p><p>Phone: 04366 277230, e-mail help@cutn.ac.in. Account No. 12345678901 at the bank. Years 2018-2021.</p>"); assert t == ["Contacts: 04366 277230, help@cutn.ac.in"], t
# doubtful values are marked here too
t = top(P.format("Submit the form on or before 20.06.2026 to the office."), ["NOTICE\nSubmit the form on or before 26.06.2026 to the office."] * 2); assert t[0].endswith("(please confirm)"), t
# long tables: two rows, then a link
T = "<table><tr><th>Date</th><th>Paper</th></tr>" + "".join(f"<tr><td>{d:02d}.03.2026</td><td>Paper number {d}</td></tr>" for d in range(1, 9)) + "</table>"; t = top(T); assert len(t) == 3 and "6 more rows" in t[2], t
# Patram's answer is only a pointer: the printed sentence is shown, or nothing
B = "<p>NOTICE</p><p>The library will be shut for repairs next week.</p><p>All students are requested to return their books to the counter without delay.</p>"
assert top(B, todo="All students are requested to return their books") == ["What to do: All students are requested to return their books to the counter without delay."]
assert top(B, todo="Please pay a fine of Rs. 900 by tomorrow") == [] and top(B, todo="Nothing.") == [] and top(B, todo="") == []
assert "<script" not in E.convert(P.format("Pay &lt;script&gt;x&lt;/script&gt; Rs. 500 at the counter of this office."), [])["html"]
# the page starts with the notice, not with the word "html"
assert BeautifulSoup(E.convert("<!DOCTYPE html><html><body><h1>CIRCULAR</h1><p>Some text for all of the students here.</p></body></html>", [])["html"], "html.parser").main.get_text(" ", strip=True).startswith("CIRCULAR")
del os.environ["NOTICE_HEAR_FIRST"]; assert "Hear this first" not in E.convert(P.format("Submit the form on or before 20.06.2026."))["html"]          # and off it stays
print("HEAR THIS FIRST PASSED")
