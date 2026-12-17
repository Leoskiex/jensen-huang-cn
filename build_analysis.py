#!/usr/bin/env python3
"""2026-12-16：「主題」頁改成「黃仁勳全訪談分析」（themes.html）。
資料只用本站 internal/data/*.json（statements / commitments / contradictions / persona_cards）、insights_rules.py 的主題關鍵詞，
以及 silicon-valley.tech/jensen 的 24 筆已驗證承諾＋66 筆有檢查狀態的預測（internal/svt/svt-ref.json，頁面標來源）。
原本的主題卡片保留在頁面下方「主題索引」。可重複執行。由 build_landing.py 末尾、restyle_pages.py 之後呼叫。"""
import os, re, json, html, collections, difflib
H = os.path.dirname(os.path.abspath(__file__))
e = lambda s: html.escape(str(s if s is not None else ''))
J = lambda p: json.load(open(os.path.join(H, p), encoding='utf-8'))
S = J('internal/data/statements.json'); C = J('internal/data/commitments.json')
X = {x['id']: x for x in J('internal/data/contradictions.json')}
PC = {c['id']: c for c in J('internal/data/persona_cards.json')['cards']}
SVT = J('internal/svt/svt-ref.json')
exec(open(os.path.join(H, 'insights_rules.py'), encoding='utf-8').read())
SID = {s['id']: s for s in S}
LABEL = {'黃仁勳全訪談分析'}

def vlink(s, text=None):
    vid = s['video_id']
    href = f"video-{vid}.html?tab=statements#s-{s['id']}"
    t = text or (f"{s['date']}" + (f" · {s['timestamp']}" if s.get('timestamp') else ''))
    src = '財報會逐字稿' if vid.startswith('ec-') else '影片'
    return f'<a class="ts-link" href="{e(href)}">{e(t)}</a> <span class="an-src">{src}</span>'

def quote(s, note=None):
    return ('<blockquote class="an-q">' + (f'<p class="an-note">{e(note)}</p>' if note else '') +
            f'<p class="q-en" lang="en">{e(s["en"])}</p>' + (f'<p class="q-zh">{e(s["zh"])}</p>' if s.get('zh') else '') +
            f'<p class="meta">{vlink(s)}</p></blockquote>')

def side_quotes(xid, max_per_side=1):
    out = []
    for sd in X[xid]['sides']:
        for s in sd['statements'][:max_per_side]:
            out.append(quote(s, sd['label']))
    return ''.join(out), sum(min(len(sd['statements']), max_per_side) for sd in X[xid]['sides'])

# ---------- 1 一致性 ----------
CONS = [('X07', '中國市場：同一年、不同場合，歸因不同'), ('X17', '監管：對美國聽眾與對歐洲政府，重點不同'),
        ('X10', '政治：「不碰政治」與公開讚揚現任總統'), ('X12', '預測能力的自評：「很不會預測」與「大部分預測都對」')]
cons_html = ''; cons_n = 0
for xid, head in CONS:
    q, n = side_quotes(xid); cons_n += n
    x = X[xid]
    cons_html += (f'<article class="an-case"><h3>{e(head)}</h3><p class="an-tag">矛盾對照 {xid} · 原分類：{e(x["category"])}</p>'
                  f'<div class="an-sides">{q}</div><p class="an-read"><b>對照說明</b>（原整理的判讀，屬 INTERPRETATION）：{e(x["analysis"])}</p>'
                  + (f'<p class="notes">待查：{e(x["open_question"] if isinstance(x["open_question"], str) else "；".join(x["open_question"]))}</p>' if x.get('open_question') else '') + '</article>')
cat = collections.Counter(x['category'] for x in X.values())
cat_txt = '、'.join(f'{k} {v} 組' for k, v in cat.most_common())

# ---------- 2 說到做到 ----------
norm = lambda t: ' '.join(re.findall(r"[a-z0-9]+", (t or '').lower()))
cb = collections.defaultdict(list)
for c in C: cb[c['statement_id']].append(c)
def match(p):
    nq = norm(p['quote']); qt = set(nq.split()); yr = p['said'][:4]; best = None
    for s in S:
        ns = norm(s['en'])
        if not ns: continue
        if nq in ns or (len(ns) >= 30 and ns in nq): sc = 1.0
        else:
            # 只認「連續相同的詞」夠長的情況，避免同主題但不同句子被誤配
            sm = difflib.SequenceMatcher(None, nq.split(), ns.split(), autojunk=False)
            blk = sm.find_longest_match(0, len(nq.split()), 0, len(ns.split())).size
            sc = 0.9 if blk >= 8 else 0.0
        if str(s['date'])[:4] != yr: sc -= 0.3
        if best is None or sc > best[0]: best = (sc, s)
    return best[1] if best and best[0] >= 0.6 else None
