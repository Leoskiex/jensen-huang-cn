/* 首頁 landing（2026-12-16）：搜尋與篩選（全部／中文精讀／有文稿／看過）、排序、隨機一篇、隨機 hero。純前端。 */
(function () {
  const $ = (s) => document.querySelector(s);
  const grid = $("#v-grid");
  const cards = Array.from(document.querySelectorAll("#v-grid .vcard"));
  if (!cards.length) return;
  const F = { q: $("#v-q"), year: $("#v-year"), type: $("#v-type"), essay: $("#v-essay") }, cnt = $("#v-count");
  function seen() { try { return JSON.parse(localStorage.getItem("jh-seen") || "{}") || {}; } catch (e) { return {}; } }
  let filt = "all", dir = "desc";
  const order = cards.slice();
  const btns = Array.from(document.querySelectorAll(".lh-filters [data-f]"));
  const seenN = $("#lh-seen-n");
  if (seenN) seenN.textContent = String(cards.filter((c) => seen()[c.dataset.id]).length);
  function ap() {
    const q = F.q ? F.q.value.trim().toLowerCase() : ""; const S = seen(); let n = 0;
    cards.forEach((c) => {
      const d = c.dataset;
      const ok = (!F.year || !F.year.value || d.year === F.year.value) && (!F.type || !F.type.value || d.type === F.type.value) && (!F.essay || !F.essay.value || d.essay === F.essay.value)
        && (filt === "all" || (filt === "essay" && d.essay === "yes") || (filt === "tr" && d.tr === "yes") || (filt === "seen" && !!S[d.id]))
        && (!q || (d.q || "").indexOf(q) !== -1);
      c.hidden = !ok; if (ok) n++;
    });
    if (cnt) cnt.textContent = "顯示 " + n + " / " + cards.length + " 支";
    const u = new URL(location.href);
    [["q", F.q], ["year", F.year], ["type", F.type]].forEach(([k, el]) => { const v = el ? el.value : ""; v ? u.searchParams.set(k, v) : u.searchParams.delete(k); });
    filt !== "all" ? u.searchParams.set("f", filt) : u.searchParams.delete("f");
    history.replaceState(null, "", u);
  }
  function applySort() {
    const list = order.slice(); if (dir === "asc") list.reverse();
    list.forEach((c) => grid.appendChild(c));
    const b = $("#lh-sort"); if (b) { b.firstChild.textContent = dir === "desc" ? "↓ " : "↑ "; b.querySelector("span").textContent = dir === "desc" ? "最新" : "最早"; }
  }
  const p = new URLSearchParams(location.search);
  ["q", "year", "type", "essay"].forEach((k) => { if (p.get(k) && F[k]) F[k].value = p.get(k); });
  if (p.get("essay") === "yes") filt = "essay";
  if (["essay", "tr", "seen"].indexOf(p.get("f")) !== -1) filt = p.get("f");
  function paint() { btns.forEach((b) => { const on = b.dataset.f === filt; b.classList.toggle("on", on); b.setAttribute("aria-pressed", String(on)); }); }
  btns.forEach((b) => b.addEventListener("click", () => { filt = b.dataset.f; paint(); ap(); document.getElementById("lh-all").scrollIntoView({ behavior: "smooth", block: "start" }); }));
  Object.values(F).forEach((el) => el && el.addEventListener("input", ap));
  const sortBtn = $("#lh-sort");
  if (sortBtn) sortBtn.addEventListener("click", () => { dir = dir === "desc" ? "asc" : "desc"; applySort(); });
  let pool = [];
  try { pool = JSON.parse($("#lh-hero-pool").textContent) || []; } catch (e) {}
  function pick(avoid) {
    if (!pool.length) return null;
    let x = pool[Math.floor(Math.random() * pool.length)];
    if (pool.length > 1 && avoid && x.id === avoid) x = pool[(pool.indexOf(x) + 1) % pool.length];
    return x;
  }
  const rb = $("#lh-random");
  if (rb) rb.addEventListener("click", () => {
    let last = ""; try { last = sessionStorage.getItem("jh-last-random") || ""; } catch (e) {}
    const x = pick(last); if (!x) return;
    try { sessionStorage.setItem("jh-last-random", x.id); } catch (e) {}
    location.href = "video-" + x.id + ".html";
  });
  const hero = $("#lh-hero");
  if (hero && pool.length) {
    let last = ""; try { last = sessionStorage.getItem("jh-last-hero") || ""; } catch (e) {}
    const x = pick(last);
    try { sessionStorage.setItem("jh-last-hero", x.id); } catch (e) {}
    const href = "video-" + x.id + ".html#essay";
    ["#lh-hero-media", "#lh-hero-zh", "#lh-hero-cta"].forEach((s) => { const el = $(s); if (el) el.href = href; });
    $("#lh-hero-zh").textContent = x.zh; $("#lh-hero-en").textContent = x.en;
    $("#lh-hero-by").textContent = [x.ch, x.date, x.ty].filter(Boolean).join(" · ");
    const img = $("#lh-hero-img"); img.style.visibility = ""; img.src = "https://i.ytimg.com/vi/" + x.id + "/hqdefault.jpg";
    hero.dataset.id = x.id;
  }
  const dt = $("#lh-date");
  if (dt) { const d = new Date(); const wk = ["日", "一", "二", "三", "四", "五", "六"]; dt.textContent = d.getFullYear() + " 年 " + (d.getMonth() + 1) + " 月 " + d.getDate() + " 日 · 星期" + wk[d.getDay()]; }
  paint(); applySort(); ap();
})();
