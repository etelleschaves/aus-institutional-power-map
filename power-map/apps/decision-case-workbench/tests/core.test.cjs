const test = require("node:test"), assert = require("node:assert/strict");
const fs = require("node:fs"), path = require("node:path"), crypto = require("node:crypto"), vm = require("node:vm");
const core = require("../core.js");
const root = path.resolve(__dirname, "../../../..");
const directory = "power-map/11-institutional-explanations/case-format.2026-10-05/cases";
const keys = ["yfys-2021", "ndis-therapy-2024"];
const files = keys.map(key => ({path: `${directory}/${key}.case.json`}));
const cases = files.map(file => {
  const bytes = fs.readFileSync(path.join(root, file.path));
  file.sha256 = crypto.createHash("sha256").update(bytes).digest("hex");
  return JSON.parse(bytes);
});
const bundle = {version: "0.1.0", cases, case_files: files};
const copy = value => JSON.parse(JSON.stringify(value));
const d = (value, precision = "day", role = "document_date") => ({value, precision, role, source_id: "example", basis: "test fixture"});
const sample = (dates, start = "2021-04-28", end = "2021-08-31") => ({scope: {decision_window: {start, end}}, records: dates.map((date, i) => ({id: String(i), dates: date}))});

test("UMD exposes the same API without CommonJS", () => {
  const context = vm.createContext({URL});
  vm.runInContext(fs.readFileSync(path.join(__dirname, "../core.js"), "utf8"), context);
  assert.deepEqual(Object.keys(context.CaseCore).sort(), Object.keys(core).sort());
});

test("two supported cases return original unmodified objects", () => {
  const before = JSON.stringify(bundle);
  for (const [i, key] of keys.entries()) {
    assert.equal(core.caseKey(cases[i]), key);
    assert.equal(core.getCase(bundle, key), cases[i]);
  }
  assert.equal(JSON.stringify(bundle), before);
});

test("unsupported, missing, duplicate, promoted and wrong-version bundles fail", () => {
  assert.throws(() => core.getCase(bundle, "other"));
  assert.throws(() => core.caseKey({case_id: "local:case:other"}));
  assert.throws(() => core.caseKey({case_id: "yfys-2021"}));
  const changes = [b => b.version = "2.0.0", b => b.cases.pop(),
    b => b.cases[1] = b.cases[0], b => b.cases[0].canonical_record = true,
    b => b.cases[0].schema_version = "2.0.0", b => b.cases[0].kind = "canonical_case",
    b => delete b.cases[0].controls.staging_import_allowed,
    b => b.case_files.pop(), b => b.case_files[1] = b.case_files[0],
    b => b.case_files[0].sha256 = "not-a-hash", b => b.case_files[0].path = "../private.json"];
  for (const change of changes) { const altered = copy(bundle); change(altered); assert.throws(() => core.getCase(altered, keys[0])); }
  for (const flag of Object.keys(cases[0].controls)) {
    const altered = copy(bundle); altered.cases[0].controls[flag] = true;
    assert.throws(() => core.getCase(altered, keys[0]));
  }
});

test("labels distinguish request, rule, report, analysis and date roles", () => {
  assert.equal(core.kindLabel("analyst_comparison"), "Analyst comparison");
  assert.equal(core.kindLabel("reported_action"), "Reported action");
  assert.equal(core.kindLabel("enacted_rule"), "Enacted rule");
  assert.equal(core.roleLabel("publication_date"), "Publication date");
  assert.equal(core.roleLabel("action_date"), "Action date");
  assert.equal(core.roleLabel("deadline"), "Deadline");
  assert.equal(core.sourceTimingLabel("retrospective"), "Later retrospective source");
  assert.equal(core.sourceTimingLabel("__proto__"), "Unrecognised source timing");
  assert.equal(core.sourceRoleLabel("constructor"), "Unrecognised source role");
  for (const c of cases) for (const r of c.records) assert(!core.kindLabel(r.kind).startsWith("Unrecognised"));
});

test("all 29 record labels retain the complete statement, exact kind label and exact ID without mutation", () => {
  const before = JSON.stringify(cases), labels = [];
  assert.equal(cases.reduce((count, c) => count + c.records.length, 0), 29);
  for (const c of cases) for (const record of c.records) {
    const label = core.recordLabel(record, c);
    const statement = record.statement.replace(/\s+/g, " ").trim();
    assert(label.includes(statement), record.id);
    assert(label.endsWith(` — ${core.kindLabel(record.kind)} — ${record.id}`), record.id);
    assert(!label.includes(`(${record.kind})`), record.id);
    assert.equal(core.recordLabel(record, c), label);
    labels.push(label);
  }
  assert.equal(new Set(labels).size, 29);
  assert.equal(JSON.stringify(cases), before);
});

