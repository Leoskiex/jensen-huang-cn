/* Design-mock interactions: tabs, ?t= ?p= ?z= deep links, ts-link seek, copy-with-citation. */
(function () {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));

  function fmt(sec) {
    sec = Math.max(0, Math.floor(Number(sec) || 0));
    const h = Math.floor(sec / 3600);
    const m = Math.floor((sec % 3600) / 60);
    const s = sec % 60;
    const pad = (n) => String(n).padStart(2, "0");
    return h ? `${h}:${pad(m)}:${pad(s)}` : `${m}:${pad(s)}`;
  }
  function parseT(v) {
    if (v == null || v === "") return null;
    if (/^\d+(\.\d+)?$/.test(v)) return Number(v);
    const p = String(v).split(":").map(Number);
    if (p.some(isNaN)) return null;
    if (p.length === 3) return p[0] * 3600 + p[1] * 60 + p[2];
    if (p.length === 2) return p[0] * 60 + p[1];
    return null;
  }
  function params() {
    return new URLSearchParams(location.search);
  }
  function setParam(k, v) {
    const u = new URL(location.href);
    if (v == null || v === "") u.searchParams.delete(k);
    else u.searchParams.set(k, v);
    history.replaceState(null, "", u);
  }


  /* reading settings: theme / font / size, persisted */
  (function () {
    const root = document.documentElement;
    function curSize() { const n = parseInt(root.dataset.size || "1", 10); return isNaN(n) ? 1 : n; }
    function apply() {
      $$(".reader-ctrl [data-theme]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.theme === (root.dataset.theme || "light"))));
      $$(".reader-ctrl [data-font]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.font === (root.dataset.font || "sans"))));
    }
    apply();
    document.addEventListener("click", (e) => {
      const t = e.target.closest(".reader-ctrl [data-theme], .reader-ctrl [data-font], .reader-ctrl [data-size]");
      if (!t) return;
      try {
        if (t.dataset.theme) { root.dataset.theme = t.dataset.theme; localStorage.setItem("jh-theme", t.dataset.theme); }
        if (t.dataset.font) { root.dataset.font = t.dataset.font; localStorage.setItem("jh-font", t.dataset.font); }
        if (t.dataset.size) {
          const n = Math.max(0, Math.min(3, curSize() + (t.dataset.size === "-1" ? -1 : 1)));
          root.dataset.size = String(n);
          localStorage.setItem("jh-size", String(n));
        }
      } catch (err) {}
      apply();
    });
  })();

  /* tabs */
  function showTab(id) {
    if (id === "essay") {
      setParam("tab", "essay");
      const el = $("#essay");
      if (el) el.scrollIntoView({ behavior: "smooth", block: "start" });
      return;
    }
    $$(".tabs button").forEach((b) => b.setAttribute("aria-selected", String(b.dataset.tab === id)));
    $$(".tab-panel").forEach((p) => {
      p.hidden = p.id !== "tab-" + id;
    });
    setParam("tab", id);
  }
  $$(".tabs button").forEach((b) => {
    b.addEventListener("click", () => showTab(b.dataset.tab));
  });
  $$(".ep-jump a").forEach((a) => {
    a.addEventListener("click", (ev) => {
      const href = a.getAttribute("href") || "";
      if (href === "#essay") return;
      if (href === "#transcript" || href === "#statements") {
        ev.preventDefault();
        showTab(href.slice(1));
        const more = $("#more");
        if (more) more.scrollIntoView({ behavior: "smooth", block: "start" });
      }
    });
  });

  /* YouTube player (or source-card fallback) */
  const player = $("#player");
  let ytReady = false;
  window.addEventListener("message", (ev) => {
    const origin = ev.origin || "";
    if (origin.indexOf("youtube") === -1) return;
    let d = ev.data;
    if (typeof d === "string") {
      try { d = JSON.parse(d); } catch (err) { return; }
    }
    if (d && (d.event === "onReady" || d.event === "infoDelivery" || d.event === "initialDelivery")) ytReady = true;
  });
  function seekYoutube(sec) {
    if (!player || !player.dataset.yt) return;
    const iframe = $("#yt", player) || $("#yt");
    const id = player.dataset.yt;
    if (!iframe || !id) return;
    const start = Math.max(0, Math.floor(sec));
    if (ytReady && iframe.contentWindow) {
      try {
        iframe.contentWindow.postMessage(JSON.stringify({ event: "command", func: "seekTo", args: [start, true] }), "*");
        iframe.contentWindow.postMessage(JSON.stringify({ event: "command", func: "playVideo", args: [] }), "*");
        return;
      } catch (err) {}
    }
    const origin = (location.protocol === "http:" || location.protocol === "https:") ? ("&origin=" + encodeURIComponent(location.origin)) : "";
    iframe.src = "https://www.youtube-nocookie.com/embed/" + id + "?enablejsapi=1&rel=0&modestbranding=1&start=" + start + "&autoplay=1" + origin;
  }
  function seekTo(sec, highlightSel) {
    if (!player) {
      if (highlightSel) {
        const el = $(highlightSel);
        if (el) el.scrollIntoView({ behavior: "smooth", block: "center" });
      }
      return;
    }
    const dur = Number(player.dataset.duration || 0) || 1;
    const t = Math.max(0, Math.min(dur || sec, sec));
    player.dataset.t = String(t);
    const bar = $(".facade-track i", player);
    if (bar) bar.style.width = (t / dur) * 100 + "%";
    const lab = $(".now-time", player);
    if (lab) lab.textContent = fmt(t);
    const hint = $(".player-links .seek-hint", document) || $(".player-links", document);
    if (hint && player.dataset.yt) {
      hint.setAttribute("data-seek", fmt(t));
    }
    seekYoutube(t);
    setParam("t", String(Math.floor(t)));
    $$(".p").forEach((p) => p.classList.toggle("hit", Number(p.dataset.t) === Math.floor(t) || (Number(p.dataset.t0) <= t && t < Number(p.dataset.t1))));
    if (highlightSel) {
      const el = $(highlightSel);
      if (el) {
        el.classList.add("hit");
        el.scrollIntoView({ behavior: "smooth", block: "center" });
      }
    }
  }
  $$(".ts-link").forEach((a) => {
    a.addEventListener("click", (e) => {
      const t = parseT(a.dataset.t || a.getAttribute("href"));
      if (t == null) return;
      e.preventDefault();
      const target = a.dataset.target;
      if (a.dataset.tab) showTab(a.dataset.tab);
      seekTo(t, target || (a.closest(".p") ? "#" + a.closest(".p").id : null));
    });
  });

  /* deep links */
  const q = params();
  const tab = q.get("tab");
  const hash = (location.hash || "").replace("#", "");
  if (tab === "essay" || hash === "essay") {
    setTimeout(() => { const el = $("#essay"); if (el) el.scrollIntoView({ block: "start" }); }, 40);
  } else if (tab && $(`.tabs button[data-tab="${tab}"]`)) {
    showTab(tab);
  } else if (hash === "transcript" || hash === "statements") {
    showTab(hash);
  }
  const t = parseT(q.get("t"));
  const z = q.get("z");
  const p = q.get("p");
  if (z && $("#z-" + z)) {
    const el = $("#z-" + z);
    el.classList.add("hit");
    setTimeout(() => el.scrollIntoView({ block: "center" }), 40);
  }
  if (p && $("#p-" + p)) {
    if ($(".tabs")) showTab("transcript");
    setTimeout(() => $("#p-" + p).scrollIntoView({ block: "center" }), 40);
  }
  if (t != null) {
    if ($(".tabs") && !z && (tab === "transcript" || (!tab && !p && hash !== "essay"))) {
      /* keep default; still seek the video on top */
    }
    if (tab === "transcript" || p) showTab("transcript");
    if (tab === "statements") showTab("statements");
    seekTo(t, p ? "#p-" + p : null);
  }

  /* filters */
  $$(".filters[data-filter]").forEach((box) => {
    box.addEventListener("click", (e) => {
      const b = e.target.closest("button[data-key]");
      if (!b) return;
      $$("button", box).forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
      const key = b.dataset.key;
      const sel = box.dataset.filter;
      $$(sel).forEach((card) => {
        if (key === "all") card.hidden = false;
        else {
          const hay = Object.values(card.dataset).join(" ");
          card.hidden = hay.split(/\s+/).indexOf(key) === -1;
        }
      });
    });
  });

  /* copy with citation */
  const bar = document.createElement("div");
  bar.className = "copy-bar";
  bar.innerHTML = '<button type="button" data-act="copy">複製</button><button type="button" data-act="poster">生成海報</button><button type="button" data-act="close">關閉</button>';
  document.body.appendChild(bar);
  let lastSel = "";
  let lastHost = null;
  function citeFor(node) {
    const host = node.closest("[data-cite]") || document.querySelector("[data-page-cite]");
    const page = document.querySelector("[data-page-cite]");
    const bits = [];
    const qel = node.closest("blockquote, .evidence, .stmt, .p, .side");
    if (qel) {
      const tsl = qel.querySelector(".ts-link, [data-t]");
      const t = tsl && (tsl.dataset.t || tsl.getAttribute("data-t"));
      bits.push("時間 " + (t ? (isNaN(t) ? t : fmt(t)) : "無時間戳"));
    }
    const title = page ? page.dataset.pageCite : document.title;
    bits.unshift(title || "黃仁勳 全訪談");
    const url = location.href;
    bits.push(url);
    return bits.join("\n");
  }
  document.addEventListener("mouseup", () => {
    const sel = window.getSelection();
    const text = sel ? String(sel.toString()).trim() : "";
    if (!text || text.length < 4) {
      bar.style.display = "none";
      return;
    }
    lastSel = text;
    lastHost = sel.anchorNode && sel.anchorNode.parentElement ? sel.anchorNode.parentElement : document.body;
    const r = sel.getRangeAt(0).getBoundingClientRect();
    bar.style.display = "flex";
    bar.style.left = Math.min(window.scrollX + r.left, window.scrollX + document.documentElement.clientWidth - 280) + "px";
    bar.style.top = window.scrollY + r.bottom + 8 + "px";
    bar.dataset.cite = citeFor(lastHost);
  });
  bar.addEventListener("mousedown", (e) => e.preventDefault());
  bar.addEventListener("click", async (e) => {
    const act = e.target.dataset.act;
    if (act === "close") { bar.style.display = "none"; return; }
    if (act === "copy") {
      const payload = "「" + lastSel + "」\n— " + (bar.dataset.cite || "");
      try { await navigator.clipboard.writeText(payload); e.target.textContent = "已複製"; setTimeout(() => { e.target.textContent = "複製"; }, 1200); }
      catch { e.target.textContent = "複製失敗"; }
    }
    if (act === "poster" && window.JH && JH.poster) {
      const parsed = lastHost && JH.poster.parseQuoteHost(lastHost);
      let payload;
      if (parsed && (parsed.en || parsed.zh)) {
        const frag = lastSel && parsed.en && lastSel.replace(/[「」""]/g, "").trim() && parsed.en.indexOf(lastSel.replace(/[「」""]/g, "").trim()) !== -1 && lastSel.replace(/[「」""]/g, "").trim() !== parsed.en;
        if (frag) {
          const isZh = /[㐀-鿿]/.test(lastSel);
          payload = Object.assign({}, parsed, { fromSelection: true, fragment: true, zh: isZh ? lastSel.replace(/[「」]/g, "").trim() : parsed.zh, en: isZh ? parsed.en : lastSel.replace(/[「」""]/g, "").trim() });
        } else payload = parsed;
      } else {
        const isZh = /[㐀-鿿]/.test(lastSel);
        payload = { en: isZh ? "" : lastSel, zh: isZh ? lastSel : "", title: (document.querySelector("[data-page-cite]") || {}).dataset && document.querySelector("[data-page-cite]").dataset.pageCite || document.title, date: "", timestamp: "", watch: "", page: "", draft: isZh, fromSelection: true, fragment: false, note: "選取片段，出處見本頁。", id: "selection" };
      }
      bar.style.display = "none";
      JH.poster.open(payload);
    }
  });
})();


  /* 最新動態導覽：現有頁不必重編，依 site.js 的 src 算出相對路徑（internal/ 會指到上層）。 */
  (function injectNewsNav() {
    return; /* 2026-12-16 Leo：最新動態（X 爆點）不是主網頁，先拿掉 */
    const main = document.querySelector(".nav-main");
    if (!main || main.querySelector("a[href$='news.html']")) return;
    const srcEl = document.querySelector("script[src*='assets/site.js']");
    const base = srcEl ? srcEl.getAttribute("src").replace(/assets\/site\.js(\?.*)?$/, "") : "";
    const href = base + "news.html";
    const a = document.createElement("a");
    a.href = href;
    a.textContent = "最新動態";
    const path = location.pathname || "";
    if (/(?:^|\/)news\.html$/.test(path)) a.setAttribute("aria-current", "page");
    main.appendChild(a);
  })();


  /* 全站頁尾＋PWA＋看過紀錄（2026-12-16）。既有頁不必重編；依 site.js 的 src 算出相對路徑（internal/ 指到上層）。 */
  (function injectFooter() {
    if (document.querySelector(".site-footer")) return;
    const srcEl = document.querySelector("script[src*='assets/site.js']");
    const base = srcEl ? srcEl.getAttribute("src").replace(/assets\/site\.js(\?.*)?$/, "") : "";
    const cfg = window.JH_CONFIG || {};
    const internal = /(^|\/)internal\//.test(location.pathname);
    if (internal) return;
    // 看過：打開影片頁就記下來
    const vm = (location.pathname || "").match(/video-([^\/]+)\.html$/);
    if (vm) { try { const S = JSON.parse(localStorage.getItem("jh-seen") || "{}") || {}; S[vm[1]] = Date.now(); localStorage.setItem("jh-seen", JSON.stringify(S)); } catch (e) {} }
    const span = 23;
    const a = (href, text, attrs) => '<a href="' + href + '"' + (attrs || "") + ">" + text + "</a>";
    const repo = (cfg.SOURCE_REPO_URL || "").trim();
    const gh = (cfg.GITHUB_URL || "").trim();
    const x = (cfg.X_URL || "https://x.com/Leoskie_L").trim();
    const f = document.createElement("footer");
    f.className = "site-footer";
    f.innerHTML = '<div class="wrap">' +
      '<div class="ft-top"><a class="ft-mark" href="' + base + 'index.html">黃仁勳 <span>全訪談</span></a><p class="ft-tag">把黃仁勳 ' + (cfg.FOOTER_SPAN || span) + ' 年的公開訪談，用中文認真讀一遍。</p></div>' +
      '<div class="ft-cols">' +
      '<nav class="ft-col" aria-label="瀏覽"><h2>瀏覽</h2>' +
        a(base + "index.html#lh-all", "全部影片") + a(base + "search.html", "文稿搜尋") + a(base + "index.html?f=essay", "中文精讀") + a(base + "trends.html", "話題趨勢") + a(base + "stats.html", "檔案數據") +
        a(base + "overview.html", "影片目錄") + a(base + "predictions.html", "預言追蹤") + a(base + "quotes.html", "語錄") + a(base + "themes.html", "全訪談分析") +
        '<button type="button" data-install>安裝為應用程式</button></nav>' +
      '<nav class="ft-col" aria-label="訂閱"><h2>訂閱</h2>' +
        a(base + "feed.xml", "RSS 全文訂閱") + '<button type="button" data-copy-feed>複製 RSS 網址</button>' +
        '<a class="ft-muted" href="https://silicon-valley.tech/jensen/" target="_blank" rel="noopener">資料來源：視頻檔案數據來自 silicon-valley.tech</a></nav>' +
      '<nav class="ft-col" aria-label="關於"><h2>關於</h2>' +
        a(base + "disclaimer.html", "免責聲明") + (repo ? a(repo, "開源程式碼", ' target="_blank" rel="noopener"') : '<span class="ft-disabled" aria-disabled="true" title="程式碼尚未公開">開源程式碼（即將公開）</span>') +
        a(base + "download.html", "下載語料") + a(base + "llms.txt", "llms.txt") + "</nav>" +
      '<div class="ft-col ft-support"><h2>支持這個專案</h2><p>一個人獨立製作，沒有廣告，也不收費。如果這裡的某篇精讀讓你有所收穫，歡迎請作者喝杯咖啡，讓它一直做下去。</p>' +
        '<div class="ft-actions">' + ((cfg.DONATE_URL || '').trim() ? '<button type="button" class="ft-btn" data-donate aria-haspopup="dialog">請我喝咖啡</button>' : '') + a(x, "關注 X", ' class="ft-btn ghost" target="_blank" rel="noopener"') +
        (gh ? a(gh, "GitHub", ' class="ft-btn ghost" target="_blank" rel="noopener"') : "") + "</div></div>" +
      "</div>" +
      '<div class="ft-bottom"><span>© 2026 Leoskie_L · 非官方站點，與 NVIDIA 及黃仁勳無隸屬關係</span><span>影片與文稿版權歸原權利方所有，本站不託管媒體文件，中文精讀由 AI 改寫，僅供學習參考 · 視頻檔案數據來自 <a href="https://silicon-valley.tech/jensen/" target="_blank" rel="noopener">silicon-valley.tech</a></span></div>' +
      "</div>";
    document.body.appendChild(f);
    // manifest link on every page
    if (!document.querySelector("link[rel='manifest']")) { const l = document.createElement("link"); l.rel = "manifest"; l.href = base + "manifest.webmanifest"; document.head.appendChild(l); }
    if (!document.querySelector("link[rel='apple-touch-icon']")) { const l = document.createElement("link"); l.rel = "apple-touch-icon"; l.href = base + "assets/icons/apple-touch-icon.png"; document.head.appendChild(l); }

    function modal(id, title, bodyHtml) {
      let m = document.getElementById(id);
      if (!m) {
        m = document.createElement("div"); m.id = id; m.className = "jh-modal"; m.hidden = true; m.setAttribute("role", "dialog"); m.setAttribute("aria-modal", "true");
        m.innerHTML = '<div class="jh-modal-card"><button type="button" class="jh-modal-close" aria-label="關閉">×</button><h3></h3><div class="jh-modal-body"></div></div>';
        document.body.appendChild(m);
        m.addEventListener("click", (ev) => { if (ev.target === m || ev.target.closest(".jh-modal-close")) m.hidden = true; });
      }
      m.querySelector("h3").textContent = title; m.querySelector(".jh-modal-body").innerHTML = bodyHtml; m.hidden = false;
    }
    let deferred = null;
    window.addEventListener("beforeinstallprompt", (ev) => { ev.preventDefault(); deferred = ev; });
    f.addEventListener("click", (ev) => {
      const t = ev.target;
      if (t.closest("[data-copy-feed]")) {
        const url = new URL(base + "feed.xml", location.href).href;
        const b = t.closest("[data-copy-feed]");
        const done = () => { b.textContent = "已複製 RSS 網址"; setTimeout(() => { b.textContent = "複製 RSS 網址"; }, 1800); };
        if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(url).then(done, () => modal("jhCopyModal", "RSS 網址", "<p><input readonly value='" + url + "' style='width:100%'></p>"));
        else modal("jhCopyModal", "RSS 網址", "<p><input readonly value='" + url + "' style='width:100%'></p>");
      } else if (t.closest("[data-install]")) {
        if (deferred) { deferred.prompt(); deferred.userChoice.finally(() => { deferred = null; }); }
        else modal("jhInstallModal", "安裝為應用程式", "<p>Chrome／Edge：點網址列右側的安裝圖示，或選單裡的「安裝…」「加到主畫面」。</p><p>Safari（Mac）：檔案 → 加入 Dock。iPhone／iPad：點「分享」→「加入主畫面」。</p>");
      } else if (t.closest("[data-donate]")) {
        const u = (cfg.DONATE_URL || "").trim();
        if (u) {
          // 2026-12-17：照 Elon 站 rewardModal 做法，開出 QR 彈窗（QR 由 build_coffee_qr.js 產生）
          const eu = u.replace(/"/g, "&quot;");
          modal("jhDonateModal", "謝謝你的支持",
            '<p class="jh-coffee-sub">每一份咖啡都會變成更多認真校過的精讀</p>' +
            '<img class="jh-coffee-qr" src="' + base + 'assets/coffee-qr.svg" alt="請我喝咖啡 QR code" width="220" height="220" loading="lazy">' +
            '<p class="jh-coffee-links">用手機相機掃描，或<a href="' + eu + '" target="_blank" rel="noopener">開啟 Buy Me a Coffee ↗</a></p>' +
            '<p class="jh-coffee-url"><a href="' + eu + '" target="_blank" rel="noopener">' + eu.replace(/^https?:\/\//, "") + '</a></p>' +
            '<p class="jh-coffee-act"><a class="ft-btn" href="' + eu + '" target="_blank" rel="noopener">請我喝咖啡</a></p>');
          const mm = document.getElementById("jhDonateModal"); mm.classList.add("jh-coffee-modal");
          setTimeout(() => { const c = mm.querySelector(".jh-modal-close"); if (c) c.focus(); }, 0);
        }
        else modal("jhDonateModal", "請我喝咖啡", "<p>謝謝你的支持！連結還在準備中，之後會放在這裡。</p>");
      }
    });
    if ("serviceWorker" in navigator && (location.protocol === "https:" || location.hostname === "localhost" || location.hostname === "127.0.0.1")) {
      window.addEventListener("load", () => { navigator.serviceWorker.register(base + "sw.js", { scope: base || "./" }).catch(() => {}); });
    }
  })();

/* ip-date */
(function () { const els = document.querySelectorAll(".ip-mast .lh-date"); if (!els.length) return; const d = new Date(); const wk = ["日", "一", "二", "三", "四", "五", "六"]; const t = d.getFullYear() + " 年 " + (d.getMonth() + 1) + " 月 " + d.getDate() + " 日 · 星期" + wk[d.getDay()]; els.forEach((e) => { e.textContent = t; }); })();
