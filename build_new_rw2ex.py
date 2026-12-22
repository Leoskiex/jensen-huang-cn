#!/usr/bin/env python3
"""2026-12-23：補 No Priors 黃仁勳專訪 RW2ExRs1U3o（2026-12-22，39:16）。
資料：internal/new-261223/（逐字稿 txt、精讀 JSON、段落小標 JSON、精讀 md）。
產生 video-RW2ExRs1U3o.html（版型照 missing11 有精讀頁：中文精讀＋英文字幕逐字稿，尚未抽取原話），
並在 internal/home-src-index.html 補首頁卡片、在 assets/essay-headings.json 補小標。可重複執行。"""
import os, re, html, json, sys
H = sys.argv[1] if len(sys.argv) > 1 else os.getcwd()
D = os.path.join(H, 'internal', 'new-261223')
e = html.escape
VID = 'RW2ExRs1U3o'
T = 'A Conversation with Jensen Huang: Rebuilding Trust Through Action'
CH = 'No Priors: AI, Machine Learning, Tech, & Startups'
DATE = '2026-12-22'; SEC = 39 * 60 + 16; KIND = '訪談／對談'
ES = json.load(open(os.path.join(D, 'jensen-essay-RW2ExRs1U3o.json'), encoding='utf-8'))
HS = json.load(open(os.path.join(D, 'jensen-essay-headings-RW2ExRs1U3o.json'), encoding='utf-8'))[VID]
ZH = ES['title_zh']

def fmt(s):
    h, r = divmod(int(s), 3600); m, s2 = divmod(r, 60)
    return f"{h}:{m:02d}:{s2:02d}" if h else f"{m}:{s2:02d}"

def chunks():
    lines = []
    for l in open(os.path.join(D, '2026-12-22-a-conversation-with-jensen-huang-rebuilding-trust-thro-RW2ExRs1U3o.txt'), encoding='utf-8'):
        m = re.match(r'\[(\d\d):(\d\d):(\d\d)\]\s*(.*)', l.rstrip('\n'))
        if m and m.group(4).strip():
            lines.append((int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3)), m.group(4).strip()))
    out = []; buf = []; start = None; last = None
    for ts, t in lines:
        if start is None: start = ts
        buf.append(t); last = ts
        if ts - start >= 45 or len(' '.join(buf).split()) > 130:
            out.append((start, last, ' '.join(buf))); buf = []; start = None
    if buf: out.append((start, last, ' '.join(buf)))
    return [(s, (out[i + 1][0] if i + 1 < len(out) else en), txt) for i, (s, en, txt) in enumerate(out)]

# headings 存檔（與既有 279 支同一格式）
hp = os.path.join(H, 'assets', 'essay-headings.json')
HD = json.load(open(hp, encoding='utf-8'))
if HD.get(VID) != HS:
    HD[VID] = HS
    open(hp, 'w', encoding='utf-8').write(json.dumps(HD, ensure_ascii=False, indent=2) + '\n')

TPL = open(os.path.join(H, 'video-I4B37S1dyQQ.html'), encoding='utf-8').read()
HEAD = TPL[:TPL.find('<main')]
TAIL = TPL[TPL.find('</main>'):]
head = re.sub(r'<title>.*?</title>', f'<title>{e(ZH)} · 黃仁勳 全訪談</title>', HEAD, count=1)
head = re.sub(r'data-page-cite="[^"]*"', f'data-page-cite="{e(T)} · {DATE} · 黃仁勳 全訪談"', head, count=1)

plist = [p for p in ES['essay'].split('\n') if p.strip()]
hmap = {int(h['start_para']): h['title'] for h in HS}
assert all(1 <= k <= len(plist) for k in hmap), 'heading start_para out of range'
bits = []
for i, para in enumerate(plist, 1):
    if i in hmap: bits.append(f'<h3 id="essay-s{i}" class="essay-h">{e(hmap[i])}</h3>')
    bits.append(f'<p>{e(para)}</p>')
toc = ''.join(f'<li><a href="#essay-s{int(h["start_para"])}">{e(h["title"])}</a></li>' for h in HS)
opts = ''.join(f'<option value="#essay-s{int(h["start_para"])}">{e(h["title"])}</option>' for h in HS)
ch_ = chunks()
tr = ''.join(
    f'<div class="p is-auto" id="p-{i}" data-t0="{s}" data-t1="{en}"><p class="speaker"><a class="ts-link" href="?t={s}" data-t="{s}">{fmt(s)}</a> <b>未標講者</b></p><p>{e(txt)}</p></div>'
    for i, (s, en, txt) in enumerate(ch_))
