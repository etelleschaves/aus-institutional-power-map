/* Pure local presentation helpers; no clock, graph traversal, fetch or writes. */
(function (root) {
  "use strict";
  const normalize = value => String(value).normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
  function filterNotices(notices, search) {
    const tokens = normalize(search || "").trim().split(/\s+/).filter(Boolean);
    return notices.filter(r => tokens.every(t => normalize([r.notice_id, r.supplier.name, r.description, r.category].join(" ")).includes(t)));
  }
  function shortDate(value) {
    if (value == null) return "Not recorded";
    if (!/^\d{4}-\d{2}-\d{2}$/.test(value)) return "Invalid date";
    const [year, month, day] = value.split("-");
    return `${Number(day)} ${["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][Number(month) - 1]} ${year}`;
  }
  function money(value) { return new Intl.NumberFormat("en-AU", {style: "currency", currency: "AUD"}).format(Number(value)); }
  function safeExternalURL(value) { try { const u = new URL(value); return u.protocol === "https:" && !u.username && !u.password ? u.href : null; } catch { return null; } }
  function safeNotePath(value) { return /^\.\.\/\.\.\/07-obsidian\/generated\/(entities|events|relationships)\/(ent|evt|rel)-[A-Za-z0-9-]+\.md$/.test(value) ? value : null; }
  const api = {filterNotices, shortDate, money, safeExternalURL, safeNotePath};
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.ProfileCore = api;
})(globalThis);
