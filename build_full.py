#!/usr/bin/env python3
"""site-design-full：用 merged/site-data/*.json 產生靜態頁（只寫本資料夾）。不跑 build_site.py、不開 port。"""
import json,html,os,re,collections
H=os.path.dirname(os.path.abspath(__file__)); SD=os.path.join(H,'..','merged','site-data')
J=lambda f:json.load(open(os.path.join(SD,f)))
OV=J('overview.json'); PC=J('persona_cards.json'); X=J('contradictions.json'); C=J('commitments.json'); TL=J('timeline.json'); SRC=J('sources.json'); VIDS=J('videos.json')
e=lambda s:html.escape(str(s if s is not None else ''))
k_=lambda s:re.sub(r'\s+','_',str(s or ''))
TODAY='2026-12-02（台北時間 UTC+8）'
NAV_MAIN=[('index.html','影片庫'),('search.html','搜尋原話')]
NAV_SUB=[('overview.html','研究總覽'),('themes.html','主題'),('trends.html','趨勢'),('stats.html','統計'),('predictions.html','預測'),('quotes.html','語錄'),('cards.html','人物卡'),('track.html','承諾表'),('timeline.html','時間軸')]
NAV_INTERNAL=[('internal/sources.html','來源庫'),('internal/download.html','下載'),('internal/contradictions.html','矛盾對照')]
INTERNAL_NAMES={'sources.html','download.html','contradictions.html'}
VT={v['video_id']:v for v in VIDS}
READER=("""<div class="reader-ctrl" role="group" aria-label="閱讀設定">"""
'<button type="button" data-theme="light" title="淺色">淺</button>'
'<button type="button" data-theme="sepia" title="紙色">紙</button>'
'<button type="button" data-theme="dark" title="深色">深</button>'
'<span class="reader-sep"></span>'
'<button type="button" data-font="serif" title="襯線字">宋</button>'
'<button type="button" data-font="sans" title="無襯線">黑</button>'
'<span class="reader-sep"></span>'
'<button type="button" data-size="-1" title="縮小">A-</button>'
'<button type="button" data-size="+1" title="放大">A+</button>'
'</div>')
BOOT='<script>(function(){try{var d=document.documentElement,ls=localStorage;d.dataset.theme=ls.getItem("jh-theme")||"light";d.dataset.font=ls.getItem("jh-font")||"sans";d.dataset.size=ls.getItem("jh-size")||"1";}catch(e){}})();</script>'
def scrub(h):
    """公開頁：把殘留的內部編號換成人話（見矛盾表／shardN／PC07（…）／CP-…｜）。"""
    h=re.sub(r'[（(]?見矛盾表[^）)<]*[）)]?','',h)
    h=re.sub(r'shard\d+','另一份資料',h)
    h=re.sub(r'PC\d\d（([^）]*)）',r'人物卡「\1」',h)
    h=re.sub(r'(?<=>)CP-[A-Za-z0-9_-]+｜','',h)
    return h
def page(fn,title,body,cur=None,main_cls='wrap',cite=None,extra_js=None):
    internal=fn.startswith('internal/'); pre='../' if internal else ''
    if internal:
        body=re.sub(r'(href|src)="(?!https?:|#|\.\./|data/|mailto:)([^"]+)"',lambda m:(m.group(0) if m.group(2).split('#')[0].split('?')[0] in INTERNAL_NAMES else f'{m.group(1)}="../{m.group(2)}"'),body)
        nav='<span class="nav-main">'+''.join(f'<a href="{h.split("/")[-1]}"{" aria-current=\"page\"" if h==fn else ""}>{t}</a>' for h,t in NAV_INTERNAL)+'<a href="../index.html">回公開站</a></span>'
        banner='<div class="banner banner-internal"><div class="wrap">內部用頁面：不給外人看，上線時不部署 internal/ 資料夾。</div></div>'
        robots='<meta name="robots" content="noindex,nofollow">'
    else:
        body=scrub(body)
        nav='<span class="nav-main">'+''.join(f'<a href="{h}"{" aria-current=\"page\"" if h==cur else ""}>{t}</a>' for h,t in NAV_MAIN)+'</span><span class="nav-sub">'+''.join(f'<a href="{h}"{" aria-current=\"page\"" if h==cur else ""}>{t}</a>' for h,t in NAV_SUB)+'</span>'
        banner='<div class="banner"><div class="wrap">中譯為 AI 初稿，未校對；引言是已核對的原話；承諾／預測全部 Not checked。</div></div>'
        robots=''
    doc=f'''<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">{robots}<title>{e(title)} · 黃仁勳發言研究庫</title><link rel="stylesheet" href="{pre}assets/site.css">{BOOT}</head>
<body data-page-cite="{e(cite or title)} · 黃仁勳發言研究庫">{banner}
<header class="mast"><div class="wrap"><div class="mast-top"><span>研究檔案</span><div class="mast-actions">{READER}</div><span>{TODAY}</span></div><h1><a href="{pre}index.html">黃仁勳發言研究庫</a></h1>
<p class="mast-dek">從他過去公開說過的話，看他怎麼做決策、怎麼談錯誤、怎麼對待員工、夥伴、對手與政府。每個判斷都點得回原話與時間戳。</p><nav class="nav">{nav}</nav></div></header>
<main class="{main_cls}">{body}</main><script src="{pre}assets/config.js"></script><script src="{pre}assets/vendor/qrcode.js"></script><script src="{pre}assets/poster.js"></script><script src="{pre}assets/site.js"></script>''' + ''.join(f'<script src="{pre}{e(x)}"></script>' for x in (extra_js or [])) + f'<script src="{pre}assets/i18n.js"></script></body></html>'
    open(os.path.join(H,fn),'w').write(doc)

