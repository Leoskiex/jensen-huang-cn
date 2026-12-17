#!/usr/bin/env python3
"""2026-12-16 全站改版（最後一步）：內頁換成首頁同一套「黃仁勳 全訪談」頁首，站名統一，頁尾資料來源註明 silicon-valley.tech。
可重複執行（冪等）。只改本資料夾的產生結果，不刪檔。由 build_landing.py 末尾呼叫。"""
import os, re, glob, json
H = os.path.dirname(os.path.abspath(__file__))
OLD, NEW = '黃仁勳發言研究庫', '黃仁勳 全訪談'
NAV = [("index.html","首頁"),("overview.html","目錄"),("search.html","搜尋"),("quotes.html","語錄"),("themes.html","主題"),("trends.html","趨勢"),("stats.html","數據"),("predictions.html","預言")]
READER = '<div class="reader-ctrl" role="group" aria-label="閱讀設定"><button type="button" data-theme="light" title="淺色">淺</button><button type="button" data-theme="sepia" title="紙色">紙</button><button type="button" data-theme="dark" title="深色">深</button><span class="reader-sep"></span><button type="button" data-font="serif" title="襯線字">宋</button><button type="button" data-font="sans" title="無襯線">黑</button><span class="reader-sep"></span><button type="button" data-size="-1" title="縮小">A-</button><button type="button" data-size="+1" title="放大">A+</button></div>'

def cur_for(fn):
    b = os.path.basename(fn)
    if b == 'overview.html': return 'overview.html'
    if b in ('search.html',): return 'search.html'
    if b == 'quotes.html': return 'quotes.html'
    if b.startswith('theme'): return 'themes.html'
    if b == 'trends.html': return 'trends.html'
    if b == 'stats.html': return 'stats.html'
    if b in ('predictions.html', 'track.html'): return 'predictions.html'
    return None

def header(fn, pre, internal):
    cur = cur_for(fn)
    nav = ''.join(f'<a href="{pre}{h}"{" aria-current=\"page\"" if h == cur else ""}>{t}</a>' for h, t in NAV)
    if internal:
        nav += ''.join(f'<a class="ip-int" href="{h.split("/")[-1]}">{t}</a>' for h, t in [('internal/sources.html','來源庫'),('internal/download.html','下載'),('internal/contradictions.html','矛盾對照')])
    return (f'<header class="lh-mast ip-mast"><div class="wrap"><div class="lh-top"><span class="lh-date"></span>'
            f'<div class="lh-actions"><nav class="lh-nav" aria-label="主要">{nav}</nav><div class="mast-actions">{READER}</div></div></div>'
            f'<p class="ip-mark"><a href="{pre}index.html">黃仁勳 <span>全訪談</span></a></p></div></header>')

def ptype(fn):
    b = os.path.basename(fn)
    if b.startswith('video-ec-'): return 'earn'
    if b.startswith('video-'): return 'video'
    if b.startswith('theme-'): return 'theme'
    if b.startswith('card-'): return 'card'
    return b[:-5]

changed = 0
files = sorted(glob.glob(os.path.join(H, '*.html')) + glob.glob(os.path.join(H, 'internal', '*.html')))
for p in files:
    fn = os.path.relpath(p, H)
    internal = fn.startswith('internal' + os.sep)
    pre = '../' if internal else ''
    s = open(p, encoding='utf-8').read(); o = s
    m = re.search(r'<header class="mast">.*?</header>', s, re.S)
    if m:
        s = s[:m.start()] + header(fn, pre, internal) + s[m.end():]
    if fn != 'index.html':
        bm = re.search(r'<body([^>]*)>', s)
        if bm and 'class="' not in bm.group(1):
            s = s[:bm.start()] + f'<body class="ip-body" data-pt="{ptype(fn)}"' + bm.group(1) + '>' + s[bm.end():]
    # 研究總覽移到「目錄」：頁首導覽已有
    s = s.replace('</main></main>', '</main>')
    s = s.replace(OLD, NEW)
    if s != o:
        open(p, 'w', encoding='utf-8').write(s); changed += 1