test("all six request labels identify their existing case-local authors", () => {
  const expected = [
    [cases[0], "Y1", "sca", "Super Consumers Australia"],
    [cases[0], "Y2", "asfa", "ASFA"],
    [cases[0], "Y3", "actu", "ACTU"],
    [cases[0], "Y4", "conexus", "Conexus Institute"],
    [cases[0], "Y5", "sca", "Super Consumers Australia"],
    [cases[1], "ahpa_request", "ahpa", "Allied Health Professions Australia"]
  ];
  assert.equal(cases.flatMap(c => c.records).filter(r => r.kind === "request").length, expected.length);
  for (const [c, id, actorID, author] of expected) {
    const record = c.records.find(r => r.id === id);
    assert.deepEqual(record.actor_ids, [actorID]);
    assert.equal(c.actors.find(actor => actor.id === actorID).label, author);
    assert.equal(core.recordLabel(record, c), `${author} — ${record.statement} — Stated request — ${id}`);
  }
});

test("record labels do not attach request authors to unattributed analyst comparisons", () => {
  for (const c of cases) for (const record of c.records.filter(r => r.kind === "analyst_comparison")) {
    assert.deepEqual(record.actor_ids, []);
    assert.equal(core.recordLabel(record, c), `${record.statement} — Analyst comparison — ${record.id}`);
  }
  const record = {id: "analysis", kind: "analyst_comparison", statement: "Not established.", actor_ids: ["asfa"]};
  assert.equal(core.recordLabel(record, cases[0]), "Not established. — Analyst comparison — analysis");
});

test("request labels normalise only whitespace, preserve qualifications and avoid repeating an existing author", () => {
  const c = {actors: [{id: "a", label: "ASFA"}, {id: "b", label: "Second recorded author"}]};
  const statement = "  ASFA requested a trial,\n  without consequences; only in the selected provisions, not proof of influence.  ";
  const record = {id: "exact:ID", kind: "request", statement, actor_ids: ["a", "b"]};
  const before = JSON.stringify({c, record});
  assert.equal(core.recordLabel(record, c),
    "Second recorded author — ASFA requested a trial, without consequences; only in the selected provisions, not proof of influence. — Stated request — exact:ID");
  assert.equal(JSON.stringify({c, record}), before);
  assert.throws(() => core.recordLabel({...record, actor_ids: ["unrecorded"]}, c), /case-local actor/);
  for (const changed of [{statement: " "}, {id: ""}, {kind: "__proto__"}])
    assert.throws(() => core.recordLabel({...record, ...changed}, c));
});

test("date formatting preserves unknown, month and year precision without timezone conversion", () => {
  assert.equal(core.formatDate(null), "Not recorded");
  assert.equal(core.formatDate(d(null, "unknown")), "Not recorded");
  assert.equal(core.formatDate(d("2021-05", "month")), "May 2021");
  assert.equal(core.formatDate(d("2025", "year")), "2025");
  assert.equal(core.formatDate(d("2021-09-27")), "27 Sept 2021");
  assert.equal(core.formatDate(d("2024-02-29")), "29 Feb 2024");
  for (const value of [d("2021-02-29"), d("1900-02-29"), d("2021-13", "month"),
    d("2021-05", "day"), d("2021-05-01", "month"), d("2021-01-01", "unknown"), d(null, "day"), d("0000", "year")])
    assert.throws(() => core.formatDate(value));
  assert.equal(core.formatDate(d("2000-02-29")), "29 Feb 2000");
});

test("timeline contains every record and every original date with stable unique indices", () => {
  for (const c of cases) {
    const before = JSON.stringify(c), rows = core.timelineRows(c);
    assert.equal(rows.length, c.records.reduce((sum, r) => sum + Math.max(1, r.dates.length), 0));
    assert.equal(new Set(rows.map(r => r.index)).size, rows.length);
    assert.deepEqual(new Set(rows.map(r => r.record.id)), new Set(c.records.map(r => r.id)));
    for (const record of c.records) {
      const selected = rows.filter(r => r.record === record);
      assert.equal(selected.length, Math.max(1, record.dates.length));
      if (record.dates.length) for (const date of record.dates) assert(selected.some(r => r.date === date));
      else assert.equal(selected[0].date, null);
    }
    assert.equal(JSON.stringify(c), before);
    assert.deepEqual(core.timelineRows(c), rows);
  }
});

test("calendar interval classification includes overlapping partial months and inclusive endpoints", () => {
  const c = sample([[d("2021-04", "month")], [d("2021-05", "month")], [d("2021", "year")],
    [d("2021-04-27")], [d("2021-04-28")], [d("2021-08-31")], [d("2021-09-01")], [], [d(null, "unknown")]]);
  const periods = Object.fromEntries(core.timelineRows(c).map(r => [r.record.id, r.period]));
  assert.deepEqual(periods, {"0": "overlapping", "1": "decision", "2": "overlapping", "3": "earlier", "4": "decision", "5": "decision", "6": "later", "7": "undated", "8": "undated"});
  assert.equal(core.timelineRows(sample([[d("2024-07", "month")]], "2024-01-25", "2024-07-01"))[0].period, "overlapping");
});