def vlink(s,tab='statements'):
    v=s.get('video_id'); t=s.get('t')
    q=f'?tab={tab}'+(f'&t={int(t)}' if t else '')
    return f'video-{v}.html{q}#s-{s["id"]}'
def ts_html(s):
    if s.get('timestamp'):
        return f'<a class="ts-link" href="{e(vlink(s))}">{e(s["timestamp"])}</a> · <a href="{e(s.get("watch_url") or "")}" rel="noopener">YouTube</a>'
    return f'<span>無時間戳（財報會）</span>'+(f' · <a href="{e(s.get("watch_url"))}">原文</a>' if s.get('watch_url') else '')
def ev_html(s,why=None,cls=''):
    vt=VT.get(s['video_id'],{}); title=vt.get('title') or s['video_id']
    dc=f'（原目錄 {e(s["date_original"])}）' if s.get('date_original') else ''
    return f'''<div class="evidence {cls}" id="s-{e(s['id'])}"><div class="meta"><span class="chip chip-QUOTE">QUOTE</span><span class="chip chip-{e(s['grade']).lower()}">{e(s['grade'])}</span>{'<span class="chip">講者信心 '+e(s['speaker_conf'])+'</span>' if s.get('speaker_conf') and s['speaker_conf']!='high' else ''}</div>
<p class="q-en">「{e(s['en'])}」</p><p class="q-zh">{e(s.get('zh'))}</p>{f'<p class="why">{e(why)}</p>' if why else ''}
<p class="src">{ts_html(s)} · <a href="video-{e(s['video_id'])}.html">{e(title[:70])}</a> · {e(s['date'])}{dc}</p></div>'''
def chip_strength(st):
    k=st.split('（')[0].strip().split('；')[0]
    k=k if k in('strong','moderate','weak') else 'moderate'
    zh={'strong':'推論強','moderate':'推論中等','weak':'推論弱'}[k]
    return f'<span class="chip chip-{k}">{zh}</span>'
