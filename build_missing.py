#!/usr/bin/env python3
"""2026-12-17：補 11 支原站 silicon-valley.tech/jensen 有、本站缺的影片（Leo 定案：11 支全部都加，有影片就好）。
- 每支都有 video-<id>.html：嵌入影片、標題、年份，註明來源是原站。
- 抓得到可用英文字幕的 4 支（YouTube 自動字幕 en-orig）：附中文精讀（AI 改寫）＋英文字幕逐字稿。
- 其餘 7 支：空殼頁，只放影片，標「尚無文稿」。
  （4b-VCQHTRi0 的自動字幕只有音樂；8lPSQOxKY-w 的自動字幕內容與標題不符，兩者都視為沒有可用文稿。）
- 在 internal/home-src-index.html 補卡片：空殼 data-essay="no"，有精讀 data-essay="yes"。
字幕與精讀資料放 internal/missing11/。可重複執行。由 build_landing.py 在讀首頁卡片來源之前呼叫。"""
import os, re, html, json
H = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(H, 'internal', 'missing11')
e = html.escape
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
SHELL_NOTE = {
 "8lPSQOxKY-w": "YouTube 上這支影片的自動字幕內容與標題不符（是汽車／駕駛安全的對話），不能當作這場演講的文稿。",
 "4b-VCQHTRi0": "YouTube 上這支影片的自動字幕只有音樂與零星字詞，沒有可用的內容。",
}
KIND = {"interview": "訪談／對談", "presentation": "演講／發表", "conference": "演講／發表"}
ESSAYS = json.load(open(os.path.join(D, 'essays.json'), encoding='utf-8')) if os.path.exists(os.path.join(D, 'essays.json')) else {}

def dur(s):
    h, r = divmod(s, 3600); m, s2 = divmod(r, 60)
    return f"{h}:{m:02d}:{s2:02d}" if h else f"{m}:{s2:02d}"

def fmt(s):
    h, r = divmod(int(s), 3600); m, s2 = divmod(r, 60)
    return f"{h}:{m:02d}:{s2:02d}" if h else f"{m}:{s2:02d}"

def chunks(vid):
    p = os.path.join(D, f'{vid}.en-orig.json3')
    if not os.path.exists(p): return []
    d = json.load(open(p, encoding='utf-8'))
    out = []; buf = []; start = None; end = None
    for ev in d.get('events', []):
        if 'segs' not in ev: continue
        t = ''.join(s.get('utf8', '') for s in ev['segs']).replace('\n', ' ').strip()
        if not t: continue
        ts = ev.get('tStartMs', 0) // 1000
        if start is None: start = ts
        buf.append(t); end = ts
        if ts - start >= 45 or len(' '.join(buf).split()) > 130:
            out.append((start, end, ' '.join(buf))); buf = []; start = None
    if buf: out.append((start, end, ' '.join(buf)))
    return out

TPL = open(os.path.join(H, 'video-3hptKYix4X8.html'), encoding='utf-8').read()
HEAD = TPL[:TPL.find('<main')]
TAIL = TPL[TPL.find('</main>'):]

def player(vid, t):
    return (f'<div class="player-wrap" id="player" data-duration="0" data-yt="{vid}"><iframe id="yt" src="https://www.youtube-nocookie.com/embed/{vid}?enablejsapi=1&rel=0&modestbranding=1" title="{e(t)}" allow="accelerometer;autoplay;clipboard-write;encrypted-media;gyroscope;picture-in-picture;fullscreen" allowfullscreen loading="lazy"></iframe></div>')