for rel in ['assets/site.js', 'assets/poster.js', 'assets/i18n.js', 'assets/config.js', 'manifest.webmanifest', 'llms.txt', 'feed.xml', 'sw.js']:
    p = os.path.join(H, rel)
    if not os.path.exists(p): continue
    s = open(p, encoding='utf-8').read(); o = s
    s = s.replace(OLD, NEW)
    if rel == 'assets/i18n.js':
        s = s.replace('"黄仁勋发言研究库",\n  "Jensen Huang Speech Archive"', '"黄仁勋 全访谈",\n  "Jensen Huang: All Interviews"', 1)
    if rel == 'assets/site.js':
        s = s.replace('<span class="ft-muted">資料來源：Jensen Huang 公開影片與財報電話會議</span>',
                      '<a class="ft-muted" href="https://silicon-valley.tech/jensen/" target="_blank" rel="noopener">資料來源：視頻檔案數據來自 silicon-valley.tech</a>')
        s = s.replace('<span>影片與文稿版權歸原權利方所有，本站不託管媒體文件，中文精讀由 AI 改寫，僅供學習參考</span>',
                      '<span>影片與文稿版權歸原權利方所有，本站不託管媒體文件，中文精讀由 AI 改寫，僅供學習參考 · 視頻檔案數據來自 <a href="https://silicon-valley.tech/jensen/" target="_blank" rel="noopener">silicon-valley.tech</a></span>')
        if 'lh-date' not in s.split('injectFooter')[0] or '/* ip-date */' not in s:
            pass
    if s != o:
        open(p, 'w', encoding='utf-8').write(s); changed += 1

# 內頁日期（同首頁格式）
p = os.path.join(H, 'assets/site.js'); s = open(p, encoding='utf-8').read()
if '/* ip-date */' not in s:
    s += ('\n/* ip-date */\n(function () { const els = document.querySelectorAll(".ip-mast .lh-date"); if (!els.length) return;'
          ' const d = new Date(); const wk = ["日", "一", "二", "三", "四", "五", "六"];'
          ' const t = d.getFullYear() + " 年 " + (d.getMonth() + 1) + " 月 " + d.getDate() + " 日 · 星期" + wk[d.getDay()];'
          ' els.forEach((e) => { e.textContent = t; }); })();\n')
    open(p, 'w', encoding='utf-8').write(s)