# ---------- index
c=OV['counts']
yb=OV['statements_by_year']; mx=max(yb.values())
bars=''.join(f'<div class="yb" title="{y}：{n} 句"><i style="height:{max(2,int(n/mx*100))}%"></i><span>{y[2:]}</span></div>' for y,n in yb.items() if y!='????')
summ=''.join(f'<li>{e(x["text"])} <a href="card-{x["card"]}.html">看人物卡</a></li>' for x in OV['summary'])
stc=''.join(f'<tr><td>{e(k)}</td><td>{n}</td></tr>' for k,n in sorted(OV['status_counts'].items(),key=lambda x:-x[1]))
cc=''.join(f'<tr><td>{e(k)}</td><td>{n}</td></tr>' for k,n in OV['contradiction_categories'].items())
body=f'''<section class="hero"><h2>一句話看懂這個人</h2><p>{e(OV['one_liner'])}</p><p class="notes">INTERPRETATION。每句都指到一張人物卡；卡片裡有原話、反例與推論強度。</p></section>
<section class="stats"><div class="stat"><b>{c['statements']:,}</b><span>已核對的黃仁勳原話</span><em>合併前 {c['statements_before_merge']:,}，去重後</em></div>
<div class="stat"><b>{c['videos_with_statements']}</b><span>有抽到原話的影片</span><em>另有 27 場財報會逐字稿</em></div>
<div class="stat"><b>{c['commitments']}</b><span>承諾／預測</span><em>全部 Not checked；{c['public_check_candidates']} 筆列為查證候選</em></div>
<div class="stat"><b>{c['persona_cards']}</b><span>人物卡</span><em>觀察→證據→反例→強度</em></div></section>
<section class="section"><h2>十二句摘要</h2><ul>{summ}</ul></section>
<section class="section"><h2>原話的年份分布</h2><p class="lead">2023 年以後語料占大多數，早期結論要打折。</p><div class="year-bars">{bars}</div></section>
<p class="notes">講者標記 {c['speaker_label_chunks']:,} 段；決策 {c['decisions']} 筆。預測錯不等於說謊；改變看法不自動算矛盾。</p>'''
page('overview.html','研究總覽',body,'overview.html')
# ---------- cards
items=''.join(f'''<a class="card" href="card-{x['id']}.html"><div class="meta"><span class="chip chip-INTERPRETATION">INTERPRETATION</span>{chip_strength(x['strength'])}<span class="chip">{e(x['layer'])}</span></div><h3>{e(x['title'])}</h3><p>{e(x['observation'][:120])}…</p><p class="more">{x['n_occasions']} 個場合 · {x['years'][0]}–{x['years'][-1]}</p></a>''' for x in PC['cards'])
page('cards.html','人物卡',f'<section class="section"><h2>人物卡（{len(PC["cards"])} 張）</h2><p class="lead">每張固定走「觀察 → 證據 → 反例 → 推論強度」。不做心理診斷、不打分、不刪反例。</p><div class="grid-3">{items}</div></section>','cards.html')
for x in PC['cards']:
    ev=''.join(ev_html(i['statement'],i['note']) for i in sorted(x['evidence'],key=lambda i:i['statement']['date'] or ''))
    cx=''.join(ev_html(i['statement'],i['note'],'counter') if i.get('statement') else f'<div class="evidence counter"><div class="meta"><span class="chip chip-INTERPRETATION">說明</span></div><p class="why">{e(i["note"])}</p></div>' for i in x['counter'])
    body=f'''<p class="kicker">人物卡 · <a href="cards.html">返回列表</a></p><h1>{e(x['title'])}</h1>
<div class="meta"><span class="chip chip-INTERPRETATION">INTERPRETATION</span>{chip_strength(x['strength'])}<span class="chip">{e(x['layer'])}</span><span class="chip">{e(x['grade'])}</span></div>
<div class="flow"><section class="flow-block"><h2>1. 觀察</h2><p>{e(x['observation'])}</p></section>
<section class="flow-block"><h2>2. 證據</h2><p class="notes">都是 QUOTE，{x['n_occasions']} 個場合，年份 {'、'.join(x['years'])}。點時間戳到影片頁該秒。</p>{ev}</section>
<section class="flow-block"><h2>3. 反例與限制</h2>{cx}</section>
<section class="flow-block"><h2>4. 推論強度與判讀</h2><p><b>{e(x['strength'])}</b></p><p>{e(x['interpretation'])}</p><p class="open-q">待查（UNKNOWN）：{e(x['open_question'])}</p></section></div>'''
    page(f"card-{x['id']}.html",x['title'],body,'cards.html','wrap-narrow dossier',x['title'])
# ---------- contradictions
arts=[]
for g in X:
    sides=''
    for sd in g['sides']:
        qs=''.join(f'<blockquote>「{e(s["en"])}」</blockquote><p class="q-zh">{e(s.get("zh"))}</p><p class="src">{ts_html(s)} · {e(s["date"])}</p>' for s in sd['statements'])
        sides+=f'<div class="side"><p class="when">{e(sd["label"])}</p>{qs}</div>'
    an=g['analysis'] if isinstance(g['analysis'],str) else '；'.join(map(str,g['analysis'] or []))
    oq=g.get('open_question'); oq=oq if isinstance(oq,str) else '；'.join(map(str,oq or []))
    arts.append(f'<article class="section" id="{g["id"]}" data-status="{e(k_(g["category"]))}"><h2>{g["id"]}｜{e(g["title"])} <span class="chip">{e(g["category"])}</span><span class="chip chip-INTERPRETATION">CANDIDATE</span></h2><div class="pair">{sides}</div><p class="notes">判讀（INTERPRETATION）：{e(an)}</p>{f"<p class=open-q>待查：{e(oq)}</p>" if oq else ""}</article>')
