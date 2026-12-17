#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2026-12-17 SEO／GEO：由 build_landing.py 最後一步呼叫，重建後仍保留。只改本資料夾。
- 每頁 <head>：description、canonical、robots、Open Graph、Twitter card、JSON-LD、favicon.ico、rel=alternate llms.txt
- robots.txt、sitemap.xml（不寫 lastmod，避免每次重建都變）、favicon.ico
- llms.txt 補 GEO 段落；llms-full.txt（Markdown：站點說明、事實、各頁摘要與來源）
- 分享圖 assets/og-cover.png（1200×630，用 Chrome 由 og_cover.html 產生；沒有 Chrome 就沿用既有檔）
可重複執行：先移除上次插入的 SEO 區塊再重寫。"""
import os, re, glob, json, html, shutil, subprocess, hashlib

H = os.path.dirname(os.path.abspath(__file__))
os.chdir(H)
cfg = open('assets/config.js', encoding='utf-8').read()
def cfgv(k, d=''):
    m = re.search(r'"%s"\s*:\s*"([^"]*)"' % k, cfg)
    return m.group(1).strip() if m else d
BASE = (cfgv('BASE_URL', 'https://jensen.leoskiex.com/') or 'https://jensen.leoskiex.com/').rstrip('/') + '/'
SITE = '黃仁勳 全訪談'
GSV = cfgv('GOOGLE_SITE_VERIFICATION')
BING = cfgv('BING_SITE_VERIFICATION')
OG_IMG = BASE + 'assets/og-cover.png'
X_URL = cfgv('X_URL', 'https://x.com/Leoskie_L')
GH = cfgv('SOURCE_REPO_URL') or cfgv('GITHUB_URL')
SHELLS = {'8lPSQOxKY-w', '4b-VCQHTRi0', 'SjcTad1tjuU', 'So7TNRhIYJ8', 'QuGGuq1FaMc', 'CImyvdWztos', 'g28jKBvhN9k'}
NOINDEX = {'news.html'} | {'video-%s.html' % s for s in SHELLS}
START, END = '<!-- seo:start -->', '<!-- seo:end -->'

def rd(p):
    with open(p, encoding='utf-8') as fh: return fh.read()
def wr(p, s):
    if not os.path.exists(p) or rd(p) != s:
        with open(p, 'w', encoding='utf-8') as fh: fh.write(s)
def strip_tags(s):
    s = re.sub(r'<script.*?<\/script>|<style.*?</style>', ' ', s, flags=re.S)
    s = re.sub(r'<[^>]+>', ' ', s)
    return re.sub(r'\s+', ' ', html.unescape(s)).strip()
def clip(s, n=150):
    s = re.sub(r'\s+', ' ', s).strip()
    if len(s) <= n: return s
    cut = s[:n]
    m = max(cut.rfind(c) for c in '。！？；')
    if m >= n * 0.55: return cut[:m + 1]
    m = max(cut.rfind(c) for c in '，、 ')
    return (cut[:m] if m >= n * 0.55 else cut).rstrip('，、 ') + '…'
def attr(s): return html.escape(s, quote=True)

pages = sorted(os.path.basename(p) for p in glob.glob('*.html'))
vids = [p for p in pages if p.startswith('video-') and not p.startswith('video-ec-')]
ecs = [p for p in pages if p.startswith('video-ec-')]
N_PUB, N_EARN = len(vids), len(ecs)

info = {}
for p in pages:
    s = rd(p)
    head, _, body = s.partition('</head>')
    title = html.unescape(re.search(r'<title>(.*?)</title>', head, re.S).group(1)).strip()
    h1m = re.search(r'<h1[^>]*>(.*?)</h1>', body, re.S)
    h1 = strip_tags(h1m.group(1)) if h1m else ''
    d = dict(file=p, title=title, h1=h1, src=s)
    if p.startswith('video-'):
        k = re.search(r'<p class="kicker">(.*?)</p>', body, re.S)
        kicker = strip_tags(k.group(1)) if k else ''
        parts = [x.strip() for x in kicker.split('·')]
        d['channel'] = parts[0] if parts else ''
        d['date'] = parts[-1] if len(parts) > 1 else ''
        en = re.search(r'<p class="ep-en"[^>]*>(.*?)</p>', body, re.S)
        d['en'] = strip_tags(en.group(1)) if en else ''
        yt = re.search(r'data-yt="([\w-]{11})"', body)
        d['yt'] = yt.group(1) if yt else ''
        du = re.search(r'data-duration="(\d+)"', body)
        d['dur'] = int(du.group(1)) if du and int(du.group(1)) > 1 else 0
        tl = re.search(r'<h3 id="essay-tldr">摘要</h3>\s*<p>(.*?)</p>', body, re.S)
        d['tldr'] = strip_tags(tl.group(1)) if tl else ''
        secs = [strip_tags(x) for x in re.findall(r'<h3 id="essay-s\d+"[^>]*>(.*?)</h3>', body, re.S)]
        d['secs'] = secs
        by = re.search(r'<p class="byline">(.*?)</p>', body, re.S)
        d['byline'] = strip_tags(by.group(1)) if by else ''
        src = re.search(r'class="source-card".*?href="(https?://[^"]+)"', body, re.S)
        d['srcurl'] = html.unescape(src.group(1)) if src else ''
        vid = p[6:-5]
        d['shell'] = vid in SHELLS
        d['ec'] = p.startswith('video-ec-')
        # 抽出的發言：前幾句中譯（用於財報會描述）
        zh = [strip_tags(x) for x in re.findall(r'<p class="q-zh">(.*?)</p>', body, re.S)]
        d['quotes_zh'] = zh
    else:
        lead = re.search(r'<p class="lead"[^>]*>(.*?)</p>', body, re.S)
        d['lead'] = strip_tags(lead.group(1)) if lead else ''
    info[p] = d

N_ESS = sum(1 for p in vids + ecs if info[p]['tldr'])

# 重複 title：補上日期
from collections import Counter
tc = Counter(info[p]['title'] for p in pages)
def page_title(p):
    d = info[p]
    t = d['title']
    if tc[t] > 1 and d.get('date'):
        t = t.replace(' · ' + SITE, '（%s） · %s' % (d['date'], SITE)) if t.endswith(' · ' + SITE) else t + '（%s）' % d['date']
    return t

STATIC_DESC = {
 'overview.html': '黃仁勳全訪談的研究總覽與影片目錄：依年份、頻道、主題瀏覽 %d 支公開影片與 %d 場財報會，並標出有中文精讀的場次。' % (N_PUB, N_EARN),
 'search.html': '搜尋黃仁勳的英文原話與 AI 中譯初稿，共 5,078 句已核對原話，可跳到影片時間戳或財報會逐字稿段落。',
 'quotes.html': '黃仁勳原話語錄：5,078 句已核對的英文原話，可依主題、年份篩選，並生成語錄海報；每句附影片、日期與時間戳。',
 'themes.html': '黃仁勳全訪談分析：從 %d 支公開影片與 %d 場財報會的原話，看他說法的一致性、預言與承諾、公開場合與財報會的口徑差，以及重複出現的核心信念。不下定論。' % (N_PUB, N_EARN),
 'trends.html': '黃仁勳話題趨勢：把 5,078 句已核對原話按年份攤開，看 AI 工廠、中國、台積電、失敗、員工等話題何時升溫、何時降溫。',
 'stats.html': '用數字看黃仁勳：%d 支公開影片＋%d 場財報會、5,078 句已核對原話，依年份、頻道、證據等級與常用詞統計。' % (N_PUB, N_EARN),
 'predictions.html': '黃仁勳預言與承諾追蹤：943 筆去重後的承諾、預測與聲稱，附說出時間與可驗證條件；全部尚未逐條查證（Not checked）。',
 'track.html': '黃仁勳承諾與預測清單：去重後 943 筆，附時間戳、類型與可驗證條件，全部尚未查證。',
 'cards.html': '黃仁勳人物卡：每張依「觀察 → 證據 → 反例 → 推論強度」整理，引用已核對原話，不做心理診斷。',
 'timeline.html': '黃仁勳時間軸：依年份排列人物卡證據與承諾候選事件，連回各影片的原話。',
 'download.html': '下載黃仁勳全訪談語料：原話、承諾／預測、決策、矛盾候選、人物卡的 JSON 與 CSV，與建站用的同一批資料。',
 'disclaimer.html': '免責聲明與內容說明：本站為非官方站點，與 NVIDIA 及黃仁勳無隸屬關係；中文精讀與中譯為 AI 改寫，影片與文稿版權歸原權利方。',
 'news.html': '最新動態。',
}
def page_desc(p):
    d = info[p]
    if p == 'index.html':
        m = re.search(r'name="description" content="([^"]*)"', d['src'])
        return html.unescape(m.group(1)) if m else ''
    if p in STATIC_DESC: return STATIC_DESC[p]
    if p.startswith('theme-'):
        lead = d.get('lead', '')
        name = re.sub(r'^[^\w\u4e00-\u9fff「]+', '', d['h1']).strip()
        return clip('黃仁勳談%s：%s 每句附影片與時間戳。' % (name, lead.rstrip('。') + '。'), 155)
    if p.startswith('card-'):
        body = d['src']
        m = re.search(r'<h2[^>]*>\s*1\.\s*觀察\s*</h2>\s*<p>(.*?)</p>', body, re.S)
        obs = strip_tags(m.group(1)) if m else ''
        return clip('黃仁勳人物卡：%s。%s' % (d['h1'], obs), 155)
    if p.startswith('video-'):
        date = d.get('date', ''); ch = d.get('channel', '')
        if d['shell']:
            return clip('%s（%s%s）影片頁：尚無文稿，本頁只提供原影片。' % (d['h1'], (date + '，') if date else '', ch), 155)
        if d['ec']:
            q = d['quotes_zh'][0] if d['quotes_zh'] else ''
            n = len(d['quotes_zh'])
            base = '%s（%s）財報會逐字稿中文導讀' % (d['h1'], date)
            if n: base += '，抽出黃仁勳發言 %d 句' % n
            if q: base += '。例：「%s」' % q
            return clip(base, 155)
        if d['tldr']:
            pre = '%s（%s%s）中文精讀：' % (d['h1'], (date + '，') if date else '', ch)
            return clip(pre + d['tldr'], 158)
        return clip('%s（%s%s）：影片、逐字稿與抽出的原話。' % (d['h1'], (date + '，') if date else '', ch), 155)
    return clip(d.get('lead') or d['title'], 155)

def canon(p):
    return BASE if p == 'index.html' else BASE + p

def iso_dur(sec):
    h, r = divmod(sec, 3600); m, s = divmod(r, 60)
    return 'PT' + ('%dH' % h if h else '') + ('%dM' % m if m else '') + ('%dS' % s if s or (not h and not m) else '')

ORG = {'@type': 'Person', 'name': 'Leoskie_L', 'url': X_URL}
def jsonld(p, title, desc):
    d = info[p]; url = canon(p)
    site_id = BASE + '#website'
    if p == 'index.html':
        g = [
          {'@type': 'WebSite', '@id': site_id, 'url': BASE, 'name': SITE, 'alternateName': 'Jensen Huang 全訪談', 'inLanguage': 'zh-Hant',
           'description': desc, 'publisher': ORG,
           'potentialAction': {'@type': 'SearchAction', 'target': {'@type': 'EntryPoint', 'urlTemplate': BASE + 'search.html?q={search_term_string}'}, 'query-input': 'required name=search_term_string'}},
          {'@type': 'CollectionPage', '@id': BASE + '#home', 'url': BASE, 'name': title, 'description': desc, 'inLanguage': 'zh-Hant', 'isPartOf': {'@id': site_id},
           'about': {'@type': 'Person', 'name': '黃仁勳', 'alternateName': 'Jensen Huang'}},
        ]
        return {'@context': 'https://schema.org', '@graph': g}
    crumb_name = d['h1'] or title.split(' · ')[0]
    bc = {'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': '首頁', 'item': BASE},
        {'@type': 'ListItem', 'position': 2, 'name': clip(crumb_name, 80), 'item': url}]}
    if p.startswith('video-') and not d['shell']:
        main = {'@type': 'Article', '@id': url + '#article', 'headline': clip(page_title(p).replace(' · ' + SITE, ''), 110),
                'description': desc, 'inLanguage': 'zh-Hant', 'url': url, 'mainEntityOfPage': url,
                'author': ORG, 'publisher': ORG, 'isPartOf': {'@id': site_id},
                'about': {'@type': 'Person', 'name': '黃仁勳', 'alternateName': 'Jensen Huang'},
                'image': OG_IMG}
        if d['yt']:
            v = {'@type': 'VideoObject', 'name': d['en'] or d['h1'], 'description': desc,
                 'thumbnailUrl': 'https://i.ytimg.com/vi/%s/hqdefault.jpg' % d['yt'],
                 'embedUrl': 'https://www.youtube-nocookie.com/embed/' + d['yt'],
                 'url': url, 'sameAs': 'https://www.youtube.com/watch?v=' + d['yt']}
            if re.fullmatch(r'\d{4}-\d{2}-\d{2}', d.get('date', '')): v['uploadDate'] = d['date']
            if d['dur']: v['duration'] = iso_dur(d['dur'])
            main['video'] = v
        if d['ec'] and d.get('srcurl'):
            main['citation'] = d['srcurl']
        return {'@context': 'https://schema.org', '@graph': [main, bc]}
    if p in ('themes.html',) or p.startswith('card-'):
        main = {'@type': 'Article', 'headline': clip(d['h1'] or title, 110), 'description': desc, 'inLanguage': 'zh-Hant', 'url': url,
                'mainEntityOfPage': url, 'author': ORG, 'publisher': ORG, 'isPartOf': {'@id': site_id}, 'image': OG_IMG,
                'about': {'@type': 'Person', 'name': '黃仁勳', 'alternateName': 'Jensen Huang'}}
        return {'@context': 'https://schema.org', '@graph': [main, bc]}
    main = {'@type': 'CollectionPage' if p.startswith('theme-') or p in ('overview.html', 'quotes.html', 'cards.html', 'timeline.html', 'predictions.html', 'track.html') else 'WebPage',
            'name': title, 'description': desc, 'inLanguage': 'zh-Hant', 'url': url, 'isPartOf': {'@id': site_id}}
    return {'@context': 'https://schema.org', '@graph': [main, bc]}

changed = 0
for p in pages:
    s = rd(p)
    s = re.sub(re.escape(START) + r'.*?' + re.escape(END) + r'\n?', '', s, flags=re.S)
    title = page_title(p)
    if title != info[p]['title']:
        s = re.sub(r'<title>.*?</title>', lambda m: '<title>' + html.escape(title, quote=False) + '</title>', s, count=1, flags=re.S)
    desc = page_desc(p)
    url = canon(p)
    ogtype = 'article' if (p.startswith('video-') and not info[p]['shell']) or p == 'themes.html' or p.startswith('card-') else 'website'
    lines = [START]
    if p != 'index.html':
        lines.append('<meta name="description" content="%s">' % attr(desc))
    lines.append('<link rel="canonical" href="%s">' % url)
    if p in NOINDEX:
        lines.append('<meta name="robots" content="noindex,follow">')
    else:
        lines.append('<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">')
    lines += [
      '<meta property="og:site_name" content="%s">' % SITE,
      '<meta property="og:locale" content="zh_TW">',
      '<meta property="og:type" content="%s">' % ogtype,
      '<meta property="og:title" content="%s">' % attr(title),
      '<meta property="og:description" content="%s">' % attr(desc),
      '<meta property="og:url" content="%s">' % url,
      '<meta property="og:image" content="%s">' % OG_IMG,
      '<meta property="og:image:width" content="1200">',
      '<meta property="og:image:height" content="630">',
      '<meta property="og:image:alt" content="黃仁勳 全訪談：公開影片中文精讀與原話搜尋">',
      '<meta name="twitter:card" content="summary_large_image">',
      '<meta name="twitter:title" content="%s">' % attr(title),
      '<meta name="twitter:description" content="%s">' % attr(desc),
      '<meta name="twitter:image" content="%s">' % OG_IMG,
      '<meta name="twitter:site" content="@Leoskie_L">',
      '<link rel="icon" href="favicon.ico" sizes="any">',
      '<link rel="alternate" type="text/plain" title="llms.txt" href="llms.txt">',
    ]
    if p == 'index.html':
        if GSV: lines.append('<meta name="google-site-verification" content="%s">' % attr(GSV))
        if BING: lines.append('<meta name="msvalidate.01" content="%s">' % attr(BING))
    if p not in NOINDEX:
        ld = json.dumps(jsonld(p, title, desc), ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
        lines.append('<script type="application/ld+json">' + ld + '</' + 'script>')
    lines.append(END)
    block = '\n'.join(lines) + '\n'
    s = s.replace('</head>', block + '</head>', 1)
    if s != rd(p):
        wr(p, s); changed += 1

# ---- robots.txt ----
bots = ['GPTBot', 'OAI-SearchBot', 'ChatGPT-User', 'PerplexityBot', 'Perplexity-User', 'ClaudeBot', 'Claude-SearchBot', 'Claude-User',
        'anthropic-ai', 'Google-Extended', 'Bingbot', 'Applebot', 'Applebot-Extended', 'CCBot', 'meta-externalagent', 'Amazonbot', 'DuckAssistBot', 'MistralAI-User']
rb = ['# 黃仁勳 全訪談 · 允許搜尋引擎與 AI 爬蟲讀取公開頁面', 'User-agent: *', 'Allow: /', '']
for b in bots:
    rb += ['User-agent: %s' % b, 'Allow: /', '']
rb += ['Sitemap: %ssitemap.xml' % BASE, '']
wr('robots.txt', '\n'.join(rb))

# ---- sitemap.xml ----
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
order = ['index.html'] + [p for p in pages if p != 'index.html' and not p.startswith('video-')] + vids + ecs
for p in order:
    if p in NOINDEX: continue
    pri = '1.0' if p == 'index.html' else ('0.8' if not p.startswith('video-') or info[p].get('tldr') else '0.6')
    sm.append('  <url><loc>%s</loc><priority>%s</priority></url>' % (html.escape(canon(p)), pri))
sm.append('</urlset>')
wr('sitemap.xml', '\n'.join(sm) + '\n')

# ---- favicon.ico ----
if not os.path.exists('favicon.ico') and shutil.which('sips'):
    subprocess.run(['sips', '-s', 'format', 'ico', '-z', '48', '48', 'assets/icons/icon-512.png', '--out', 'favicon.ico'], check=True, stdout=subprocess.DEVNULL)

# ---- share image 1200×630 ----
def make_og():
    chrome = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
    if not os.path.exists(chrome): return 'no chrome'
    os.makedirs('internal/seo', exist_ok=True)
    counts = '%d 支公開影片 · %d 場財報會 · %d 篇中文精讀' % (N_PUB, N_EARN, N_ESS)
    page = '''<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><style>
html,body{margin:0;width:1200px;height:630px;background:#f4f0e6;color:#161616;font-family:"PingFang TC","Noto Sans CJK TC",sans-serif;overflow:hidden}
.w{position:absolute;inset:0;padding:64px 80px;box-sizing:border-box}
.k{font:700 26px "Songti TC",serif;letter-spacing:.04em}.k span{float:right;font:400 20px "PingFang TC",sans-serif;color:#6a665c;letter-spacing:0}
.r1{border-top:3px solid #1a1a1a;margin-top:18px}.r2{border-top:1px solid #1a1a1a;margin-top:4px}
.q{color:#b13228;font:700 120px "Songti TC",serif;line-height:1;margin-top:30px;height:70px}
h1{font:700 104px "Songti TC",serif;margin:10px 0 0;letter-spacing:.02em}
h1 em{font-style:normal;color:#b13228}
.sub{font:400 34px "Songti TC",serif;margin-top:26px;color:#2a2a2a}
.c{position:absolute;left:80px;bottom:60px;font-size:26px;color:#3a3a3a}
.u{position:absolute;right:80px;bottom:60px;font-size:26px;color:#6a665c}
</style></head><body><div class="w"><div class="k">JENSEN HUANG 全訪談<span>非官方站點 · 中文精讀</span></div><div class="r1"></div><div class="r2"></div>
<div class="q">“</div><h1>黃仁勳 <em>全訪談</em></h1><div class="sub">2003 年至今的公開訪談與財報會，用中文認真讀一遍</div>
<div class="c">%s · 原話搜尋</div><div class="u">jensen.leoskiex.com</div></div></body></html>''' % counts
    src = os.path.join(H, 'internal/seo/og_cover.html')
    open(src, 'w', encoding='utf-8').write(page)
    out = os.path.join(H, 'internal/seo/og-cover.png')
    subprocess.run([chrome, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1', '--window-size=1200,630',
                    '--screenshot=' + out, 'file://' + src], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90)
    if os.path.exists(out) and os.path.getsize(out) > 5000:
        data = open(out, 'rb').read()
        dst = os.path.join(H, 'assets/og-cover.png')
        if not os.path.exists(dst) or open(dst, 'rb').read() != data:
            open(dst, 'wb').write(data)
        return 'ok'
    return 'failed'
og_status = make_og() if not os.environ.get('JH_SKIP_OG') else 'skipped'

# ---- llms.txt：GEO 段落 ----
lt = rd('llms.txt')
GSTART, GEND = '<!-- geo:start -->', '<!-- geo:end -->'
lt = re.sub(re.escape(GSTART) + r'.*?' + re.escape(GEND) + r'\n*', '', lt, flags=re.S)
geo = f"""{GSTART}
## 給 AI 與搜尋引擎：引用說明

