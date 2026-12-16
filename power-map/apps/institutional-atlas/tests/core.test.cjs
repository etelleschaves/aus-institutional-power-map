"use strict";
const test = require("node:test"), assert = require("node:assert/strict");
const fs = require("node:fs"), path = require("node:path"), vm = require("node:vm");
const core = require("../core.js");
const source = fs.readFileSync(path.join(__dirname, "../core.js"), "utf8");
const payloadPath = path.join(__dirname, "../data/atlas.v0.1.0.json");
const payloadBytes = fs.readFileSync(payloadPath, "utf8");
const data = JSON.parse(payloadBytes);
const copy = value => structuredClone(value);
const types = ["organisation", "office", "person", "arrangement", "scheme", "product", "asset", "place", "reform"];
const ids = rows => rows.map(row => row.id);
const caseBytes = fs.readFileSync(path.join(__dirname,
  "../../../11-institutional-explanations/case-format.2026-10-05/cases/yfys-2021.case.json"), "utf8");
const caseCitation = (record_id, evidence_index = 0) => ({kind: "case", record_id, evidence_index});
function narrativeFixture() {
  const fixture = copy(data), rawCase = JSON.parse(caseBytes);
  fixture.narrative = {
    id: "test:yfys-narrative", title: rawCase.title, kind: "local_research_narrative", canonical_record: false,
    source_ref: {path: "frozen test case"},
    paragraphs: [
      {id: "requests", heading: "Requests", text: "Selected requests.", citations: [caseCitation("Y1")]},
      {id: "followup", heading: "Follow-up", text: "Retrospective reporting.", citations: [caseCitation("Y6")]},
      {id: "profile", heading: "Profile", text: "Separate profile record.", citations: [
        {kind: "profile", record_id: "evt-apra-first-performance-test-results-2021-08-31", evidence_index: 0}
      ]}
    ],
    players: rawCase.actors.map(actor => ({
      actor_id: actor.id, summary: actor.role,
      citations: [caseCitation(rawCase.records.find(record => record.actor_ids.includes(actor.id)).id)]
    })),
    boundaries: ["Not a canonical graph import."], raw_case: rawCase
  };
  return fixture;
}

test("CommonJS and offline browser exports expose the same pure helper API", () => {
  const calls = [];
  const forbidden = name => () => { calls.push(name); throw new Error("Network API called"); };
  const context = vm.createContext({URL, fetch: forbidden("fetch"), XMLHttpRequest: forbidden("XHR"),
    WebSocket: forbidden("WebSocket"), navigator: {sendBeacon: forbidden("beacon")}});
  vm.runInContext(source, context);
  assert.deepEqual(Object.keys(context.AtlasCore).sort(), Object.keys(core).sort());
  context.AtlasCore.validate(data);
  context.AtlasCore.filterNeighborhood(data);
  context.AtlasCore.schemaConnections(data, "office");
  context.AtlasCore.tour(data);
  context.AtlasCore.resolveNarrativeCitation(narrativeFixture(), caseCitation("Y1"));
  assert.deepEqual(calls, []);
});

test("nine exact ontology types and three lenses remain distinct enumerations", () => {
  assert.deepEqual(core.TYPES, types);
  assert.deepEqual(core.LENSES, ["all", "historical", "procurement"]);
  assert.deepEqual(data.ontology.types.map(row => row.id), types);
  assert.equal(core.validate(data), true);
});

test("validation rejects incomplete envelopes", () => {
  for (const item of [null, {}, {ontology: {}}, {neighborhood: {}},
    {...copy(data), ontology: {types: null, predicates: []}}]) assert.throws(() => core.validate(item));
});

test("validation rejects missing duplicated and unknown ontology types", () => {
  for (const change of [d => d.ontology.types.pop(), d => d.ontology.types.push(copy(d.ontology.types[0])),
    d => d.ontology.types[0].id = "__proto__", d => d.ontology.types[0].id = "body"]) {
    const altered = copy(data); change(altered); assert.throws(() => core.validate(altered));
  }
});

test("validation rejects unsupported empty and duplicated predicate definitions", () => {
  for (const change of [d => d.ontology.predicates[0].subject_types = [],
    d => d.ontology.predicates[0].object_types = ["__proto__"],
    d => d.ontology.predicates[0].name = "",
    d => d.ontology.predicates.push(copy(d.ontology.predicates[0]))]) {
    const altered = copy(data); change(altered); assert.throws(() => core.validate(altered));
  }
});

