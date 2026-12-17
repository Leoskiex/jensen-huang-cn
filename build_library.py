# 由 build_full.py 末尾 exec：語錄、搜尋、下載頁 + quotes-data.js + data/*.json,csv
import csv, io, json as _j, re as _re, collections as _C
from insights_rules import THEMES, ENT

def _csv(path, rows, fields):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k) if not isinstance(r.get(k), (list, dict)) else _j.dumps(r.get(k), ensure_ascii=False) for k in fields})

S_LIB = J('statements.json')
# parse timestamp → seconds when t is missing
def _sec(s):
    if s.get('t'): 
        try: return int(s['t'])
        except Exception: pass
    ts = s.get('timestamp') or ''
    p = [int(x) for x in str(ts).split(':') if str(x).isdigit()]
    if not p: return None
    return sum(v * 60 ** i for i, v in enumerate(reversed(p)))

# glossary（本地詞表，給中文搜尋對到英文；不是翻譯 API）
GLOSS = [
    ('加速運算', 'accelerated computing'), ('摩爾定律', "Moore's law"),
    ('AI 工廠', 'AI factory'), ('資料中心', 'data center'), ('算力', 'compute'),
    ('全面量產', 'full production'), ('出貨', 'ship'), ('路線圖', 'roadmap'),
    ('台積電', 'TSMC'), ('張忠謀', 'Morris Chang'), ('供應鏈', 'supply chain'),
    ('台灣', 'Taiwan'), ('中國', 'China'), ('出口管制', 'export control'), ('華為', 'Huawei'),
    ('主權 AI', 'sovereign AI'), ('政府', 'government'), ('監管', 'regulation'),
    ('川普', 'Trump'), ('拜登', 'Biden'), ('美國', 'United States'),
    ('機器人', 'robot'), ('實體 AI', 'physical AI'), ('數位孿生', 'digital twin'),
    ('人型機器人', 'humanoid'),
    ('自駕', 'self-driving'), ('汽車', 'car'), ('自動駕駛', 'autonomous driving'),
    ('遊戲', 'gaming'), ('顯卡', 'GPU'), ('繪圖', 'graphics'), ('光線追蹤', 'ray tracing'),
    ('開源', 'open source'), ('軟體', 'software'), ('模型', 'model'),
    ('工作', 'job'), ('教育', 'education'), ('學生', 'student'), ('失業', 'unemployment'),
    ('能源', 'energy'), ('電力', 'electricity'), ('核能', 'nuclear'), ('電網', 'grid'),
    ('量子', 'quantum'), ('醫療', 'healthcare'), ('生物', 'biology'), ('科學', 'science'),
    ('倒閉', 'out of business'), ('生存', 'survive'), ('創業', 'start a company'), ('創辦', 'founder'),
    ('員工', 'employee'), ('團隊', 'team'), ('組織', 'organization'), ('裁員', 'layoff'),
    ('競爭者', 'competitor'), ('對手', 'competitor'), ('失敗', 'fail'), ('錯誤', 'mistake'), ('痛苦', 'pain'),
    ('馬斯克', 'Elon Musk'), ('微軟', 'Microsoft'), ('谷歌', 'Google'), ('亞馬遜', 'Amazon'),
    ('戴爾', 'Dell'), ('甲骨文', 'Oracle'), ('孫正義', 'Masayoshi Son'), ('軟銀', 'SoftBank'),
    ('祖克柏', 'Zuckerberg'), ('開源模型', 'open source model'),
    ('推論', 'inference'), ('訓練', 'training'), ('晶片', 'chip'),
    ('財報', 'earnings'), ('營收', 'revenue'), ('毛利', 'margin'),
    ('承諾', 'commitment'), ('預測', 'prediction'),
    ('離倒閉 30 天', '30 days from going out of business'),
    ('30 天', '30 days'),
]
# 從主題／人物規則再補中英對
for _k, name, _ic, pat in THEMES:
    for piece in _re.findall(r'[\u4e00-\u9fff][\u4e00-\u9fffA-Za-z0-9\- ]{0,12}', name):
        piece = piece.strip()
        if piece and not any(g[0] == piece for g in GLOSS):
            # 主題名本身若沒有對應英文，不硬造
            pass
for z, en, role, pat in ENT:
    zh = z.split('／')[0].strip()
    eng = en.split(' / ')[0].strip()
    if zh and eng and not any(g[0] == zh for g in GLOSS):
        GLOSS.append((zh, eng))
# 去重、較長的中文詞優先（搜尋時較精準）
_seen = set(); GLOSSARY = []
for a, b in GLOSS:
    if (a, b) in _seen: continue
    _seen.add((a, b)); GLOSSARY.append((a, b))
