# 由 build_full.py 末尾 exec 載入：共用 page()/e()/vlink()/VT/OV/C/PC/X。只寫本資料夾。
# 產生 themes.html、theme-*.html、trends.html（+assets/trends-data.js）、stats.html、predictions.html
import json as _j, re as _re, statistics as _st, collections as _C
from insights_rules import THEMES, ENT
S_ALL=J('statements.json'); DEC=J('decisions.json')
SMAP={s['id']:s for s in S_ALL}
yr=lambda d:(str(d or '')[:4] if _re.match(r'\d{4}',str(d or '')) else None)
TXT=lambda s:((s.get('en') or '')+' '+(s.get('zh') or '')).lower()
BUCKETS=[('2003–10',range(2003,2011)),('2011–14',range(2011,2015)),('2015–17',range(2015,2018))]+[(str(y),range(y,y+1)) for y in range(2018,2027)]
def bkt(y):
    if not y: return None
    y=int(y)
    for n,r in BUCKETS:
        if y in r: return n
BASE=_C.Counter(bkt(yr(s['date'])) for s in S_ALL)
SIG_ZH={'recurring_value':'反覆出現的價值觀','about_partners_customers':'談夥伴與客戶','self_description':'自我描述','response_to_sharp_question':'回應尖銳提問','about_employees':'談員工','about_competitors':'談競爭者','failure_or_mistake':'談失敗與錯誤','inconsistency_candidate':'可能前後不一'}
SIG_IC={'recurring_value':'🔁','about_partners_customers':'🤝','self_description':'🪞','response_to_sharp_question':'❓','about_employees':'👥','about_competitors':'⚔️','failure_or_mistake':'🩹','inconsistency_candidate':'⚖️'}
DIM_ZH={'strategic_judgment':'策略判斷','honesty_credibility':'誠實與可信度','prediction_accuracy':'預測準確度','relationships_trust':'關係與信任','self_awareness_humility':'自知與謙遜','values_integrity':'價值觀與正直','leadership_management':'領導與管理','risk':'風險','emotional_resilience':'情緒韌性','promise_delivery':'承諾與兌現','execution':'執行','accountability':'當責','ego_vs_reality':'自我 vs 現實','learning_adaptability':'學習與調適'}
TYPE_ZH={'opinion':'觀點','claim_fact':'事實陳述','self_description':'自我描述','forecast':'預測','value_statement':'價值觀陳述','humor_or_aside':'玩笑／旁白','anecdote':'故事','explanation':'解釋','commitment':'承諾','other':'其他','praise':'讚美'}
NAV_EXTRA=None
def sline(counts,w=120,h=26,share=True):
    # counts: dict bucket->n ; draws share of base per bucket as polyline (svg)
    vals=[(counts.get(b,0)/BASE[b] if share and BASE[b] else counts.get(b,0)) for b,_ in BUCKETS]
    mx=max(vals) or 1; n=len(vals)
    pts=' '.join(f'{i*(w-4)/(n-1)+2:.1f},{h-2-(v/mx)*(h-4):.1f}' for i,v in enumerate(vals))
    return f'<svg class="spark" viewBox="0 0 {w} {h}" width="{w}" height="{h}" aria-hidden="true"><polyline fill="none" stroke="var(--accent)" stroke-width="1.6" points="{pts}"/></svg>'
def srow(s):
    vt=VT.get(s['video_id'],{}); title=(vt.get('title') or s['video_id'])[:60]
    zh=f'<p class="q-zh">{e(s["zh"])}</p>' if s.get('zh') else ''
    tsl=f'<a class="ts-link" href="{e(vlink(s))}">{e(s["timestamp"])}</a>' if s.get('timestamp') else '<span class="notes">無時間戳（財報會）</span>'
    return f'<div class="evidence compact"><p class="q-en">「{e(s["en"])}」</p>{zh}<p class="src">{tsl} · <a href="video-{e(s["video_id"])}.html">{e(title)}</a> · {e(s["date"])} · <span class="chip chip-{e(s["grade"]).lower()}">{e(s["grade"])}</span> </p></div>'
