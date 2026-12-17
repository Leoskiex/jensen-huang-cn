#!/usr/bin/env python3
"""2026-12-17：補 11 支原站 silicon-valley.tech/jensen 有、本站缺的影片。
- 產生 video-<id>.html：標題、日期、頻道、片長、類型、原站連結；目前都沒有可用逐字稿，精讀／逐字稿／原話標「待補」。
- 在 internal/home-src-index.html（首頁卡片來源）補卡片，首頁格狀列表、統計與篩選會跟著更新。
資料：silicon-valley.tech/jensen 影片清單（標題、頻道、日期、片長、類型）＋本站先前整理的中文標題（6 支）；其餘 5 支中文標題為本站翻譯。
可重複執行。放在 build_landing.py 之前跑。"""
import os, re, html
H = os.path.dirname(os.path.abspath(__file__))
e = html.escape
# id, 英文標題, 中文標題, 頻道, 日期, 秒, 原站類型
MISSING = [
 ("r5yzK63EIBc", "Watch: Nvidia CEO Jensen Huang's Full Senate Hearing | WSJ", "黃仁勳參議院聽證會全程", "WSJ News", "2026-12-03", 10800, "conference"),
 ("KsW3rJLm0lU", "FULL PANEL: Elon Musk and Nvidia's Huang on AI Safety, Super Intelligence & America’s AI Future|AI1N", "馬斯克與黃仁勳談 AI 安全、超級智慧與美國 AI 未來（全場座談）", "DRM News", "2026-10", 1561, "conference"),
 ("8lPSQOxKY-w", "LIVE: Nvidia CEO Jensen Huang Unveils Major AI Vision At GTC Conference Berlin | DWs News | AI14", "GTC 柏林：他公布的 AI 大願景", "DWS News", "2026-10", 4281, "presentation"),
 ("I4B37S1dyQQ", "Jensen Huang: The Mindset That Built NVIDIA", "打造 NVIDIA 的心態", "Y Combinator", "2026-07", 2939, "interview"),
 ("Z_5PKPgUQmg", "LIVE: Nvidia CEO Jensen Huang Keynote at AI Conference 2026 | AI1E", "AI Conference 2026 主題演講", "DWS News", "2026", 11406, "presentation"),
 ("SjcTad1tjuU", "NVIDIA Press Conference at CES 2026 with Founder and CEO Jensen Huang", "CES 2026 記者會：創辦人暨 CEO 黃仁勳", "G Steege", "2026", 755, "presentation"),
 ("So7TNRhIYJ8", "What’s Jensen been cooking?", "Jensen 最近在忙什麼？", "NVIDIA", "2020", 28, "presentation"),
 ("QuGGuq1FaMc", "Elon Musk interview with NVIDIA CEO Jen Hsun Huang at GTC 2015", "馬斯克在 GTC 2015 專訪黃仁勳", "hnmk guyh", "2015", 2245, "presentation"),
 ("4b-VCQHTRi0", "NVIDIA GTC 2014 Jen-Hsun Huang Keynote: Pascal GPU, GeForce GTX Titan Z, Tech Demos and More", "GTC 2014 主題演講：Pascal GPU、GTX Titan Z 與技術展示", "HotHardware", "2014", 687, "presentation"),
 ("CImyvdWztos", "Jen-Hsun Huang on Nvidia’s Rise and the Power of Graphics Processing | Charlie Rose Rewind", "Charlie Rose 專訪：NVIDIA 的崛起與 GPU 的力量", "Charlie Rose", "2009", 2295, "interview"),
 ("g28jKBvhN9k", "Jensen Huang in 2009: The Charlie Rose Interview Before AI Changed the World", "2009 年的黃仁勳：AI 改變世界之前的 Charlie Rose 專訪", "Charlie Rose", "2009", 2431, "interview"),
]
NOTE = {"8lPSQOxKY-w": "先前下載到的字幕與標題不符（內容是汽車／駕駛安全對話），視為壞稿，因此沒有採用。"}
KIND = {"interview": "訪談／對談", "presentation": "演講／發表", "conference": "演講／發表"}

def dur(s):
    h, r = divmod(s, 3600); m, s2 = divmod(r, 60)
    return f"{h}:{m:02d}:{s2:02d}" if h else f"{m}:{s2:02d}"

TPL = open(os.path.join(H, 'video-3hptKYix4X8.html'), encoding='utf-8').read()
HEAD = TPL[:TPL.find('<main')]
TAIL = TPL[TPL.find('</main>'):]
NAV = re.search(r'<nav class="lh-nav".*?</nav>', HEAD, re.S).group(0)