GLOSSARY.sort(key=lambda x: -len(x[0]))

THEME_RX = [(k, name, _re.compile(p)) for k, name, _ic, p in THEMES]
def themes_of(s):
    t = ((s.get('en') or '') + ' ' + (s.get('zh') or '')).lower()
    return [k for k, name, r in THEME_RX if r.search(t)]

# ----- quotes-data.js
quotes = []
for s in S_LIB:
    t = _sec(s)
    quotes.append({
        'i': s['id'], 'v': s['video_id'], 'd': s.get('date') or '',
        'ts': s.get('timestamp') or '', 't': t,
        'w': s.get('watch_url') or '',
        'en': s.get('en') or '', 'zh': s.get('zh') or '',
        'th': themes_of(s)
    })
vid_index = {v['video_id']: [(v.get('title') or v['video_id']), v.get('date') or ''] for v in VIDS}
open(os.path.join(H, 'assets', 'quotes-data.js'), 'w', encoding='utf-8').write(
    'window.JH_VIDEOS=' + _j.dumps(vid_index, ensure_ascii=False, separators=(',', ':')) +
    ';\nwindow.JH_THEMES=' + _j.dumps([[k, n] for k, n, _ic, _p in THEMES], ensure_ascii=False, separators=(',', ':')) +
    ';\nwindow.JH_GLOSSARY=' + _j.dumps(GLOSSARY, ensure_ascii=False, separators=(',', ':')) +
    ';\nwindow.JH_QUOTES=' + _j.dumps(quotes, ensure_ascii=False, separators=(',', ':')) + ';\n'
)
open(os.path.join(H, 'assets', 'config.js'), 'w', encoding='utf-8').write(
    '/* 公開站台網址尚未決定。BASE_URL 留空時，海報 QR 指向該句的 YouTube／原文時間戳連結。\n'
    '   若之後有固定網址，設成例如 "https://example.com/jensen/"（結尾斜線），QR 改指到本站影片頁。 */\n'
    'window.JH_CONFIG=' + _j.dumps({
        'BASE_URL': '',
        'SITE_URL_TEXT': '［網站網址未定］',
        'SITE_NAME': '黃仁勳發言研究庫',
        'COUNTS_LINE': f"{OV['counts']['videos_analyzable']} 支公開影片 · {OV['counts']['earnings_calls']} 場財報會 · 中文精讀 · 原話檢索",
        'POSTER_HEADER': 'JENSEN HUANG 全訪談',
        'POSTER_KICKER': '黃仁勳原話',
        'ATTRIBUTION': '—— 黃仁勳',
        'QR_HINT': '長按識別二維碼，看原影片這一刻'
    }, ensure_ascii=False, indent=2) + ';\n'
)

# ----- data downloads
DDIR = os.path.join(H, 'internal', 'data')
os.makedirs(DDIR, exist_ok=True)
def dump_json(name, obj):
    p = os.path.join(DDIR, name)
    with open(p, 'w', encoding='utf-8') as f:
        _j.dump(obj, f, ensure_ascii=False, separators=(',', ':'))
    return p

dump_json('statements.json', S_LIB)
_csv(os.path.join(DDIR, 'statements.csv'), [{
    'id': s['id'], 'video_id': s['video_id'], 'date': s.get('date'), 'timestamp': s.get('timestamp'),
    't': _sec(s), 'watch_url': s.get('watch_url'), 'en': s.get('en'), 'zh': s.get('zh'),
    'translation_status': s.get('translation_status'), 'label': s.get('label'), 'grade': s.get('grade'),
    'type': s.get('type'), 'signals': s.get('signals'), 'dims': s.get('dims'),
    'speaker_conf': s.get('speaker_conf'), 'source': s.get('source')
} for s in S_LIB],
    ['id','video_id','date','timestamp','t','watch_url','en','zh','translation_status','label','grade','type','signals','dims','speaker_conf','source'])

dump_json('commitments.json', C)
_csv(os.path.join(DDIR, 'commitments.csv'), [{
    'id': c.get('id'), 'statement_id': c.get('statement_id'), 'video_id': c.get('video_id'),
    'kind': c.get('kind'), 'topic': c.get('topic'), 'said': c.get('said'), 'timestamp': c.get('timestamp'),
    'quote': c.get('quote'), 'quote_zh': c.get('quote_zh'), 'verifiable_condition': c.get('verifiable_condition'),
    'horizon': c.get('horizon'), 'status': c.get('status'), 'claim_label': c.get('claim_label'),
    'evidence_grade': c.get('evidence_grade'), 'public_check_candidate': c.get('public_check_candidate'),
    'watch_url': c.get('watch_url')
} for c in C],
    ['id','statement_id','video_id','kind','topic','said','timestamp','quote','quote_zh','verifiable_condition','horizon','status','claim_label','evidence_grade','public_check_candidate','watch_url'])