test("validation rejects duplicate node identities and missing center", () => {
  const duplicate = copy(data); duplicate.neighborhood.nodes.push(copy(duplicate.neighborhood.nodes[0]));
  assert.throws(() => core.validate(duplicate));
  const missing = copy(data); missing.neighborhood.center_id = "ent-not-present";
  assert.throws(() => core.validate(missing));
});

test("validation rejects nonstring empty and unsupported node identities or types", () => {
  for (const change of [d => d.neighborhood.nodes[0].id = 17,
    d => d.neighborhood.nodes[0].id = "", d => d.neighborhood.nodes[0].type = "__proto__",
    d => d.neighborhood.nodes[0].type = "body"]) {
    const altered = copy(data); change(altered); assert.throws(() => core.validate(altered));
  }
});

test("validation rejects duplicate relationship IDs and either dangling endpoint", () => {
  for (const change of [d => d.neighborhood.edges.push(copy(d.neighborhood.edges[0])),
    d => d.neighborhood.edges[0].source = "ent-missing", d => d.neighborhood.edges[0].target = "ent-missing"]) {
    const altered = copy(data); change(altered); assert.throws(() => core.validate(altered));
  }
});

test("validation rejects malformed relationship IDs and unknown predicates", () => {
  for (const change of [d => d.neighborhood.edges[0].id = "", d => d.neighborhood.edges[0].id = 12,
    d => d.neighborhood.edges[0].predicate = "__proto__", d => d.neighborhood.edges[0].predicate = "INFLUENCES_EVERYTHING"]) {
    const altered = copy(data); change(altered); assert.throws(() => core.validate(altered));
  }
});

test("validation rejects real nodes connected through a type-incompatible predicate", () => {
  const altered = copy(data);
  altered.neighborhood.edges[0].predicate = "HOLDS_OFFICE";
  assert.throws(() => core.validate(altered));
});

test("all nine schema selections emit only permitted type triples touching that type", () => {
  const predicates = new Map(data.ontology.predicates.map(p => [p.name, p]));
  for (const type of types) {
    const result = core.schemaConnections(data, type);
    assert(result.length > 0, type);
    assert.equal(new Set(ids(result)).size, result.length);
    for (const row of result) {
      const p = predicates.get(row.predicate);
      assert(p.subject_types.includes(row.source)); assert(p.object_types.includes(row.target));
      assert(row.source === type || row.target === type);
      assert.equal(row.id, `schema:${row.predicate}:${row.source}:${row.target}`);
      assert.equal(row.description, p.description);
      assert(!data.neighborhood.edges.some(edge => edge.id === row.id));
    }
  }
});

test("schema predicate filter is an intersection, not a union or instance edge", () => {
  assert.deepEqual(core.schemaConnections(data, "office", "HOLDS_OFFICE").map(({source, target, predicate}) =>
    ({source, target, predicate})), [{source: "person", target: "office", predicate: "HOLDS_OFFICE"}]);
  assert.deepEqual(core.schemaConnections(data, "asset", "HOLDS_OFFICE"), []);
  for (const p of data.ontology.predicates) for (const type of types) {
    assert.deepEqual(core.schemaConnections(data, type, p.name),
      core.schemaConnections(data, type).filter(row => row.predicate === p.name));
  }
});

test("prototype-shaped unknown and malformed schema selectors fail closed", () => {
  for (const value of ["__proto__", "constructor", "toString", "Office", "", null, undefined, {}])
    assert.deepEqual(core.schemaConnections(data, value), []);
  for (const value of ["__proto__", "constructor", "toString", "UNKNOWN", "", null, {}])
    assert.deepEqual(core.schemaConnections(data, "office", value), []);
});

test("saved neighborhood has the expected bounded historical and procurement cohorts", () => {
  const all = core.filterNeighborhood(data);
  assert.deepEqual(all.edges, data.neighborhood.edges);
  assert.equal(all.nodes.length, 11); assert.equal(all.edges.length, 12);
  const historical = core.filterNeighborhood(data, {lens: "historical"});
  const procurement = core.filterNeighborhood(data, {lens: "procurement"});
  assert.equal(historical.edges.length, 2); assert.equal(procurement.edges.length, 10);
  assert(historical.edges.every(e => e.predicate !== "PROCURES_FROM"));
  assert(procurement.edges.every(e => e.predicate === "PROCURES_FROM"));
  assert.deepEqual(new Set([...ids(historical.edges), ...ids(procurement.edges)]), new Set(ids(all.edges)));
});