css = r'''
/* ===== 2026-12-16 全站改版：內頁與首頁同一套風格（白底編輯風、襯線標題、雙線、灰卡、紅重點） ===== */
body.ip-body { --bg: #ffffff; --bg-elev: #f6f6f4; --ink: #141414; --ink-soft: #333333; --muted: #6b6b6b; --faint: #9a9a9a; --line: #e6e6e3; --line-strong: #cfcfca; --rule: #111111; --accent: #b3261e; --accent-soft: #fbeceb; --lh-card: #f5f5f3; background: #fff; }
html[data-theme="sepia"] body.ip-body { --bg: #f6f1e6; --bg-elev: #fbf7ee; --lh-card: #efe8d8; background: #f6f1e6; }
html[data-theme="dark"] body.ip-body { --bg: #121212; --bg-elev: #1c1c1c; --ink: #ececec; --ink-soft: #cfcfcf; --muted: #a0a0a0; --line: #2c2c2c; --line-strong: #444; --rule: #e0e0e0; --accent: #ff6b5e; --accent-soft: #3a1d1a; --lh-card: #1d1d1d; background: #121212; }
body.ip-body .banner { background: transparent; color: var(--muted); font-size: 12px; border-bottom: 0; padding: 6px 0 0; text-align: center; }
body.ip-body .banner-internal { background: #f3d9d4; color: #6b2a22; padding: 6px 0; }
.ip-mast { padding-top: 14px; }
.ip-mast .ip-mark { font-family: "Times New Roman", var(--serif); font-weight: 700; font-size: clamp(30px, 4.2vw, 46px); text-align: center; margin: 18px 0 4px; line-height: 1.15; letter-spacing: -.01em; }
.ip-mast .ip-mark a { color: inherit; text-decoration: none; }
.ip-mast .ip-mark span { font-family: var(--serif); margin-left: .15em; }
.ip-mast .lh-nav a.ip-int { color: #999; }
body.ip-body main { padding-top: 30px; }
body.ip-body .kicker { color: var(--accent); font-size: 12px; letter-spacing: .14em; text-transform: uppercase; font-weight: 600; }
body.ip-body .kicker a { color: inherit; }
body.ip-body main > h1, body.ip-body .ins-title, body.ip-body .ep-head h1, body.ip-body .hero h2 { font-family: var(--serif); font-weight: 700; letter-spacing: -.005em; }
body.ip-body main > h1, body.ip-body .ins-title { font-size: clamp(28px, 3.6vw, 40px); line-height: 1.25; margin: 6px 0 12px; }
body.ip-body .lead { font-size: 16px; color: var(--ink-soft); max-width: 820px; }
body.ip-body h2 { font-family: var(--serif); font-weight: 700; }
body.ip-body .section > h2 { font-size: 24px; border-bottom: 1px solid var(--line); padding-bottom: 8px; }
body.ip-body .card, body.ip-body .notes-box, body.ip-body .stat, body.ip-body .hero, body.ip-body .source-card { background: var(--lh-card); border: 0; border-radius: 10px; box-shadow: none; }
body.ip-body .stat b { font-family: var(--serif); color: var(--ink); }
body.ip-body .stats .stat:first-child b { color: var(--accent); }
body.ip-body a { text-underline-offset: 3px; }
body.ip-body main a:hover { color: var(--accent); }
body.ip-body .crumbs { font-size: 13px; color: var(--muted); }
body.ip-body .ep-head { padding: 10px 0 6px; }
body.ip-body .ep-head h1 { font-size: clamp(26px, 3.4vw, 38px); line-height: 1.25; }
body.ip-body .ep-head .kicker { margin-bottom: 8px; }
body.ip-body .player-wrap { border-radius: 10px; overflow: hidden; }
body.ip-body .tabs .tab[aria-selected="true"], body.ip-body .tabs button[aria-selected="true"] { border-bottom-color: var(--accent); color: var(--accent); }
body.ip-body table th { background: var(--lh-card); }
body.ip-body .ng-form input { border-radius: 999px; }
body.ip-body .ep-en { font-family: var(--serif); font-size: 17px; color: var(--muted); margin: 2px 0 8px; }
body.ip-body .essay-sub { display: none; }
@media (max-width: 720px) { .ip-mast .lh-top { justify-content: center; } .ip-mast .lh-nav { justify-content: center; gap: 12px; } }
'''
p = os.path.join(H, 'assets/site.css'); s = open(p, encoding='utf-8').read()
if '全站改版：內頁與首頁同一套風格' not in s:
    open(p, 'w', encoding='utf-8').write(s + css)

# 影片頁：有中文精讀的，頁首改成 中文標題（h1）＋斜體英文標題，同參考站 ep 版型
vt = 0
for p in sorted(glob.glob(os.path.join(H, 'video-*.html'))):
    s = open(p, encoding='utf-8').read()
    if 'class="ep-zh"' in s: continue
    m = re.search(r'<h3 class="essay-sub">(.*?)</h3>', s, re.S)
    hm = re.search(r'(<header class="ep-head">.*?)(<h1>)(.*?)(</h1>)', s, re.S)
    if not m or not hm: continue
    zh = m.group(1).strip()
    s = s[:hm.start(2)] + '<h1 class="ep-zh">' + zh + '</h1><p class="ep-en" lang="en"><i>' + hm.group(3) + '</i></p>' + s[hm.end(4):]
    open(p, 'w', encoding='utf-8').write(s); vt += 1

left = sum(open(f, encoding='utf-8').read().count(OLD) for f in files)
print(json.dumps(dict(restyle_changed=changed, files=len(files), old_name_left_html=left, video_retitled=vt), ensure_ascii=False))