dump_json('decisions.json', DEC if 'DEC' in dir() else J('decisions.json'))
DEC_L = DEC if 'DEC' in dir() else J('decisions.json')
_csv(os.path.join(DDIR, 'decisions.csv'), [{
    'id': d.get('id'), 'video_id': d.get('video_id'), 'video_date': d.get('video_date'),
    'decision': d.get('decision'), 'category': d.get('category'), 'decided_when': d.get('decided_when'),
    'jensen_role': d.get('jensen_role'), 'stated_rationale': d.get('stated_rationale'),
    'context_constraints': d.get('context_constraints'), 'outcome': d.get('outcome'),
    'claim_label': d.get('claim_label'), 'evidence_grade': d.get('evidence_grade')
} for d in DEC_L],
    ['id','video_id','video_date','decision','category','decided_when','jensen_role','stated_rationale','context_constraints','outcome','claim_label','evidence_grade'])

dump_json('contradictions.json', X)
_csv(os.path.join(DDIR, 'contradictions.csv'), [{
    'id': g.get('id'), 'topic': g.get('topic'), 'title': g.get('title'), 'category': g.get('category'),
    'analysis': g.get('analysis') if isinstance(g.get('analysis'), str) else _j.dumps(g.get('analysis'), ensure_ascii=False),
    'analysis_label': g.get('analysis_label'), 'open_question': g.get('open_question') if isinstance(g.get('open_question'), str) else _j.dumps(g.get('open_question'), ensure_ascii=False),
    'side_labels': ' | '.join(sd.get('label') or '' for sd in g.get('sides') or []),
    'statement_ids': ' '.join(i for sd in g.get('sides') or [] for i in (sd.get('statement_ids') or []))
} for g in X],
    ['id','topic','title','category','analysis','analysis_label','open_question','side_labels','statement_ids'])

cards = PC['cards'] if isinstance(PC, dict) else PC
dump_json('persona_cards.json', PC)
_csv(os.path.join(DDIR, 'persona_cards.csv'), [{
    'id': x.get('id'), 'title': x.get('title'), 'layer': x.get('layer'), 'label': x.get('label'),
    'observation': x.get('observation'), 'interpretation': x.get('interpretation'),
    'strength': x.get('strength'), 'grade': x.get('grade'), 'open_question': x.get('open_question'),
    'n_occasions': x.get('n_occasions'), 'years': x.get('years'),
    'evidence_ids': ' '.join((i.get('statement') or {}).get('id') or '' for i in x.get('evidence') or []),
    'counter_ids': ' '.join((i.get('statement') or {}).get('id') or '' for i in x.get('counter') or [] if i.get('statement'))
} for x in cards],
    ['id','title','layer','label','observation','interpretation','strength','grade','open_question','n_occasions','years','evidence_ids','counter_ids'])

def fsize(name):
    n = os.path.getsize(os.path.join(DDIR, name))
    return f'{n/1048576:.1f} MB' if n >= 1048576 else f'{round(n/1024)} KB'