test("search is case-insensitive trimmed and intersects the selected lens", () => {
  const historical = data.neighborhood.edges.find(e => e.predicate === "ADMINISTERS");
  assert.deepEqual(ids(core.filterNeighborhood(data, {lens: "historical", query: "  administers  "}).edges), [historical.id]);
  assert.deepEqual(core.filterNeighborhood(data, {lens: "procurement", query: "ADMINISTERS"}).edges, []);
  assert.deepEqual(ids(core.filterNeighborhood(data, {query: historical.id.toUpperCase()}).edges), [historical.id]);
  for (const lens of core.LENSES) for (const query of ["Consultancies", "administers", "not-a-real-record", "Deloitte"]) {
    const expected = core.filterNeighborhood(data, {query}).edges.filter(e =>
      lens === "all" || (lens === "procurement") === (e.predicate === "PROCURES_FROM"));
    assert.deepEqual(core.filterNeighborhood(data, {lens, query}).edges, expected);
  }
});

test("each procurement notice lookup matches only its own relationship, not supplier anchor evidence", () => {
  const notices = data.neighborhood.edges.filter(e => e.predicate === "PROCURES_FROM");
  assert.equal(notices.length, 10);
  assert.equal(new Set(notices.map(e => e.raw.notice_id)).size, notices.length);
  for (const edge of notices) {
    assert.match(edge.raw.notice_id, /^CN/);
    for (const lens of ["all", "procurement"]) {
      const found = core.filterNeighborhood(data, {lens, query: `  ${edge.raw.notice_id.toLowerCase()}  `});
      assert.deepEqual(ids(found.edges), [edge.id], `${lens}: ${edge.raw.notice_id}`);
      assert.deepEqual(new Set(ids(found.nodes)), new Set([data.neighborhood.center_id, edge.source, edge.target]));
    }
    assert.deepEqual(core.filterNeighborhood(data, {lens: "historical", query: edge.raw.notice_id}).edges, []);
  }
  const regression = notices.find(e => e.raw.notice_id === "CN4193553");
  assert(regression);
  assert.deepEqual(ids(core.filterNeighborhood(data, {query: "CN4193553"}).edges), [regression.id]);
});

test("relationship search ignores text injected only into nested supplier evidence", () => {
  const altered = copy(data), marker = "nested-evidence-only-marker-5937";
  const procurement = altered.neighborhood.edges.find(e => e.predicate === "PROCURES_FROM");
  procurement.raw.supplier = {label: marker, evidence: [{paraphrase: marker, locator: marker}]};
  assert.deepEqual(core.filterNeighborhood(altered, {query: marker}).edges, []);
  assert.deepEqual(ids(core.filterNeighborhood(altered, {query: procurement.raw.notice_id}).edges), [procurement.id]);
});

test("clear and no-match search preserve the cohort or retain only the center", () => {
  assert.deepEqual(core.filterNeighborhood(data, {query: "  "}), core.filterNeighborhood(data));
  const result = core.filterNeighborhood(data, {query: "definitely-no-matching-atlas-record-9183"});
  assert.deepEqual(result.edges, []);
  assert.deepEqual(ids(result.nodes), [data.neighborhood.center_id]);
});

test("filtered node set is exactly the selected edge endpoints plus center", () => {
  for (const lens of core.LENSES) for (const query of ["", "ADMINISTERS", "Deloitte", "unmatched-9183"]) {
    const result = core.filterNeighborhood(data, {lens, query});
    assert.deepEqual(new Set(ids(result.nodes)),
      new Set([data.neighborhood.center_id, ...result.edges.flatMap(e => [e.source, e.target])]));
    for (const edge of result.edges) assert(data.neighborhood.edges.includes(edge));
    for (const node of result.nodes) assert(data.neighborhood.nodes.includes(node));
  }
});

test("unknown lens values use the documented all-lens fallback without property lookup", () => {
  for (const lens of ["__proto__", "constructor", "HISTORICAL", "", null, {}, 1])
    assert.deepEqual(core.filterNeighborhood(data, {lens}), core.filterNeighborhood(data, {lens: "all"}));
  for (const query of ["__proto__", "constructor", "toString"])
    assert.doesNotThrow(() => core.filterNeighborhood(data, {query}));
});

