#!/usr/bin/env python3
"""首頁改版（landing）＋RSS／llms.txt／免責聲明／PWA manifest／service worker。2026-12-16。
資料來源：本資料夾已產生的頁面（index.html 卡片、video-*.html 精讀與逐字稿、predictions.html）
＋assets/trends-data.js＋insights_rules.py。不需要 ../merged/。可重複執行。
由 build_home.py 末尾呼叫，重建後仍保留。只寫本資料夾。"""
import re, html, json, os, collections, datetime, email.utils
H = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(H, *a)
e = lambda s: html.escape(str(s if s is not None else ''), quote=True)
SITE = '黃仁勳 全訪談'
rd = lambda f: open(P(f), encoding='utf-8').read()
def wr(f, s):
    old = open(P(f), encoding='utf-8').read() if os.path.exists(P(f)) else None
    if old != s:
        os.makedirs(os.path.dirname(P(f)) or H, exist_ok=True)
        open(P(f), 'w', encoding='utf-8').write(s)

# 2026-12-17：補原站有、本站缺的 11 支影片（頁面＋首頁卡片來源）
exec(open(os.path.join(H, "build_missing.py"), encoding="utf-8").read())

# 來源卡片：第一次執行時存一份原始影片庫首頁，之後重跑都從這份讀
SRC = 'internal/home-src-index.html'
if not os.path.exists(P(SRC)):
    cur = rd('index.html')
    if 'lh-body' in cur: raise SystemExit('index.html 已是新版，但缺少 ' + SRC)
    open(P(SRC), 'w', encoding='utf-8').write(cur)
idx = rd(SRC)
cards = re.findall(r'<a class="vcard".*?</a>', idx, re.S)
assert cards, '來源首頁沒有影片卡片'
V = []
for c in cards:
    def g(p, s=c):
        m = re.search(p, s, re.S); return m.group(1) if m else ''
    vid = g(r'href="video-([^"]+)\.html"')
    meta = g(r'<p class="vc-meta">(.*?)</p>')
    ty = g(r'<span class="vc-type">(.*?)</span>')
    parts = [re.sub(r'<[^>]+>', '', x).strip() for x in meta.split(' · ')]
    ch = parts[-1] if len(parts) >= 2 and parts[-1] != ty and not re.fullmatch(r'[\d:]+', parts[-1]) else ''
    ch = html.unescape(ch)  # 2026-12-23：卡片裡的 &amp; 先還原，避免 hero 再 escape 成 &amp;amp;
    vp = rd(f'video-{vid}.html')
    m = re.search(r'<h3 class="essay-sub">(.*?)</h3>', vp, re.S)
    i = vp.find('id="tab-transcript"'); j = vp.find('id="tab-statements"', i)
    V.append(dict(id=vid, card=c, year=g(r'data-year="([^"]*)"'), type=ty, essay=g(r'data-essay="([^"]*)"') == 'yes',
        title=html.unescape(g(r'<h3 class="vc-title">(.*?)</h3>')), date=parts[0] if parts else '', channel=ch,
        earn='thumb-earn' in c, zh=html.unescape(m.group(1)).strip() if m else '',
        tr=i >= 0 and '<div class="p ' in vp[i:j], page=vp))
N_ALL = len(V)
N_PUB = sum(1 for v in V if not v['earn'])
N_ESS = sum(1 for v in V if v['essay'])
N_TR = sum(1 for v in V if v['tr'])
N_EARN = N_ALL - N_PUB
years = sorted(int(v['year']) for v in V if re.fullmatch(r'\d{4}', v['year']))
Y0 = years[0]
NOWY = datetime.date.today().year
SPAN = NOWY - Y0
BYID = {v['id']: v for v in V}

# 話題趨勢（沿用主題頁的關鍵詞規則）
exec(open(P('insights_rules.py'), encoding='utf-8').read())
t = rd('assets/trends-data.js')
STM = json.loads(t[len('window.JH_STMTS='):t.index('];window.JH_BUCKETS') + 1])
TXT = lambda s: (s[1] + ' ' + s[2]).lower()
theme_counts = []
for k, n, ic, p in THEMES:
    r = re.compile(p); L = [s for s in STM if r.search(TXT(s))]
    theme_counts.append(dict(key=k, name=n, n=len(L), L=L))