def page(v):
    vid, t, zh, ch, d, sec, k = v
    yr = d[:4]
    src = f"https://silicon-valley.tech/jensen/#v-yt-{vid}"
    srcline = f'<p class="notes">資料來源：<a href="{src}" target="_blank" rel="noopener">silicon-valley.tech/jensen</a>（原站影片清單：標題、頻道、日期、片長）。影片版權歸原權利方所有，本站不託管媒體檔案。</p>'
    es = ESSAYS.get(vid)
    ch_ = chunks(vid) if es else []
    full = bool(es and ch_)
    head = re.sub(r'<title>.*?</title>', f'<title>{e(zh)} · 黃仁勳 全訪談</title>', HEAD, count=1)
    head = re.sub(r'data-page-cite="[^"]*"', f'data-page-cite="{e(t)} · {e(d)} · 黃仁勳 全訪談"', head, count=1)
    pl = player(vid, t).replace('data-duration="0"', f'data-duration="{sec}"')
    top = f'''<main class="wrap"><p class="crumbs"><a href="index.html">影片庫</a> › {e(yr)} › {e(t)}</p>
<header class="ep-head"><p class="kicker">{e(ch)} · {e(d)}</p><h1 class="ep-zh">{e(zh)}</h1><p class="ep-en" lang="en"><i>{e(t)}</i></p>
<p class="byline"><span>{e(d)} · {dur(sec)} · {e(KIND[k])} · {e(ch)}</span></p>
'''
    if not full:
        note = SHELL_NOTE.get(vid, "YouTube 上這支影片沒有字幕，原站也沒有提供逐字稿。")
        main = top + '<div class="quality"><span class="chip">尚無文稿</span></div></header>\n' + pl + \
            f'<p class="player-links"><a href="https://www.youtube.com/watch?v={vid}" rel="noopener">在 YouTube 觀看</a></p>\n' + \
            f'<section class="essay-section" id="essay"><h2>中文精讀</h2><p class="notes-box"><b>尚無文稿</b>：這支影片收錄自原站 <a href="{src}" target="_blank" rel="noopener">silicon-valley.tech/jensen</a>。{note}本頁只提供影片。</p></section>\n' + \
            f'<section class="more-section" id="more">{srcline}</section>\n'
        return head + main + TAIL
    secs = es['sections']
    toc = ''.join(f'<li><a href="#essay-s{i+1}">{e(h)}</a></li>' for i, (h, _) in enumerate(secs))
    opts = ''.join(f'<option value="#essay-s{i+1}">{e(h)}</option>' for i, (h, _) in enumerate(secs))
    body = f'<h3 id="essay-tldr">摘要</h3><p>{e(es["tldr"])}</p>' + ''.join(f'<h3 id="essay-s{i+1}" class="essay-h">{e(h)}</h3><p>{e(p)}</p>' for i, (h, p) in enumerate(secs))
    tr = ''.join(
        f'<div class="p is-auto" id="p-{i}" data-t0="{s}" data-t1="{en}"><p class="speaker"><a class="ts-link" href="?t={s}" data-t="{s}">{fmt(s)}</a> <b>未標講者</b></p><p>{e(txt)}</p></div>'
        for i, (s, en, txt) in enumerate(ch_))
    main = top + '<div class="quality"><span class="chip">有中文精讀</span><span class="chip">YouTube 自動字幕</span></div></header>\n' + pl + \
        f'<p class="player-links"><a href="https://www.youtube.com/watch?v={vid}" rel="noopener">在 YouTube 觀看</a> · 點逐字稿裡的時間戳，上方影片會跳到該秒。</p>\n' + \
        '<nav class="ep-jump"><a href="#essay">中文精讀</a><a href="#transcript">英文字幕逐字稿</a></nav>\n' + \
        f'<section class="essay-section" id="essay"><h2>中文精讀</h2><p class="notes">中文精讀由 AI 依 YouTube 自動字幕改寫，非官方翻譯；自動字幕可能有聽錯的字。精讀就在這支影片下面。</p><h3 class="essay-sub">{e(zh)}</h3><div class="essay-layout"><nav class="essay-toc" aria-label="本篇段落"><p class="toc-label">本篇段落</p><ol><li><a href="#essay-tldr">摘要</a></li>{toc}</ol><label class="toc-jump"><span>本篇段落</span><select id="essay-toc-sel" aria-label="本篇段落"><option value="#essay-tldr">摘要</option>{opts}</select></label></nav><article class="essay-body">{body}</article></div></section>\n' + \
        f'<section class="more-section" id="more"><div class="tabs" role="tablist" id="transcript"><button type="button" role="tab" data-tab="transcript" aria-selected="true">英文字幕逐字稿</button></div>' + \
        '<p class="tab-disclaimer">下面是 YouTube 自動產生的英文字幕（原文照錄，未校正），自動字幕沒有標示講者。「>>」表示換人說話。這支影片尚未抽取已核對原話。</p>' + \
        f'<div class="tab-panel" id="tab-transcript" role="tabpanel">{tr}</div>{srcline}</section>\n'
    return head + main + TAIL

def card(v):
    vid, t, zh, ch, d, sec, k = v
    full = vid in ESSAYS and bool(chunks(vid))
    q = ' '.join([t, ch, zh]).lower()
    tag = '<span class=chip-ess>有精讀</span>' if full else '<span class=chip-q>尚無文稿</span>'
    return (f'<a class="vcard" href="video-{vid}.html" data-year="{d[:4]}" data-type="{KIND[k]}" data-essay="{"yes" if full else "no"}" data-q="{e(q)}">'
            f'<div class="thumb"><img loading="lazy" alt="" src="https://i.ytimg.com/vi/{vid}/mqdefault.jpg" onerror="this.remove()"><span class="play">▶</span></div>'
            f'<div class="vc-body"><h3 class="vc-title">{e(t)}</h3><p class="vc-meta">{e(d)} · {dur(sec)} · <span class="vc-type">{KIND[k]}</span> · {e(ch)}</p>'
            f'<p class="vc-tags">{tag}</p></div></a>')

full_ids = []
for v in MISSING:
    s = page(v)
    open(os.path.join(H, f'video-{v[0]}.html'), 'w', encoding='utf-8').write(s)
    if 'id="tab-transcript"' in s: full_ids.append(v[0])

SRC = os.path.join(H, 'internal', 'home-src-index.html')
s = open(SRC, encoding='utf-8').read()
added = 0
for v in MISSING:
    c = card(v)
    old = re.search(r'<a class="vcard" href="video-' + re.escape(v[0]) + r'\.html".*?</a>', s, re.S)
    if old:
        if old.group(0) != c: s = s[:old.start()] + c + s[old.end():]
        continue
    cards = list(re.finditer(r'<a class="vcard".*?</a>', s, re.S))
    pos = None
    for m in cards:
        dm = re.search(r'<p class="vc-meta">([^<·]*)', m.group(0))
        dd = dm.group(1).strip() if dm else ''
        if dd and dd < v[4]: pos = m.start(); break
    if pos is None: pos = cards[-1].end()
    s = s[:pos] + c + s[pos:]
    added += 1
open(SRC, 'w', encoding='utf-8').write(s)
print('missing11: full', full_ids, 'shell', [v[0] for v in MISSING if v[0] not in full_ids], 'cards added', added)