test("edge grouping preserves parallel assertions separately in first-seen order", () => {
  const edges = [
    {id: "a", source: "one", target: "two"}, {id: "b", source: "two", target: "one"},
    {id: "c", source: "one", target: "two"}, {id: "d", source: "one", target: "three"}
  ];
  const result = core.groupEdges(edges);
  assert.deepEqual(result.map(g => [g.source, g.target, ids(g.edges)]),
    [["one", "two", ["a", "c"]], ["two", "one", ["b"]], ["one", "three", ["d"]]]);
  assert.equal(result[0].edges[0], edges[0]);
  assert.deepEqual(core.groupEdges(edges), result);
  assert.deepEqual(core.groupEdges([]), []);
});

test("group keys cannot collide through punctuation or prototype-shaped identities", () => {
  const edges = [
    {id: "a", source: "a,b", target: "c"}, {id: "b", source: "a", target: "b,c"},
    {id: "c", source: "__proto__", target: "constructor"}, {id: "d", source: "constructor", target: "__proto__"}
  ];
  assert.equal(core.groupEdges(edges).length, 4);
  assert.equal(core.groupEdges(data.neighborhood.edges).flatMap(g => g.edges).length, 12);
});

test("HTTPS source URLs with ordinary encoded path/query remain usable", () => {
  for (const value of ["https://example.gov.au/path", "https://example.gov.au/a%20b?q=x%20y#section",
    "https://files.parliament.nsw.gov.au/fileapi/ParlFiles/GetArtifact?serverRelativeUrl=%2Fhp%2Fa.pdf"])
    assert.equal(core.safeURL(value), new URL(value).href);
  for (const node of data.neighborhood.nodes) for (const evidence of node.evidence) assert(core.safeURL(evidence.url));
  for (const edge of data.neighborhood.edges) for (const evidence of edge.evidence) assert(core.safeURL(evidence.url));
});

test("active non-HTTPS credentialed and ambiguous source URLs are rejected", () => {
  for (const value of [null, {}, "", "javascript:alert(1)", "data:text/html,x", "http://example.com",
    "file:///private/a", "//example.com", "https://user:pass@example.com", "https://user@example.com",
    " https://example.com", "https://example.com\n", "https:\\example.com", "https:example.com", "https:///example.com"])
    assert.equal(core.safeURL(value), null, String(value));
});

test("raw encoded controls and malformed percent encodings are rejected", () => {
  for (const value of ["https://example.com/\u0000", "https://example.com/\u007f", "https://example.com/\u0085",
    "https://example.com/%00", "https://example.com/%0a", "https://example.com/%1F", "https://example.com/%7f",
    "https://example.com/%C2%85", "https://example.com/%zz", "https://example.com/%"])
    assert.equal(core.safeURL(value), null, String(value));
});

test("date and text labels preserve literal precision and unknown dates", () => {
  for (const value of [null, undefined, ""]) assert.equal(core.dateLabel(value), "Not recorded");
  for (const value of ["2026", "2026-08", "2026-08-06", "2026-09-21T15:35:45Z"])
    assert.equal(core.dateLabel(value), value);
  assert.equal(core.humanPredicate("HOLDS_OFFICE"), "holds office");
  assert.equal(core.typeLabel("office"), "Office");
  assert.equal(core.typeLabel(null), "");
});

test("filtering retains original evidence dates status value semantics and raw records", () => {
  for (const lens of core.LENSES) for (const edge of core.filterNeighborhood(data, {lens}).edges) {
    const original = data.neighborhood.edges.find(e => e.id === edge.id);
    assert.equal(edge, original);
    for (const key of ["evidence", "valid_from", "valid_to", "date_meaning", "raw", "assertion_type",
      "review_status", "confidence", "reported_value_aud", "value_semantics", "source_ref"])
      assert.equal(edge[key], original[key]);
  }
  const datedUnknown = data.neighborhood.edges.find(e => e.valid_to == null);
  assert(datedUnknown); assert.equal(core.dateLabel(datedUnknown.valid_to), "Not recorded");
});