def pick3(L):
    ok=[s for s in L if s.get('speaker_conf')=='high' and s.get('timestamp') and 40<=len(s['en'])<=260]
    pri=[s for s in ok if 'recurring_value' in (s.get('signals') or []) or s.get('type') in ('value_statement','self_description')] or ok or L
    pri=sorted(pri,key=lambda s:(str(s['date']),s['id']))
    if len(pri)<=3: return pri
    return [pri[0],pri[len(pri)//2],pri[-1]]
# ---------- 主題歸類
TH=[]  # dict(key,name,icon,kind,rule,stm)
for k,n,ic,p in THEMES:
    r=_re.compile(p); TH.append(dict(key=k,name=n,icon=ic,kind='kw',rule=p,stm=[s for s in S_ALL if r.search(TXT(s))]))
for sg,n in SIG_ZH.items():
    TH.append(dict(key='sig-'+sg.replace('_','-'),name=n,icon=SIG_IC[sg],kind='sig',rule=f'signals 含 {sg}（抽取時標註）',stm=[s for s in S_ALL if sg in (s.get('signals') or [])]))
for t in TH:
    L=t['stm']; t['n']=len(L); t['vids']=len({s['video_id'] for s in L})
    ys=sorted(int(yr(s['date'])) for s in L if yr(s['date'])); t['first']=ys[0] if ys else None
    bc=_C.Counter(bkt(yr(s['date'])) for s in L); t['bc']=bc
    elig=[(bc[b]/BASE[b],b) for b,_ in BUCKETS if BASE[b]>=50 and bc[b]]
    t['peak']=max(elig) if elig else None
    t['rawpeak']=max(((bc[b],b) for b,_ in BUCKETS),default=(0,None))
    t['cp']=None
NONE_KW=sum(1 for s in S_ALL if not any(_re.search(p,TXT(s)) for *_,p in THEMES))
def theme_card(t):
    pk=t['peak']; q=''.join(srow(s) for s in pick3(t['stm']))
    pk_s=f'占比最高在 {pk[1]}（該期原話 {pk[0]*100:.1f}%）' if pk else '樣本不足'
    return f'''<article class="card theme" id="{t['key']}"><div class="meta"><span class="chip">{'關鍵詞歸類' if t['kind']=='kw' else '抽取標註'}</span></div>
<h3><span class="th-ic">{t['icon']}</span> <a href="theme-{t['key']}.html">{e(t['name'])}</a></h3>
<p class="th-num"><b>{t['n']:,}</b> 句原話 · {t['vids']} 支影片／財報會 · 最早 {t['first']} · {pk_s}</p>
<div class="th-spark">{sline(t['bc'],220,34)}<span class="notes">占各期原話比例（{BUCKETS[0][0]}→2026）</span></div>
<p class="notes">代表原話（規則：講者信心 high、有時間戳，優先「反覆價值觀／自我描述／價值觀陳述」，取最早、中間、最新各一句）：</p>{q}
<p class="more"><a href="theme-{t['key']}.html">看全部 {t['n']:,} 句 →</a></p></article>'''
kw=[t for t in TH if t['kind']=='kw']; sg=[t for t in TH if t['kind']=='sig']
kw.sort(key=lambda t:-t['n']); sg.sort(key=lambda t:-t['n'])
body=f'''<p class="kicker">研究專題</p><h1 class="ins-title">主題</h1>
<p class="lead">把 {len(S_ALL):,} 句已核對的黃仁勳原話，歸成 {len(kw)} 條「他談什麼」和 {len(sg)} 條「從原話看這個人」的線索。每條附句數、影片數、占比最高的時期與代表原話。</p>
<div class="notes-box"><b>怎麼算的</b>：「他談什麼」用公開的關鍵詞規則比對英文原話＋AI 中譯初稿，一句可同時落入多個主題，可能誤分；{NONE_KW:,} 句（{NONE_KW/len(S_ALL)*100:.0f}%）沒有命中任何主題。「從原話看這個人」用抽取時逐句標的 signals，不是關鍵詞。占比最高時期只計原話 ≥50 句的時期；2003–2017 合計僅 {sum(BASE[b] for b in ('2003–10','2011–14','2015–17'))} 句，早期結論要打折。不做心理診斷；人物判讀見<a href="cards.html">人物卡</a>。</div>
<section class="section"><h2>從原話看這個人（{len(sg)} 條）</h2><div class="grid-2">{''.join(theme_card(t) for t in sg)}</div></section>
<section class="section"><h2>他談什麼（{len(kw)} 條）</h2><div class="grid-2">{''.join(theme_card(t) for t in kw)}</div></section>'''
page('themes.html','主題',body,'themes.html')
for t in TH:
    by=_C.defaultdict(list)
    for s in t['stm']: by[yr(s['date']) or '????'].append(s)
    yrs=sorted(by,reverse=True)
    toc=''.join(f'<a href="#y{y}">{y}（{len(by[y])}）</a>' for y in yrs)
    secs=''.join(f'<section class="section" id="y{y}"><h2>{y}（{len(by[y])} 句）</h2>{"".join(srow(s) for s in sorted(by[y],key=lambda s:(str(s["date"]),s["id"])))}</section>' for y in yrs)
    rule=f'<code>{e(t["rule"])}</code>' if t['kind']=='kw' else e(t['rule'])
    body=f'''<p class="kicker">主題 · <a href="themes.html">返回主題</a> · <a href="trends.html">看趨勢</a></p><h1 class="ins-title">{t['icon']} {e(t['name'])}</h1>
<p class="lead">{t['n']:,} 句原話 · {t['vids']} 支影片／財報會。依年份由新到舊，全部是 QUOTE（中譯為 AI 初稿）。</p><p class="notes">歸類規則：{rule}</p><div class="toc year-toc">{toc}</div>{secs}'''
    page(f'theme-{t["key"]}.html',t['name'],body,'themes.html')
# ---------- 趨勢
hm_rows=''
for grp,L in (('從原話看這個人',sg),('他談什麼',kw)):
    hm_rows+=f'<tr class="hm-grp"><th colspan="{len(BUCKETS)+2}">{grp}</th></tr>'
    for t in L:
        vals=[(t['bc'][b]/BASE[b] if BASE[b] else 0) for b,_ in BUCKETS]; mx=max(vals) or 1
        cells=''.join(f'<td class="hm-c" style="--a:{v/mx:.2f}" title="{b}：{t["bc"][b]}/{BASE[b]} 句（{v*100:.1f}%）"><a href="theme-{t["key"]}.html">{v*100:.0f}</a></td>' for (b,_),v in zip(BUCKETS,vals))
        hm_rows+=f'<tr><th class="hm-name"><a href="theme-{t["key"]}.html">{t["icon"]} {e(t["name"])}</a></th>{cells}<td class="hm-tot">{t["n"]:,}</td></tr>'
hm_head='<tr><th>主題</th>'+''.join(f'<th>{b}</th>' for b,_ in BUCKETS)+'<th>句</th></tr>'
hm_base='<tr class="hm-base"><th>該期原話數</th>'+''.join(f'<td>{BASE[b]}</td>' for b,_ in BUCKETS)+'<td></td></tr>'
# 人物／公司
ent_rows=[]
for z,en,role,p in ENT:
    r=_re.compile(p); L=[s for s in S_ALL if r.search(TXT(s))]
    if len(L)<3: continue
    bc=_C.Counter(bkt(yr(s['date'])) for s in L); mb=max(bc.items(),key=lambda x:x[1])[0]
    ex=pick3(L)[-1] if pick3(L) else L[-1]
    ent_rows.append((z,en,role,len(L),len({s['video_id'] for s in L}),sline(bc,110,24,share=False),mb,ex))
ent_rows=sorted(ent_rows,key=lambda x:-x[3])
ent_html=''.join(f'<tr><td><b>{e(z)}</b><br><span class="notes">{e(en)}{" · "+e(role) if role else ""}</span></td><td class="num">{n}</td><td class="num">{v}</td><td>{sp}</td><td>{e(mb)}</td><td class="ex"><a class="ts-link" href="{e(vlink(x))}">{e(x.get("timestamp") or "原文")}</a> 「{e(x["en"][:110])}{"…" if len(x["en"])>110 else ""}」<span class="notes"> {e(x["date"])}</span></td></tr>' for z,en,role,n,v,sp,mb,x in ent_rows)
# 他嘴裡的未來
FUT=_C.defaultdict(list)
for s in S_ALL:
    y0=yr(s['date'])
    if not y0: continue
    for m in set(_re.findall(r'(?i)\b(?:in|by|around|until|through|before|after|of|since|from|to|year|early|late|mid|starting|beyond)\s+(20[0-9]{2})\b(?!\s*(?:billion|million|ti\b|super|series|gpu|card|dollars|watts))',s['en'])):
        if int(m)>int(y0): FUT[int(m)].append((int(m)-int(y0),s))
ftot=sum(len(v) for v in FUT.values())
fmx=max(len(v) for v in FUT.values()) if FUT else 1
fys=range(min(FUT),max(FUT)+1) if FUT else []
fbars=''.join(f'<div class="yb" title="{y}：{len(FUT.get(y,[]))} 次"><i style="height:{max(1,int(len(FUT.get(y,[]))/fmx*100)) if FUT.get(y) else 0}%"></i><span>{str(y)[2:] if y%5==0 or len(FUT.get(y,[]))==fmx else ""}</span></div>' for y in fys)
ftop=sorted(FUT.items(),key=lambda x:-len(x[1]))[:6]
def fex(L):
    L2=sorted([x for x in L if x[1].get('timestamp')],key=lambda x:(str(x[1]['date']),x[1]['id'])) or sorted(L,key=lambda x:str(x[1]['date']))
    return L2[0][1]
fcards=''.join(f'<div class="fut"><b>{y}</b><span>被提到 {len(L)} 次 · 說的時候距那年中位數 {_st.median([d for d,_ in L]):g} 年</span>{srow(fex(L))}</div>' for y,L in sorted(ftop))
NEXTY=_C.Counter(bkt(yr(s['date'])) for s in S_ALL if _re.search(r'next year|this time next year',s['en'].lower()))
# 自己比一比的資料
_j.dump([[int(yr(s['date']) or 0),(s.get('en') or '').lower(),(s.get('zh') or '').lower()] for s in S_ALL],open(os.path.join(H,'assets','trends-data.json.tmp'),'w'),ensure_ascii=False)
open(os.path.join(H,'assets','trends-data.js'),'w').write('window.JH_STMTS='+open(os.path.join(H,'assets','trends-data.json.tmp')).read()+';window.JH_BUCKETS='+_j.dumps([[b,list(r)[0],list(r)[-1]] for b,r in BUCKETS],ensure_ascii=False)+';')
os.remove(os.path.join(H,'assets','trends-data.json.tmp'))
presets=[('AI 工廠, data center','ai factory, data center'),('中國 vs 美國','china, united states'),('台積電','tsmc'),('機器人 vs 自駕','robot, self-driving'),('「明年」','next year'),('倒閉','out of business'),('員工','employee'),('「全面量產」','full production')]
pre=''.join(f'<button type="button" class="chip" data-ng="{e(v)}">{e(z)}</button>' for z,v in presets)
body=f'''<p class="kicker">資料洞察</p><h1 class="ins-title">黃仁勳在關心什麼</h1>
<p class="lead">把 {len(S_ALL):,} 句已核對原話按年份攤開，看 AI 工廠、中國、台積電、失敗、員工這些話題在他嘴裡什麼時候升溫、什麼時候冷下來。</p>
<div class="notes-box"><b>統計範圍</b>：只算「抽出的黃仁勳原話」（不含主持人、不含全逐字稿）。2003–2010、2011–2014、2015–2017 樣本少，各合成一欄；每欄底下標了該期原話數。2021–2024（拜登政府期間）語料偏薄，2026 年單年就占 {OV['statements_by_year'].get('2026',0):,} 句。日期用合併後（已更正）的影片日期。</div>
<section class="section"><h2>話題熱力圖</h2><p class="lead">每格數字＝那一期原話中命中該主題的百分比；顏色按每一列自己的最高點深淺，看的是這個主題在他嘴裡什麼時候最熱。點格子進主題頁看原話。</p>
<div class="hm-wrap"><table class="hm">{hm_head}{hm_rows}{hm_base}</table></div></section>
<section class="section"><h2>自己比一比</h2><p class="lead">輸入最多 4 個詞（逗號隔開），看它們在原話裡逐期出現的比例（每 100 句原話有幾句提到）。比對英文原話與 AI 中譯初稿；中文不會自動翻成英文。</p>
<form class="ng-form" onsubmit="return false"><input id="ngq" type="search" autocomplete="off" placeholder="例如：tsmc, china" aria-label="要比較的詞"><button type="submit" class="ng-go">比較</button></form>
<div class="filters ng-presets">{pre}</div><div id="ng-out"><p class="notes">這個圖需要啟用 JavaScript。</p></div></section>
<section class="section"><h2>他嘴裡的公司與人</h2><p class="lead">原話裡提到這些公司或人物的句數（關鍵詞比對；少於 3 句的不列）。小折線是各期句數。例句取最新一句符合選句規則的原話。</p>
<table class="ent"><tr><th>對象</th><th>句</th><th>影片</th><th>各期</th><th>最多</th><th>例句</th></tr>{ent_html}</table>
<p class="notes">原話以 Jensen 本人為準，所以「被主持人問到」不算；這也是川普、拜登句數偏低的原因之一（拜登 0 句未列）。</p></section>
<section class="section"><h2>他嘴裡的未來</h2><p class="lead">原話裡每提到一次「比說話當年更晚的年份」算一次（只算前面接 in／by／around／until 等介詞的四位數年份，排除 RTX 2060 這類型號），共 {ftot} 次。下方是被提得最多的 {len(ftop)} 個年份與一句原話（取最早有時間戳的一句）。</p>
<div class="year-bars fut-bars">{fbars}</div><p class="notes">X 軸 {min(FUT) if FUT else ''}–{max(FUT) if FUT else ''}。另外，含「next year」的原話：{'、'.join(f'{b} {NEXTY[b]}' for b,_ in BUCKETS if NEXTY[b])}（句）。</p><div class="grid-2">{fcards}</div></section>
<script src="assets/trends-data.js"></script><script src="assets/insights.js"></script>'''
page('trends.html','趨勢',body,'trends.html')
# ---------- 統計
def plen(x):
    p=[int(a) for a in str(x or '').split(':') if a.isdigit()]
    return sum(v*60**i for i,v in enumerate(reversed(p))) if p else 0
VA=[v for v in VIDS if v.get('status')!='earnings_call']; EC=[v for v in VIDS if v.get('status')=='earnings_call']
USED=[v for v in VA if v.get('n_statements')]
hrs=sum(plen(v.get('length')) for v in VA)/3600; hrs_used=sum(plen(v.get('length')) for v in USED)/3600
words=sum(len(_re.findall(r"[A-Za-z][A-Za-z']*",s['en'])) for s in S_ALL)
GROUP={'extracted':'有抽到原話','partial_dup_extracted':'有抽到原話','extracted_all_merged':'原話全併入他片','same_event_dup':'同場重複上傳','earnings_call_video_dup':'財報會影片版','no_jensen_speech':'無黃仁勳發言','replay_only_no_new':'重播無新內容'}
GK=['有抽到原話','原話全併入他片','同場重複上傳','財報會影片版','重播無新內容','無黃仁勳發言','財報會逐字稿']
GC={'有抽到原話':'var(--accent)','原話全併入他片':'#8aa0b2','同場重複上傳':'#b9c3cc','財報會影片版':'#c9b48a','重播無新內容':'#d8d2c4','無黃仁勳發言':'#e3ddd0','財報會逐字稿':'var(--quote)'}
vy=_C.defaultdict(_C.Counter)
for v in VIDS:
    g='財報會逐字稿' if v.get('status')=='earnings_call' else GROUP.get(v.get('status'),'其他')
    vy[yr(v.get('date')) or '????'][g]+=1
vmx=max(sum(c.values()) for c in vy.values())
vbars=''.join(f'<div class="yb stack" title="{y}：'+'、'.join(f'{g} {vy[y][g]}' for g in GK if vy[y][g])+f'"><div class="stk" style="height:{sum(vy[y].values())/vmx*100:.0f}%">'+''.join(f'<i style="flex:{vy[y][g]};background:{GC[g]}"></i>' for g in GK if vy[y][g])+f'</div><span>{y[2:]}</span></div>' for y in sorted(vy) if y!='????')
vleg=''.join(f'<span><i style="background:{GC[g]}"></i>{g}</span>' for g in GK)
ch=_C.Counter(v.get('channel') or '（未標頻道）' for v in VA).most_common(12)
chm=ch[0][1]
chh=''.join(f'<div class="meter"><span>{e(k)}</span><div class="bar"><i style="width:{n/chm*100:.0f}%"></i></div><span class="n">{n}</span></div>' for k,n in ch)
lng=sorted(USED,key=lambda v:-plen(v.get('length')))[:10]
lngh=''.join(f'<tr><td>{i}</td><td><a href="video-{e(v["video_id"])}.html">{e((v.get("title") or "")[:90])}</a></td><td>{e(v.get("date"))}</td><td>{e(v.get("channel") or "")}</td><td class="num">{e(v.get("length"))}</td><td class="num">{v.get("n_statements")}</td></tr>' for i,v in enumerate(lng,1))
# 標籤
LAB=['FACT','QUOTE','INTERPRETATION','HYPOTHESIS','UNKNOWN']
objs=[('原話',[s.get('label') for s in S_ALL]),('承諾／預測',[c.get('claim_label') for c in C]),('決策',[d.get('claim_label') for d in DEC]),('人物卡',[x.get('label') for x in PC['cards']]),('矛盾組判讀',[g.get('analysis_label') for g in X])]
labh=''.join(f'<tr><td>{o}</td>'+''.join(f'<td class="num">{_C.Counter(L)[l] or "—"}</td>' for l in LAB)+f'<td class="num">{len(L)}</td></tr>' for o,L in objs)
def walk(o,skip=('label','claim_label','analysis_label')):
    if isinstance(o,dict):
        for k,v in o.items():
            if k in skip: continue
            yield from walk(v)
    elif isinstance(o,list):
        for v in o: yield from walk(v)
    elif isinstance(o,str): yield o
inl=_C.Counter()
for src in (S_ALL,C,DEC,PC,X):
    for st in walk(src):
        for m in _re.findall(r'\b(FACT|INTERPRETATION|HYPOTHESIS|UNKNOWN)\b',st): inl[m]+=1
inlh='、'.join(f'{l} {inl[l]}' for l in LAB if inl[l])
gN=lambda x:(_re.match(r'E[1-4]',str(x or '')) or [None])[0]
gobjs=[('原話',[gN(s.get('grade')) for s in S_ALL]),('承諾／預測',[gN(c.get('evidence_grade')) for c in C]),('決策',[gN(d.get('evidence_grade')) for d in DEC])]
grh=''.join(f'<tr><td>{o}</td>'+''.join(f'<td class="num">{_C.Counter(L)[g] or "—"}</td>' for g in ('E1','E2','E3','E4'))+'</tr>' for o,L in gobjs)
selfrep=sum(1 for d in DEC if 'self-report' in str(d.get('evidence_grade')))
def meters(cnt,zh,top=None):
    L=cnt.most_common(top); m=L[0][1] if L else 1
    return ''.join(f'<div class="meter"><span>{e(zh.get(k,k))}</span><div class="bar"><i style="width:{n/m*100:.0f}%"></i></div><span class="n">{n:,}</span></div>' for k,n in L)
tyh=meters(_C.Counter(s.get('type') for s in S_ALL),TYPE_ZH)
sch=meters(_C.Counter(s.get('speaker_conf') for s in S_ALL),{'high':'高','medium':'中','low':'低'})
sgh=meters(_C.Counter(x for s in S_ALL for x in (s.get('signals') or [])),SIG_ZH)
dmh=meters(_C.Counter(x for s in S_ALL for x in (s.get('dims') or [])),DIM_ZH)
# 常用詞與片語
SW=set("""a an the and or but if so of to in on at for from by with as is are was were be been being am i you he she it we they me my our your his her its their them us this that these those there here what which who whom whose when where why how not no yes do does did done doing have has had having will would can could should shall may might must just very really also than then too more most much many some any all every each other another such only own same into out up down over under again further once about against between through during before after above below off because until while going get got gonna want know think thing things like said say says well yeah okay oh um uh one two now even way lot make made go see look right actually kind sort let come came take it's we're don't that's you're we've there's they're didn't i'm i've what's he's she's isn't doesn't can't won't let's here's we'll you'll they've wasn't aren't there're years year time times first last next today people world world's nvidia company companies""".split())
toks=[(t,s) for s in S_ALL for t in _re.findall(r"[a-z][a-z']+",s['en'].lower())]
NW=len(toks); wc=_C.Counter(t for t,_ in toks if t not in SW and len(t)>=4)
def wex(w):
    r=_re.compile(r'\b'+_re.escape(w)+r'\b')
    L=[s for s in S_ALL if r.search(s['en'].lower()) and s.get('timestamp') and s.get('speaker_conf')=='high' and 40<=len(s['en'])<=200]
    L.sort(key=lambda s:(len(s['en']),s['id']))
    return L[0] if L else None
wh=''
for i,(w,n) in enumerate(wc.most_common(20),1):
    x=wex(w); ex=f'<a class="ts-link" href="{e(vlink(x))}">▶ {e(x["timestamp"])}</a> 「{e(x["en"])}」<span class="notes"> {e(x["date"])}</span>' if x else ''
    wh+=f'<tr><td class="num">{i:02d}</td><td><b>{e(w)}</b></td><td class="num">{n}</td><td class="num">{n/NW*1e4:.1f}</td><td class="ex">{ex}</td></tr>'
def ngr(n):
    g=_C.Counter(); gv=_C.defaultdict(set)
    for s in S_ALL:
        w=_re.findall(r"[a-z][a-z']+",s['en'].lower()); seen=set()
        for i in range(len(w)-n+1):
            t=tuple(w[i:i+n])
            if sum(x not in SW and len(x)>2 for x in t)>=2 and t not in seen: seen.add(t); g[t]+=1; gv[t].add(s['video_id'])
    return g,gv
PH=[]
for n in (3,4):
    g,gv=ngr(n); PH+=[(' '.join(k),c,len(gv[k])) for k,c in g.items() if len(gv[k])>=4]
PH.sort(key=lambda x:(-x[2],-x[1],x[0])); keep=[]
for p in PH:
    ck=lambda t:frozenset(w for w in t.split() if w not in SW and len(w)>2)
    if any(p[0] in q[0] or q[0] in p[0] or ck(p[0])==ck(q[0]) for q in keep): continue
    keep.append(p)
    if len(keep)>=20: break
phh=''.join(f'<tr><td>「{e(p)}」</td><td class="num">{c}</td><td class="num">{v}</td></tr>' for p,c,v in keep)
byv=_C.Counter(yr(s['date']) for s in S_ALL)
sy_mx=max(byv.values())
sybars=''.join(f'<div class="yb" title="{y}：{n} 句"><i style="height:{max(2,int(n/sy_mx*100))}%"></i><span>{y[2:]}</span></div>' for y,n in sorted(OV['statements_by_year'].items()) if y!='????')
cc=OV['counts']
body=f'''<p class="kicker">資料洞察</p><h1 class="ins-title">用數字看黃仁勳</h1>
<p class="lead">{len(VA)} 支公開影片＋{len(EC)} 場財報會、{cc['statements']:,} 句已核對原話攤開來看：哪年說得多、在哪些頻道、證據有多硬、他最常用哪些詞。</p>
<section class="stats"><div class="stat"><b>{len(VA)}</b><span>可分析影片</span><em>{min(yr(v.get('date')) for v in VA if yr(v.get('date')))}–{max(yr(v.get('date')) for v in VA if yr(v.get('date')))}；有原話 {len(USED)} 支</em></div>
<div class="stat"><b>{len(EC)}</b><span>財報會逐字稿</span><em>{min(v['date'] for v in EC)[:7]} – {max(v['date'] for v in EC)[:7]}，無時間戳</em></div>
<div class="stat"><b>{cc['statements']:,}</b><span>已核對原話</span><em>去重前 {cc['statements_before_merge']:,}；英文 {words:,} 詞</em></div>
<div class="stat"><b>{hrs:.0f}</b><span>小時影片</span><em>有原話的影片 {hrs_used:.0f} 小時；講者標記 {cc['speaker_label_chunks']:,} 段</em></div></section>
<section class="stats"><div class="stat"><b>{cc['commitments']}</b><span>承諾／預測</span><em>全部 Not checked</em></div><div class="stat"><b>{cc['decisions']}</b><span>決策紀錄</span><em>其中 {selfrep} 筆屬本人自述</em></div>
<div class="stat"><b>{cc['persona_cards']}</b><span>人物卡</span><em>觀察→證據→反例→強度</em></div></section>
<section class="section"><h2>每年留下了多少影片</h2><p class="lead">按處理狀態分色。2023 年以後明顯變多；2003–2017 很薄。</p><div class="stk-legend">{vleg}</div><div class="year-bars tall">{vbars}</div></section>
<section class="section"><h2>原話的年份分布</h2><div class="year-bars">{sybars}</div><p class="notes">2003–2017 合計 {sum(n for y,n in OV['statements_by_year'].items() if y<'2018')} 句；2021–2024 合計 {sum(n for y,n in OV['statements_by_year'].items() if '2021'<=y<='2024'):,} 句；2025–2026 合計 {sum(n for y,n in OV['statements_by_year'].items() if y>='2025'):,} 句。</p></section>
<section class="section grid-2"><div><h2>來自哪些頻道（前 12）</h2><div class="meters">{chh}</div></div>
<div><h2>發言類型</h2><div class="meters">{tyh}</div><h2>講者信心</h2><div class="meters">{sch}</div><p class="notes">講者由雲端模型依上下文判斷；中、低信心的原話在頁面上有標記。</p></div></section>
<section class="section"><h2>最長的十場（有抽到原話的影片）</h2><table><tr><th>#</th><th>標題</th><th>日期</th><th>頻道</th><th>長度</th><th>原話</th></tr>{lngh}</table></section>
<section class="section"><h2>判讀標籤</h2><table class="lab"><tr><th>物件</th>{''.join(f'<th><span class="chip chip-{l}">{l}</span></th>' for l in LAB)}<th>合計</th></tr>{labh}</table>
<p class="notes">表內是每個物件的主標籤欄位。另在備註／分析文字中內嵌標註：{inlh}。FACT 目前很少，因為外部事實查證還沒做。</p>
<h2>證據等級</h2><table class="lab"><tr><th>物件</th><th><span class="chip chip-e1">E1</span></th><th><span class="chip chip-e2">E2</span></th><th><span class="chip chip-e3">E3</span></th><th><span class="chip chip-e4">E4</span></th></tr>{grh}</table>
<p class="notes">E1＝影片中本人原話；E2 主要是財報會逐字稿。E3／E4（第三方／二手）主標籤目前為 0，只在部分人物卡與備註中被引用。</p></section>
<section class="section grid-2"><div><h2>抽取時標的線索</h2><div class="meters">{sgh}</div></div><div><h2>研究維度</h2><div class="meters">{dmh}</div></div></section>
<section class="section"><h2>他最常用的詞</h2><p class="lead">只算抽出的原話（{NW:,} 個英文詞，不是全逐字稿），去掉功能詞與 Nvidia、world、year 這類高頻名詞後，按每萬詞出現次數排序。每個詞配一句最短的、有時間戳的原話。</p>
<table><tr><th>#</th><th>詞</th><th>次</th><th>/萬詞</th><th>原話</th></tr>{wh}</table></section>
<section class="section"><h2>他反覆說的片語</h2><p class="lead">3–4 個詞的片語，至少出現在 4 支不同影片，按影片數排序（去掉互相包含的重複）。</p>
<table><tr><th>片語</th><th>句</th><th>影片</th></tr>{phh}</table></section>
<section class="section"><h2>已知缺口</h2><ul><li>2003–2017 原話只有 {sum(n for y,n in OV['statements_by_year'].items() if y<'2018')} 句；2021–2024（拜登政府期間）語料偏薄，PC07（對政府）證據集中在 2023–2026。</li><li>{cc['statements']:,} 句中譯全部是 AI 初稿，未校對。</li><li>只有年份、沒有月份的影片，同場偵測較弱。</li><li>DGX-1 第一台還是第二台、每 GW 造價口徑、「全面量產」的定義，都需要外部資料。</li></ul></section>'''
page('stats.html','統計',body,'stats.html')
# ---------- 預測
KZ={'prediction':'預測','commitment':'承諾','claim':'聲稱','claim_to_verify':'待查聲稱'}
def cp_link(c):
    s=SMAP.get(c.get('statement_id'))
    if s: return vlink(s)
    return f'video-{c["video_id"]}.html?tab=statements'
def hy(h):
    if any(k in str(h or '') for k in ('說','起','發表時','即時','near future','未定','GTC')): return None
    m=[int(x) for x in _re.findall(r'(?<!\d)(20\d\d)(?!\d)',str(h or ''))]; return max(m) if m else None
NOWY=2026
for c in C: c['_hy']=hy(c.get('horizon'))
due=[c for c in C if c['_hy'] and c['_hy']<NOWY]
hyc=_C.Counter(c['_hy'] for c in C if c['_hy'])
hmx=max(hyc.values()) if hyc else 1
hbars=''.join(f'<div class="yb" title="期限 {y}：{hyc[y]} 筆"><i style="height:{max(2,int(hyc[y]/hmx*100))}%;{"background:var(--late)" if y<NOWY else ""}"></i><span>{str(y)[2:]}</span></div>' for y in range(min(hyc),max(hyc)+1)) if hyc else ''
sy=_C.defaultdict(_C.Counter)
for c in C: sy[(c.get('said') or '????')[:4]][c['kind']]+=1
symx=max(sum(v.values()) for v in sy.values())
KC={'prediction':'var(--accent)','commitment':'var(--quote)','claim':'#c9b48a','claim_to_verify':'#8aa0b2'}
sbars=''.join(f'<div class="yb stack" title="{y}：'+'、'.join(f'{KZ[k]} {sy[y][k]}' for k in KZ if sy[y][k])+f'"><div class="stk" style="height:{sum(sy[y].values())/symx*100:.0f}%">'+''.join(f'<i style="flex:{sy[y][k]};background:{KC[k]}"></i>' for k in KZ if sy[y][k])+f'</div><span>{y[2:]}</span></div>' for y in sorted(sy) if y!='????')
sleg=''.join(f'<span><i style="background:{KC[k]}"></i>{KZ[k]}</span>' for k in KZ)
def cprow2(c):
    q=c.get('quote') or ''; zh=c.get('quote_zh')
    ts=f'<a class="ts-link" href="{e(cp_link(c))}">{e(c["timestamp"])}</a>' if c.get('timestamp') else f'<a href="{e(cp_link(c))}">原文</a>（無時間戳）'
    vt=VT.get(c['video_id'],{})
    return f'''<article class="pred" id="{e(c['id'])}" data-topic="{e(c.get('topic'))}" data-year="{e((c.get('said') or '')[:4])}" data-kind="{e(c['kind'])}" data-cand="{'1' if c.get('public_check_candidate') else '0'}" data-due="{'1' if c in due else '0'}">
<div class="meta"><span class="chip st-pend">Not checked</span><span class="chip">{e(KZ.get(c['kind'],c['kind']))}</span><span class="chip">{e(c.get('topic'))}</span><span class="chip chip-{e(c.get('evidence_grade','')).lower()}">{e(c.get('evidence_grade'))}</span>{'<span class="chip chip-HYPOTHESIS">查證候選</span>' if c.get('public_check_candidate') else ''}{'<span class="chip st-late">期限已過・未查證</span>' if c in due else ''}</div>
<p class="pred-when">{e(c.get('said'))} 說{(' · 期限 '+e(c.get('horizon'))) if c.get('horizon') else ''}</p>
<p class="q-en">「{e(q)}」</p>{f'<p class="q-zh">{e(zh)}</p>' if zh else ''}
<p class="notes">可驗證條件：{e(c.get('verifiable_condition') or '—')}</p><p class="notes">結果：尚未查證。</p>
<p class="src">{ts} · <a href="video-{e(c['video_id'])}.html">{e((vt.get('title') or c['video_id'])[:70])}</a></p></article>'''
cand=[c for c in C if c.get('public_check_candidate')]
tops=_C.Counter(c.get('topic') for c in C).most_common()
yrs=sorted({(c.get('said') or '')[:4] for c in C if c.get('said')},reverse=True)
opt=lambda L:''.join(f'<option value="{e(v)}">{e(t)}</option>' for v,t in L)
allc=''.join(cprow2(c) for c in sorted(C,key=lambda c:(str(c.get('said') or ''),c['id']),reverse=True))
body=f'''<p class="kicker">研究專題</p><h1 class="ins-title">預言與承諾追蹤</h1>
<p class="lead">{len(C)} 筆去重後的承諾與預測（預測 {_C.Counter(c['kind'] for c in C)['prediction']}、承諾 {_C.Counter(c['kind'] for c in C)['commitment']}、聲稱 {_C.Counter(c['kind'] for c in C)['claim']}、待查聲稱 {_C.Counter(c['kind'] for c in C)['claim_to_verify']}）。<b>全部 Not checked</b>：「已兌現／遲到兌現／未兌現」一筆都還沒判定，因為還沒逐條對照外部資料。</p>
<section class="section jh-time"><h2>「黃仁勳時間」：還不能算</h2><p>參考站算出「馬斯克時間 ×2.2」，前提是每條都查過實際完成日。本庫 {len(C)} 筆尚未逐條比對外部資料，所以倍數留白。可以先算的只有：<b>{sum(1 for c in C if c['_hy'])}</b> 筆寫了明確年份期限，其中 <b>{len(due)}</b> 筆的期限年份早於 {NOWY} 年（期限已過、尚未查證）；另有 <b>{len(cand)}</b> 筆列為優先公開查證候選。</p></section>
<section class="section grid-2"><div><h2>他在哪一年說出口</h2><div class="stk-legend">{sleg}</div><div class="year-bars">{sbars}</div><p class="notes">2024–2026 占 {sum(sum(sy[y].values()) for y in ('2024','2025','2026'))} 筆，反映語料分布，不代表他早年較少承諾。</p></div>
<div><h2>他給的期限落在哪一年</h2><div class="year-bars">{hbars}</div><p class="notes">只算 horizon 欄有寫年份的 {sum(hyc.values())} 筆；琥珀色＝期限已過。其餘 {len(C)-sum(hyc.values())} 筆是「未指定、持續、某世代」等。</p></div></section>
<section class="section"><h2>優先查證的 {len(cand)} 筆</h2><p class="lead">挑選標準：有明確可對照的產品、時間或數字，能用財報、新聞稿或官方產品頁查證。這裡只列查證方向，不下結論。</p>{''.join(cprow2(c) for c in sorted(cand,key=lambda c:str(c.get('said') or '')))}</section>
<section class="section" id="all"><h2>逐條清單</h2>
<div class="pred-filters"><label>主題 <select id="f-topic"><option value="">全部</option>{opt((k,f'{k}（{n}）') for k,n in tops)}</select></label>
<label>說的年份 <select id="f-year"><option value="">全部</option>{opt((y,y) for y in yrs)}</select></label>
<label>類型 <select id="f-kind"><option value="">全部</option>{opt((k,v) for k,v in KZ.items())}</select></label>
<label>狀態 <select id="f-status"><option value="">全部（皆 Not checked）</option><option value="due">期限已過・未查證</option><option value="cand">查證候選</option></select></label>
<label class="grow">搜尋 <input id="f-q" type="search" placeholder="例如 Rubin、2030、robot"></label><span id="f-count" class="notes"></span></div>
<p class="notes">「其他」主題 {dict(tops).get('其他',0)} 筆是關鍵詞沒命中的，可能誤分；主題用關鍵詞自動歸類。</p>
<div id="pred-list">{allc}</div></section>
<script src="assets/insights.js"></script>'''
page('predictions.html','預測',body,'predictions.html')
print('insights ok: themes',len(TH),'stmts',len(S_ALL),'cp',len(C),'due',len(due),'future mentions',ftot)