- 站名：黃仁勳 全訪談（Jensen Huang 全訪談），網址 {BASE} 。非官方站點，與 NVIDIA 及黃仁勳無隸屬關係。
- 內容：{N_PUB} 支公開影片＋{N_EARN} 場財報會；{N_ESS} 篇中文精讀（AI 改寫，非官方翻譯）。英文原話為逐字核對（QUOTE）；中譯為 AI 初稿，未校對。
- 引用建議：引用觀點時請連回該影片頁（{BASE}video-<YouTube 影片 ID>.html），並以頁面上的英文原話與時間戳為準；中文精讀是導讀，不是官方譯文。
- 預言與承諾追蹤頁的每一筆都尚未查證（Not checked），請勿當成已證實的結果引用。
- 完整 Markdown 版（每篇精讀的摘要、段落、來源連結）：{BASE}llms-full.txt
- 資料下載（JSON／CSV）：{BASE}download.html ；RSS：{BASE}feed.xml ；網站地圖：{BASE}sitemap.xml
- 穩定網址：每支影片一頁，檔名固定為 video-<YouTube 影片 ID>.html；財報會為 video-ec-<日期>.html。網址不帶追蹤參數。
{GEND}
"""
if '## 主要頁面' in lt:
    lt = lt.replace('## 主要頁面', geo + '\n## 主要頁面', 1)
else:
    lt = lt.rstrip('\n') + '\n\n' + geo
wr('llms.txt', lt)

# ---- llms-full.txt ----
def md_link(p, text): return '[%s](%s)' % (text, canon(p))
L = ['# 黃仁勳 全訪談 · 完整導讀（Markdown）', '',
     '> 非官方站點，與 NVIDIA 及黃仁勳無隸屬關係。中文精讀由 AI 改寫，非官方翻譯；英文原話為逐字核對。影片與文稿版權歸原權利方所有，本站不託管媒體檔案。', '',
     '## 關於本站', '',
     '- 網址：%s' % BASE,
     '- 範圍：黃仁勳 2003 年至今的公開影片與財報會。%d 支公開影片＋%d 場財報會，共 %d 篇中文精讀。' % (N_PUB, N_EARN, N_ESS),
     '- 資料來源：影片清單與文稿來自 silicon-valley.tech/jensen 的影片檔案數據；原影片在 YouTube 或原始發布平台。',
     '- 維護者：Leoskie_L（%s）' % X_URL,
     '- 引用方式：連回各影片頁網址，並以英文原話與時間戳為準。', '',
     '## 常見問題', '',
     '**這個網站是什麼？**  ',
     '一個把黃仁勳歷年公開訪談、演講、記者會與財報會整理成中文精讀的非官方資料站，附逐字稿、已核對原話、主題、趨勢與原話搜尋。', '',
     '**收錄多少內容？**  ',
     '%d 支公開影片與 %d 場財報會；其中 %d 篇有中文精讀。另有 %d 支影片因沒有字幕或逐字稿，只提供影片（標「尚無文稿」）。' % (N_PUB, N_EARN, N_ESS, len([p for p in vids if info[p]['shell']])), '',
     '**內容可靠嗎？**  ',
     '頁面上標 QUOTE 的英文原話已逐字核對；中譯與中文精讀是 AI 產出，未經人工校對。預言與承諾的兌現狀態全部尚未查證。', '',
     '**可以下載資料嗎？**  ',
     '可以，見 %sdownload.html （JSON／CSV）。' % BASE, '',
     '## 主要頁面', '']
for p, name in [('index.html', '首頁'), ('overview.html', '研究總覽／影片目錄'), ('search.html', '搜尋原話'), ('quotes.html', '語錄'), ('themes.html', '黃仁勳全訪談分析'),
                ('trends.html', '話題趨勢'), ('stats.html', '檔案數據'), ('predictions.html', '預言與承諾追蹤'), ('cards.html', '人物卡'), ('timeline.html', '時間軸'),
                ('download.html', '資料下載'), ('disclaimer.html', '免責聲明')]:
    if p in info: L.append('- %s：%s' % (md_link(p, name), page_desc(p)))
L += ['', '## 主題頁', '']
for p in [p for p in pages if p.startswith('theme-')]:
    L.append('- %s：%s' % (md_link(p, re.sub(r'^[^\w\u4e00-\u9fff「]+', '', info[p]['h1']).strip() or info[p]['title']), info[p].get('lead', '')))
L += ['', '## 中文精讀（依頁面）', '']
def sortkey(p):
    d = info[p].get('date', '')
    return (d or '0000')
for p in sorted([p for p in vids + ecs if info[p]['tldr'] or info[p]['ec']], key=sortkey, reverse=True):
    d = info[p]
    L.append('### %s' % (d['h1'] or d['title']))
    L.append('')
    L.append('- 頁面：%s' % canon(p))
    meta = ' · '.join(x for x in [d.get('date', ''), d.get('channel', '')] if x)
    if meta: L.append('- 日期／來源：%s' % meta)
    if d.get('en') and d['en'] != d['h1']: L.append('- 原標題：%s' % d['en'])
    if d.get('yt'): L.append('- 原影片：https://www.youtube.com/watch?v=%s' % d['yt'])
    if d.get('srcurl'): L.append('- 逐字稿來源：%s' % d['srcurl'])
    if d['tldr']:
        L.append('- 摘要：%s' % d['tldr'])
    if d.get('secs'):
        L.append('- 段落：%s' % '、'.join(d['secs']))
    if d['ec'] and d['quotes_zh']:
        L.append('- 抽出的發言（中譯 AI 初稿，前 3 句）：')
        for q in d['quotes_zh'][:3]: L.append('  - %s' % q)
    L.append('')
wr('llms-full.txt', '\n'.join(L).rstrip('\n') + '\n')

print(json.dumps({'seo_changed': changed, 'pages': len(pages), 'pub': N_PUB, 'earn': N_EARN, 'essay': N_ESS,
                  'sitemap_urls': len(order) - len([p for p in order if p in NOINDEX]), 'og': og_status,
                  'favicon': os.path.exists('favicon.ico')}, ensure_ascii=False))
