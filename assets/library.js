/* 語錄列表與搜尋頁。資料來自 assets/quotes-data.js，不連外部。 */
(function () {
  const $ = (s, r) => (r || document).querySelector(s);
  const $$ = (s, r) => Array.from((r || document).querySelectorAll(s));
  const Q = window.JH_QUOTES || [];
  const V = window.JH_VIDEOS || {};
  const TH = window.JH_THEMES || [];
  const GL = window.JH_GLOSSARY || [];
  const esc = (t) => String(t == null ? "" : t).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

  function video(q) { return V[q.v] || ["", ""]; }
  function payload(q, extra) {
    const vt = video(q);
    return Object.assign({
      id: q.i, en: q.en, zh: q.zh, title: vt[0], date: q.d, timestamp: q.ts || "",
      watch: q.w || "", page: "video-" + q.v + ".html" + (q.t ? "?tab=statements&t=" + q.t : "?tab=statements") + "#s-" + q.i,
      draft: true, fromSelection: false
    }, extra || {});
  }
  function card(q) {
    const vt = video(q);
    const ts = q.ts
      ? '<a class="ts-link" href="video-' + esc(q.v) + '.html?tab=statements' + (q.t ? '&t=' + q.t : '') + '#s-' + esc(q.i) + '">' + esc(q.ts) + '</a>'
      : '<span class="notes">無時間戳（財報會）</span>';
    const yt = q.w ? ' · <a href="' + esc(q.w) + '" rel="noopener">原文</a>' : "";
    return '<article class="quote-item evidence" data-qid="' + esc(q.i) + '" data-year="' + esc(String(q.d || "").slice(0, 4)) + '" data-themes="' + esc((q.th || []).join(" ")) + '">' +
      '<p class="q-zh">' + esc(q.zh) + ' <span class="chip chip-draft">譯文未校</span></p>' +
      '<p class="q-en">「' + esc(q.en) + '」</p>' +
      '<p class="src">' + ts + yt + ' · <a href="video-' + esc(q.v) + '.html">' + esc(vt[0].slice(0, 70)) + '</a> · ' + esc(q.d) + '</p>' +
      '<p class="quote-acts"><button type="button" class="ng-go" data-poster>生成海報</button></p></article>';
  }

  /* ---- quotes page ---- */
  const list = $("#quote-list");
  if (list && Q.length) {
    const fTheme = $("#q-theme"), fYear = $("#q-year"), fQ = $("#q-q"), fShort = $("#q-short"), fCount = $("#q-count");
    let shown = 0, matches = [];
    const PAGE = 40;
    function shortOk(q) { return q.en.length >= 28 && q.en.length <= 200 && (q.zh || "").length >= 8; }
    function apply() {
      const th = fTheme && fTheme.value, y = fYear && fYear.value, qq = ((fQ && fQ.value) || "").trim().toLowerCase();
      const only = fShort && fShort.checked;
      matches = Q.filter((q) => {
        if (only && !shortOk(q)) return false;
        if (th && !(q.th || []).includes(th)) return false;
        if (y && String(q.d || "").slice(0, 4) !== y) return false;
        if (qq && !(q.en.toLowerCase().includes(qq) || (q.zh || "").toLowerCase().includes(qq))) return false;
        return true;
      });
      matches.sort((a,b)=>String(b.d).localeCompare(String(a.d))||String(a.i).localeCompare(String(b.i)));
      shown = 0;
      list.innerHTML = "";
      more();
    }
    function more() {
      const slice = matches.slice(shown, shown + PAGE);
      list.insertAdjacentHTML("beforeend", slice.map(card).join(""));
      shown += slice.length;
      if (fCount) fCount.textContent = "顯示 " + shown + " / " + matches.length + " 句";
      const b = $("#q-more");
      if (b) b.hidden = shown >= matches.length;
    }
    list.addEventListener("click", (e) => {
      const b = e.target.closest("[data-poster]");
      if (!b || !window.JH || !JH.poster) return;
      const art = b.closest(".quote-item");
      const q = Q.find((x) => x.i === art.dataset.qid);
      if (q) JH.poster.open(payload(q));
    });
    ["change", "input"].forEach((ev) => {
      [fTheme, fYear, fQ, fShort].forEach((el) => el && el.addEventListener(ev, apply));
    });
    $("#q-more") && $("#q-more").addEventListener("click", more);
    const params = new URLSearchParams(location.search);
    if (fTheme && params.get("theme")) fTheme.value = params.get("theme");
    if (fYear && params.get("year")) fYear.value = params.get("year");
    if (fQ && params.get("q")) fQ.value = params.get("q");
    if (params.get("all") === "1" && fShort) fShort.checked = false;
    apply();
    const openId = params.get("id");
    if (openId && window.JH && JH.poster) {
      const q = Q.find((x) => x.i === openId);
      if (q) JH.poster.open(payload(q));
    }
  }

  /* ---- search ---- */
  const out = $("#search-out");
  if (out && Q.length) {
    const inp = $("#search-q");
    const meta = $("#search-meta");
    function expand(raw) {
      const q = raw.trim();
      const terms = new Set([q]);
      const hits = [];
      if (!q) return { terms: [], hits };
      const lower = q.toLowerCase();
      GL.forEach((pair) => {
        const zh = pair[0], en = pair[1];
        if (!zh || !en) return;
        if (q.indexOf(zh) !== -1) { terms.add(en); terms.add(q.split(zh).join(en)); hits.push([zh, en]); }
        else if (lower.indexOf(en.toLowerCase()) !== -1) { terms.add(zh); hits.push([en, zh]); }
      });
      return { terms: Array.from(terms).filter(Boolean), hits };
    }
    function run(raw) {
      const q = (raw || "").trim();
      if (q.length < 1) { out.innerHTML = ""; if (meta) meta.textContent = ""; return; }
      const { terms, hits } = expand(q);
      const needles = terms.map((t) => t.toLowerCase());
      const found = [];
      for (let i = 0; i < Q.length && found.length < 80; i++) {
        const item = Q[i];
        const hay = (item.en + "\n" + (item.zh || "") + "\n" + (video(item)[0] || "")).toLowerCase();
        if (needles.some((n) => n && hay.indexOf(n) !== -1)) found.push(item);
      }
      const more = /* count rest cheaply */ (function () {
        let n = found.length;
        for (let i = 0; i < Q.length; i++) {
          if (n > found.length && n >= 0) { /* noop keep exact */ }
        }
        let total = 0;
        for (let i = 0; i < Q.length; i++) {
          const item = Q[i];
          const hay = (item.en + "\n" + (item.zh || "") + "\n" + (video(item)[0] || "")).toLowerCase();
          if (needles.some((n) => n && hay.indexOf(n) !== -1)) total++;
        }
        return total;
      })();
      if (meta) {
        const map = hits.length ? "已對應：" + hits.slice(0, 8).map((h) => h[0] + " → " + h[1]).join("、") : "詞表沒有對到額外英文，仍用原字搜英文原話與中譯欄位。";
        meta.innerHTML = "找到 " + more + " 句" + (more > found.length ? "（先顯示 " + found.length + "）" : "") + "。 " + esc(map);
      }
      out.innerHTML = found.map(card).join("") || '<p class="notes">沒有找到。</p>';
    }
    const form = $("#search-form");
    form && form.addEventListener("submit", (e) => { e.preventDefault(); run(inp.value); });
    out.addEventListener("click", (e) => {
      const b = e.target.closest("[data-poster]");
      if (!b || !window.JH || !JH.poster) return;
      const art = b.closest(".quote-item");
      const q = Q.find((x) => x.i === art.dataset.qid);
      if (q) JH.poster.open(payload(q));
    });
    const params = new URLSearchParams(location.search);
    const preset = params.get("q");
    if (preset) { inp.value = preset; run(preset); }
  }
})();
