/* 最新動態：X 爆點主題＋新聞可報清單。標題、摘要、原因、貼文原文不交給 i18n 翻譯。 */
(function () {
  const $ = (s, r) => (r || document).querySelector(s);

  function jsonUrl() {
    const el = document.querySelector("script[src*='assets/news.js'],script[src*='assets/site.js']");
    if (!el) return "assets/news.json";
    return el.src.replace(/assets\/[^/]+(\?.*)?$/, "assets/news.json");
  }

  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function fmtNum(n) {
    n = Number(n) || 0;
    return n.toLocaleString("zh-Hant");
  }

  function themeHtml(t) {
    const links = (t.links || []).map(function (lk) {
      return (
        '<li class="news-link">' +
          '<a class="news-title" href="' + esc(lk.url) + '" rel="noopener noreferrer" target="_blank">' +
            esc(lk.excerpt || lk.url) +
          "</a>" +
          '<span class="news-origin">' +
            esc((lk.author || "") + (lk.views ? " · 觀看 " + fmtNum(lk.views) : "")) +
          "</span>" +
        "</li>"
      );
    }).join("");
    return (
      '<article class="theme-item news-item">' +
        '<p class="news-meta-line">' +
          '<span class="chip news-chip">X 爆點</span>' +
          '<span class="news-origin">討論 ' + fmtNum(t.posts) + " 則 · 觀看 " + fmtNum(t.views) + " · 每小時 " + fmtNum(t.views_per_h) + "</span>" +
        "</p>" +
        '<h3 class="news-title">' + esc(t.title) + "</h3>" +
        (t.summary ? '<p class="news-sum">' + esc(t.summary) + "</p>" : "") +
        (links ? '<ul class="news-links">' + links + "</ul>" : "") +
      "</article>"
    );
  }

  function newsHtml(it) {
    const chips = [];
    chips.push('<span class="chip news-chip chip-ok">可報</span>');
    if (it.x_hot) chips.push('<span class="chip news-chip">亦為 X 爆點</span>');
    if (it.bottleneck && it.bottleneck !== "無") chips.push('<span class="chip news-chip">' + esc(it.bottleneck) + "</span>");
    return (
      '<article class="news-item">' +
        '<p class="news-meta-line">' +
          (it.time ? '<time class="news-time" datetime="' + esc(it.time) + '">' + esc(it.time) + "</time>" : "") +
          chips.join("") +
          (it.origin ? '<span class="news-origin">' + esc(it.origin) + "</span>" : "") +
        "</p>" +
        '<h3 class="news-title"><a href="' + esc(it.url) + '" rel="noopener noreferrer" target="_blank">' + esc(it.title) + "</a></h3>" +
        (it.summary ? '<p class="news-sum">' + esc(it.summary) + "</p>" : "") +
        (it.reason ? '<p class="news-reason">可報原因：' + esc(it.reason) + "</p>" : "") +
      "</article>"
    );
  }

  function renderPage(data) {
    const themes = ((data.x_hot || {}).themes) || [];
    const items = ((data.news || {}).items) || data.items || [];
    const meta = $("#news-meta");
    if (meta) {
      const when = data.generated_at || "";
      meta.textContent =
        "摘要與原因由本地模型依原文改寫，未新增事實；討論量來自爆文雷達；請以原始連結為準。" +
        (when ? "更新於 " + when + "（台北時間）。" : "") +
        "X 爆點 " + themes.length + " 題，可報 " + items.length + " 則。";
    }
    const hotBox = $("#x-hot-list");
    if (hotBox) {
      hotBox.innerHTML = themes.length
        ? themes.map(themeHtml).join("")
        : '<p class="notes">目前沒有歸納出 X 爆點。</p>';
    }
    const newsBox = $("#news-list");
    if (newsBox) {
      newsBox.innerHTML = items.length
        ? items.map(newsHtml).join("")
        : '<p class="notes">目前沒有可報的新聞。</p>';
    }
  }

  function renderTeaser(data) {
    const box = $("#news-teaser");
    if (!box) return;
    const themes = (((data.x_hot || {}).themes) || []).slice(0, 2);
    const items = ((((data.news || {}).items) || data.items) || []).slice(0, 2);
    if (!themes.length && !items.length) {
      box.hidden = true;
      return;
    }
    box.hidden = false;
    let html = '<div class="news-teaser-head"><h2>最新動態</h2><a class="news-more" href="news.html">查看全部</a></div>';
    if (themes.length) {
      html += '<p class="news-teaser-label">X 爆點</p><div class="news-teaser-list">' + themes.map(themeHtml).join("") + "</div>";
    }
    if (items.length) {
      html += '<p class="news-teaser-label">新聞可報</p><div class="news-teaser-list">' + items.map(newsHtml).join("") + "</div>";
    }
    box.innerHTML = html;
  }

  fetch(jsonUrl(), { cache: "no-store" })
    .then(function (r) {
      if (!r.ok) throw new Error("news.json " + r.status);
      return r.json();
    })
    .then(function (data) {
      renderPage(data);
      renderTeaser(data);
    })
    .catch(function (err) {
      const box = $("#news-list");
      if (box) box.innerHTML = '<p class="notes">讀不到最新動態資料（請用 http 預覽，不要用 file://）。</p>';
      const teaser = $("#news-teaser");
      if (teaser) teaser.hidden = true;
      console.warn("news.js", err);
    });
})();