test("timeline sorts real intervals and keeps all undated rows at the end", () => {
  const c = sample([[d("2021-08-31")], [d("2021-05", "month")], [d("2021-05-25")],
    [d("2021-05", "month")], [], [d("2020", "year")], [d("2022", "year")]]);
  assert.deepEqual(core.timelineRows(c).map(r => r.record.id), ["5", "1", "3", "2", "0", "6", "4"]);
  for (const row of core.timelineRows(c)) assert.deepEqual(Object.keys(row).sort(), ["date", "index", "period", "record"]);
});

test("YFYS action dates are not replaced by deadlines or report publication", () => {
  const rows = core.timelineRows(cases[0]);
  for (const id of ["Y6", "Y7"]) {
    const group = rows.filter(r => r.record.id === id);
    const action = group.find(r => r.date?.role === "action_date");
    assert.equal(action.date.value, null); assert.equal(action.period, "undated");
    const publication = group.find(r => r.date?.role === "publication_date");
    assert.equal(publication.date.value, "2022-06-24"); assert.equal(publication.period, "later");
  }
  const deadline = rows.find(r => r.record.id === "Y6" && r.date?.role === "deadline");
  assert.equal(deadline.date.value, "2021-09-27"); assert.equal(deadline.period, "later");
});

test("NDIS earlier, overlapping, later and announcement-only semantics remain intact", () => {
  const c = cases[1], rows = core.timelineRows(c), records = Object.fromEntries(c.records.map(r => [r.id, r]));
  assert.equal(rows.find(r => r.record.id === "board_route" && r.date?.precision === "month").period, "overlapping");
  assert.equal(rows.find(r => r.record.id === "retrospective_applicability").period, "later");
  assert.equal(rows.find(r => r.record.id === "version_history").period, "later");
  assert.equal(records.earlier_applicability.kind, "context");
  assert.equal(records.announced_decision.kind, "announced_decision");
  assert(!rows.some(r => r.record.kind === "reported_action"));
});

test("fixture identities remain distinct and canonical references remain reference-only", () => {
  const yfys = core.getCase(bundle, keys[0]), ndis = core.getCase(bundle, keys[1]);
  const yactors = Object.fromEntries(yfys.actors.map(a => [a.id, a]));
  assert.notEqual(yactors.trustees, yactors.statutory_trustees);
  assert(yfys.records.find(r => r.id === "Y2-rule").actor_ids.includes("statutory_trustees"));
  for (const id of ["Y6", "Y7"]) assert(yfys.records.find(r => r.id === id).actor_ids.includes("trustees"));
  assert(yfys.canonical_references.every(r => r.usage === "reference_only"));
  assert.equal(yactors.apra.canonical_ref, "ent-2fce6be6cb3557e0b5e94ebe91d9c61c");
  assert.deepEqual(ndis.actors.filter(a => ["ndia", "board", "ceo"].includes(a.id)).map(a => a.kind), ["organisation", "body", "office"]);
});

test("external links accept HTTPS without credentials and reject active or ambiguous URLs", () => {
  assert.equal(core.safeExternalURL("https://treasury.gov.au/consultation/c2021-162375"), "https://treasury.gov.au/consultation/c2021-162375");
  for (const value of [null, {}, "", "javascript:alert(1)", "data:text/html,x", "http://example.com", "file:///private/a", "//example.com",
    "https://user:pass@example.com", "https://evil@example.com", " https://example.com", "https://example.com\n", "https:\\example.com", "https:example.com", "https:///example.com",
    "https://example.com/%0aheader", "https://example.com/%00", "https://example.com/\u007f", "https://example.com/%zz"])
    assert.equal(core.safeExternalURL(value), null, String(value));
});

test("repository links encode segments and reject traversal, authorities and encoded attacks", () => {
  assert.equal(core.repoHref("power-map/a folder/naïve.md"), "../../../power-map/a%20folder/na%C3%AFve.md");
  assert.equal(core.repoHref("power-map/a'b.md"), "../../../power-map/a%27b.md");
  for (const value of [null, "", "/power-map/a", "//power-map/a", "power-map", "power-map/", "power-map//a", "power-map/./a",
    "power-map/../secret", "power-map/a/../../secret", "power-map/%2e%2e/secret", "power-map/%252e%252e/secret", "power-map/a%2fb",
    "power-map/a\\..\\b", "power-map/a?x=1", "power-map/a#fragment", "power-map/a\n", "C:/power-map/a", "https://example.com/a",
    "../../system/data/raw/example.pdf"])
    assert.equal(core.repoHref(value), null, String(value));
  for (const c of cases) {
    for (const input of c.inputs) assert(core.repoHref(input.path));
    for (const source of c.sources) if (source.asset_path) assert(core.repoHref(source.asset_path));
  }
});