test("tour has five bounded steps and every graph step binds an existing visible edge", () => {
  const steps = core.tour(data);
  assert.equal(steps.length, 5);
  assert.deepEqual(steps.map(s => s.mode), ["model", "model", "neighborhood", "neighborhood", "research"]);
  for (const step of steps) {
    assert.equal(typeof step.title, "string"); assert(step.title.trim()); assert(step.body.trim());
    if (step.mode === "model") assert(types.includes(step.type));
    if (step.mode === "neighborhood") {
      assert(core.LENSES.includes(step.lens));
      assert(core.filterNeighborhood(data, {lens: step.lens}).edges.some(e => e.id === step.edge));
    }
  }
  const selected = data.neighborhood.edges.find(e => e.id === steps[2].edge);
  assert.equal(selected.predicate, "ADMINISTERS");
  assert.match(steps[3].body, /does not establish expenditure/);
  assert.match(steps[4].body, /not automatically canonical/);
});

test("tour historical fallback never selects a procurement edge", () => {
  const altered = copy(data);
  altered.neighborhood.edges = altered.neighborhood.edges.filter(e => e.predicate !== "ADMINISTERS");
  const step = core.tour(altered)[2];
  const selected = altered.neighborhood.edges.find(e => e.id === step.edge);
  assert(selected); assert.notEqual(selected.predicate, "PROCURES_FROM");
});

test("all presentation helpers are repeatable and leave input data and saved bytes unchanged", () => {
  const before = JSON.stringify(data);
  for (let repeat = 0; repeat < 2; repeat++) {
    core.validate(data);
    for (const type of types) core.schemaConnections(data, type);
    for (const lens of core.LENSES) core.filterNeighborhood(data, {lens, query: "a"});
    core.groupEdges(data.neighborhood.edges);
    core.tour(data);
  }
  assert.equal(JSON.stringify(data), before);
  assert.equal(fs.readFileSync(payloadPath, "utf8"), payloadBytes);
});

test("narrative validates separately while legacy payloads without narrative remain supported", () => {
  const fixture = narrativeFixture();
  assert.equal(core.validate(fixture), true);
  delete fixture.narrative;
  assert.equal(core.validate(fixture), true);
});

test("the actual narrative adapter resolves every citation against its unmodified frozen case or profile", () => {
  assert(data.narrative);
  assert.equal(data.narrative.canonical_record, false);
  assert.deepEqual(data.narrative.raw_case, JSON.parse(caseBytes));
  for (const item of [...data.narrative.paragraphs, ...data.narrative.players]) {
    assert(item.citations.length > 0);
    for (const ref of item.citations) {
      const result = core.resolveNarrativeCitation(data, ref);
      assert.equal(result.evidence, result.record.evidence[ref.evidence_index]);
      if (ref.kind === "case") {
        assert(data.narrative.raw_case.records.includes(result.record));
        assert(data.narrative.raw_case.sources.includes(result.source));
      } else {
        assert(data.neighborhood.records.includes(result.record));
        assert.equal(result.source, null);
      }
    }
  }
  assert.equal(core.validate(data), true);
});

test("case citation Y1 preserves exact month precision and unestablished receipt/publication", () => {
  const fixture = narrativeFixture(), result = core.resolveNarrativeCitation(fixture, caseCitation("Y1"));
  const rawCase = fixture.narrative.raw_case;
  assert.equal(result.kind, "case");
  assert.equal(result.record, rawCase.records.find(record => record.id === "Y1"));
  assert.equal(result.evidence, result.record.evidence[0]);
  assert.equal(result.source, rawCase.sources.find(item => item.id === "SCA"));
  assert.deepEqual(result.record.dates, [{
    value: "2021-05", precision: "month", role: "document_date", source_id: "SCA",
    basis: "Document date only; receipt and first publication not established"
  }]);
  assert.equal(result.source.metadata.document_date, "2021-05");
  assert.equal(result.source.metadata.date_precision, "month");
  assert.equal(result.source.availability_at_decision_end, "not_established");
  assert.deepEqual(result.evidence.locators, ["PDF p9, Underperformance test"]);
  assert.equal(result.evidence.role, "support");
  assert.equal(Object.hasOwn(result.evidence, "anchor_id"), false);
});

