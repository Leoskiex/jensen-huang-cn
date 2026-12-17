# 黃仁勳 全訪談

線上版：<https://leoskiex.github.io/jensen-huang-cn/>

非官方的繁體中文靜態網站：把黃仁勳 2003 年至今的公開影片與財報電話會議，用中文認真讀一遍。收錄影片頁、中文精讀（AI 改寫）、英文逐字稿、原話搜尋、語錄、預言追蹤、話題趨勢、檔案數據，以及「黃仁勳全訪談分析」。

- RSS 全文訂閱：<https://leoskiex.github.io/jensen-huang-cn/feed.xml>
- AI／Agent 清單：[llms.txt](https://leoskiex.github.io/jensen-huang-cn/llms.txt)
- 語料下載：[download.html](https://leoskiex.github.io/jensen-huang-cn/download.html)（`internal/data/` 內的 JSON／CSV：原話、承諾／預測、決策、矛盾候選、人物卡）

## 資料來源

- 影片檔案資料：來自 [silicon-valley.tech/jensen](https://silicon-valley.tech/jensen/)（視頻檔案數據來自 silicon-valley.tech）。
- 原始影片：YouTube 等平台上的公開影片與財報電話會議逐字稿，版權歸原權利方所有。本站不託管任何影片或音訊檔，影片以官方嵌入或原連結呈現。
- 中文精讀與中譯：AI 改寫／AI 初稿，未經人工逐句校對，僅供學習參考。承諾／預測的狀態全部是「尚未查證」。

## 網站框架

網站的版面結構與做法參考 [joeseesun/elon-musk-cn](https://github.com/joeseesun/elon-musk-cn)（「Elon Musk 全访谈」，MIT License，Copyright (c) 2026 向阳乔木 (joeseesun)）。只參考結構與模式，沒有沿用其內容或品牌。

前端 QR code 使用 [qrcode-generator](https://github.com/kazuhikoarase/qrcode-generator)（MIT，見 `assets/vendor/LICENSE`）。

## 結構

- `index.html` 等根目錄 HTML：網站頁面（GitHub Pages 直接從 `main` 分支根目錄發佈）
- `assets/`：樣式、前端程式、圖示、設定 `assets/config.js`
- `feed.xml`、`llms.txt`、`manifest.webmanifest`、`sw.js`：RSS、AI 清單、PWA
- `download.html`、`internal/data/`：公開的語料下載
- `internal/missing11/`：2026-12-17 補入的 11 支影片所用的 YouTube 自動字幕與精讀資料
- `build_*.py`、`restyle_pages.py`：建置腳本。重跑時最後執行 `python3 build_landing.py`（它會依序呼叫 `restyle_pages.py`、`build_analysis.py`、`build_download.py`）

## 授權

程式碼採 MIT（見 [LICENSE](LICENSE)）。影片、逐字稿與英文原文版權歸原權利方。