def zh_status(st):
    s = st.lower()
    if s.startswith('kept'): return ('已兌現', 'ok')
    if s.startswith('late'): return ('遲到兌現', 'late')
    if s.startswith('missed'): return ('未兌現', 'miss')
    if s.startswith('upcoming') or s.startswith('open'): return ('期限未到', 'open')
    return ('未驗證', 'na')
rows = []; matched_cp = set(); svt_counts = collections.Counter()
for kind, name in [('curated', '原站已驗證承諾'), ('auto', '原站財報會預測')]:
    for p in SVT[kind]:
        s = match(p); lab, cls = zh_status(p['status']); svt_counts[(kind, lab)] += 1
        cps = [c['id'] for c in cb.get(s['id'], [])] if s else []
        matched_cp.update(cps)
        link = vlink(s) if s else '<span class="an-src">本站語料沒有對應原話</span>'
        claim = p.get('claim') or p['quote']
        outcome = p.get('outcome') or ''
        cp_txt = ('本站 ' + '、'.join(f'<a href="predictions.html#{e(c)}">{e(c)}</a>' for c in cps)) if cps else ('本站有這句原話，但未列入 943 筆' if s else '')
        rows.append(f'<tr><td>{e(p["said"])}</td><td>{e(name)}</td><td>{e(claim)}<br><span class="q-en" lang="en">“{e(p["quote"])}”</span>'
                    + (f'<br><span class="an-src">原站查證：{e(outcome)}</span>' if outcome and lab in ('已兌現', '遲到兌現', '未兌現') else '') +
                    f'</td><td><span class="an-st an-{cls}">{lab}</span><br><span class="an-src">原站：{e(p["status"])}</span></td><td>{link}<br><span class="an-src">{cp_txt}</span></td></tr>')
N_PRED = len({c['id'] for c in C})
due = 0
ph = open(os.path.join(H, 'predictions.html'), encoding='utf-8').read()
m = re.search(r'<b>(\d+)</b> 筆的期限年份早於 2026', ph)
DUE = int(m.group(1)) if m else None
svt_total = len(SVT['curated']) + len(SVT['auto'])
svt_sum = collections.Counter()
for (kind, lab), n in svt_counts.items(): svt_sum[lab] += n
n_svt_matched = sum(1 for kind in ('curated', 'auto') for p in SVT[kind] if match(p))

# ---------- 3 財報會 vs 公開場合 ----------
ec = [s for s in S if s['video_id'].startswith('ec-')]; pub = [s for s in S if not s['video_id'].startswith('ec-')]
def hits(lst, rx):
    r = re.compile(rx, re.I); return sum(1 for s in lst if r.search((s['en'] or '') + ' ' + (s['zh'] or '')))
cmp_rows = []
for k, n, ic, rx in THEMES:
    a = hits(ec, rx); b = hits(pub, rx)
    cmp_rows.append((n, a, 100 * a / len(ec), b, 100 * b / len(pub)))
sig_rows = []
for sg, nm in [('self_description', '自我描述'), ('recurring_value', '反覆出現的價值觀'), ('failure_or_mistake', '談失敗或錯誤'), ('response_to_sharp_question', '回應尖銳提問')]:
    a = sum(sg in s['signals'] for s in ec); b = sum(sg in s['signals'] for s in pub)
    sig_rows.append((nm, a, 100 * a / len(ec), b, 100 * b / len(pub)))
def bar_row(nm, a, pa, b, pb):
    return (f'<tr><th scope="row">{e(nm)}</th><td class="an-bar"><i style="width:{min(100, pa / 15 * 100):.0f}%"></i><span>{a} 句 · {pa:.1f}%</span></td>'
            f'<td class="an-bar pub"><i style="width:{min(100, pb / 15 * 100):.0f}%"></i><span>{b} 句 · {pb:.1f}%</span></td></tr>')
cmp_html = ''.join(bar_row(*r) for r in cmp_rows)
sig_html = ''.join(bar_row(*r) for r in sig_rows)
pc01_counter = [c for c in PC['PC01']['counter'] if not c.get('statement')]