ranked = sorted(theme_counts, key=lambda x: -x['n'])
TOP5 = ranked[:5]
SHORT = {'software': '軟體／模型', 'products': '產品世代', 'jobs': '工作／教育', 'ai-factory': 'AI 工廠', 'gaming': '遊戲／繪圖'}
COLS = [('03–10', range(2003, 2011)), ('11–14', range(2011, 2015)), ('15–17', range(2015, 2018))] + [(str(y)[2:], range(y, y + 1)) for y in range(2018, NOWY + 1)]
def colof(y):
    for i, (_, r) in enumerate(COLS):
        if y in r: return i
hm_rows = []
for th in TOP5:
    cnt = [0] * len(COLS)
    for s in th['L']:
        c = colof(int(s[0])) if s[0] else None
        if c is not None: cnt[c] += 1
    mx = max(cnt) or 1
    hm_rows.append((SHORT.get(th['key'], th['name']), th['name'], th['key'], cnt, [x / mx for x in cnt]))
N_TOPICS = len(THEMES)
N_DOCS = N_TR

# 預言追蹤
pr = rd('predictions.html')
pids = re.findall(r'<article class="pred" id="([^"]+)"([^>]*)>', pr)
N_PRED = len({i for i, _ in pids})
N_DUE = len({i for i, a in pids if 'data-due="1"' in a})

# 他最愛用的詞：只算逐字稿中「只有黃仁勳」的段落
STOP = set("""the a an and or but if of to in on at for with by from as is are was were be been being it its this that these those
i you he she we they me him us them my your his our their there here what which who whom whose when where why how not no so do does did
done have has had can could will would shall should may might must than then just very also about into over up out all any some more most
other such only own same too because yeah okay ok like know think going get got one really right well now say said see want thing things
lot kind way much many even still go make made let uh um oh yes am actually something anything everything nothing every basically obviously
don't you're we've they're it's i'm that's there's we're can't won't isn't didn't doesn't haven't wasn't i'll we'll you'll i've you've he's
she's ain't gonna gotta let's themselves myself yourself himself herself itself ourselves yourselves theirs hers whoever whatever however
though although whether while since until before after again once both each few nor off down through during between against above below
under further either neither bit part whole lots stuff doing gets getting makes making goes went come comes came coming take takes took
taking put puts give gives gave need needs needed good great big little new old first last next back day days time times year years people
guys thank thanks hello hi sure course maybe probably perhaps quite rather yet already always never often sometimes ever another else
mean means meant says talking talk look looks looking two three four five ten hundred thousand million billion percent number""".split())
wc = collections.Counter(); W_TOT = 0; W_VIDS = set()
for v in V:
    vp = v['page']
    i = vp.find('id="tab-transcript"'); j = vp.find('id="tab-statements"', i)
    if i < 0: continue
    for m in re.finditer(r'<div class="p ([^"]*)"[^>]*>(.*?)</div>', vp[i:j], re.S):
        b = m.group(2); sp = re.search(r'<b>(.*?)</b>', b)
        if not sp or sp.group(1) != '黃仁勳': continue
        txt = html.unescape(' '.join(re.findall(r'<p>(.*?)</p>', b, re.S)))
        txt = re.sub(r'\[[^\]]*\]', ' ', txt).replace('>>', ' ')
        ws = re.findall(r"[a-z0-9]+(?:'[a-z]+)?", txt.lower())
        W_TOT += len(ws); W_VIDS.add(v['id'])
        for w in ws:
            if w in STOP or "'" in w: continue
            if len(w) < 4 and w != 'ai': continue
            wc[w] += 1
WORDS = [(w, n, n / W_TOT * 10000) for w, n in wc.most_common(4)]

def aug(v):
    c = v['card']
    if 'data-id=' in c: return c
    return c.replace('<a class="vcard"', f'<a class="vcard" data-id="{e(v["id"])}" data-tr="{"yes" if v["tr"] else "no"}" data-date="{e(v["date"])}"', 1)
grid = ''.join(aug(v) for v in V)
hero_pool = [dict(id=v['id'], zh=v['zh'] or v['title'], en=v['title'], date=v['date'], ch=v['channel'], ty=v['type']) for v in V if v['essay'] and not v['earn']]
PICKS = ['SAYBJKGbq0w', 'u-x7PdnvCyI', 'SXO6E6heklk', 'Z2XlNfCtxwI', 'y6NfxiemvHg', 'I6qQinoY9WM', 'TOXp-Yk_Gsk', 'DpQQi2scsHo', '53iujxhGRsE', '0c8i4T9BSqY', '3hptKYix4X8', 'vif8NQcjVf0']
picks = [BYID[i] for i in PICKS if i in BYID]