srcline = (f'<p class="notes">逐字稿來源：YouTube 英文字幕（上傳字幕，非自動字幕），原文照錄。影片：<a href="https://www.youtube.com/watch?v={VID}" rel="noopener">YouTube</a>。'
           '影片版權歸原權利方所有，本站不託管媒體檔案。</p>')
main = f'''<main class="wrap"><p class="crumbs"><a href="index.html">影片庫</a> › {DATE[:4]} › {e(T)}</p>
<header class="ep-head"><p class="kicker">{e(CH)} · {DATE}</p><h1 class="ep-zh">{e(ZH)}</h1><p class="ep-en" lang="en"><i>{e(T)}</i></p>
<p class="byline"><span>{DATE} · {fmt(SEC)} · {KIND} · {e(CH)}</span></p>
<div class="quality"><span class="chip">有中文精讀</span><span class="chip">YouTube 英文字幕</span><span class="chip">尚未抽取原話</span></div></header>
<div class="player-wrap" id="player" data-duration="{SEC}" data-yt="{VID}"><iframe id="yt" src="https://www.youtube-nocookie.com/embed/{VID}?enablejsapi=1&rel=0&modestbranding=1" title="{e(T)}" allow="accelerometer;autoplay;clipboard-write;encrypted-media;gyroscope;picture-in-picture;fullscreen" allowfullscreen loading="lazy"></iframe></div><p class="player-links"><a href="https://www.youtube.com/watch?v={VID}" rel="noopener">在 YouTube 觀看</a> · 點逐字稿裡的時間戳，上方影片會跳到該秒。</p>
<nav class="ep-jump"><a href="#essay">中文精讀</a><a href="#transcript">英文字幕逐字稿</a></nav>
<section class="essay-section" id="essay"><h2>中文精讀</h2><p class="notes">中文精讀由 AI 依 YouTube 英文字幕改寫，非官方翻譯；字幕沒有講者標記，誰說的依上下文判斷。精讀就在這支影片下面。</p><h3 class="essay-sub">{e(ZH)}</h3><section class="rw2-cards" id="quote-cards" aria-labelledby="rw2-cards-h"><div class="rw2-cards-head"><h3 id="rw2-cards-h">重點原話卡片（4 張）</h3><p>點任一張可開啟原圖。</p></div><div class="rw2-cards-grid"><a class="rw2-card" href="assets/rw2ex-card-01.jpg" target="_blank" rel="noopener"><img src="assets/rw2ex-card-01.jpg" width="1512" height="2688" loading="lazy" decoding="async" alt="01/04 商業模式變革：把出口管制變成商業模式，有疑慮的客戶不賣、改租"></a><a class="rw2-card" href="assets/rw2ex-card-02.jpg" target="_blank" rel="noopener"><img src="assets/rw2ex-card-02.jpg" width="1512" height="2688" loading="lazy" decoding="async" alt="02/04 接班機制與管理：不設單一繼承人，改設臨時營運團隊與分散式管理"></a><a class="rw2-card" href="assets/rw2ex-card-03.jpg" target="_blank" rel="noopener"><img src="assets/rw2ex-card-03.jpg" width="1512" height="2688" loading="lazy" decoding="async" alt="03/04 資安防禦策略：資安防守要靠免費開源模型海，建立不對稱優勢"></a><a class="rw2-card" href="assets/rw2ex-card-04.jpg" target="_blank" rel="noopener"><img src="assets/rw2ex-card-04.jpg" width="1512" height="2688" loading="lazy" decoding="async" alt="04/04 個人回歸與創新：直球承認私事，100% 回歸，創新全面加速"></a></div></section><div class="essay-layout"><nav class="essay-toc" aria-label="本篇段落"><p class="toc-label">本篇段落</p><ol><li><a href="#essay-tldr">摘要</a></li>{toc}</ol><label class="toc-jump"><span>本篇段落</span><select id="essay-toc-sel" aria-label="本篇段落"><option value="#essay-tldr">摘要</option>{opts}</select></label></nav><article class="essay-body"><h3 id="essay-tldr">摘要</h3><p>{e(ES['tldr'])}</p>{''.join(bits)}</article></div></section>
<section class="more-section" id="more"><div class="tabs" role="tablist" id="transcript"><button type="button" role="tab" data-tab="transcript" aria-selected="true">英文字幕逐字稿</button></div><p class="tab-disclaimer">下面是 YouTube 的英文字幕（上傳字幕，原文照錄，未校正），字幕沒有標示講者。這支影片尚未抽取已核對原話。</p><div class="tab-panel" id="tab-transcript" role="tabpanel">{tr}</div>{srcline}</section>
'''
open(os.path.join(H, f'video-{VID}.html'), 'w', encoding='utf-8').write(head + main + TAIL)

