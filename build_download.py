"""2026-12-17：公開「下載語料」頁 download.html（GitHub Pages 公開，比照 joeseesun/elon-musk-cn 公開語料下載）。
由 internal/download.html 產生：去掉內部橫幅與 noindex、拿掉內部頁連結、路徑改成根目錄相對。
資料檔仍在 internal/data/。可重複執行。由 build_landing.py 末尾、build_analysis.py 之後呼叫。"""
import os, re
H = os.path.dirname(os.path.abspath(__file__))
src = os.path.join(H, 'internal', 'download.html')
if os.path.exists(src):
    h = open(src, encoding='utf-8').read()
    h = h.replace('<meta name="robots" content="noindex,nofollow">', '')
    h = re.sub(r'<div class="banner banner-internal">.*?</div></div>\n?', '', h, count=1, flags=re.S)
    h = h.replace('href="../', 'href="').replace('src="../', 'src="')
    h = re.sub(r'<a class="ip-int" href="[^"]*">[^<]*</a>', '', h)
    h = h.replace('href="data/', 'href="internal/data/')
    h = h.replace('<a href="themes.html">主題</a>', '<a href="themes.html">全訪談分析</a>')
    h = h.replace('<body class="ip-body"', '<body class=""', 1)
    open(os.path.join(H, 'download.html'), 'w', encoding='utf-8').write(h)
    print('download.html ok')