# 設定
cfg = rd('assets/config.js')
def cfg_add(key, val, comment):
    global cfg
    if re.search(r'"%s"\s*:' % key, cfg): return
    cfg = cfg.replace('\n};', ',\n  /* %s */\n  "%s": %s\n};' % (comment, key, json.dumps(val, ensure_ascii=False)), 1)
cfg_add('DONATE_URL', '', '請我喝咖啡連結（Buy Me a Coffee）。留空時「請我喝咖啡」按鈕不顯示。')
cfg_add('GITHUB_URL', 'https://github.com/Leoskiex', '作者 GitHub（取自 Mac 上 gh 登入帳號）。留空則不顯示。')
cfg_add('X_URL', 'https://x.com/Leoskie_L', '作者 X。')
cfg_add('SOURCE_REPO_URL', '', '本站開源程式碼 repo。留空時頁尾顯示「即將公開」。')
cfg = re.sub(r'"COUNTS_LINE": "\d+ 支公開影片 · \d+ 場財報會', '"COUNTS_LINE": "%d 支公開影片 · %d 場財報會' % (N_PUB, N_EARN), cfg)
cfg = re.sub(r'"FOOTER_SPAN": \d+', '"FOOTER_SPAN": %d' % SPAN, cfg)
cfg_add('FOOTER_SPAN', SPAN, '頁尾標語用：今年 − 最早影片年份')
wr('assets/config.js', cfg)

chips = ''.join(f'<a class="lh-chip" href="theme-{e(x["key"])}.html">{e(x["name"])}</a>' for x in ranked[:10])
hm = ''
for short, name, key, cnt, vs in hm_rows:
    cells = ''.join(f'<i style="--v:{vv:.2f}" title="{e(name)}｜{e(COLS[i][0])}：{cnt[i]} 句"></i>' for i, vv in enumerate(vs))
    hm += f'<div class="ic-hm-r"><a href="theme-{e(key)}.html">{e(short)}</a><div>{cells}</div></div>'
hm += f'<div class="ic-hm-x"><span>{COLS[0][0]}</span><span>{COLS[-1][0]}</span></div>'
wmx = WORDS[0][2] if WORDS else 1
words_html = ''.join(f'<div class="ic-w"><b lang="en">{e(w)}</b><span><i style="width:{r / wmx * 100:.0f}%"></i></span><small>{r:.1f}</small></div>' for w, n, r in WORDS)
pick_html = ''.join(
    f'<a class="pick-card" href="video-{e(v["id"])}.html"><div class="pick-thumb"><img loading="lazy" alt="" src="https://i.ytimg.com/vi/{e(v["id"])}/mqdefault.jpg" onerror="this.remove()"></div>'
    f'<div class="pick-body"><div class="pick-title">{e(v["zh"] or v["title"])}</div><div class="pick-en" lang="en">{e(v["title"])}</div></div></a>' for v in picks)