test("case citation Y6 retains retrospective publication, unknown action date and source inspection limits", () => {
  const fixture = narrativeFixture(), result = core.resolveNarrativeCitation(fixture, caseCitation("Y6"));
  assert.equal(result.record.kind, "reported_action");
  assert.deepEqual(result.record.dates.map(({value, precision, role}) => ({value, precision, role})), [
    {value: null, precision: "unknown", role: "action_date"},
    {value: "2022-06-24", precision: "day", role: "publication_date"},
    {value: "2021-09-27", precision: "day", role: "deadline"}
  ]);
  assert.equal(result.source.id, "ASIC729");
  assert.equal(result.source.temporal_use, "retrospective");
  assert.equal(result.source.availability_at_decision_end, "published_after_cutoff");
  assert.equal(result.source.metadata.publication_date, "2022-06-24");
  assert.equal(result.source.metadata.mode, "reference_only");
  assert.equal(result.source.metadata.text_inspected, true);
  assert.equal(result.source.metadata.visual_check_completed, false);
  assert.equal(result.record.metrics.universal_member_receipt_verified, false);
  assert.equal(result.record.metrics.underlying_notices_inspected, false);
  assert.deepEqual(result.evidence.locators, ["PDF p6", "PDF pp13-14", "PDF p20"]);
});

test("profile citation returns its original record and evidence without inventing a case source", () => {
  const fixture = narrativeFixture(), ref = fixture.narrative.paragraphs[2].citations[0];
  const result = core.resolveNarrativeCitation(fixture, ref);
  assert.equal(result.kind, "profile");
  assert.equal(result.record, fixture.neighborhood.records.find(record => record.id === ref.record_id));
  assert.equal(result.evidence, result.record.evidence[0]);
  assert.equal(result.source, null);
  assert.equal(result.record.event_date, "2021-08-31");
  assert.deepEqual(result.evidence, data.neighborhood.records.find(record => record.id === ref.record_id).evidence[0]);
  assert.throws(() => core.resolveNarrativeCitation(fixture, {...ref, kind: "case"}), /unknown case record/);
  assert.throws(() => core.resolveNarrativeCitation(fixture, {...caseCitation("Y1"), kind: "profile"}), /unknown profile record/);
});

test("statutory trustee category and ASIC review sample remain distinct noncanonical collectives", () => {
  const fixture = narrativeFixture(), rawCase = fixture.narrative.raw_case;
  const statutory = rawCase.actors.find(actor => actor.id === "statutory_trustees");
  const reviewed = rawCase.actors.find(actor => actor.id === "trustees");
  assert.notEqual(statutory.id, reviewed.id); assert.notEqual(statutory.label, reviewed.label);
  for (const actor of [statutory, reviewed]) {
    assert.equal(actor.kind, "collective"); assert.equal(actor.canonical_ref, null);
    assert(fixture.narrative.players.some(player => player.actor_id === actor.id));
    assert(!fixture.neighborhood.nodes.some(node => node.id === actor.id));
  }
  const duty = core.resolveNarrativeCitation(fixture, caseCitation("Y2-rule"));
  const reported = core.resolveNarrativeCitation(fixture, caseCitation("Y6"));
  assert(duty.record.actor_ids.includes(statutory.id));
  assert(!duty.record.actor_ids.includes(reviewed.id));
  assert(reported.record.actor_ids.includes(reviewed.id));
  assert(!reported.record.actor_ids.includes(statutory.id));
  assert.notEqual(duty.source.id, reported.source.id);
  assert.equal(core.validate(fixture), true);
});

test("citation resolver rejects malformed references, IDs, indices and unknown kinds with readable errors", () => {
  const fixture = narrativeFixture();
  const invalid = [null, undefined, [], {}, "Y1",
    ...["__proto__", "constructor", "", "CASE", "unknown"].map(kind => ({...caseCitation("Y1"), kind})),
    ...["__proto__", "constructor", "", " ", "missing-record", 12, null].map(record_id => ({...caseCitation("Y1"), record_id})),
    ...[-1, "0", 0.5, null, undefined, NaN, Infinity, 99].map(evidence_index => ({...caseCitation("Y1"), evidence_index}))
  ];
  // An omitted index is invalid too; the test helper's default is deliberately not used here.
  invalid.push({kind: "case", record_id: "Y1"});
  for (const ref of invalid) assert.throws(() => core.resolveNarrativeCitation(fixture, ref), /Invalid narrative citation:/);
});

