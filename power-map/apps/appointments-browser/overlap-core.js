/* Pure, read-only overlap queries. No clock, network, DOM, identity matching or writes. */
(function (root) {
  "use strict";
  const core = typeof module !== "undefined" && module.exports ? require("./core.js") : root.AppointmentsCore;
  const {normalize, validDate} = core;
  const requireValue = (condition, message) => { if (!condition) throw new Error(message); };
  const clone = value => JSON.parse(JSON.stringify(value));
  const compare = (a, b) => a < b ? -1 : a > b ? 1 : 0;
  const calendarDate = value => validDate(value) && !value.startsWith("0000-");
  const ordinal = value => new Date(value + "T12:00:00Z").getTime() / 86400000;
  function normalizeQuery(query, bodyIds) {
    requireValue(query && Object.keys(query).sort().join("|") === "body_ids|from|mode|search|to", "Unexpected or missing query fields");
    requireValue(["on_date", "within_window"].includes(query.mode) && calendarDate(query.from) && calendarDate(query.to) && query.from <= query.to, "Enter valid ordered calendar dates.");
    requireValue(query.mode !== "on_date" || query.from === query.to, "On-date endpoints must agree.");
    requireValue(Array.isArray(query.body_ids) && query.body_ids.length <= 2 && new Set(query.body_ids).size === query.body_ids.length && query.body_ids.every(id => bodyIds.includes(id)), "Choose zero, one or two distinct scoped bodies.");
    requireValue(typeof query.search === "string" && [...query.search].length <= 200, "Person search must be at most 200 characters.");
    return {...query, body_ids: [...query.body_ids].sort(), search: query.search.trim()};
  }
  function unionIntervals(intervals) {
    const result = [];
    for (const interval of [...intervals].sort((a, b) => compare(a.from, b.from) || compare(a.to, b.to))) {
      const last = result.at(-1);
      if (last && ordinal(interval.from) <= ordinal(last.to) + 1) last.to = last.to > interval.to ? last.to : interval.to;
      else result.push({...interval});
    }
    return result;
  }
  function queryGroups(witnesses, query, personNames = null) {
    const groups = new Map(), tokens = normalize(query.search).split(/\s+/).filter(Boolean);
    for (const witness of witnesses) {
      const ids = query.body_ids;
      if ((ids.length === 1 && !witness.body_ids.includes(ids[0])) || (ids.length === 2 && ids.join("|") !== witness.body_ids.join("|"))) continue;
      const names = personNames ? personNames.get(witness.person_id) : [witness.person_name, ...witness.backing_rows.map(r => r.source.cells[1])].join(" ");
      if (!tokens.every(token => normalize(names || "").includes(token))) continue;
      const effective = {from: witness.full_overlap.from > query.from ? witness.full_overlap.from : query.from, to: witness.full_overlap.to < query.to ? witness.full_overlap.to : query.to};
      if (effective.from > effective.to) continue;
      const key = [witness.person_id, ...witness.body_ids].join("|");
      if (!groups.has(key)) groups.set(key, {group_key: key, person_id: witness.person_id, person_name: witness.person_name, body_ids: [...witness.body_ids], witnesses: []});
      groups.get(key).witnesses.push({...clone(witness), effective_overlap: effective});
    }
    const ordered = [...groups.values()].sort((a, b) => compare(a.group_key, b.group_key));
    for (const group of ordered) {
      group.witnesses.sort((a, b) => compare(a.full_overlap.from, b.full_overlap.from) || compare(a.witness_key, b.witness_key));
      group.coverage_intervals = unionIntervals(group.witnesses.map(w => w.effective_overlap));
    }
    return {groups: ordered, result_counts: {distinct_people: new Set(ordered.map(g => g.person_id)).size,
      distinct_body_pairs: new Set(ordered.map(g => g.body_ids.join("|"))).size, person_body_pair_results: ordered.length,
      witness_row_pairs: ordered.reduce((n, g) => n + g.witnesses.length, 0)}};
  }
  function queryInventory(inventory, rawQuery) {
    requireValue(inventory.kind === "appointments_declared_overlap_inventory" && inventory.canonical_record === false, "Invalid derived inventory");
    const query = normalizeQuery(rawQuery, inventory.basis.bodies.map(b => b.entity_id));
    const names = new Map();
    for (const row of inventory.basis.reviewed_rows) names.set(row.canonical.person_id, (names.get(row.canonical.person_id) || "") + " " + row.name + " " + row.source.cells[1]);
    const {witnesses, ...base} = inventory;
    return {...base, kind: "appointments_declared_overlap_response", query, ...queryGroups(witnesses, query, names)};
  }
  const api = {normalizeQuery, unionIntervals, queryGroups, queryInventory};
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.AppointmentsOverlap = api;
})(globalThis);