h0 = hero_pool[0]
NAV = [('index.html', '首頁'), ('overview.html', '目錄'), ('search.html', '搜尋'), ('quotes.html', '語錄'), ('themes.html', '主題'), ('trends.html', '趨勢'), ('stats.html', '數據'), ('predictions.html', '預言')]
nav_html = ''.join(f'<a href="{h}"{" aria-current=\"page\"" if h == "index.html" else ""}>{n}</a>' for h, n in NAV)
READER = re.search(r'<div class="reader-ctrl".*?</div>', idx, re.S).group(0)
BOOT = re.search(r'<script>\(function\(\)\{try\{var d=document\.documentElement.*?<\/script>', idx, re.S).group(0)
yopts = ''.join(f'<option value="{y}">{y}</option>' for y in sorted({v["year"] for v in V if v["year"]}, reverse=True))
topts = ''.join(f'<option value="{e(x)}">{e(x)}</option>' for x in ['訪談／對談', '演講／發表', '財報會', '其他'])
h0by = e(" · ".join(x for x in [h0["ch"], h0["date"], h0["ty"]] if x))
home = f'''<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{SITE} · {N_PUB} 支公開影片 · 中文精讀 · 原話搜尋</title>
<meta name="description" content="{SITE}：{Y0} 年至今 {N_PUB} 支公開影片與 {N_EARN} 場財報會逐字稿，{N_ESS} 篇中文精讀，附原話搜尋、主題、趨勢與預言追蹤。非官方站點。">
<link rel="stylesheet" href="assets/site.css"><link rel="manifest" href="manifest.webmanifest"><link rel="alternate" type="application/rss+xml" title="{SITE} · 中文精讀" href="feed.xml"><link rel="icon" href="assets/icons/icon-192.png"><link rel="apple-touch-icon" href="assets/icons/apple-touch-icon.png"><meta name="theme-color" content="#ffffff">{BOOT}</head>
<body class="lh-body" data-page-cite="影片庫 · 黃仁勳發言研究庫">
<header class="lh-mast"><div class="wrap">
<div class="lh-top"><span class="lh-date" id="lh-date"></span><div class="lh-actions"><nav class="lh-nav" aria-label="主要">{nav_html}</nav><div class="mast-actions">{READER}</div></div></div>
<h1 class="lh-title"><a href="index.html">黃仁勳 <span>全訪談</span></a></h1>
<p class="lh-sub">{N_PUB} 個公開影片 · {N_ESS} 篇中文精讀 · {Y0} 年至今</p>
</div></header>
<div class="lh-toolbar"><div class="wrap">
<div class="lh-tools" role="search">
<div class="lh-search"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg><input id="v-q" type="search" placeholder="搜尋公司、產品、話題…" aria-label="搜尋影片標題、頻道、精讀標題" autocomplete="off"></div>
<div class="lh-filters" role="group" aria-label="篩選">
<button type="button" data-f="all" class="on" aria-pressed="true">全部 <span class="n">{N_ALL}</span></button>
<button type="button" data-f="essay" aria-pressed="false">中文精讀 <span class="n">{N_ESS}</span></button>
<button type="button" data-f="tr" aria-pressed="false">有文稿 <span class="n">{N_TR}</span></button>
<button type="button" data-f="seen" aria-pressed="false">看過 <span class="n" id="lh-seen-n">0</span></button>
</div>
<button type="button" class="lh-sort" id="lh-sort" data-dir="desc" aria-label="切換排序">↓ <span>最新</span></button>
<button type="button" class="lh-random" id="lh-random">隨機一篇</button>
</div>
<div class="lh-chips" aria-label="主題">{chips}</div>
<p class="lh-hint notes"><span id="v-count"></span> · 想搜他說過的原話，請用<a href="search.html">搜尋原話</a>。</p>
</div></div>
<main class="wrap lh-main">
<section class="lh-hero" id="lh-hero" aria-label="隨機精讀"><a class="lh-hero-media" id="lh-hero-media" href="video-{e(h0["id"])}.html#essay" tabindex="-1" aria-hidden="true"><img id="lh-hero-img" alt="" src="https://i.ytimg.com/vi/{e(h0["id"])}/hqdefault.jpg" onerror="this.style.visibility='hidden'"></a>
<div class="lh-hero-text"><div class="lh-kicker">隨機精讀</div><h2 class="lh-hero-title"><a id="lh-hero-zh" href="video-{e(h0["id"])}.html#essay">{e(h0["zh"])}</a></h2><p class="lh-hero-en" lang="en" id="lh-hero-en">{e(h0["en"])}</p><p class="lh-hero-by" id="lh-hero-by">{h0by}</p><a class="lh-hero-cta" id="lh-hero-cta" href="video-{e(h0["id"])}.html#essay">閱讀全文 →</a></div></section>
<script type="application/json" id="lh-hero-pool">{json.dumps(hero_pool, ensure_ascii=False).replace("</", "<\\/")}</script>

<section class="lh-ins" aria-label="數據洞察"><div class="lh-sec-h"><h2>數據洞察</h2><small>把 {SPAN} 年的訪談變成圖表</small></div>
<div class="ic-row">
<div class="ic"><div class="ic-k">話題趨勢</div><div class="ic-t"><a href="trends.html">黃仁勳在關心什麼</a></div><div class="ic-hm">{hm}</div><div class="ic-d">{N_TOPICS} 個話題、{N_DOCS} 份文稿，逐年看熱度</div></div>
<div class="ic"><div class="ic-k">預言追蹤</div><div class="ic-t"><a href="predictions.html">他說過的承諾與預測</a></div><div class="ic-big">{N_PRED}<small> 筆</small></div><div class="ic-d">其中 {N_DUE} 筆期限已過、尚未查證；全部 {N_PRED} 筆都還沒逐條核對結果。</div></div>
<div class="ic"><div class="ic-k">檔案數據</div><div class="ic-t"><a href="stats.html">他最愛用的詞</a></div><div class="ic-ws">{words_html}</div><div class="ic-d">每萬詞出現次數（{len(W_VIDS)} 支影片中只算黃仁勳本人的段落，已排除虛詞）</div></div>
</div></section>

<section class="lh-picks" aria-label="必看精選"><div class="lh-sec-h"><h2>必看精選</h2><small>檔案編輯選出的關鍵現場</small></div><div class="pick-row">{pick_html}</div></section>

<section class="lh-all" id="lh-all"><div class="lh-sec-h"><h2>全部影片</h2><small>{N_ALL} 筆：{N_PUB} 支公開影片＋{N_EARN} 場財報會逐字稿</small></div>
<div class="vfilters lh-oldfilters"><select id="v-year" aria-label="年份"><option value="">全部年份</option>{yopts}</select>
<select id="v-type" aria-label="類型"><option value="">全部類型</option>{topts}</select>
<select id="v-essay" hidden aria-label="精讀"><option value=""></option><option value="yes"></option><option value="no"></option></select></div>
<p class="notes">類型依標題關鍵字自動歸類，可能不準。日期有些只有年份或年月。</p></section>
<div class="vgrid" id="v-grid">{grid}</div>
</main>
<script src="assets/config.js"></script><script src="assets/vendor/qrcode.js"></script><script src="assets/poster.js"></script><script src="assets/site.js"></script><script src="assets/home.js"></script><script src="assets/i18n.js"></script></body></html>
'''
wr('index.html', home)