# 首頁卡片來源
SRC = os.path.join(H, 'internal', 'home-src-index.html')
s = open(SRC, encoding='utf-8').read()
q = ' '.join([T, CH, ZH]).lower()
card = (f'<a class="vcard" href="video-{VID}.html" data-year="{DATE[:4]}" data-type="{KIND}" data-essay="yes" data-q="{e(q)}">'
        f'<div class="thumb"><img loading="lazy" alt="" src="https://i.ytimg.com/vi/{VID}/mqdefault.jpg" onerror="this.remove()"><span class="play">▶</span></div>'
        f'<div class="vc-body"><h3 class="vc-title">{e(T)}</h3><p class="vc-meta">{DATE} · {fmt(SEC)} · <span class="vc-type">{KIND}</span> · {e(CH)}</p>'
        f'<p class="vc-tags"><span class=chip-ess>有精讀</span></p></div></a>')
added = 0
old = re.search(r'<a class="vcard" href="video-' + VID + r'\.html".*?</a>', s, re.S)
if old:
    if old.group(0) != card: s = s[:old.start()] + card + s[old.end():]
else:
    cards = list(re.finditer(r'<a class="vcard".*?</a>', s, re.S))
    pos = None
    for m in cards:
        dm = re.search(r'<p class="vc-meta">([^<·]*)', m.group(0))
        dd = dm.group(1).strip() if dm else ''
        if dd and dd < DATE: pos = m.start(); break
    if pos is None: pos = cards[-1].end()
    s = s[:pos] + card + s[pos:]
    added = 1
open(SRC, 'w', encoding='utf-8').write(s)
print(json.dumps(dict(video=VID, paras=len(plist), headings=len(HS), transcript_chunks=len(ch_), card_added=added, headings_total=len(HD)), ensure_ascii=False))

# 2026-12-23：專屬分享封面（4 張重點原話卡片合成 1200×630）＋頁面卡片區塊樣式。重建後仍保留。
_vp = os.path.join(H, f'video-{VID}.html')
_pg = open(_vp, encoding='utf-8').read()
_OG = 'https://jensen.leoskiex.com/assets/og-RW2ExRs1U3o.jpg'
_pg = re.sub(r'<meta property="og:image" content="[^"]*">', f'<meta property="og:image" content="{_OG}">', _pg, count=1)
_pg = re.sub(r'<meta name="twitter:image" content="[^"]*">', f'<meta name="twitter:image" content="{_OG}">', _pg, count=1)
_pg = re.sub(r'<meta property="og:image:alt" content="[^"]*">', '<meta property="og:image:alt" content="No Priors 黃仁勳專訪：四張重點原話卡片">', _pg, count=1)
if 'og:image:width' not in _pg:
    _pg = _pg.replace(f'<meta property="og:image" content="{_OG}">', f'<meta property="og:image" content="{_OG}">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">', 1)
if 'twitter:card' not in _pg:
    _pg = _pg.replace('</head>', '<meta name="twitter:card" content="summary_large_image">\n</head>', 1)
_pg = re.sub(r'<meta name="twitter:card" content="[^"]*">', '<meta name="twitter:card" content="summary_large_image">', _pg, count=1)
_STYLE = '<style id="rw2-cards-css">\n.rw2-cards{margin:14px 0 18px;padding:16px;border:1px solid var(--line);border-radius:12px;background:#141614}\n.rw2-cards-head{display:flex;align-items:baseline;justify-content:space-between;gap:12px;flex-wrap:wrap;margin:0 0 12px}\n.rw2-cards-head h3{font-family:var(--serif);font-size:18px;font-weight:600;margin:0;color:#eceee8}\n.rw2-cards-head p{margin:0;font-size:12px;color:#a3a89e}\n.rw2-cards-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}\n.rw2-card{display:block;border-radius:10px;overflow:hidden;border:1px solid #343833;background:#121212;transition:transform .15s,border-color .15s}\n.rw2-card:hover{transform:translateY(-2px);border-color:#9fbf4a}\n.rw2-card:focus-visible{outline:2px solid #9fbf4a;outline-offset:2px}\n.rw2-card{min-width:0}\n.rw2-card img{display:block;width:100%;max-width:100%;height:auto}\nhtml[data-theme="dark"] .rw2-cards{border-color:#2e2b25}\n@media (max-width:860px){.rw2-cards-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.rw2-cards{padding:12px}}\n@media (max-width:420px){.rw2-cards-grid{gap:8px}}\n</style>\n'
if 'id="rw2-cards-css"' not in _pg:
    _pg = _pg.replace('</head>', _STYLE + '</head>', 1)
open(_vp, 'w', encoding='utf-8').write(_pg)
