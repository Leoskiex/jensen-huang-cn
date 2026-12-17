# 由 build_full.py exec：來源庫＋影片頁（影片在上、精讀在下，同一頁）
n_essay = sum(1 for v in VIDS if v.get('has_essay'))
_HEADP=os.path.join(H,'assets','essay-headings.json')
HEADS=json.load(open(_HEADP,encoding='utf-8')) if os.path.exists(_HEADP) else {}
def es_cell(v):
    if v.get('has_essay'):
        return f'<a href="video-{e(v["video_id"])}.html#essay">有精讀</a>'
    return '—'
rows = ''.join(
    f'<tr data-status="{e(v.get("status"))}" data-essay="{"yes" if v.get("has_essay") else "no"}">'
    f'<td><a href="video-{e(v["video_id"])}.html">{e(v["video_id"])}</a></td>'
    f'<td>{e((v.get("title") or "")[:70])}</td>'
    f'<td>{e(v.get("date"))}{"（原 "+e(v.get("date_original"))+"）" if v.get("date_correction") else ""}</td>'
    f'<td>{e(v.get("status"))}</td><td>{v.get("n_statements",0)}</td><td>{es_cell(v)}</td>'
    f'<td>{e(v.get("note") or "")}</td></tr>'
    for v in sorted(VIDS, key=lambda v: v.get('date') or '')
)
stf = ''.join(f'<button type="button" data-key="{e(k_(k))}" aria-pressed="false">{e(k)}（{n}）</button>' for k, n in SRC['status_counts'].items())
exc = ''.join(f'<li><code>{e(x["video_id"])}</code>：{e(x["reason"])}</li>' for x in SRC['excluded_pre_analysis'])
gaps = ''.join(f'<li>{e(g)}</li>' for g in SRC['gaps'])
page('internal/sources.html', '來源庫', f'''<section class="section"><h2>來源庫</h2>
<p class="lead">analyzable 279 支影片＋27 場財報會，每支都有處理狀態。其中 {n_essay} 支有中文精讀：精讀寫在該影片頁、緊接在影片下面，沒有另外的精讀站。</p>
<div class="grid-2"><div><h3>建庫時排除</h3><ul>{exc}</ul></div><div><h3>已知缺口</h3><ul class="gaps">{gaps}</ul></div></div>
<div class="filters" data-filter="tr[data-status]"><button type="button" data-key="all" aria-pressed="true">全部</button>{stf}<button type="button" data-key="yes" aria-pressed="false">有精讀（{n_essay}）</button></div>
<table><tr><th>影片</th><th>標題</th><th>日期</th><th>狀態</th><th>原話數</th><th>精讀</th><th>備註</th></tr>{rows}</table></section>''', 'internal/sources.html')

SPK = {'J':'黃仁勳','H':'主持人','O':'其他人','A':'廣告','V':'旁白／影片','M':'音樂','N':'雜訊','U':'未判定','VJ':'存檔片段含黃仁勳'}
def fmt_t(sec):
    sec = int(sec or 0); h, m, s = sec//3600, (sec%3600)//60, sec%60
    return f'{h}:{m:02d}:{s:02d}' if h else f'{m}:{s:02d}'
def tsec(ts):
    p = [int(x) for x in str(ts).split(':') if str(x).isdigit() or (str(x).lstrip('0') or '0').isdigit()]
    # safer parse
    parts = []
    for x in str(ts).split(':'):
        try: parts.append(int(x))
        except Exception: return 0
    if len(parts) == 3: return parts[0]*3600 + parts[1]*60 + parts[2]
    if len(parts) == 2: return parts[0]*60 + parts[1]
    if len(parts) == 1: return parts[0]
    return 0
def yt_of(vid, st):
    if re.fullmatch(r'[A-Za-z0-9_-]{11}', vid or ''):
        return vid, f'https://www.youtube.com/watch?v={vid}'
    watch = ''
    for s_ in st:
        wu = s_.get('watch_url') or ''
        m = re.search(r'(?:v=|/embed/|youtu\.be/)([A-Za-z0-9_-]{11})', wu)
        if m:
            return m.group(1), wu.split('&t=')[0].split('?t=')[0] if 't=' in wu else wu
        if wu and not watch:
            watch = wu
    return None, watch