# ---------------- RSS ----------------
cfgd = dict(re.findall(r'"([A-Z_]+)"\s*:\s*"([^"]*)"', cfg))
BASE = cfgd.get('BASE_URL', '').strip()
def link(p): return (BASE.rstrip('/') + '/' + p) if BASE else p
def pdate(d):
    try:
        if re.fullmatch(r'\d{4}-\d\d-\d\d', d): return datetime.datetime.fromisoformat(d)
        if re.fullmatch(r'\d{4}-\d\d', d): return datetime.datetime(int(d[:4]), int(d[5:7]), 1)
        if re.fullmatch(r'\d{4}', d): return datetime.datetime(int(d), 1, 1)
    except ValueError: pass
    return None
items = []
for v in sorted([v for v in V if v['essay']], key=lambda v: (v['date'] or ''), reverse=True):
    vp = v['page']
    i = vp.find('<article class="essay-body">'); j = vp.find('</article>', i)
    body = vp[i + len('<article class="essay-body">'):j] if i >= 0 else ''
    body = re.sub(r'\s+id="[^"]*"', '', body).replace(']]>', ']]]]><![CDATA[>')
    dt = pdate(v['date'] or '')
    pub = f'<pubDate>{email.utils.format_datetime(dt.replace(tzinfo=datetime.timezone.utc))}</pubDate>' if dt else ''
    u = link(f'video-{v["id"]}.html#essay')
    guid = e(u) if BASE else e('video-' + v['id'])
    items.append(f'<item><title>{e(v["zh"] or v["title"])}</title><link>{e(u)}</link><guid isPermaLink="{"true" if BASE else "false"}">{guid}</guid>{pub}'
                 f'<description>{e(v["title"])}</description><content:encoded><![CDATA[<p><i>{e(v["title"])}</i></p>{body}]]></content:encoded></item>')
feed = ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:content="http://purl.org/rss/1.0/modules/content/" xmlns:atom="http://www.w3.org/2005/Atom">\n<channel>\n'
        f'<title>{SITE} · 中文精讀</title>\n<link>{e(link("index.html"))}</link>\n' + (f'<atom:link href="{e(link("feed.xml"))}" rel="self" type="application/rss+xml"/>\n' if BASE else '') +
        f'<description>{SITE}的中文精讀全文（AI 改寫，非官方翻譯；非官方站點）</description>\n<language>zh-tw</language>\n<lastBuildDate>{email.utils.format_datetime(datetime.datetime.now(datetime.timezone.utc))}</lastBuildDate>\n'
        + '\n'.join(items) + '\n</channel>\n</rss>\n')