# ---------- 4 重複的核心信念 ----------
REC = [('PC01', '「離倒閉只有 30 天」、求生與焦慮'), ('PC09', '核心句子多年幾乎逐字重複'), ('PC10', 'Denny\'s 洗碗工與「沒有工作在我之下」')]
rec_html = ''; rec_n = 0
for pid, head in REC:
    c = PC[pid]; evs = c['evidence']
    rec_n += len(evs)
    rec_html += (f'<article class="an-case"><h3>{e(head)}</h3><p class="an-tag">人物卡 <a href="card-{pid}.html">{pid}</a> · {e(c["title"])} · {e(c["n_occasions"])} 個場合 · {e("、".join(c["years"]))}</p>'
                 f'<p>{e(c["observation"])}</p>' + ''.join(quote(ev['statement'], ev.get('note')) for ev in evs if ev.get('statement')) + '</article>')
rv = [s for s in S if 'recurring_value' in s['signals']]
rv_years = sorted({str(s['date'])[:4] for s in rv})

# ---------- 5 結論 ----------
def card_line(pid):
    c = PC[pid]; return f'<li>{e(c["title"])}：{e(c["observation"])} <a href="card-{pid}.html">人物卡 {pid}</a></li>'
pos = ''.join(card_line(p) for p in ['PC09', 'PC01', 'PC02', 'PC05'])
neg = ''.join(card_line(p) for p in ['PC07', 'PC08', 'PC09', 'PC11'])

# ---------- 原主題索引 ----------
src_p = os.path.join(H, 'internal/themes-topics-src.html')
topics = open(src_p, encoding='utf-8').read()
ti = topics.find('<section class="section">')
topics_inner = topics[ti:topics.rfind('</main>')]