STATUS_ZH={'extracted':'已抽取原話','partial_dup_extracted':'部分與他片重複','extracted_all_merged':'原話已併入他片','same_event_dup':'同場重複上傳','earnings_call_video_dup':'財報會影片版','no_jensen_speech':'無黃仁勳發言','replay_only_no_new':'重播，無新內容','earnings_call':'財報會逐字稿'}
def clean_note(v):
    t=v.get('note') or ''
    t=re.sub(r'（?shard\d+）?','',t).replace('llms-full，','').replace('（，','（').replace('（）','')
    def vt_link(m):
        k=m.group(1); x=VT.get(k)
        return f'<a href="video-{e(k)}.html">《{e((x or {}).get("title","")[:60])}》</a>' if x else ''
    out=e(t)
    out=re.sub(r'主版本 (ec-\d{4}-\d\d-\d\d|[A-Za-z0-9_-]{11})',lambda m:'主版本：'+vt_link(m) if m.group(1) in VT else '主版本在他片',out)
    out=re.sub(r'(ec-\d{4}-\d\d-\d\d)',lambda m:vt_link(m) or '財報會逐字稿',out)
    out=re.sub(r'另一版本 ([A-Za-z0-9_-]+)',lambda m:'另一版本',out)
    return out.strip(' ·')
_VIDRE=re.compile('(?<![A-Za-z0-9_-])('+'|'.join(re.escape(k) for k in VT)+')(?![A-Za-z0-9_-])')
def idlink(t):
    # 文字裡出現的影片編號 → 改成該片標題的連結（不在畫面顯示編號）
    def r(m):
        x=VT[m.group(1)]; tt=(x.get('title') or '')[:42]
        return f'<a href="video-{m.group(1)}.html">《{tt}》</a>'
    return _VIDRE.sub(r,e(t))