if os.path.exists(P('feed.xml')):
    oldf = rd('feed.xml')
    strip = lambda s: re.sub(r'<lastBuildDate>.*?</lastBuildDate>', '', s)
    if strip(oldf) == strip(feed): feed = oldf
wr('feed.xml', feed)

# ---------------- llms.txt ----------------
pages = [('index.html', '首頁：隨機精讀、數據洞察、必看精選、全部影片'), ('overview.html', '影片目錄／研究總覽'), ('search.html', '搜尋原話（英文原話＋中文譯稿，可跳到時間戳）'),
         ('quotes.html', '語錄'), ('themes.html', '主題'), ('trends.html', '話題趨勢'), ('stats.html', '檔案數據'), ('predictions.html', '預言與承諾追蹤（全部尚未查證）')]
ll = [f'# {SITE}', '', f'> 黃仁勳 {Y0} 年至今的公開影片中文導讀站（非官方，與 NVIDIA 及黃仁勳無隸屬關係）：{N_PUB} 支公開影片＋{N_EARN} 場財報會逐字稿，{N_ESS} 篇 AI 改寫的中文精讀，附帶講者逐字稿與已核對原話。影片與文稿版權歸原權利方所有，本站不託管媒體檔案。', '', '## 主要頁面', '']
ll += [f'- [{n}]({link(h)})' for h, n in pages]
ll += ['', '## 主題', ''] + [f'- [{x["name"]}]({link("theme-" + x["key"] + ".html")})：{x["n"]} 句原話' for x in ranked]
ll += ['', '## 訂閱與說明', '', f'- [RSS 全文訂閱]({link("feed.xml")})', f'- [免責聲明]({link("disclaimer.html")})', '', '## 中文精讀', '']
for v in sorted([v for v in V if v['essay']], key=lambda v: v['date'] or '', reverse=True):
    ll.append(f'- [{v["zh"] or v["title"]}]({link("video-" + v["id"] + ".html#essay")})：{v["date"]}，{v["title"]}')
ll += ['', '引用時請註明出處（影片、日期、時間戳），並以原始影片與逐字稿為準。', '']
wr('llms.txt', '\n'.join(ll))

# ---------------- 免責聲明 ----------------
shell_src = rd('search.html')
head_end = shell_src.find('<main')
pre = shell_src[:head_end]
pre = re.sub(r'<title>.*?</title>', f'<title>免責聲明 · {SITE}</title>', pre, count=1)
pre = pre.replace(' aria-current="page"', '')
tail = shell_src[shell_src.find('</main>'):]
tail = re.sub(r'<script src="assets/(quotes-data|library)\.js"></script>', '', tail)
disc_main = f'''<main class="wrap wrap-narrow disc"><p class="kicker">關於本站</p><h1 class="ins-title">免責聲明與內容說明</h1>
<section class="section"><p>本站「{SITE}」是個人製作的非官方研究與導讀站，整理黃仁勳 {Y0} 年至今的公開影片與財報電話會議，方便中文讀者查找、閱讀。本站與 NVIDIA、黃仁勳及其任何關聯公司均無隸屬、合作或授權關係，內容不代表其觀點或立場。</p></section>
<section class="section"><h2>內容版權</h2><p>影片、音訊、逐字稿、標題與節目名稱等原始內容，版權歸 NVIDIA、各媒體與相應權利方所有。本站不託管、不儲存、不分發任何媒體檔案；影片透過 YouTube 官方嵌入播放，並保留指向原始來源的連結。</p></section>
<section class="section"><h2>中文精讀</h2><p>「中文精讀」由 AI 依原始影片與逐字稿輔助改寫，並非官方翻譯，也未經本人或權利方審閱，可能有理解偏差、遺漏或錯誤。僅供學習與參考，請以原始影片與逐字稿為準。</p></section>
<section class="section"><h2>數據與預言</h2><p>主題、趨勢、常用詞等統計由程式依本站資料計算，主題歸類依公開的關鍵詞規則，可能誤分。承諾與預測全部尚未逐條查證，不代表已兌現或未兌現。</p></section>
<section class="section"><h2>非投資建議</h2><p>本站內容僅供學習與研究參考，不構成任何投資建議。任何投資決定請自行判斷並承擔風險。</p></section>
<section class="section"><h2>使用與聯絡</h2><p>本站無廣告、不收費。如權利方認為本站任何內容不適合展示，請透過 <a href="https://x.com/Leoskie_L" rel="noopener">X（@Leoskie_L）</a> 聯絡，確認後會移除或更正。</p></section>
<p><a href="index.html">← 回首頁</a></p></main>'''
wr('disclaimer.html', pre + disc_main + tail)

