/* 黃仁勳 全訪談 · 介面多語言（i18n）。做法同 elon.qiaomu.ai 的 i18n.js：DICT 對照表、localStorage、偵測瀏覽器語言、MutationObserver、window.I18N。
 * 只翻介面字（導覽／按鈕／標籤／固定標題／提示／placeholder／aria），絕不翻內容：原話、中譯、精讀、逐字稿、影片標題、日期、數字。
 * 對照表是自己寫的（由 gen_i18n.py 產生），不接任何翻譯服務。預設繁體中文。
 * 語言：URL ?lang= > localStorage('jh-lang') > 瀏覽器語言（USE_BROWSER_LANG=false 可關閉）> 繁中。 */
(function () {
  'use strict';
  var USE_BROWSER_LANG = true;
  var ORDER = ["zh-TW", "zh", "en"];
  var LABELS = {"zh-TW": "繁體中文", "zh": "简体中文", "en": "English"};
  var LANG_ATTR = {"zh-TW": "zh-Hant", "zh": "zh-Hans", "en": "en"};
  var ICON_LANG = '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m5 8 6 6"/><path d="m4 14 6-6 2-3"/><path d="M2 5h12"/><path d="M7 2h1"/><path d="m22 22-5-10-5 10"/><path d="M14 18h6"/></svg>';
  // 繁中原文 -> [zh-TW(空=原文), zh, en]
  var DICT = {
 "全訪談分析": [
  "",
  "全访谈分析",
  "Interview Analysis"
 ],
 "黃仁勳 全訪談": [
  "",
  "黄仁勋 全访谈",
  "Jensen Huang: All Interviews"
 ],
 "研究檔案": [
  "",
  "研究档案",
  "Research archive"
 ],
 "從他過去公開說過的話，看他怎麼做決策、怎麼談錯誤、怎麼對待員工、夥伴、對手與政府。每個判斷都點得回原話與時間戳。": [
  "",
  "从他过去公开说过的话，看他怎么做决策、怎么谈错误、怎么对待员工、伙伴、对手与政府。每个判断都点得回原话与时间戳。",
  "Read what he has said in public: how he decides, talks about mistakes, and treats staff, partners, rivals and governments. Every judgement links back to the quote and its timestamp."
 ],
 "中譯為 AI 初稿，未校對；引言是已核對的原話；承諾／預測全部 Not checked。": [
  "",
  "中译为 AI 初稿，未校对；引言是已核对的原话；承诺／预测全部 Not checked。",
  "Chinese translations are unreviewed AI drafts; quotes are verified originals; all commitments/predictions are Not checked."
 ],
 "影片庫": [
  "",
  "视频库",
  "Videos"
 ],
 "搜尋原話": [
  "",
  "搜索原话",
  "Search quotes"
 ],
 "研究總覽": [
  "",
  "研究总览",
  "Overview"
 ],
 "主題": [
  "",
  "主题",
  "Themes"
 ],
 "趨勢": [
  "",
  "趋势",
  "Trends"
 ],
 "統計": [
  "",
  "统计",
  "Stats"
 ],
 "預測": [
  "",
  "预测",
  "Predictions"
 ],
 "語錄": [
  "",
  "语录",
  "Quotes"
 ],
 "人物卡": [
  "",
  "",
  "Persona cards"
 ],
 "承諾表": [
  "",
  "承诺表",
  "Commitments"
 ],
 "時間軸": [
  "",
  "时间轴",
  "Timeline"
 ],
 "最新動態": [
  "",
  "最新动态",
  "Latest"
 ],
 "搜尋": [
  "",
  "搜索",
  "Search"
 ],
 "閱讀設定": [
  "",
  "阅读设置",
  "Reading settings"
 ],
 "淺色": [
  "",
  "浅色",
  "Light"
 ],
 "紙色": [
  "",
  "纸色",
  "Sepia"
 ],
 "深色": [
  "",
  "",
  "Dark"
 ],
 "襯線字": [
  "",
  "衬线字",
  "Serif"
 ],
 "無襯線": [
  "",
  "无衬线",
  "Sans-serif"
 ],
 "縮小": [
  "",
  "缩小",
  "Smaller"
 ],
 "放大": [
  "",
  "",
  "Larger"
 ],
 "淺": [
  "",
  "浅",
  "L"
 ],
 "紙": [
  "",
  "纸",
  "S"
 ],
 "深": [
  "",
  "",
  "D"
 ],
 "宋": [
  "",
  "",
  "Serif"
 ],
 "黑": [
  "",
  "",
  "Sans"
 ],
 "語言": [
  "",
  "语言",
  "Language"
 ],
 "搜尋影片標題、頻道": [
  "",
  "搜索视频标题、频道",
  "Search video titles, channels"
 ],
 "全部年份": [
  "",
  "",
  "All years"
 ],
 "全部類型": [
  "",
  "全部类型",
  "All types"
 ],
 "有無精讀": [
  "",
  "有无精读",
  "With / without deep read"
 ],
 "沒有精讀": [
  "",
  "没有精读",
  "No deep read"
 ],
 "年份": [
  "",
  "",
  "Year"
 ],
 "類型": [
  "",
  "类型",
  "Type"
 ],
 "精讀": [
  "",
  "精读",
  "Deep read"
 ],
 "訪談／對談": [
  "",
  "访谈／对谈",
  "Interview / conversation"
 ],
 "演講／發表": [
  "",
  "演讲／发布",
  "Talk / keynote"
 ],
 "財報會": [
  "",
  "财报会",
  "Earnings call"
 ],
 "其他": [
  "",
  "",
  "Other"
 ],
 "有精讀": [
  "",
  "有精读",
  "Deep read"
 ],
 "原話 {n} 句": [
  "",
  "原话 {n} 句",
  "{n} quotes"
 ],
 "財報會逐字稿": [
  "",
  "财报会逐字稿",
  "Earnings call transcript"
 ],
 "財報會\n逐字稿": [
  "",
  "财报会\n逐字稿",
  "Earnings call\ntranscript"
 ],
 "顯示 {n} / {n} 支": [
  "",
  "显示 {n} / {n} 支",
  "Showing {n} / {n} videos"
 ],
 "類型依標題關鍵字自動歸類，可能不準。日期有些只有年份或年月。想搜他說過的話，請用": [
  "",
  "类型依标题关键字自动归类，可能不准。日期有些只有年份或年月。想搜他说过的话，请用",
  "Types are guessed from title keywords and may be off. Some dates have only a year or month. To search what he said, use "
 ],
 "{n} 筆資料：{n} 支公開影片＋{n} 場財報會逐字稿，其中 {n} 支影片有中文精讀。點進去：影片在上，精讀在下，接著是逐字稿與已核對原話。": [
  "",
  "{n} 条资料：{n} 支公开视频＋{n} 场财报会逐字稿，其中 {n} 支视频有中文精读。点进去：视频在上，精读在下，接着是逐字稿与已核对原话。",
  "{n} records: {n} public videos plus {n} earnings-call transcripts; {n} videos have a Chinese deep read. Open one: video on top, deep read below, then the transcript and verified quotes."
 ],
 "原話 {n} 句 · 承諾／預測 {n} · 決策 {n}": [
  "",
  "原话 {n} 句 · 承诺／预测 {n} · 决策 {n}",
  "{n} quotes · {n} commitments/predictions · {n} decisions"
 ],
 "有精讀（{n}）": [
  "",
  "有精读（{n}）",
  "With deep read ({n})"
 ],
 "{n} 支公開影片": [
  "",
  "{n} 支公开视频",
  "{n} public videos"
 ],
 "中文精讀": [
  "",
  "中文精读",
  "Chinese deep read"
 ],
 "帶講者的逐字稿": [
  "",
  "带讲者的逐字稿",
  "Transcript with speakers"
 ],
 "抽出的發言（{n}）": [
  "",
  "抽出的发言（{n}）",
  "Extracted quotes ({n})"
 ],
 "摘要": [
  "",
  "",
  "Summary"
 ],
 "在 YouTube 觀看": [
  "",
  "在 YouTube 观看",
  "Watch on YouTube"
 ],
 "打開原文連結": [
  "",
  "打开原文链接",
  "Open the source"
 ],
 "本片沒有精讀。不另寫一篇。": [
  "",
  "本片没有精读。不另写一篇。",
  "No deep read for this video. None is made up."
 ],
 "中文精讀由 AI 改寫，非官方翻譯；引言以下方「抽出的發言」（已逐字核對）為準。精讀就在這支影片下面，不是另一個站。": [
  "",
  "中文精读由 AI 改写，非官方翻译；引言以下方「抽出的发言」（已逐字核对）为准。精读就在这支影片下面，不是另一个站。",
  "The Chinese deep read is an AI rewrite, not an official translation; the \"Extracted quotes\" below (checked word for word) are authoritative."
 ],
 "已抽取原話": [
  "",
  "已抽取原话",
  "Quotes extracted"
 ],
 "部分與他片重複": [
  "",
  "部分与他片重复",
  "Partly duplicated elsewhere"
 ],
 "原話已併入他片": [
  "",
  "原话已并入他片",
  "Quotes merged into another video"
 ],
 "同場重複上傳": [
  "",
  "同场重复上传",
  "Duplicate upload"
 ],
 "財報會影片版": [
  "",
  "财报会视频版",
  "Earnings call video"
 ],
 "無黃仁勳發言": [
  "",
  "无黄仁勋发言",
  "No Jensen speech"
 ],
 "重播，無新內容": [
  "",
  "重播，无新内容",
  "Replay, nothing new"
 ],
 "中文精讀（本片沒有）": [
  "",
  "中文精读（本片没有）",
  "Chinese deep read (none for this video)"
 ],
 "抽出的發言": [
  "",
  "抽出的发言",
  "Extracted quotes"
 ],
 "黃仁勳原話": [
  "",
  "黄仁勋原话",
  "Jensen Huang quotes"
 ],
 "搜原話": [
  "",
  "搜原话",
  "Search quotes"
 ],
 "全部主題": [
  "",
  "全部主题",
  "All themes"
 ],
 "生成海報": [
  "",
  "生成海报",
  "Make poster"
 ],
 "下載 PNG": [
  "",
  "下载 PNG",
  "Download PNG"
 ],
 "關閉": [
  "",
  "关闭",
  "Close"
 ],
 "複製": [
  "",
  "复制",
  "Copy"
 ],
 "已複製": [
  "",
  "已复制",
  "Copied"
 ],
 "複製失敗": [
  "",
  "复制失败",
  "Copy failed"
 ],
 "載入更多": [
  "",
  "加载更多",
  "Load more"
 ],
 "譯文未校": [
  "",
  "译文未校",
  "Translation unreviewed"
 ],
 "無時間戳（財報會）": [
  "",
  "无时间戳（财报会）",
  "No timestamp (earnings call)"
 ],
 "原文": [
  "",
  "",
  "Source"
 ],
 "先看較短、適合海報的句子（{n} 句）": [
  "",
  "先看较短、适合海报的句子（{n} 句）",
  "Short, poster-friendly quotes first ({n})"
 ],
 "顯示 {n} / {n} 句": [
  "",
  "显示 {n} / {n} 句",
  "Showing {n} / {n} quotes"
 ],
 "語錄海報": [
  "",
  "语录海报",
  "Quote poster"
 ],
 "例如 full production、台積電": [
  "",
  "例如 full production、台积电",
  "e.g. full production, TSMC"
 ],
 "例如：台積電、加速運算、30 days": [
  "",
  "例如：台积电、加速运算、30 days",
  "e.g. TSMC, accelerated computing, 30 days"
 ],
 "沒有找到。": [
  "",
  "没有找到。",
  "Nothing found."
 ],
 "要比較的詞": [
  "",
  "要比较的词",
  "Terms to compare"
 ],
 "例如：tsmc, china": [
  "",
  "",
  "e.g. tsmc, china"
 ],
 "比較": [
  "",
  "比较",
  "Compare"
 ],
 "自己比一比": [
  "",
  "",
  "Compare your own terms"
 ],
 "預言與承諾追蹤": [
  "",
  "预言与承诺追踪",
  "Predictions & commitments tracker"
 ],
 "全部": [
  "",
  "",
  "All"
 ],
 "說的年份": [
  "",
  "说的年份",
  "Year said"
 ],
 "狀態": [
  "",
  "状态",
  "Status"
 ],
 "全部（皆 Not checked）": [
  "",
  "",
  "All (all Not checked)"
 ],
 "期限已過・未查證": [
  "",
  "期限已过・未查证",
  "Past deadline · unchecked"
 ],
 "查證候選": [
  "",
  "查证候选",
  "Check candidate"
 ],
 "結果：尚未查證。": [
  "",
  "结果：尚未查证。",
  "Result: not checked yet."
 ],
 "承諾": [
  "",
  "承诺",
  "Commitment"
 ],
 "聲稱": [
  "",
  "声称",
  "Claim"
 ],
 "待查聲稱": [
  "",
  "待查声称",
  "Claim to verify"
 ],
 "例如 Rubin、2030、robot": [
  "",
  "",
  "e.g. Rubin, 2030, robot"
 ],
 "顯示 {n} / {n} 筆": [
  "",
  "显示 {n} / {n} 筆",
  "Showing {n} / {n}"
 ],
 "「黃仁勳時間」：還不能算": [
  "",
  "「黄仁勋时间」：还不能算",
  "\"Jensen time\": not computable yet"
 ],
 "逐條清單": [
  "",
  "逐条清单",
  "Full list"
 ],
 "資料洞察": [
  "",
  "数据洞察",
  "Data insights"
 ],
 "研究專題": [
  "",
  "研究专题",
  "Research feature"
 ],
 "黃仁勳在關心什麼": [
  "",
  "黄仁勋在关心什么",
  "What Jensen Huang cares about"
 ],
 "用數字看黃仁勳": [
  "",
  "用数字看黄仁勋",
  "Jensen Huang in numbers"
 ],
 "話題熱力圖": [
  "",
  "话题热力图",
  "Topic heatmap"
 ],
 "他嘴裡的公司與人": [
  "",
  "他嘴里的公司与人",
  "Companies and people he mentions"
 ],
 "他嘴裡的未來": [
  "",
  "他嘴里的未来",
  "The future in his words"
 ],
 "已知缺口": [
  "",
  "",
  "Known gaps"
 ],
 "判讀標籤": [
  "",
  "判读标签",
  "Judgement labels"
 ],
 "證據等級": [
  "",
  "证据等级",
  "Evidence grades"
 ],
 "他最常用的詞": [
  "",
  "他最常用的词",
  "His most-used words"
 ],
 "他反覆說的片語": [
  "",
  "他反复说的短语",
  "Phrases he repeats"
 ],
 "從原話看這個人": [
  "",
  "从原话看这个人",
  "Reading the person from his words"
 ],
 "他談什麼": [
  "",
  "他谈什么",
  "What he talks about"
 ],
 "怎麼算的": [
  "",
  "怎么算的",
  "How this is computed"
 ],
 "統計範圍": [
  "",
  "统计范围",
  "Scope"
 ],
 "返回主題": [
  "",
  "返回主题",
  "Back to themes"
 ],
 "看趨勢": [
  "",
  "看趋势",
  "See trends"
 ],
 "返回列表": [
  "",
  "",
  "Back to list"
 ],
 "看人物卡": [
  "",
  "",
  "See persona card"
 ],
 "關鍵詞歸類": [
  "",
  "关键词归类",
  "Keyword-based"
 ],
 "抽取標註": [
  "",
  "抽取标注",
  "Extraction tags"
 ],
 "人物卡（12 張）": [
  "",
  "人物卡（12 张）",
  "Persona cards (12)"
 ],
 "1. 觀察": [
  "",
  "1. 观察",
  "1. Observation"
 ],
 "2. 證據": [
  "",
  "2. 证据",
  "2. Evidence"
 ],
 "3. 反例與限制": [
  "",
  "3. 反例与限制",
  "3. Counterexamples & limits"
 ],
 "4. 推論強度與判讀": [
  "",
  "4. 推论强度与判读",
  "4. Strength of inference"
 ],
 "承諾與預測": [
  "",
  "承诺与预测",
  "Commitments & predictions"
 ],
 "一句話看懂這個人": [
  "",
  "一句话看懂这个人",
  "The person in one sentence"
 ],
 "十二句摘要": [
  "",
  "",
  "Twelve-line summary"
 ],
 "原話的年份分布": [
  "",
  "原话的年份分布",
  "Quotes by year"
 ],
 "已核對的黃仁勳原話": [
  "",
  "已核对的黄仁勋原话",
  "Verified Jensen Huang quotes"
 ],
 "有抽到原話的影片": [
  "",
  "有抽到原话的影片",
  "Videos with quotes"
 ],
 "承諾／預測": [
  "",
  "承诺／预测",
  "Commitments / predictions"
 ],
 "可分析影片": [
  "",
  "",
  "Analysable videos"
 ],
 "決策紀錄": [
  "",
  "决策纪录",
  "Decision records"
 ],
 "已核對原話": [
  "",
  "已核对原话",
  "Verified quotes"
 ],
 "小時影片": [
  "",
  "小时影片",
  "Hours of video"
 ],
 "INTERPRETATION": [
  "",
  "",
  "INTERPRETATION"
 ],
 "說明": [
  "",
  "说明",
  "Note"
 ],
 "AI 工廠與資料中心需求": [
  "",
  "AI 工厂与数据中心需求",
  "AI factories & data-center demand"
 ],
 "加速運算與 CUDA 平台": [
  "",
  "加速计算与 CUDA 平台",
  "Accelerated computing & CUDA"
 ],
 "產品世代與量產": [
  "",
  "产品世代与量产",
  "Product generations & ramp"
 ],
 "台積電、供應鏈與台灣": [
  "",
  "台积电、供应链与台湾",
  "TSMC, supply chain & Taiwan"
 ],
 "中國與出口管制": [
  "",
  "中国与出口管制",
  "China & export controls"
 ],
 "政府、主權 AI 與政策": [
  "",
  "政府、主权 AI 与政策",
  "Government, sovereign AI & policy"
 ],
 "機器人與實體 AI": [
  "",
  "机器人与实体 AI",
  "Robotics & physical AI"
 ],
 "自駕與汽車": [
  "",
  "自驾与汽车",
  "Autonomy & automotive"
 ],
 "遊戲、PC 與繪圖": [
  "",
  "游戏、PC 与图形",
  "Gaming, PC & graphics"
 ],
 "軟體、開源與模型": [
  "",
  "软件、开源与模型",
  "Software, open source & models"
 ],
 "AI 與工作、教育": [
  "",
  "AI 与工作、教育",
  "AI, work & education"
 ],
 "能源與電力": [
  "",
  "能源与电力",
  "Energy & power"
 ],
 "量子運算": [
  "",
  "量子计算",
  "Quantum computing"
 ],
 "醫療、生物與科學": [
  "",
  "医疗、生物与科学",
  "Healthcare, biology & science"
 ],
 "創業、倒閉與生存": [
  "",
  "创业、倒闭与生存",
  "Startups, failure & survival"
 ],
 "產品路線圖與量產時程": [
  "",
  "产品路线图与量产时程",
  "Roadmap & production timelines"
 ],
 "AI 需求與資料中心投資": [
  "",
  "AI 需求与数据中心投资",
  "AI demand & data-center investment"
 ],
 "AI 與社會（工作、能源、安全、AGI）": [
  "",
  "AI 与社会（工作、能源、安全、AGI）",
  "AI & society (jobs, energy, safety, AGI)"
 ],
 "開源與軟體": [
  "",
  "开源与软件",
  "Open source & software"
 ],
 "遊戲與 PC": [
  "",
  "游戏与 PC",
  "Gaming & PC"
 ],
 "財務與營收": [
  "",
  "财务与营收",
  "Finance & revenue"
 ],
 "主權 AI 與國家合作": [
  "",
  "主权 AI 与国家合作",
  "Sovereign AI & national partnerships"
 ],
 "量子": [
  "",
  "",
  "Quantum"
 ],
 "產品路線圖與量產時程（{n}）": [
  "",
  "产品路线图与量产时程（{n}）",
  "Roadmap & production timelines ({n})"
 ],
 "其他（{n}）": [
  "",
  "",
  "Other ({n})"
 ],
 "訪談／對談（{n}）": [
  "",
  "访谈／对谈（{n}）",
  "Interview / conversation ({n})"
 ],
 "演講／發表（{n}）": [
  "",
  "演讲／发布（{n}）",
  "Talk / keynote ({n})"
 ],
 "財報會（{n}）": [
  "",
  "财报会（{n}）",
  "Earnings call ({n})"
 ],
 "AI 需求與資料中心投資（{n}）": [
  "",
  "AI 需求与数据中心投资（{n}）",
  "AI demand & data-center investment ({n})"
 ],
 "自駕與汽車（{n}）": [
  "",
  "自驾与汽车（{n}）",
  "Autonomy & automotive ({n})"
 ],
 "AI 與社會（工作、能源、安全、AGI）（{n}）": [
  "",
  "AI 与社会（工作、能源、安全、AGI）（{n}）",
  "AI & society (jobs, energy, safety, AGI) ({n})"
 ],
 "開源與軟體（{n}）": [
  "",
  "开源与软件（{n}）",
  "Open source & software ({n})"
 ],
 "機器人與實體 AI（{n}）": [
  "",
  "机器人与实体 AI（{n}）",
  "Robotics & physical AI ({n})"
 ],
 "遊戲與 PC（{n}）": [
  "",
  "游戏与 PC（{n}）",
  "Gaming & PC ({n})"
 ],
 "中國與出口管制（{n}）": [
  "",
  "中国与出口管制（{n}）",
  "China & export controls ({n})"
 ],
 "財務與營收（{n}）": [
  "",
  "财务与营收（{n}）",
  "Finance & revenue ({n})"
 ],
 "主權 AI 與國家合作（{n}）": [
  "",
  "主权 AI 与国家合作（{n}）",
  "Sovereign AI & national partnerships ({n})"
 ],
 "量子（{n}）": [
  "",
  "",
  "Quantum ({n})"
 ],
 "{n}（{n} 句）": [
  "",
  "",
  "{n} ({n} quotes)"
 ],
 "{n}：{n} 句": [
  "",
  "",
  "{n}: {n} quotes"
 ],
 "從原話看這個人（{n} 條）": [
  "",
  "从原话看这个人（{n} 条）",
  "The person in his own words ({n})"
 ],
 "他談什麼（{n} 條）": [
  "",
  "他谈什么（{n} 条）",
  "What he talks about ({n})"
 ],
 "占各期原話比例（2003–10→2026）": [
  "",
  "占各期原话比例（2003–10→2026）",
  "Share of quotes per period (2003–10 → 2026)"
 ],
 "歸類規則：": [
  "",
  "归类规则：",
  "Classification rule:"
 ],
 "主題 · ·": [
  "",
  "主题 · ·",
  "Theme · ·"
 ],
 "主題 ·": [
  "",
  "主题 ·",
  "Theme ·"
 ],
 "人物卡 ·": [
  "",
  "",
  "Persona card ·"
 ],
 "標題": [
  "",
  "标题",
  "Title"
 ],
 "日期": [
  "",
  "",
  "Date"
 ],
 "頻道": [
  "",
  "频道",
  "Channel"
 ],
 "長度": [
  "",
  "长度",
  "Length"
 ],
 "原話": [
  "",
  "原话",
  "Quote"
 ],
 "物件": [
  "",
  "对象",
  "Object"
 ],
 "合計": [
  "",
  "合计",
  "Total"
 ],
 "詞": [
  "",
  "词",
  "Word"
 ],
 "次": [
  "",
  "",
  "times"
 ],
 "片語": [
  "",
  "短语",
  "Phrase"
 ],
 "句": [
  "",
  "",
  "quotes"
 ],
 "研究維度": [
  "",
  "研究维度",
  "Dimension"
 ],
 "發言類型": [
  "",
  "发言类型",
  "Statement type"
 ],
 "講者信心": [
  "",
  "讲者信心",
  "Speaker confidence"
 ],
 "來自哪些頻道（前 12）": [
  "",
  "来自哪些频道（前 12）",
  "Top 12 channels"
 ],
 "最長的十場（有抽到原話的影片）": [
  "",
  "最长的十场（有抽到原话的视频）",
  "Ten longest videos (with extracted quotes)"
 ],
 "每年留下了多少影片": [
  "",
  "",
  "Videos per year"
 ],
 "他在哪一年說出口": [
  "",
  "他在哪一年说出口",
  "Year it was said"
 ],
 "他給的期限落在哪一年": [
  "",
  "他给的期限落在哪一年",
  "Year of the deadline he gave"
 ],
 "優先查證的 20 筆": [
  "",
  "优先查证的 20 笔",
  "20 items to check first"
 ],
 "該期原話數": [
  "",
  "该期原话数",
  "Quotes in period"
 ],
 "對象": [
  "",
  "对象",
  "Subject"
 ],
 "各期": [
  "",
  "",
  "Per period"
 ],
 "最多": [
  "",
  "",
  "Most"
 ],
 "例句": [
  "",
  "",
  "Example"
 ],
 "影片": [
  "",
  "视频",
  "Videos"
 ],
 "中國 vs 美國": [
  "",
  "中国 vs 美国",
  "China vs US"
 ],
 "機器人 vs 自駕": [
  "",
  "机器人 vs 自驾",
  "Robots vs autonomy"
 ],
 "台積電": [
  "",
  "台积电",
  "TSMC"
 ],
 "倒閉": [
  "",
  "倒闭",
  "Going bankrupt"
 ],
 "員工": [
  "",
  "员工",
  "Employees"
 ],
 "推論強": [
  "",
  "推论强",
  "Strong inference"
 ],
 "推論中等": [
  "",
  "推论中等",
  "Moderate inference"
 ],
 "推論弱": [
  "",
  "推论弱",
  "Weak inference"
 ],
 "私人自述／驅動力": [
  "",
  "私人自述／驱动力",
  "Private self-description / drive"
 ],
 "怎麼談失敗與錯誤": [
  "",
  "怎么谈失败与错误",
  "On failure & mistakes"
 ],
 "怎麼做決策": [
  "",
  "怎么做决策",
  "How he decides"
 ],
 "對員工": [
  "",
  "对员工",
  "Toward employees"
 ],
 "對夥伴": [
  "",
  "对伙伴",
  "Toward partners"
 ],
 "對競爭者": [
  "",
  "对竞争者",
  "Toward competitors"
 ],
 "對政府": [
  "",
  "对政府",
  "Toward governments"
 ],
 "數字與說服技巧": [
  "",
  "数字与说服技巧",
  "Numbers & persuasion"
 ],
 "不同聽眾前說法是否一致": [
  "",
  "不同听众前说法是否一致",
  "Consistency across audiences"
 ],
 "私人自述": [
  "",
  "",
  "Private self-description"
 ],
 "預測與自我評價": [
  "",
  "预测与自我评价",
  "Predictions & self-assessment"
 ],
 "價值觀": [
  "",
  "价值观",
  "Values"
 ],
 "承諾與預測追蹤": [
  "",
  "承诺与预测追踪",
  "Commitments & predictions tracker"
 ],
 "全部 Not checked": [
  "",
  "",
  "All Not checked"
 ],
 "觀察→證據→反例→強度": [
  "",
  "观察→证据→反例→强度",
  "Observation → evidence → counterexample → strength"
 ],
 "可驗證條件：": [
  "",
  "可验证条件：",
  "Verifiable condition: "
 ],
 "跟黃仁勳、輝達有關的最新消息": [
  "",
  "跟黄仁勋、辉达有关的最新消息",
  "Latest on Jensen Huang and NVIDIA"
 ],
 "從 AISTOCKMAP 新聞牆與爆文雷達抓新消息，先用關鍵字粗篩，再由本地模型判斷是否相關，並用原文寫一句摘要。標題、連結、時間都來自原文，沒有另行編寫新聞。": [
  "",
  "从 AISTOCKMAP 新闻墙与爆文雷达抓新消息，先用关键字粗筛，再由本地模型判断是否相关，并用原文写一句摘要。标题、链接、时间都来自原文，没有另行编写新闻。",
  "Items are pulled from the AISTOCKMAP news wall and the viral radar, keyword-filtered, then a local model judges relevance and writes one-sentence summaries from the source text only. Titles, links and times come from the originals; nothing is invented."
 ],
 "摘要由本地模型依原文改寫，未新增事實；請以原始連結為準。": [
  "",
  "摘要由本地模型依原文改写，未新增事实；请以原始链接为准。",
  "Summaries are local-model rewrites of the source text only, with no added facts; treat the original link as authoritative."
 ],
 "查看全部": [
  "",
  "",
  "See all"
 ],
 "新聞牆": [
  "",
  "新闻墙",
  "News wall"
 ],
 "爆文雷達": [
  "",
  "爆文雷达",
  "Viral radar"
 ],
 "目前沒有符合的新消息。": [
  "",
  "目前没有符合的新消息。",
  "No matching updates yet."
 ],
 "讀不到最新動態資料（請用 http 預覽，不要用 file://）。": [
  "",
  "读不到最新动态资料（请用 http 预览，不要用 file://）。",
  "Could not load the updates file (open over http, not file://)."
 ],
 "X 爆點與新聞可報": [
  "",
  "X 爆点与新闻可报",
  "X hot topics and reportable news"
 ],
 "兩條線分開看。X 爆點是爆文雷達裡正在討論的主題，討論量用雷達數字，摘要只改寫原文。新聞可報清單只放跟 AI 工廠實體瓶頸（CoWoS、HBM、CPO、電力、載板等）以及卡在這些瓶頸上的台美供應商有關的則；生活、政治、加密貨幣、泛總經不報。若一則新聞同時是 X 爆點，會加權排前。": [
  "",
  "两条线分开看。X 爆点是爆文雷达里正在讨论的主题，讨论量用雷达数字，摘要只改写原文。新闻可报清单只放跟 AI 工厂实体瓶颈（CoWoS、HBM、CPO、电力、载板等）以及卡在这些瓶颈上的台美供应商有关的则；生活、政治、加密货币、泛总经不报。若一则新闻同时是 X 爆点，会加权排前。",
  "Two tracks. X hot topics are themes currently moving on the viral radar; volumes come from radar counts, and summaries only rephrase the posts. The reportable-news list only keeps items about physical AI-factory bottlenecks (CoWoS, HBM, CPO, power, substrates, and similar) and the Taiwan/US suppliers stuck on them. Lifestyle, politics, crypto and broad macro are out. News that is also an X hot topic is ranked higher."
 ],
 "X 爆點": [
  "",
  "X 爆点",
  "X hot topics"
 ],
 "新聞可報清單": [
  "",
  "新闻可报清单",
  "Reportable news"
 ],
 "新聞可報": [
  "",
  "新闻可报",
  "Reportable"
 ],
 "可報": [
  "",
  "可报",
  "Report"
 ],
 "不用報": [
  "",
  "不用报",
  "Skip"
 ],
 "亦為 X 爆點": [
  "",
  "亦为 X 爆点",
  "Also an X hot topic"
 ],
 "目前沒有歸納出 X 爆點。": [
  "",
  "目前没有归纳出 X 爆点。",
  "No X hot topics clustered yet."
 ],
 "目前沒有可報的新聞。": [
  "",
  "目前没有可报的新闻。",
  "No reportable news yet."
 ],
 "摘要與原因由本地模型依原文改寫，未新增事實；請以原始連結為準。": [
  "",
  "摘要与原因由本地模型依原文改写，未新增事实；请以原始链接为准。",
  "Summaries and reasons are local-model rewrites of the source text only, with no added facts; treat the original link as authoritative."
 ],
 "本篇段落": [
  "",
  "",
  "In this essay"
 ],
 "點段落標題或側欄可跳到該節。": [
  "",
  "点段落标题或侧栏可跳到该节。",
  "Tap a heading or the section list to jump."
 ],
 "跳到內容": [
  "",
  "跳到内容",
  "Skip to content"
 ],
 "回公開站": [
  "",
  "回公开站",
  "Back to public site"
 ]
};
  var IDX = {}; ORDER.forEach(function (l, i) { IDX[l] = i; });
  function esc(s) { return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }
  // 含 {n} 的條目 → 數字樣式
  var PATS = [];
  Object.keys(DICT).forEach(function (k) {
    if (k.indexOf('{n}') < 0) return;
    var re = new RegExp('^' + esc(k).replace(/\\\{n\\\}/g, '(\\d[\\d,]*)') + '$');
    PATS.push([re, DICT[k]]);
  });
  var cur = 'zh-TW';
  function detectLang() {
    try {
      var m = new URLSearchParams(location.search).get('lang');
      if (m) { m = m.toLowerCase(); if (m.indexOf('zh-tw') === 0 || m.indexOf('zh-hant') === 0 || m.indexOf('zh-hk') === 0) return 'zh-TW'; if (m.indexOf('zh') === 0) return 'zh'; if (m.indexOf('en') === 0) return 'en'; }
    } catch (e) {}
    try { var saved = localStorage.getItem('jh-lang'); if (saved && IDX[saved] !== undefined) return saved; } catch (e) {}
    if (USE_BROWSER_LANG) {
      var langs = navigator.languages || [navigator.language || 'zh-TW'];
      for (var k = 0; k < langs.length; k++) {
        var L = (langs[k] || '').toLowerCase();
        if (!L || (L === 'en-us' && langs.length > 1)) continue;
        if (L.indexOf('zh') === 0) { return (L.indexOf('hant') >= 0 || L.indexOf('tw') >= 0 || L.indexOf('hk') >= 0 || L.indexOf('mo') >= 0) ? 'zh-TW' : 'zh'; }
        if (L.indexOf('en') === 0) return 'en';
      }
    }
    return 'zh-TW';
  }
  cur = detectLang();
  var SKIP = 'script,style,noscript,.q-en,.q-zh,.essay-body,.essay-h,.essay-sub,.essay-toc,.p,.vc-title,blockquote,.why,td.ex,.ep-head h1,.src,.evidence .q-en,.stmt,.quote-item .q-en,.quote-item .q-zh,.news-title,.news-sum,.news-origin,.news-time,.news-item,.news-reason,.news-links,.theme-item';
  var ORIG = new WeakMap();
  function cacheOrig(root) { var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null, false), n; while ((n = w.nextNode())) { if (!ORIG.has(n)) ORIG.set(n, n.nodeValue); } }
  function translateText(orig) {
    var i = IDX[cur]; if (i === 0) return orig;
    var whole = orig.trim(); if (!whole) return orig;
    var ent = DICT[whole];
    if (ent && ent[i]) return orig.replace(whole, ent[i]);
    for (var p = 0; p < PATS.length; p++) {
      var m = whole.match(PATS[p][0]);
      if (m && PATS[p][1][i]) { var c = 0, out = PATS[p][1][i].replace(/\{n\}/g, function () { return m[++c]; }); return orig.replace(whole, out); }
    }
    return orig;
  }
  function translateFromOrig(root) {
    var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null, false), n;
    while ((n = w.nextNode())) {
      var p = n.parentElement; if (!p || p.closest(SKIP)) continue;
      try { var orig = ORIG.has(n) ? ORIG.get(n) : n.nodeValue; if (!ORIG.has(n)) ORIG.set(n, orig); var next = translateText(orig); if (next !== n.nodeValue) n.nodeValue = next; } catch (e) {}
    }
    var els = []; if (root.nodeType === 1 && root.matches && root.matches('[aria-label],[title],[placeholder],[alt]')) els.push(root);
    if (root.querySelectorAll) Array.prototype.push.apply(els, root.querySelectorAll('[aria-label],[title],[placeholder],[alt]'));
    els.forEach(function (el) {
      if (el.closest(SKIP)) return;
      ['aria-label', 'title', 'placeholder', 'alt'].forEach(function (a) {
        var v = el.getAttribute(a); if (!v) return; var k = '__i18n_' + a, orig = el.getAttribute(k);
        if (orig === null) { orig = v; el.setAttribute(k, orig); }
        var tr = translateText(orig); if (tr !== v) el.setAttribute(a, tr);
      });
    });
    // <option> 與 value 不動，只翻文字節點（上面已處理）
  }
  function setLang(lang) {
    if (IDX[lang] === undefined) lang = 'zh-TW';
    cur = lang;
    try { localStorage.setItem('jh-lang', lang); } catch (e) {}
    document.documentElement.setAttribute('lang', LANG_ATTR[lang]);
    cacheOrig(document.body); translateFromOrig(document.body); syncSwitcher();
    try { document.dispatchEvent(new CustomEvent('i18n:change', { detail: { lang: lang } })); } catch (e) {}
  }
  function syncSwitcher() {
    var btn = document.getElementById('i18nBtn');
    if (btn) { if (!btn.querySelector('svg')) btn.innerHTML = ICON_LANG; btn.setAttribute('title', LABELS[cur]); btn.setAttribute('aria-label', LABELS[cur]); var s = btn.querySelector('.i18n-cur'); if (s) s.textContent = LABELS[cur]; }
    Array.prototype.forEach.call(document.querySelectorAll('[data-lang]'), function (el) { var on = el.getAttribute('data-lang') === cur; el.setAttribute('aria-current', on ? 'true' : 'false'); el.classList.toggle('on', on); });
  }
  function buildSwitcher() {
    var host = document.querySelector('.mast-actions'); if (!host || document.getElementById('i18nPicker')) return;
    var wrap = document.createElement('div'); wrap.className = 'i18n-picker'; wrap.id = 'i18nPicker';
    var btn = document.createElement('button'); btn.type = 'button'; btn.className = 'i18n-btn'; btn.id = 'i18nBtn';
    btn.setAttribute('aria-haspopup', 'true'); btn.setAttribute('aria-expanded', 'false'); btn.innerHTML = ICON_LANG + '<span class="i18n-cur"></span>';
    var menu = document.createElement('div'); menu.className = 'i18n-menu'; menu.setAttribute('role', 'menu'); menu.hidden = true;
    ORDER.forEach(function (l) {
      var b = document.createElement('button'); b.type = 'button'; b.setAttribute('role', 'menuitem'); b.setAttribute('data-lang', l); b.textContent = LABELS[l];
      b.addEventListener('click', function (e) { e.stopPropagation(); setLang(l); menu.hidden = true; btn.setAttribute('aria-expanded', 'false'); });
      menu.appendChild(b);
    });
    btn.addEventListener('click', function (e) { e.stopPropagation(); menu.hidden = !menu.hidden; btn.setAttribute('aria-expanded', menu.hidden ? 'false' : 'true'); });
    document.addEventListener('click', function () { menu.hidden = true; btn.setAttribute('aria-expanded', 'false'); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') { menu.hidden = true; btn.setAttribute('aria-expanded', 'false'); } });
    wrap.appendChild(btn); wrap.appendChild(menu); host.insertBefore(wrap, host.firstChild); syncSwitcher();
  }
  var observer = null, observing = false;
  function observe(root) {
    if (!('MutationObserver' in window)) return;
    if (!observer) observer = new MutationObserver(function (records) {
      if (observing) return; observing = true;
      try { records.forEach(function (r) { r.addedNodes.forEach(function (n) {
        if (n.nodeType === 1) { cacheOrig(n); translateFromOrig(n); }
        else if (n.nodeType === 3) { var p = n.parentElement; if (p && !p.closest(SKIP)) { var o = n.nodeValue; ORIG.set(n, o); var nx = translateText(o); if (nx !== o) n.nodeValue = nx; } }
      }); }); } finally { observing = false; }
    });
    observer.observe(root, { childList: true, subtree: true });
  }
  function init() {
    document.documentElement.setAttribute('lang', LANG_ATTR[cur]);
    cacheOrig(document.body); if (cur !== 'zh-TW') translateFromOrig(document.body);
    buildSwitcher(); observe(document.body);
    document.addEventListener('i18n:refresh', function () { translateFromOrig(document.body); });
  }
  window.I18N = { t: function (k) { var e = DICT[k], i = IDX[cur]; return (e && e[i]) ? e[i] : k; }, get lang() { return cur; }, setLang: setLang, supported: ORDER.slice(), labels: LABELS, refresh: function () { try { translateFromOrig(document.body); } catch (e) {} } };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
