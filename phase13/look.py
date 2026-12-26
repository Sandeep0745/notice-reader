import os; os.environ.setdefault("NOTICE_HEAR_FIRST", "1")          # the section is off in the app since the test; here it is shown as it was tested
import json,sys,re; sys.path[:0]=['engine']; import engine as E
from bs4 import BeautifulSoup
A={**json.load(open('phase9/test2_app.json',encoding='utf-8')),**json.load(open('phase12/test3_app.json',encoding='utf-8'))}
for n in sys.argv[1:]:
    s=A[n]['saved'][0]; r=E.convert(s['html'],s['ocr'],boxes=s['boxes'],cut=s['cut'],extra=s['extra']); b=BeautifulSoup(r['html'],'html.parser'); print('##',n,'| H1:',b.h1.get_text(' ',strip=True)[:90]); [print('   -',l.get_text(' ',strip=True)[:260]) for l in b.select('section[aria-labelledby=first] li')]
