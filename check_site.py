#!/usr/bin/env python3
"""站內檢查：連結是否壞、公開頁是否連到 internal、可見文字是否殘留內部編號。用法：python3 check_site.py"""
import os,re,sys,collections as C
from urllib.parse import urldefrag,unquote
from bs4 import BeautifulSoup
H=os.path.dirname(os.path.abspath(__file__))
pages=[]
for r,d,f in os.walk(H):
    if '/.git' in r or 'screenshots' in r: continue
    for x in f:
        if x.endswith('.html'): pages.append(os.path.relpath(os.path.join(r,x),H))
broken=[];leak=[];ids=C.defaultdict(list)
IDP=[r'\bJH-[A-Z0-9_-]{3,}',r'\bCP-[A-Za-z0-9_-]+-\d+',r'\bDC-[A-Z0-9_]*\d[A-Za-z0-9_-]*',r'\bec-20\d\d-\d\d-\d\d',r'\bPC\d\d\b',r'(?<![A-Za-z])X(?!86)\d\d\b',r'shard\d',r'llms-full',r'video_id']
import json
VIDS=[v['video_id'] for v in json.load(open(os.path.join(H,'..','merged','site-data','videos.json')))]
VRE=re.compile('(?<![A-Za-z0-9_-])('+'|'.join(re.escape(v) for v in VIDS)+')(?![A-Za-z0-9_-])')
idcache={}
for p in pages:
    html=open(os.path.join(H,p),encoding='utf-8').read()
    soup=BeautifulSoup(html,'lxml')
    internal=p.startswith('internal/')
    base=os.path.dirname(p)
    for a in soup.find_all('a',href=True):
        h=a['href']
        if re.match(r'(https?:|mailto:|#|javascript:)',h): continue
        t,frag=urldefrag(h); t=unquote(t.split('?')[0])
        if not t: continue
        tp=os.path.normpath(os.path.join(base,t))
        if not os.path.exists(os.path.join(H,tp)): broken.append((p,h)); continue
        if not internal and tp.startswith('internal'): leak.append((p,h))
        if frag and tp.endswith('.html'):
            if tp not in idcache: idcache[tp]=set(re.findall(r'\sid="([^"]+)"',open(os.path.join(H,tp),encoding='utf-8').read()))
            if frag not in idcache[tp]: broken.append((p,h+' (錨點不存在)'))
    if internal: continue
    for s in soup(['script','style']): s.decompose()
    for tag in soup.find_all(True):
        for k in list(tag.attrs):
            if k in ('placeholder','title','alt','aria-label'): 
                txt=tag.attrs[k]
                for pat in IDP:
                    for m in re.findall(pat,txt if isinstance(txt,str) else ''): ids[p].append(('attr:'+k,m))
    txt=soup.get_text(' ')
    for pat in IDP:
        for m in re.findall(pat,txt): ids[p].append(('text',m))
    for m in VRE.findall(txt): ids[p].append(('videoid',m))
print('頁數',len(pages)); print('壞連結',len(broken)); [print('  ',b) for b in broken[:30]]
print('公開頁連到 internal/',len(leak)); [print('  ',b) for b in leak[:30]]
n=sum(len(v) for v in ids.values()); print('可見文字編號殘留',n, '涉及頁',len(ids))
for p,v in list(ids.items())[:25]: print('  ',p,v[:4])
sys.exit(1 if broken or leak or n else 0)
