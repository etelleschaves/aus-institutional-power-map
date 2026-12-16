/* Pure filtering functions shared by the offline page and Node regression tests. */
(function (root) {
  "use strict";
  const normalize = value => String(value).normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
  function validDate(value) {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(value)) return false;
    const date = new Date(value + "T12:00:00Z");
    return !Number.isNaN(date.getTime()) && date.toISOString().slice(0, 10) === value;
  }
  function filterRows(model, filters) {
    const held = filters.view === "held";
    if (!held && filters.time === "on" && !validDate(filters.date)) {
      return {rows: [], error: "Enter a valid date to match a reviewed declared term."};
    }
    const tokens = normalize(filters.search || "").trim().split(/\s+/).filter(Boolean);
    const rows = (held ? model.held_rows : model.reviewed_rows).filter(row => {
      const searchable = normalize(row.name + " " + row.source.cells[1]);
      return tokens.every(token => searchable.includes(token)) &&
        (!filters.body || row.body_id === filters.body) && (!filters.role || row.role === filters.role) &&
        (held || filters.time !== "on" || (row.interval.from <= filters.date && filters.date <= row.interval.to));
    }).sort((a, b) => a.name.localeCompare(b.name, "en-AU") || a.page_id.localeCompare(b.page_id) || a.role.localeCompare(b.role));
    return {rows, error: null};
  }
  function shortDate(iso) {
    if (!validDate(iso)) return "Unresolved";
    const [year, month, day] = iso.split("-");
    return `${Number(day)} ${["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][Number(month) - 1]} ${year}`;
  }
  function safeExternalURL(value) {
    try { const url = new URL(value); return url.protocol === "https:" && !url.username && !url.password ? url.href : null; }
    catch { return null; }
  }
  const api = {normalize, validDate, filterRows, shortDate, safeExternalURL};
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.AppointmentsCore = api;
})(typeof globalThis === "undefined" ? this : globalThis);