n = 0
n_yt = 0
for v in VIDS:
    vid = v['video_id']
    P = json.load(open(os.path.join(SD, 'videos', f'{vid}.json')))
    st = P['statements']; tr = P.get('transcript') or []; es = P.get('essay')
    try:
        dur = tsec(v['length']) if v.get('length') else 0
    except Exception:
        dur = 0
    dur = max([dur or 0] + [s.get('t') or 0 for s in st] + [tsec(c['ts']) for c in tr if c.get('ts')] + [1])
    stm = ''.join(ev_html(s) for s in st) or '<p class="notes">本片沒有抽出主版本原話（見上方狀態說明）。</p>'
    trh = ''
    for ci, c in enumerate(tr):
        t1 = tsec(tr[ci+1]['ts']) if ci+1 < len(tr) else tsec(c['ts'])+60
        sp = c.get('speakers') or 'U'
        spk = sp if isinstance(sp, str) else '|'.join(sp)
        isj = 'J' in spk.split('|') or spk == 'J'
        trh += (
            f'<div class="p {"is-jensen" if isj else "not-jensen"}" id="p-{c["chunk"]}" data-t0="{tsec(c["ts"])}" data-t1="{t1}">'
            f'<p class="speaker"><a class="ts-link" href="?t={tsec(c["ts"])}" data-t="{tsec(c["ts"])}">{e(c["ts"])}</a> '
            f'<b>{e("、".join(SPK.get(x,x) for x in spk.split("|")))}</b> '
            f'<span class="spk-meta">信心 {e(c.get("confidence"))} · {e(c.get("read_depth"))}</span></p>'
            f'<p>{e(c["text"][:1200])}</p></div>'
        )
    trh = trh or '<p class="notes">財報會逐字稿沒有時間戳，請看「抽出的發言」。</p>'
    has_es = bool(es and ((es.get('essay') or '').strip() or (es.get('tldr') or '').strip()))
    if has_es:
        plist=[p for p in (es.get('essay') or '').split('\n') if p.strip()]
        hmap={int(h['start_para']):h['title'] for h in (HEADS.get(vid) or [])}
        bits=[]
        for i,para in enumerate(plist,1):
            if i in hmap:
                bits.append(f'<h3 id="essay-s{i}" class="essay-h">{e(hmap[i])}</h3>')
            bits.append(f'<p>{idlink(para)}</p>')
        paras=''.join(bits)
        tldr = es.get('tldr') or ''
        sub = f'<h3 class="essay-sub">{e(es.get("title_zh"))}</h3>' if es.get('title_zh') else ''
        tldr_h = f'<h3 id="essay-tldr">摘要</h3><p>{idlink(tldr)}</p>' if tldr else ''
        toc_items=[]
        if tldr: toc_items.append('<li><a href="#essay-tldr">摘要</a></li>')
        for h in (HEADS.get(vid) or []):
            toc_items.append(f'<li><a href="#essay-s{int(h["start_para"])}">{e(h["title"])}</a></li>')
        toc=''
        if len(toc_items)>=2:
            toc=(
                '<nav class="essay-toc" aria-label="本篇段落">'
                '<p class="toc-label">本篇段落</p>'
                f'<ol>{"".join(toc_items)}</ol>'
                '<label class="toc-jump"><span>本篇段落</span>'
                '<select id="essay-toc-sel" aria-label="本篇段落">'
                + (('<option value="#essay-tldr">摘要</option>' if tldr else '')
                   + ''.join(f'<option value="#essay-s{int(h["start_para"])}">{e(h["title"])}</option>' for h in (HEADS.get(vid) or [])))
                + '</select></label></nav>'
            )
        esh = (
            f'<section class="essay-section" id="essay">'
            f'<h2>中文精讀</h2>'
            f'<p class="notes">中文精讀由 AI 改寫，非官方翻譯；引言以下方「抽出的發言」（已逐字核對）為準。精讀就在這支影片下面，不是另一個站。點段落標題或側欄可跳到該節。</p>'
            f'{sub}<div class="essay-layout">{toc}<article class="essay-body">{tldr_h}{paras}</article></div></section>'
        )
    else:
        esh = '<section class="essay-section" id="essay"><h2>中文精讀</h2><p class="notes">本片沒有精讀。不另寫一篇。</p></section>'
    st_chip = f'<span class="chip">{e(STATUS_ZH.get(v.get("status"),""))}</span>'
    if v.get('lossy_captions'):
        st_chip += f'<span class="chip">字幕疑漏字 wpm {e(v.get("hub_wpm"))}</span>'
    if v.get('date_correction'):
        st_chip += f'<span class="chip">日期更正：原 {e(v.get("date_original"))}</span>'
    ytid, watch = yt_of(vid, st)
    if ytid:
        n_yt += 1
        player = (
            f'<div class="player-wrap" id="player" data-duration="{dur}" data-yt="{e(ytid)}">'
            f'<iframe id="yt" src="https://www.youtube-nocookie.com/embed/{e(ytid)}?enablejsapi=1&rel=0&modestbranding=1" '
            f'title="{e(v.get("title") or "")}" allow="accelerometer;autoplay;clipboard-write;encrypted-media;gyroscope;picture-in-picture;fullscreen" '
            f'allowfullscreen loading="lazy"></iframe></div>'
            f'<p class="player-links"><a href="{e(watch)}" rel="noopener">在 YouTube 觀看</a>'
            f' · 點精讀下方或逐字稿裡的時間戳，上方影片會跳到該秒。</p>'
        )
    elif watch:
        player = (
            f'<div class="source-card" id="player" data-duration="{dur}">'
            f'<p>本場沒有可嵌入的 YouTube 影片（多半是財報會逐字稿）。</p>'
            f'<p><a href="{e(watch)}" rel="noopener">打開原文連結</a></p></div>'
        )
    else:
        player = (
            f'<div class="source-card" id="player" data-duration="{dur}">'
            f'<p>本場沒有可嵌入的 YouTube 影片，也沒有存到原文連結。</p></div>'
        )
    jump = (
        f'<nav class="ep-jump">'
        f'<a href="#essay">中文精讀{"（本片沒有）" if not has_es else ""}</a>'
        f'<a href="#transcript">帶講者的逐字稿</a>'
        f'<a href="#statements">抽出的發言（{len(st)}）</a>'
        f'</nav>'
    )
    body = f'''<p class="crumbs"><a href="index.html">影片庫</a> › {e(str(v.get("date") or "")[:4])} › {e((v.get("title") or "")[:60])}</p>
<header class="ep-head"><p class="kicker">{e(v.get("channel") or "財報會逐字稿")} · {e(v.get("date"))}</p><h1>{e(v.get("title") or "")}</h1>
<p class="byline"><span>原話 {len(st)} 句 · 承諾／預測 {v.get("n_cp",0)} · 決策 {v.get("n_decisions",0)}</span>{(" · "+clean_note(v)) if clean_note(v) else ""}</p>
<div class="quality">{st_chip}</div></header>
{player}
{jump}
{esh}
<section class="more-section" id="more">
<div class="tabs" role="tablist" id="transcript">
<button type="button" role="tab" data-tab="transcript" aria-selected="true">帶講者的逐字稿</button>
<button type="button" role="tab" data-tab="statements" aria-selected="false">抽出的發言（{len(st)}）</button>
</div>
<p class="tab-disclaimer">下面是同頁的逐字稿與已核對原話。深連結：?t=秒、?p=段號、?tab=transcript|statements、#essay（舊的 ?tab=essay 會跳到上方精讀）。講者是雲端模型依上下文判斷。</p>
<div class="tab-panel" id="tab-transcript" role="tabpanel">{trh}</div>
<div class="tab-panel" id="tab-statements" role="tabpanel" hidden>{stm}</div>
</section>'''
    page(f'video-{vid}.html', v.get('title') or vid, body, None, 'wrap', f'{v.get("title") or vid} · {v.get("date")}', ['assets/essay-toc.js'])
    n += 1
print('pages ok; video pages', n, 'with youtube embed', n_yt, 'with essay', n_essay)