FILES = [
    ('statements.json', 'statements.csv', f'{len(S_LIB):,} 句已核對原話（英文＋AI 中譯初稿）', 'id, video_id, date, timestamp, t, watch_url, en, zh, translation_status, label, grade, type, signals, dims, speaker_conf, source'),
    ('commitments.json', 'commitments.csv', f'{len(C)} 筆承諾／預測，狀態全部是 Not checked', 'id, statement_id, video_id, kind, topic, said, timestamp, quote, quote_zh, verifiable_condition, horizon, status, claim_label, evidence_grade, public_check_candidate, watch_url'),
    ('decisions.json', 'decisions.csv', f'{len(DEC_L)} 筆決策紀錄（判讀標籤是 INTERPRETATION）', 'id, video_id, video_date, decision, category, decided_when, jensen_role, stated_rationale, context_constraints, outcome, claim_label, evidence_grade'),
    ('contradictions.json', 'contradictions.csv', f'{len(X)} 組矛盾／改口候選（無一組判為真矛盾）；CSV 為組摘要，完整兩邊原話在 JSON', 'id, topic, title, category, analysis, analysis_label, open_question, side_labels, statement_ids'),
    ('persona_cards.json', 'persona_cards.csv', f'{len(cards)} 張人物卡；CSV 是卡片欄位＋證據 id，完整原話在 JSON', 'id, title, layer, label, observation, interpretation, strength, grade, open_question, n_occasions, years, evidence_ids, counter_ids'),
]
rows = ''.join(
    f'<tr><td>{e(desc)}</td><td><a href="data/{a}" download>{a}</a> <span class="notes">({fsize(a)})</span></td>'
    f'<td><a href="data/{b}" download>{b}</a> <span class="notes">({fsize(b)})</span></td><td class="notes">{e(fields)}</td></tr>'
    for a, b, desc, fields in FILES
)
body = f'''<p class="kicker">資料下載</p><h1 class="ins-title">把語料帶走</h1>
<p class="lead">下面是本庫用來建站的同一批合併資料：原話、承諾／預測、決策、矛盾候選、人物卡。JSON 保留巢狀結構；CSV 方便試算表。全部在本站靜態目錄，不經外部伺服器。</p>
<div class="notes-box"><b>使用時請注意</b>：引言（en）是已核對的英文原話；中譯（zh）全部是 AI 初稿，未校對。承諾／預測的 status 全部是 Not checked，下載檔裡也不會出現查證結果。人物卡與矛盾組的分析是 INTERPRETATION，不是 FACT。引用請註明出處（影片、日期、時間戳與語句 id）。</div>
<section class="section"><table class="lab"><tr><th>內容</th><th>JSON</th><th>CSV</th><th>欄位</th></tr>{rows}</table></section>
<section class="section"><h2>授權與來源</h2><p class="notes">影片與文稿版權歸原權利方。本站不托管媒體檔。這些整理檔是研究摘錄，不是官方語料包。</p></section>'''
page('internal/download.html', '下載', body, 'internal/download.html')

# ----- quotes page
years = sorted({(s.get('date') or '')[:4] for s in S_LIB if (s.get('date') or '')[:4].isdigit()}, reverse=True)
opt_th = ''.join(f'<option value="{e(k)}">{e(n)}</option>' for k, n, _ic, _p in THEMES)
opt_y = ''.join(f'<option value="{e(y)}">{e(y)}</option>' for y in years)
n_short = sum(1 for q in quotes if 28 <= len(q['en']) <= 200 and len(q['zh']) >= 8)
body = f'''<p class="kicker">語錄</p><h1 class="ins-title">黃仁勳原話</h1>
<p class="lead">{len(quotes):,} 句已核對的英文原話，可依主題、年份篩選，並生成 1024×1024 語錄海報。中譯是 AI 初稿，每條都標了「譯文未校」。海報 QR 預設指向該句的 YouTube 時間戳（財報會則指向逐字稿頁）；本站公開網址尚未決定，見 <code>assets/config.js</code> 的 BASE_URL。</p>
<div class="pred-filters" id="quote-filters">
<label>主題 <select id="q-theme"><option value="">全部主題</option>{opt_th}</select></label>
<label>年份 <select id="q-year"><option value="">全部年份</option>{opt_y}</select></label>
<label class="grow">搜尋 <input id="q-q" type="search" placeholder="例如 full production、台積電"></label>
<label><input type="checkbox" id="q-short" checked> 先看較短、適合海報的句子（{n_short} 句）</label>
<span id="q-count" class="notes"></span>
</div>
<div id="quote-list"></div>
<p style="margin:16px 0 48px"><button type="button" id="q-more" class="ng-go">載入更多</button></p>'''
page('quotes.html', '語錄', body, 'quotes.html', extra_js=['assets/quotes-data.js','assets/library.js'])

# ----- search page
gloss_ex = '、'.join(f'{a}→{b}' for a, b in (('台積電','TSMC'),('加速運算','accelerated computing'),('AI 工廠','AI factory'),('主權 AI','sovereign AI'),('全面量產','full production')))
body = f'''<p class="kicker">搜尋</p><h1 class="ins-title">搜原話</h1>
<p class="lead">在 {len(quotes):,} 句英文原話與 AI 中譯初稿裡搜尋。中文會先用本地詞表對到英文（例如 {e(gloss_ex)}），再同時搜英文欄與中譯欄。沒有連外翻譯，也不會假裝能譯任意句子。</p>
<form id="search-form" class="ng-form" role="search"><input id="search-q" type="search" autocomplete="off" placeholder="例如：台積電、加速運算、30 days" aria-label="搜尋原話"><button type="submit" class="ng-go">搜尋</button></form>
<p class="notes" id="search-meta"></p>
<div id="search-out"></div>'''
page('search.html', '搜尋', body, 'search.html', extra_js=['assets/quotes-data.js','assets/library.js'])
print('library ok: quotes', len(quotes), 'glossary', len(GLOSSARY), 'data', {a: fsize(a) for a, b, *_ in FILES})