body = f'''<main class="wrap an-page"><p class="kicker">全訪談分析</p><h1 class="ins-title">黃仁勳全訪談分析</h1>
<p class="lead">這個站最早的初衷，是從黃仁勳多年的公開發言分析他這個人：他是不是說真話、表裡如一，還是在不同場合換上不同的面孔。下面只攤開語料裡的原話和落差，不做道德定論。「偷吃的貓不代表是壞貓」：前後說法不同，可能是場合、聽眾、時間造成，也可能是值得追問的地方；判斷留給讀者。</p>
<nav class="an-toc" aria-label="本頁段落"><a href="#an-consistency">一致性</a><a href="#an-promises">說到做到</a><a href="#an-earnings">公開場合與財報會</a><a href="#an-recurring">重複的核心信念</a><a href="#an-conclusion">整理</a><a href="#an-topics">主題索引</a></nav>

<section class="section" id="an-consistency"><h2>一、一致性：同一件事，不同年份、不同聽眾</h2>
<p class="lead">從本站的矛盾對照表（共 {len(X)} 組：{e(cat_txt)}）挑出 4 組和「對不同聽眾說法是否一致」直接相關的對照，附原話與出處。</p>
{cons_html}</section>

<section class="section" id="an-promises"><h2>二、說到做到：預言與承諾</h2>
<p class="lead">本站整理了 {N_PRED} 筆去重後的承諾與預測，<b>全部尚未查證</b>（Not checked）{f"；其中 <b>{DUE}</b> 筆的期限年份早於 2026 年（期限已過、尚未查證）" if DUE is not None else ""}。下面不計算準確率。</p>
<p>原始資料來源 <a href="https://silicon-valley.tech/jensen/" target="_blank" rel="noopener">silicon-valley.tech/jensen</a> 的承諾與預測清單裡，有 {len(SVT["curated"])} 筆已驗證承諾，以及 {len(SVT["auto"])} 筆從財報會抽出、附檢查狀態的預測。這 {svt_total} 筆的原站判定如下：已兌現 {svt_sum["已兌現"]}、遲到兌現 {svt_sum["遲到兌現"]}、未兌現 {svt_sum["未兌現"]}、期限未到 {svt_sum["期限未到"]}、未驗證 {svt_sum["未驗證"]}（原站標 not assessed）。這些判定是原站做的，本站沒有重新查證。</p>
<p class="notes">用原話文字比對，這 {svt_total} 筆裡有 {n_svt_matched} 筆能在本站語料找到對應原話，其中 {len(matched_cp)} 筆對到本站的承諾／預測編號；對不到的只列原站內容，不連到本站影片。原站清單只涵蓋 {svt_total} 筆，其餘本站預測一律視為未驗證。</p>
<div class="an-tablewrap"><table class="an-table"><thead><tr><th>說的時間</th><th>來源清單</th><th>內容與原話</th><th>狀態</th><th>本站出處</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>
<p class="more"><a href="predictions.html">看本站全部 {N_PRED} 筆預言與承諾 →</a></p></section>

<section class="section" id="an-earnings"><h2>三、公開場合與財報電話會議的口徑差</h2>
<p class="lead">比較 {len(ec)} 句財報會原話（27 場）和 {len(pub):,} 句公開影片原話。主題用本站公開的關鍵詞規則比對，一句可落入多個主題；人物標註用抽取時逐句標的 signals。數字是各類原話中命中的比例。</p>
<div class="an-tablewrap"><table class="an-table an-cmp"><thead><tr><th>主題</th><th>財報會（{len(ec)} 句）</th><th>公開影片（{len(pub):,} 句）</th></tr></thead><tbody>{cmp_html}</tbody></table></div>
<h3>人物標註比例</h3>
<div class="an-tablewrap"><table class="an-table an-cmp"><thead><tr><th>標註</th><th>財報會</th><th>公開影片</th></tr></thead><tbody>{sig_html}</tbody></table></div>
{('<p class="an-read"><b>人物卡 PC01 的反例紀錄</b>：' + e(pc01_counter[0].get("note") or "") + ' <a href="card-PC01.html">人物卡 PC01</a></p>') if pc01_counter else ''}
<p class="notes">比例差異反映的是場合和聽眾不同：財報會的聽眾是投資人與分析師，話題本來就偏向業績、產品和供應。這不等於他在某一種場合說了假話。</p></section>

<section class="section" id="an-recurring"><h2>四、重複的核心信念</h2>
<p class="lead">抽取時被標為「反覆出現的價值觀」的原話共 {len(rv):,} 句，分布在 {rv_years[0]}–{rv_years[-1]} 年。下面列 3 張人物卡整理過的反覆說法，共 {rec_n} 句原話。多年、多場合重複出現，是「說法穩定」的正面證據，但不代表內容一定正確。</p>
{rec_html}</section>

<section class="section" id="an-conclusion"><h2>五、整理：不下定論</h2>
<div class="an-two"><div class="card"><h3>看起來表裡如一的地方</h3><ul>{pos}</ul>
<p>原站查證過的 {svt_total} 筆裡，已兌現 {svt_sum["已兌現"]} 筆、遲到兌現 {svt_sum["遲到兌現"]} 筆。</p></div>
<div class="card"><h3>值得懷疑或帶有推銷意味的地方</h3><ul>{neg}</ul>
<p>原站查證過的 {svt_total} 筆裡，未兌現 {svt_sum["未兌現"]} 筆；本站 {N_PRED} 筆承諾與預測尚未逐筆查證。</p></div></div>
<p class="an-read">同一個人可以同時有穩定不變的核心說法，也有隨場合調整的強調點。本頁把兩邊的證據都列出來，不判定他是「說真話的人」或「雙面人」。</p></section>

<section class="section an-topics" id="an-topics"><h2>主題索引</h2><p class="lead">原本「主題」頁的分類保留在這裡。</p>{topics_inner}</section>
</main>'''

p = os.path.join(H, 'themes.html')
h = open(p, encoding='utf-8').read()
i = h.find('<main'); j = h.find('</main>', i) + len('</main>')
h = h[:i] + body + h[j:]
h = re.sub(r'<title>.*?</title>', '<title>黃仁勳全訪談分析 · 黃仁勳 全訪談</title>', h, count=1)
h = re.sub(r'data-page-cite="[^"]*"', 'data-page-cite="黃仁勳全訪談分析 · 黃仁勳 全訪談"', h, count=1)
open(p, 'w', encoding='utf-8').write(h)

# 導覽標籤：首頁、內頁頁首、頁尾
n = 0
for root, ds, fs in os.walk(H):
    if 'internal' in root.split(os.sep) or any(x.startswith('bak-') for x in root.split(os.sep)): continue
    for f in fs:
        if not (f.endswith('.html') or f in ('site.js',)): continue
        fp = os.path.join(root, f); s = open(fp, encoding='utf-8').read(); o = s
        s = s.replace('<a href="themes.html">主題</a>', '<a href="themes.html">全訪談分析</a>')
        s = s.replace('<a href="themes.html" aria-current="page">主題</a>', '<a href="themes.html" aria-current="page">全訪談分析</a>')
        s = re.sub(r'(a\(base \+ "themes\.html", )"主題"\)', r'\1"全訪談分析")', s)
        if s != o: open(fp, 'w', encoding='utf-8').write(s); n += 1