def page(v):
    vid, t, zh, ch, d, sec, k = v
    yr = d[:4]
    src = f"https://silicon-valley.tech/jensen/#v-yt-{vid}"
    note = NOTE.get(vid, "原站與本站目前都沒有這支影片的可用逐字稿。")
    head = re.sub(r'<title>.*?</title>', f'<title>{e(zh)} · 黃仁勳 全訪談</title>', HEAD, count=1)
    head = re.sub(r'data-page-cite="[^"]*"', f'data-page-cite="{e(t)} · {e(d)} · 黃仁勳 全訪談"', head, count=1)
    main = f'''<main class="wrap"><p class="crumbs"><a href="index.html">影片庫</a> › {e(yr)} › {e(t)}</p>
<header class="ep-head"><p class="kicker">{e(ch)} · {e(d)}</p><h1 class="ep-zh">{e(zh)}</h1><p class="ep-en" lang="en"><i>{e(t)}</i></p>
<p class="byline"><span>{e(d)} · {dur(sec)} · {e(KIND[k])} · {e(ch)}</span></p>
<div class="quality"><span class="chip">逐字稿待補</span><span class="chip">中文精讀待補</span></div></header>
<div class="player-wrap" id="player" data-duration="{sec}" data-yt="{vid}"><iframe id="yt" src="https://www.youtube-nocookie.com/embed/{vid}?enablejsapi=1&rel=0&modestbranding=1" title="{e(t)}" allow="accelerometer;autoplay;clipboard-write;encrypted-media;gyroscope;picture-in-picture;fullscreen" allowfullscreen loading="lazy"></iframe></div><p class="player-links"><a href="https://www.youtube.com/watch?v={vid}" rel="noopener">在 YouTube 觀看</a></p>
<section class="essay-section" id="essay"><h2>中文精讀</h2><p class="notes-box"><b>待補</b>：這支影片是原站 <a href="{src}" target="_blank" rel="noopener">silicon-valley.tech/jensen</a> 收錄、本站先前缺少的影片。{note}取得逐字稿後再補中文精讀、逐字稿與原話；在那之前本頁只列原站資料，不寫內容摘要。</p></section>
<section class="more-section" id="more"><h2>逐字稿與抽出的發言</h2><p class="notes">待補。</p>
<p class="notes">資料來源：<a href="{src}" target="_blank" rel="noopener">silicon-valley.tech/jensen</a>（標題、頻道、日期、片長）。影片版權歸原權利方所有，本站不託管媒體檔案。</p></section>
'''
    return head + main + TAIL

def card(v):
    vid, t, zh, ch, d, sec, k = v
    q = ' '.join([t, ch, zh]).lower()
    return (f'<a class="vcard" href="video-{vid}.html" data-year="{d[:4]}" data-type="{KIND[k]}" data-essay="no" data-q="{e(q)}">'
            f'<div class="thumb"><img loading="lazy" alt="" src="https://i.ytimg.com/vi/{vid}/mqdefault.jpg" onerror="this.remove()"><span class="play">▶</span></div>'
            f'<div class="vc-body"><h3 class="vc-title">{e(t)}</h3><p class="vc-meta">{e(d)} · {dur(sec)} · <span class="vc-type">{KIND[k]}</span> · {e(ch)}</p>'
            f'<p class="vc-tags"><span class=chip-q>精讀待補</span></p></div></a>')

for v in MISSING:
    open(os.path.join(H, f'video-{v[0]}.html'), 'w', encoding='utf-8').write(page(v))

SRC = os.path.join(H, 'internal', 'home-src-index.html')
s = open(SRC, encoding='utf-8').read()
added = 0
for v in MISSING:
    if f'href="video-{v[0]}.html"' in s: continue
    # 依日期新到舊插入：放在第一張日期小於等於它的卡片前面；沒有就放最後
    cards = list(re.finditer(r'<a class="vcard".*?</a>', s, re.S))
    pos = None
    for m in cards:
        dm = re.search(r'<p class="vc-meta">([^<·]*)', m.group(0))
        dd = dm.group(1).strip() if dm else ''
        if dd and dd < v[4]: pos = m.start(); break
    if pos is None: pos = cards[-1].end()
    s = s[:pos] + card(v) + s[pos:]
    added += 1
open(SRC, 'w', encoding='utf-8').write(s)
print('missing pages', len(MISSING), 'cards added', added, 'cards total', len(re.findall(r'<a class="vcard"', s)))
