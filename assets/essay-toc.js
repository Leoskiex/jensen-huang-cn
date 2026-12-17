/* 精讀段落目錄：捲動高亮、點擊跳轉、手機下拉同步。小標屬內容，不翻。 */
(function () {
  const nav = document.querySelector(".essay-toc");
  if (!nav) return;
  const links = Array.from(nav.querySelectorAll("ol a"));
  const sel = document.getElementById("essay-toc-sel");
  const ids = links.map((a) => {
    const id = (a.getAttribute("href") || "").replace(/^#/, "");
    return document.getElementById(id);
  }).filter(Boolean);
  if (!ids.length) return;
  function mark(id) {
    links.forEach((a) => a.setAttribute("aria-current", a.getAttribute("href") === "#" + id ? "true" : "false"));
    if (sel) {
      const v = "#" + id;
      if (sel.value !== v) sel.value = v;
    }
  }
  function jump(hash) {
    const el = document.querySelector(hash);
    if (!el) return;
    el.scrollIntoView({ behavior: "smooth", block: "start" });
    mark(hash.slice(1));
  }
  links.forEach((a) => a.addEventListener("click", (e) => { e.preventDefault(); jump(a.getAttribute("href")); history.replaceState(null, "", a.getAttribute("href")); }));
  if (sel) sel.addEventListener("change", () => { if (sel.value) jump(sel.value); });
  let ticking = false;
  function onscroll() {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(() => {
      ticking = false;
      const y = 80;
      let cur = ids[0];
      for (const el of ids) {
        if (el.getBoundingClientRect().top <= y) cur = el;
      }
      if (cur) mark(cur.id);
    });
  }
  window.addEventListener("scroll", onscroll, { passive: true });
  onscroll();
  if (location.hash && document.querySelector(location.hash)) mark(location.hash.slice(1));
})();
