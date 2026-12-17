/* 語錄海報：純前端 canvas，1024×1024。QR 用本地 MIT 庫 assets/vendor/qrcode.js。 */
(function () {
  const CFG = () => (window.JH_CONFIG || {});
  const W = 1024, H = 1024;
  const BG = "#f4f0e6", INK = "#161616", MUTED = "#6a665c", FAINT = "#9a9588", RED = "#b13228", LINE = "#1a1a1a";
  const SERIF = '"Noto Serif CJK TC","Songti TC","STSong","PMingLiU","Noto Serif",serif';
  const SANS = '"Noto Sans CJK TC","PingFang TC","Noto Sans TC","Helvetica Neue",sans-serif';
  const LAT_ITAL = 'italic 400 1px "Noto Serif","Liberation Serif","Georgia","Times New Roman",serif';

  function el(html) {
    const d = document.createElement("div");
    d.innerHTML = html.trim();
    return d.firstElementChild;
  }
  function wrap(ctx, text, maxW) {
    const lines = [];
    for (const para of String(text || "").split(/\n/)) {
      const tokens = para.split(/(\s+)|(?=[\u3400-\u9fff\uf900-\ufaff])|(?<=[\u3400-\u9fff\uf900-\ufaff])/).filter((t) => t != null && t !== "");
      let line = "";
      for (const tok of tokens) {
        const trial = line + tok;
        if (line && ctx.measureText(trial).width > maxW) {
          const m = line.match(/^(.*[：:，,。．.；;、？！?!\s])(.*)$/);
          if (m && ctx.measureText(m[1]).width >= maxW * 0.4) {
            lines.push(m[1].replace(/\s+$/, ""));
            line = (m[2] + tok).replace(/^\s+/, "");
          } else {
            lines.push(line.replace(/\s+$/, ""));
            line = tok.replace(/^\s+/, "");
          }
        } else line = trial;
      }
      lines.push(line);
    }
    return lines;
  }
  function parseQuoteHost(node) {
    if (!node || !node.closest) return null;
    const host = node.closest(".evidence, .stmt, article.pred, .quote-item, [data-qid]");
    if (!host) return null;
    const enRaw = (host.querySelector(".q-en") && host.querySelector(".q-en").textContent) || host.dataset.en || "";
    const zhRaw = (host.querySelector(".q-zh") && host.querySelector(".q-zh").textContent) || host.dataset.zh || "";
    const en = enRaw.replace(/^[「\"“]+|[」\"”]+$/g, "").trim();
    const zh = zhRaw.replace(/^[「\"“]+|[」\"”]+$/g, "").trim();
    const yt = host.querySelector('a[href*="youtube.com"], a[href*="youtu.be"]');
    const srcA = host.querySelector('.src a[href^="video-"]');
    const tsEl = host.querySelector(".ts-link");
    const code = host.querySelector("code");
    const srcText = (host.querySelector(".src") && host.querySelector(".src").textContent) || "";
    const dateM = srcText.match(/(20\d{2}(?:-\d{2}(?:-\d{2})?)?)/);
    return {
      id: host.dataset.qid || (code && code.textContent) || "",
      en, zh,
      title: (srcA && srcA.textContent.trim()) || host.dataset.title || "",
      date: host.dataset.date || (dateM && dateM[1]) || "",
      timestamp: (tsEl && tsEl.textContent.trim()) || host.dataset.ts || "",
      watch: (yt && yt.href) || host.dataset.watch || "",
      page: (srcA && srcA.getAttribute("href")) || "",
      draft: true,
      fromSelection: false
    };
  }
  function posterUrl(p) {
    const c = CFG();
    if (c.BASE_URL && p.page) {
      try {
        return new URL(p.page, c.BASE_URL).href;
      } catch (e) {}
    }
    if (p.watch) return p.watch;
    return "";
  }
  async function readyFonts() {
    if (!document.fonts || !document.fonts.load) return;
    try {
      await Promise.all([
        document.fonts.load("700 36px " + SERIF),
        document.fonts.load("600 56px " + SERIF),
        document.fonts.load("400 18px " + SANS),
        document.fonts.load('italic 400 32px "Noto Serif"')
      ]);
    } catch (e) {}
  }
  function drawQr(ctx, url, x, y, size) {
    if (!url || typeof qrcode !== "function") return false;
    const qr = qrcode(0, "M");
    qr.addData(url);
    qr.make();
    const n = qr.getModuleCount();
    const quiet = 3;
    const cell = size / (n + quiet * 2);
    ctx.fillStyle = "#fff";
    ctx.fillRect(x, y, size, size);
    ctx.fillStyle = "#111";
    for (let r = 0; r < n; r++) {
      for (let c = 0; c < n; c++) {
        if (qr.isDark(r, c)) ctx.fillRect(x + (c + quiet) * cell, y + (r + quiet) * cell, cell + 0.4, cell + 0.4);
      }
    }
    return true;
  }
  function draw(canvas, p) {
    const c = CFG();
    const ctx = canvas.getContext("2d");
    canvas.width = W; canvas.height = H;
    ctx.fillStyle = BG; ctx.fillRect(0, 0, W, H);
    const pad = 80, right = W - pad, maxW = W - pad * 2;

    ctx.fillStyle = INK;
    ctx.font = '700 34px "Noto Serif","Liberation Serif",' + SERIF;
    ctx.textBaseline = "alphabetic";
    ctx.fillText(c.POSTER_HEADER || "JENSEN HUANG 全訪談", pad, 100);
    ctx.fillStyle = MUTED;
    ctx.font = "400 18px " + SANS;
    ctx.textAlign = "right";
    ctx.fillText(c.POSTER_KICKER || "黃仁勳原話", right, 100);
    ctx.textAlign = "left";
    ctx.strokeStyle = LINE; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.moveTo(pad, 122); ctx.lineTo(right, 122); ctx.stroke();
    ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(pad, 128); ctx.lineTo(right, 128); ctx.stroke();

    ctx.fillStyle = RED;
    ctx.font = "700 92px " + SERIF;
    ctx.fillText("“", pad - 6, 230);

    const zh = p.zh || "";
    const en = p.en || "";
    const midTop = 250, midBot = 740;
    let zhSize = zh.length <= 18 ? 56 : zh.length <= 32 ? 46 : zh.length <= 48 ? 38 : zh.length <= 72 ? 32 : 28;
    let enSize = 26;
    let zhLines, enLines, zhH, enH;
    function layout() {
      ctx.font = "600 " + zhSize + "px " + SERIF;
      zhLines = zh ? wrap(ctx, zh, maxW) : [];
      zhH = zhLines.length * zhSize * 1.35;
      ctx.font = 'italic 400 ' + enSize + 'px "Noto Serif","Liberation Serif","Georgia",serif';
      enLines = en ? wrap(ctx, en, maxW) : [];
      enH = enLines.length * enSize * 1.4;
    }
    layout();
    while (midTop + zhH + (zh && p.draft ? 28 : 0) + 16 + enH + 90 > midBot && (zhSize > 22 || enSize > 16)) {
      if (zhSize > 22) zhSize -= 2;
      if (enSize > 16) enSize -= 1;
      layout();
    }
    let y = midTop;
    ctx.fillStyle = INK;
    ctx.font = "600 " + zhSize + "px " + SERIF;
    ctx.textBaseline = "top";
    zhLines.forEach((ln) => { ctx.fillText(ln, pad, y); y += zhSize * 1.35; });
    if (zh && p.draft !== false) {
      y += 4;
      ctx.fillStyle = FAINT;
      ctx.font = "400 14px " + SANS;
      ctx.fillText("譯文未校", pad, y);
      y += 24;
    }
    y += 10;
    ctx.fillStyle = "#3a3832";
    ctx.font = 'italic 400 ' + enSize + 'px "Noto Serif","Liberation Serif","Georgia",serif';
    enLines.forEach((ln) => { ctx.fillText(ln, pad, y); y += enSize * 1.4; });
    y += 28;
    ctx.fillStyle = INK;
    ctx.font = "600 26px " + SERIF;
    ctx.fillText(c.ATTRIBUTION || "—— 黃仁勳", pad, y);
    y += 40;
    ctx.fillStyle = MUTED;
    ctx.font = "400 18px " + SANS;
    const srcBits = [];
    if (p.title) srcBits.push(p.title);
    if (p.date) srcBits.push(p.date);
    if (p.timestamp) srcBits.push(p.timestamp);
    const srcLine = srcBits.length ? srcBits.join(" · ") : (p.note || "");
    wrap(ctx, srcLine, maxW - (p.fromSelection ? 0 : 0)).forEach((ln) => { ctx.fillText(ln, pad, y); y += 26; });
    if (p.fromSelection) {
      ctx.fillStyle = FAINT;
      ctx.font = "400 14px " + SANS;
      ctx.fillText(p.fragment ? "節錄自已核對原話，非全句。" : "選取片段（此段不是一條獨立核對的引言）。", pad, y);
    }

    ctx.strokeStyle = "#d4cfc3"; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(pad, 778); ctx.lineTo(right, 778); ctx.stroke();

    const qrSize = 168, qrX = right - qrSize, qrY = 806;
    const url = posterUrl(p);
    const hasQr = drawQr(ctx, url, qrX, qrY, qrSize);

    ctx.fillStyle = INK;
    ctx.font = "700 30px " + SERIF;
    ctx.textBaseline = "top";
    ctx.fillText(c.SITE_NAME || "黃仁勳 全訪談", pad, 806);
    ctx.fillStyle = MUTED;
    ctx.font = "400 18px " + SANS;
    ctx.fillText(c.COUNTS_LINE || "", pad, 848);
    ctx.fillStyle = RED;
    ctx.font = "700 22px " + SANS;
    ctx.fillText(c.SITE_URL_TEXT || "［網站網址未定］", pad, 880);
    ctx.fillStyle = FAINT;
    ctx.font = "400 15px " + SANS;
    ctx.fillText(hasQr ? (c.QR_HINT || "長按識別二維碼，看原影片這一刻") : "沒有可指向的原片連結", pad, 916);

    return canvas;
  }

  function ensureModal() {
    let m = document.getElementById("poster-modal");
    if (m) return m;
    m = el('<div id="poster-modal" hidden role="dialog" aria-modal="true" aria-label="語錄海報"><div class="poster-box"><canvas id="poster-canvas" width="1024" height="1024"></canvas><div class="poster-actions"><button type="button" class="ng-go" data-act="dl">下載 PNG</button><button type="button" data-act="close">關閉</button><p class="notes" id="poster-note"></p></div></div></div>');
    document.body.appendChild(m);
    m.addEventListener("click", (e) => {
      if (e.target === m || e.target.dataset.act === "close") close();
      if (e.target.dataset.act === "dl") download();
    });
    document.addEventListener("keydown", (e) => { if (e.key === "Escape" && !m.hidden) close(); });
    return m;
  }
  let lastPayload = null;
  function close() { const m = document.getElementById("poster-modal"); if (m) m.hidden = true; }
  async function open(payload) {
    lastPayload = payload;
    const m = ensureModal();
    const canvas = document.getElementById("poster-canvas");
    await readyFonts();
    draw(canvas, payload);
    const c = CFG();
    const note = [];
    if (payload.zh && payload.draft !== false) note.push("中譯為 AI 初稿，未校對。");
    if (!c.BASE_URL) note.push("公開網址尚未決定，QR 指向 " + (payload.watch ? "YouTube 時間戳" : "（無影片連結）") + "。");
    if (payload.fromSelection && !payload.fragment) note.push("這是選取的片段，不是一條獨立核對的引言。");
    document.getElementById("poster-note").textContent = note.join(" ");
    m.hidden = false;
  }
  function download() {
    const canvas = document.getElementById("poster-canvas");
    if (!canvas) return;
    const id = (lastPayload && (lastPayload.id || "quote")) || "quote";
    const a = document.createElement("a");
    a.download = "jensen-quote-" + String(id).replace(/[^\w.-]+/g, "_") + ".png";
    a.href = canvas.toDataURL("image/png");
    a.click();
  }
  window.JH = window.JH || {};
  window.JH.poster = { open, close, draw, download, parseQuoteHost, posterUrl };
})();
