const test = require("node:test");
const assert = require("node:assert/strict");
const model = require("../data/appointments.v0.1.0.json");
const {filterRows, validDate, safeExternalURL, shortDate} = require("../core.js");
const defaults = {view: "reviewed", search: "", body: "", role: "", time: "all", date: "2026-10-01"};
const select = change => filterRows(model, {...defaults, ...change});

test("reviewed and held populations never mix", () => {
  assert.equal(select({}).rows.length, 36);
  assert.equal(select({view: "held"}).rows.length, 6);
  assert(select({}).rows.every(r => !r.held));
});
test("person search matches accents, original source spelling and multiple tokens", () => {
  assert.equal(select({search: "renee fry"}).rows[0].name, "Renée Fry-McKibbin");
  assert.equal(select({search: "Renee Fry-McKibbon"}).rows.length, 1);
  assert.equal(select({search: "Gina Gottlieb"}).rows.length, 2);
});
test("body and exact role filters compose", () => {
  const row = model.reviewed_rows.find(r => r.name === "Andrea Laing" && r.role === "Acting Chair");
  assert(row);
  assert.equal(select({search: "Andrea", body: row.body_id, role: row.role}).rows.length, 1);
  assert.equal(select({search: "Andrea", body: "missing"}).rows.length, 0);
});
test("declared dates include both endpoints, never silently today", () => {
  for (const date of ["2026-09-01", "2026-11-30"])
    assert.equal(select({search: "Andrea", role: "Acting Chair", time: "on", date}).rows.length, 1);
  for (const date of ["2026-08-31", "2026-12-01"])
    assert.equal(select({search: "Andrea", role: "Acting Chair", time: "on", date}).rows.length, 0);
  assert.equal(select({search: "Andrea", time: "on", date: "2026-12-01"}).rows.length, 1);
});
test("held source dates are never calculated, even with a bad date filter", () => {
  for (const date of ["", "2099-12-31", "bad"])
    assert.equal(select({view: "held", time: "on", date}).rows.length, 6);
});
test("invalid dates return an explicit error; calendar and leap days checked", () => {
  for (const date of ["", "2026-02-29", "2026-02-30", "2026-13-01", "2026-2-1", "bad"])
    assert(select({time: "on", date}).error);
  assert(validDate("2024-02-29"));
  assert.equal(shortDate("2026-10-01"), "1 Oct 2026");
});
test("external links exclude executable URLs and user-info lookalikes", () => {
  for (const url of ["javascript:alert(1)", "data:text/html,bad", "file:///etc/passwd", "https://user:pw@example.com", "//example.com"])
    assert.equal(safeExternalURL(url), null);
  assert.equal(safeExternalURL("https://example.com/report.pdf#page=165"), "https://example.com/report.pdf#page=165");
});