# ---------------- PWA ----------------
man = {"id": "./", "name": SITE, "short_name": SITE, "description": f"黃仁勳 {Y0} 年至今的公開影片與中文精讀", "lang": "zh-Hant", "start_url": "./index.html", "scope": "./",
       "display": "standalone", "background_color": "#ffffff", "theme_color": "#ffffff",
       "icons": [{"src": "assets/icons/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
                 {"src": "assets/icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
                 {"src": "assets/icons/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]}
wr('manifest.webmanifest', json.dumps(man, ensure_ascii=False, indent=2) + '\n')
sw = """/* 黃仁勳 全訪談 · Service Worker（最小版）
   - assets/ 與圖示：先用快取，背景更新
   - HTML 頁面：網路優先，斷網時回退快取 */
const VERSION = 'jh-v5';
const ASSETS = VERSION + '-assets', PAGES = VERSION + '-pages';
self.addEventListener('install', (e) => { self.skipWaiting(); });
self.addEventListener('activate', (e) => {
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => !k.startsWith(VERSION)).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  if (req.mode === 'navigate' || /\\.html$/.test(url.pathname)) {
    e.respondWith(fetch(req).then((res) => { if (res.ok) { const c = res.clone(); caches.open(PAGES).then((x) => x.put(req, c)); } return res; })
      .catch(() => caches.match(req, { ignoreSearch: true }).then((hit) => hit || caches.match('./index.html'))));
    return;
  }
  if (/\\/assets\\//.test(url.pathname) || /\\.(webmanifest|png|ico|svg)$/.test(url.pathname)) {
    e.respondWith(caches.open(ASSETS).then(async (c) => {
      // 2026-12-16：改成網路優先，避免改版後仍先顯示舊的 CSS/JS（舊版快取會讓新頁面跑版）
      try { const res = await fetch(req, { cache: 'no-cache' }); if (res && res.ok) c.put(req, res.clone()); if (res) return res; } catch (err) {}
      const hit = await c.match(req);
      return hit || Response.error();
    }));
  }
});
"""
wr('sw.js', sw)

print(json.dumps(dict(all=N_ALL, pub=N_PUB, earn=N_EARN, essay=N_ESS, tr=N_TR, y0=Y0, span=SPAN, topics=N_TOPICS, docs=N_DOCS,
    top5=[(x['key'], x['n']) for x in TOP5], pred=N_PRED, due=N_DUE, words=[(w, n, round(r, 1)) for w, n, r in WORDS], words_total=W_TOT,
    word_vids=len(W_VIDS), picks=len(picks), hero_pool=len(hero_pool), feed_items=len(items), base=BASE or '(relative)'), ensure_ascii=False))

# 2026-12-16 全站改版：最後一步，內頁頁首、站名、頁尾資料來源（冪等）
exec(open(os.path.join(H, "restyle_pages.py"), encoding="utf-8").read())

# 2026-12-16：「主題」改為「黃仁勳全訪談分析」（必須在 restyle_pages.py 之後）
exec(open(os.path.join(H, "build_analysis.py"), encoding="utf-8").read())

# 2026-12-17：公開下載頁（在 build_analysis.py 之後）
exec(open(os.path.join(H, "build_download.py"), encoding="utf-8").read())

# 2026-12-17：GitHub Pages 自訂網域（子網域根目錄）
wr('CNAME', 'jensen.leoskiex.com\n')

# 2026-12-17：請我喝咖啡 QR（內容＝config.js DONATE_URL），輸出 assets/coffee-qr.svg
import subprocess as _sp, shutil as _sh
if _sh.which('node'):
    _sp.run(['node', os.path.join(H, 'build_coffee_qr.js')], check=True)
else:
    print('node not found: keep existing assets/coffee-qr.svg')

# 2026-12-17：SEO／GEO（meta、canonical、OG／Twitter、JSON-LD、robots.txt、sitemap.xml、favicon.ico、llms.txt／llms-full.txt、分享圖）
exec(open(os.path.join(H, 'build_seo.py'), encoding='utf-8').read())