lp = os.path.join(H, 'llms.txt')
if os.path.exists(lp):
    s = open(lp, encoding='utf-8').read(); s2 = s.replace('[主題]', '[黃仁勳全訪談分析]')
    if s2 != s: open(lp, 'w', encoding='utf-8').write(s2)

css = '''
/* ===== 2026-12-16 黃仁勳全訪談分析頁 ===== */
.an-toc { display: flex; flex-wrap: wrap; gap: 8px; margin: 14px 0 6px; }
.an-toc a { border: 1px solid var(--line); border-radius: 999px; padding: 4px 12px; font-size: 13px; text-decoration: none; color: var(--ink-soft); }
.an-case { background: var(--lh-card, #f5f5f3); border-radius: 10px; padding: 16px 18px; margin: 14px 0; }
.an-case h3 { margin: 0 0 4px; font-family: var(--serif); }
.an-tag { font-size: 12.5px; color: var(--muted); margin: 0 0 10px; }
.an-sides { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 10px; }
.an-q { margin: 6px 0; padding: 8px 12px; border-left: 3px solid var(--accent); background: rgba(255,255,255,.55); }
html[data-theme="dark"] .an-q { background: rgba(0,0,0,.2); }
.an-q p { margin: 3px 0; }
.an-note { font-size: 12.5px; color: var(--accent); font-weight: 600; }
.an-q .q-en { font-family: var(--serif); }
.an-q .meta, .an-src { font-size: 12px; color: var(--muted); }
.an-read { margin-top: 10px; }
.an-tablewrap { overflow-x: auto; }
.an-table { width: 100%; border-collapse: collapse; font-size: 13.5px; }
.an-table td:first-child, .an-table th { white-space: nowrap; }
@media (max-width: 720px) { .an-table { min-width: 680px; } .an-tablewrap { -webkit-overflow-scrolling: touch; } }
.an-table th, .an-table td { border-bottom: 1px solid var(--line); padding: 7px 8px; text-align: left; vertical-align: top; }
.an-st { display: inline-block; border-radius: 999px; padding: 1px 9px; font-size: 12px; border: 1px solid var(--line); white-space: nowrap; }
.an-ok { background: #e4efe8; color: #2f5d45; } .an-late { background: #f5ead4; color: #8a5a16; } .an-miss { background: #f6e4e1; color: #8b2e24; }
.an-open { background: #eceef0; color: #4a5560; } .an-na { background: #eee; color: #666; }
.an-bar { position: relative; min-width: 180px; }
.an-bar i { display: block; height: 10px; background: var(--accent); border-radius: 5px; opacity: .8; margin-bottom: 3px; }
.an-bar.pub i { background: #6b6b6b; }
.an-two { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.an-two .card { padding: 16px 18px; }
@media (max-width: 720px) { .an-two { grid-template-columns: 1fr; } }
'''
cp = os.path.join(H, 'assets/site.css'); cs = open(cp, encoding='utf-8').read()
if 'an-table { min-width: 680px' not in cs: open(cp, 'w', encoding='utf-8').write(cs + (css if '黃仁勳全訪談分析頁' not in cs else css[css.find('.an-table td:first-child'):]))
ip = os.path.join(H, 'assets/i18n.js'); is_ = open(ip, encoding='utf-8').read()
if '"全訪談分析"' not in is_:
    is_ = is_.replace('  var DICT = {\n', '  var DICT = {\n "全訪談分析": [\n  "",\n  "全访谈分析",\n  "Interview Analysis"\n ],\n', 1)
    open(ip, 'w', encoding='utf-8').write(is_)
print(json.dumps(dict(nav_files=n, consistency_quotes=cons_n, contradictions=len(X), svt=svt_total, svt_status=dict(svt_sum), svt_matched=n_svt_matched,
     matched_cp=len(matched_cp), preds=N_PRED, due=DUE, ec=len(ec), pub=len(pub), recurring_value=len(rv), rec_quotes=rec_n), ensure_ascii=False))