cats=collections.Counter(g['category'] for g in X)
flt=''.join(f'<button type="button" data-key="{e(k_(k))}" aria-pressed="false">{e(k)}（{n}）</button>' for k,n in cats.items())
page('internal/contradictions.html','矛盾對照',f'<section class="section"><h2>矛盾／改口對照（{len(X)} 組）</h2><p class="lead">分類：真矛盾／觀點隨時間改變／口誤／語境不同／待查。預測錯不等於說謊。前 21 組來自影片分片，後 15 組來自財報會。</p><div class="filters" data-filter="article.section"><button type="button" data-key="all" aria-pressed="true">全部</button>{flt}</div>{"".join(arts)}</section>','internal/contradictions.html')
# ---------- track
cand=[x for x in C if x.get('public_check_candidate')]
def cprow(x):
    v=x['video_id']; t=x.get('timestamp')
    tl=f'<a href="video-{e(v)}.html?tab=statements">{e(t)}</a>' if t else '無時間戳'
    return f'<tr id="{e(x["id"])}" data-status="{e(k_(x.get("topic")))}"><td>{e(x.get("said"))}</td><td>{tl}</td><td>{e(x["kind"])}</td><td>{e((x.get("quote") or "")[:160])}</td><td>{e((x.get("verifiable_condition") or "")[:90])}</td><td>Not checked</td></tr>'
th='<tr><th>說的時間</th><th>時間戳</th><th>類型</th><th>原文</th><th>可驗證條件</th><th>狀態</th></tr>'
tops=collections.Counter(x.get('topic') for x in C)
flt=''.join(f'<button type="button" data-key="{e(k_(k))}" aria-pressed="false">{e(k)}（{n}）</button>' for k,n in tops.most_common())
allrows=''.join(cprow(x) for x in sorted(C,key=lambda x:(x.get('topic') or '',x.get('said') or '')))
page('track.html','承諾與預測',f'''<section class="section"><h2>承諾與預測追蹤</h2><p class="lead">去重後 {len(C)} 筆，全部 <b>Not checked</b>。本頁不判定兌現與否。</p>
<h3>建議優先查證的 {len(cand)} 筆</h3><table>{th}{"".join(cprow(x) for x in cand)}</table>
<h3>全部（依主題）</h3><div class="filters" data-filter="tr[data-status]"><button type="button" data-key="all" aria-pressed="true">全部</button>{flt}</div><table>{th}{allrows}</table></section>''','track.html')
# ---------- timeline
yb2=''.join(f'<div class="yb" title="{y}：{n}"><i style="height:{max(2,int(n/mx*100))}%"></i><span>{y[2:]}</span></div>' for y,n in TL['statements_by_year'].items() if y!='????')
def evlink(ev):
    if ev.get('card'): return f'card-{ev["card"]}.html'
    if ev.get('contra'): return None
    if ev.get('cp'): return f'track.html#{ev["cp"]}'
    return '#'
def _tt(t): return re.sub(r'^(PC\d+|X\d+)｜','',t or '')
def _tl(ev):
    lk=evlink(ev); ttl=e(_tt(ev["title"]))
    h=f'<a href="{lk}">{ttl}</a>' if lk else ttl
    vlk=f'<p><a href="video-{e(ev["video_id"])}.html">看影片：{e(VT.get(ev["video_id"],{}).get("title","")[:70])}</a></p>' if ev.get("video_id") and ev["video_id"] in VT else ''
    return f'<div class="tl-item"><p class="tl-date">{e(ev["date"])} · {e(ev["kind"])}</p><h3>{h}</h3>{vlk}</div>'
tli=''.join(_tl(ev) for ev in TL['events'] if ev.get('kind')!='矛盾候選')
page('timeline.html','時間軸',f'<section class="section"><h2>時間軸</h2><p class="lead">年份分布＋人物卡證據、承諾候選兩類事件。多數影片只有年份，排序只到年或月。</p><div class="year-bars">{yb2}</div><div class="tl">{tli}</div></section>','timeline.html','wrap-narrow')
exec(open(os.path.join(H,'build_video_pages.py'),encoding='utf-8').read())
exec(open(os.path.join(H,'build_home.py'),encoding='utf-8').read())
exec(open(os.path.join(H,'build_insights.py')).read())
exec(open(os.path.join(H,'build_library.py')).read())

# 2026-12-16：全部頁面產生後再跑一次 landing（build_library.py 會重寫 config.js）
exec(open(os.path.join(H, "build_landing.py"), encoding="utf-8").read())
