# 由 build_full.py exec：首頁＝影片庫（卡片：縮圖、標題、日期、時長／場合、有精讀標記；可搜尋／篩選）
import re as _re, json as _j, collections as _C
def vtype(v):
    t=(v.get('title') or '').lower()
    if v.get('status')=='earnings_call' or _re.search(r'earnings|financial results',t): return '財報會'
    if _re.search(r'keynote|speech|address|commencement|lecture|unveils?|announc|presents|gtc|computex|\bces\b|siggraph|investor day|opening remarks',t): return '演講／發表'
    if _re.search(r'interview|conversation|chat|podcast|fireside|q&a|q & a|sits? down|discussion|panel|talks?\b|with\b|oral history|#\d|\bon\b|says|speaks|joins|asks|explains|warns|sees|weighs|talk',t): return '訪談／對談'
    return '其他'
TYPES=['訪談／對談','演講／發表','財報會','其他']
cards=[]; ycount=_C.Counter(); tcount=_C.Counter(); n_ess=0
for v in sorted(VIDS,key=lambda v:(str(v.get('date') or ''),v.get('title') or ''),reverse=True):
    vid=v['video_id']; P=json.load(open(os.path.join(SD,'videos',f'{vid}.json')))
    es=P.get('essay') or {}; has=bool(v.get('has_essay'))
    n_ess+=has
    yr_=str(v.get('date') or '')[:4]; ty=vtype(v); ycount[yr_]+=1; tcount[ty]+=1
    ytid=vid if _re.fullmatch(r'[A-Za-z0-9_-]{11}',vid) else None
    if ytid: thumb=f'<div class="thumb"><img loading="lazy" alt="" src="https://i.ytimg.com/vi/{e(ytid)}/mqdefault.jpg" onerror="this.remove()"><span class="play">▶</span></div>'
    else: thumb='<div class="thumb thumb-earn"><span>財報會<br>逐字稿</span></div>'
    dur=v.get('length') or ''
    meta=[e(v.get('date') or '')]+([e(dur)] if dur else [])+[f'<span class="vc-type">{e(ty)}</span>']
    if v.get('channel'): meta.append(e(v['channel']))
    q=' '.join([v.get('title') or '',v.get('channel') or '',es.get('title_zh') or '']).lower()
    n_st=v.get('n_statements',0)
    cards.append(f'<a class="vcard" href="video-{e(vid)}.html" data-year="{e(yr_)}" data-type="{e(ty)}" data-essay="{"yes" if has else "no"}" data-q="{e(q)}">{thumb}<div class="vc-body"><h3 class="vc-title">{e(v.get("title") or "")}</h3><p class="vc-meta">{" · ".join(meta)}</p><p class="vc-tags">{"<span class=chip-ess>有精讀</span>" if has else ""}{f"<span class=chip-q>原話 {n_st} 句</span>" if n_st else ""}</p></div></a>')
yopts=''.join(f'<option value="{e(y)}">{e(y)}（{n}）</option>' for y,n in sorted(ycount.items(),reverse=True))
topts=''.join(f'<option value="{e(t)}">{e(t)}（{tcount[t]}）</option>' for t in TYPES if tcount[t])
body=f'''<section class="home-hero"><h2>影片庫</h2>
<p class="lead">{len(VIDS)} 筆資料：{len(VIDS)-tcount["財報會"]+0 if False else len([v for v in VIDS if v.get("status")!="earnings_call"])} 支公開影片＋{len([v for v in VIDS if v.get("status")=="earnings_call"])} 場財報會逐字稿，其中 {n_ess} 支影片有中文精讀。點進去：影片在上，精讀在下，接著是逐字稿與已核對原話。</p>
<div class="vfilters"><input id="v-q" type="search" placeholder="搜尋影片標題、頻道" aria-label="搜尋影片標題、頻道">
<select id="v-year" aria-label="年份"><option value="">全部年份</option>{yopts}</select>
<select id="v-type" aria-label="類型"><option value="">全部類型</option>{topts}</select>
<select id="v-essay" aria-label="精讀"><option value="">有無精讀</option><option value="yes">有精讀（{n_ess}）</option><option value="no">沒有精讀</option></select>
<span id="v-count" class="notes"></span></div>
<p class="notes">類型依標題關鍵字自動歸類，可能不準。日期有些只有年份或年月。想搜他說過的話，請用<a href="search.html">搜尋原話</a>。</p></section>
<div class="vgrid" id="v-grid">{"".join(cards)}</div>
<script src="assets/home.js"></script>'''
page('index.html','影片庫',body,'index.html')
print('home ok: cards',len(cards),'essay',n_ess,'types',dict(tcount))

# 2026-12-16：首頁改版（landing）＋RSS／llms.txt／免責聲明／PWA，重建後保留
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_landing.py"), encoding="utf-8").read())
