const test = require("node:test"), assert = require("node:assert/strict"), path = require("node:path"), {execFileSync} = require("node:child_process");
const api = require("../overlap-core.js"), inventory = require("../data/appointments-declared-overlap.v0.1.0.json");
const q = (from="2026-10-01", to=from, mode="on_date") => ({mode, from, to, body_ids:[], search:""});
test("snapshot query is exactly the schema-validated Python response", () => {
  assert.deepEqual(api.queryInventory(inventory, q()), require("../data/appointments-declared-overlap.snapshot-response.v0.1.0.json"));
});
test("invalid dates, reversed ranges, fields and body selectors fail visibly", () => {
  const bodies = inventory.basis.bodies.map(b => b.entity_id);
  for (const bad of [q(""), q("0000-01-01"), q("2026-02-29"), q("2026-12-31","2026-01-01","within_window"),
    {...q(), extra:true}, {...q(), body_ids:[bodies[0],bodies[0]]}, {...q(), body_ids:bodies.slice(0,3)}, {...q(), body_ids:["unknown"]}, {...q(), search:"x".repeat(201)}])
    assert.throws(() => api.queryInventory(inventory, bad));
});
test("window clipping is non-mutating and no-match counts are explicit", () => {
  const before = JSON.stringify(inventory);
  const result = api.queryInventory(inventory, q("2026-01-01","2026-12-31","within_window"));
  for (const g of result.groups) assert.deepEqual(g.coverage_intervals,[{from:"2026-01-01",to:"2026-12-31"}]);
  assert.equal(JSON.stringify(inventory), before);
  assert.equal(api.queryInventory(inventory,q("2000-01-01")).result_counts.distinct_people,0);
});
test("union preserves a real gap and includes leap-day adjacency", () => {
  assert.deepEqual(api.unionIntervals([{from:"2024-03-01",to:"2024-03-02"},{from:"2024-02-28",to:"2024-02-29"},{from:"2024-03-04",to:"2024-03-05"}]),[{from:"2024-02-28",to:"2024-03-02"},{from:"2024-03-04",to:"2024-03-05"}]);
});
test("same-body roles, held identities and source status remain outside derived claims", () => {
  for (const search of ["Andrea", "Jenny", "Kate", "Meredith", "Brad"]) assert.equal(api.queryInventory(inventory,{...q(),search}).groups.length,0);
  assert.equal(api.queryInventory(inventory,q()).basis.held_rows.length,6);
  assert.equal(api.queryInventory(inventory,q()).canonical_record,false);
});
test("Python and JavaScript agree on 19 production and 6 synthetic cases", () => {
  const root = path.resolve(__dirname,"../../../..");
  const oracle = JSON.parse(execFileSync(path.join(root,"power-map/system/.venv/bin/python"),[path.join(__dirname,"reference_overlap.py")],{maxBuffer:8*1024*1024}));
  assert.equal(oracle.production_cases.length,19); assert.equal(oracle.synthetic_cases.length,6);
  for (const c of oracle.production_cases) { const result=api.queryInventory(inventory,c.query); assert.deepEqual({groups:result.groups,result_counts:result.result_counts},c.expected); }
  for (const c of oracle.synthetic_cases) assert.deepEqual(api.queryGroups(oracle.synthetic_witnesses,c.query),c.expected);
});