test("citation resolver rejects missing evidence, dangling sources and ambiguous record/source identities", () => {
  for (const change of [
    d => d.narrative.raw_case.records.find(record => record.id === "Y1").evidence = [],
    d => d.narrative.raw_case.records.find(record => record.id === "Y1").evidence = {0: {}},
    d => d.narrative.raw_case.records.find(record => record.id === "Y1").evidence[0] = null,
    d => d.narrative.raw_case.records.find(record => record.id === "Y1").evidence[0].source_id = "missing-source",
    d => d.narrative.raw_case.records.find(record => record.id === "Y1").evidence[0].source_id = null,
    d => d.narrative.raw_case.sources = [],
    d => d.narrative.raw_case.sources.push(copy(d.narrative.raw_case.sources.find(item => item.id === "SCA"))),
    d => d.narrative.raw_case.records.push(copy(d.narrative.raw_case.records.find(record => record.id === "Y1")))
  ]) {
    const fixture = narrativeFixture(); change(fixture);
    assert.throws(() => core.resolveNarrativeCitation(fixture, caseCitation("Y1")), /Invalid narrative citation:/);
  }
  const missingCase = narrativeFixture(); delete missingCase.narrative;
  assert.throws(() => core.resolveNarrativeCitation(missingCase, caseCitation("Y1")), /case records are unavailable/);
});

test("narrative validation rejects canonical promotion or missing false flags", () => {
  for (const change of [
    d => d.narrative = null,
    d => d.narrative.canonical_record = true,
    d => delete d.narrative.canonical_record,
    d => d.narrative.raw_case.canonical_record = true,
    d => delete d.narrative.raw_case.canonical_record,
    d => d.narrative.raw_case = null
  ]) {
    const fixture = narrativeFixture(); change(fixture);
    assert.throws(() => core.validate(fixture), /noncanonical research record/);
  }
});

test("narrative validation rejects duplicate sections/players and unknown or ambiguous actor identities", () => {
  for (const change of [
    d => d.narrative.paragraphs = [],
    d => d.narrative.paragraphs = null,
    d => d.narrative.players = null,
    d => d.narrative.paragraphs.push(copy(d.narrative.paragraphs[0])),
    d => d.narrative.players.push(copy(d.narrative.players[0])),
    d => d.narrative.paragraphs[0].id = "",
    d => d.narrative.players[0].actor_id = "__proto__",
    d => d.narrative.players[0].actor_id = null,
    d => d.narrative.raw_case.actors.push(copy(d.narrative.raw_case.actors[0])),
    d => d.narrative.raw_case.records.push(copy(d.narrative.raw_case.records[0])),
    d => d.narrative.raw_case.sources.push(copy(d.narrative.raw_case.sources[0]))
  ]) {
    const fixture = narrativeFixture(); change(fixture);
    assert.throws(() => core.validate(fixture), /narrative/i);
  }
});

test("narrative validation requires citations for every paragraph and player and resolves every item", () => {
  for (const key of ["paragraphs", "players"]) {
    for (const citations of [[], null, {}, undefined, [caseCitation("Y1"), caseCitation("missing")]]) {
      const fixture = narrativeFixture(); fixture.narrative[key][0].citations = citations;
      assert.throws(() => core.validate(fixture), /narrative/i);
    }
  }
  const dangling = narrativeFixture();
  dangling.narrative.raw_case.sources = dangling.narrative.raw_case.sources.filter(source => source.id !== "SCA");
  assert.throws(() => core.validate(dangling), /unknown case source SCA/);
});

test("narrative resolution and validation do not mutate source metadata or canonical graph populations", () => {
  const fixture = narrativeFixture(), before = JSON.stringify(fixture);
  for (const row of [...fixture.narrative.paragraphs, ...fixture.narrative.players])
    for (const citation of row.citations) core.resolveNarrativeCitation(fixture, citation);
  core.validate(fixture);
  assert.equal(JSON.stringify(fixture), before);
  assert.equal(fixture.neighborhood.nodes.length, 11);
  assert.equal(fixture.neighborhood.edges.length, 12);
  assert.equal(fixture.neighborhood.records.length, 12);
  assert.deepEqual(fixture.neighborhood, data.neighborhood);
  assert.deepEqual(core.filterNeighborhood(fixture), core.filterNeighborhood(data));
  assert.deepEqual(core.tour(fixture), core.tour(data));
  assert.equal(JSON.stringify(fixture.narrative.raw_case), JSON.stringify(JSON.parse(caseBytes)));
});
