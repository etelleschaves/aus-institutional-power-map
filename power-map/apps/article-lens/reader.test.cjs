"use strict";
const {test} = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const reader = require("./reader.js");

function fixture() {
  const packet = {
    case: {
      article: {cutoff: "2026-05-31"},
      claims: [{id: "c-a", text: "A conditional power.", kind: "authority", status: "supported",
        attribution: null, entity_ids: ["a-one"], evidence_refs: ["e-a"], limits: ["Only within scope."]}],
      entities: [{id: "a-one", label: "AEMO", discovery: "jurisdictional_lead"}],
      sources: [{id: "s-a", availability_at_cutoff: "before_or_on"}],
      evidence: [{id: "e-a", source_id: "s-a", role: "support"}]
    },
    claim_details: [{claim_id: "c-a", mode: "authority", qualifiers: ["Not performance"],
      conditions: ["After a threat"], jurisdictions: ["East coast"]}],
    source_details: [{source_id: "s-a", content_date: {value: null, precision: "unknown"}}],
    connection_details: []
  };
  return packet;
}
const filters = () => ({query: "", mode: "all", discovery: "all", time: "all"});
test("only safe HTTPS source links are offered", () => {
  assert.equal(reader.safeSourceURL("javascript:alert(1)"), null);
  assert.equal(reader.safeSourceURL("https://user:pass@example.com"), null);
  assert.equal(reader.safeSourceURL("https://example.com/\nfoo"), null);
  assert.equal(reader.safeSourceURL("https://example.com/safe"), "https://example.com/safe");
});
test("local artifact links cannot escape or become protocols", () => {
  for (const path of ["/etc/passwd", "../x", "a/../../b", "C:/secret", "a\\b", "a//b", ""]) {
    assert.equal(reader.safeLocalURL(path), null);
  }
  assert.equal(reader.safeLocalURL("power-map/source with space.pdf"),
    "../../../power-map/source%20with%20space.pdf");
});
test("unknown dates are not converted into an event date", () => {
  assert.equal(reader.afterCutoff({value: null, precision: "unknown"}, "2026-05-31"), false);
  assert.equal(reader.afterCutoff({value: "2026-06", precision: "month"}, "2026-05-31"), true);
  assert.equal(reader.afterCutoff({value: "2026", precision: "year"}, "2026-05-31"), false);
});
test("strict cutoff excludes late and unknown publication sources", () => {
  const packet = fixture(), claim = packet.case.claims[0];
  assert.equal(reader.claimMatches(claim, reader.indexCase(packet), {...filters(), time: "cutoff"}), true);
  packet.case.sources[0].availability_at_cutoff = "after";
  assert.equal(reader.claimMatches(claim, reader.indexCase(packet), {...filters(), time: "cutoff"}), false);
  packet.case.sources[0].availability_at_cutoff = "unknown";
  assert.equal(reader.claimMatches(claim, reader.indexCase(packet), {...filters(), time: "cutoff"}), false);
});
test("strict cutoff excludes an explicitly later content version", () => {
  const packet = fixture();
  packet.source_details[0].content_date = {value: "2026-07-01", precision: "day"};
  assert.equal(reader.claimTime(packet.case.claims[0], reader.indexCase(packet)).hasLate, true);
});
test("a mixed pre/post-cutoff evidence basis is not rewritten", () => {
  const packet = fixture();
  packet.case.sources.push({id: "s-b", availability_at_cutoff: "after"});
  packet.case.evidence.push({id: "e-b", source_id: "s-b", role: "counter"});
  packet.case.claims[0].evidence_refs.push("e-b");
  assert.equal(reader.claimTime(packet.case.claims[0], reader.indexCase(packet)).eligible, false);
});
test("metadata alone does not make an undated substantive claim eligible", () => {
  const packet = fixture();
  packet.case.evidence[0].role = "metadata";
  assert.equal(reader.claimTime(packet.case.claims[0], reader.indexCase(packet)).eligible, false);
});
test("authority filter does not promote a conditional power to an action", () => {
  const packet = fixture(), ctx = reader.indexCase(packet), claim = packet.case.claims[0];
  assert.equal(reader.claimMatches(claim, ctx, {...filters(), mode: "authority"}), true);
  assert.equal(reader.claimMatches(claim, ctx, {...filters(), mode: "documented_action"}), false);
});
test("entity discovery and contextual qualifications are searchable", () => {
  const packet = fixture(), ctx = reader.indexCase(packet), claim = packet.case.claims[0];
  assert.equal(reader.claimMatches(claim, ctx, {...filters(), discovery: "unnamed", query: "AEMO"}), true);
  assert.equal(reader.claimMatches(claim, ctx, {...filters(), discovery: "explicit"}), false);
  assert.equal(reader.claimMatches(claim, ctx, {...filters(), query: "after a threat"}), true);
});

function realBundle() {
  const sandbox = {window: {}};
  vm.runInNewContext(fs.readFileSync(path.join(__dirname, "data.js"), "utf8"), sandbox);
  return sandbox.window.ARTICLE_LENS_DATA;
}
test("real bundle keeps all 39 Grattan recommendations in proposal mode", () => {
  const data = realBundle();
  const grattan = data.cases.find(row => row.packet_id.includes("grattan"));
  const ctx = reader.indexCase(grattan);
  assert.equal(grattan.coverage.rows.length, 39);
  for (const row of grattan.coverage.rows) {
    assert.equal(ctx.details.get(row.claim_id).mode, "proposal");
    assert.equal(reader.claimMatches(ctx.claims.get(row.claim_id), ctx, {...filters(), mode: "documented_action"}), false);
  }
});
test("real bundle exposes late BBC company evidence separately", () => {
  const packet = realBundle().cases.find(row => row.packet_id.includes("bbc"));
  const ctx = reader.indexCase(packet);
  const enriched = packet.case.claims.filter(claim => reader.claimTime(claim, ctx).hasLate);
  assert.ok(enriched.length > 0);
  for (const claim of enriched) assert.equal(reader.claimMatches(claim, ctx, {...filters(), time: "cutoff"}), false);
});
function mountReader(bundle = realBundle(), browser = {}) {
  // A small DOM stand-in catches data/renderer integration errors. It does not
  // substitute for real-browser layout, focus, accessibility or CSP checks.
  class Element {
    constructor(tag) {
      this.tagName = tag.toUpperCase(); this.children = []; this.dataset = {};
      this.attributes = {}; this.events = {}; this.isConnected = true; this.open = false;
      this.className = ""; this.value = ""; this.textContent = "";
      this.classList = {
        add: value => { this.className += " " + value; },
        toggle: () => {}
      };
    }
    append(...children) { this.children.push(...children); }
    replaceChildren(...children) { this.children = children; }
    addEventListener(name, fn) { (this.events[name] ||= []).push(fn); }
    setAttribute(name, value) { this.attributes[name] = value; }
    removeAttribute(name) { delete this.attributes[name]; }
    querySelectorAll(tag) {
      return this.children.flatMap(child => [
        ...(child.tagName === tag.toUpperCase() ? [child] : []),
        ...(child.querySelectorAll ? child.querySelectorAll(tag) : [])
      ]);
    }
    focus() {}
    showModal() { this.open = true; }
    close() { this.open = false; this.fire("close"); }
    fire(name) { for (const fn of this.events[name] || []) fn({target: this, currentTarget: this}); }
  }
  const html = fs.readFileSync(path.join(__dirname, "index.html"), "utf8");
  const ids = new Map([...html.matchAll(/\bid="([^"]+)"/g)].map(match => [match[1], new Element("div")]));
  const doc = {getElementById: id => ids.get(id), createElement: tag => new Element(tag), activeElement: null};
  const sandbox = {window: {ARTICLE_LENS_DATA: bundle, ...browser}, document: doc, URL, Intl};
  vm.runInNewContext(fs.readFileSync(path.join(__dirname, "reader.js"), "utf8"), sandbox);
  return ids;
}
const allText = node => node.textContent + node.children.map(allText).join("");
const navigation = (ids, name) => ids.get("navigation").children.find(node => node.dataset.view === name);
function withReading() {
  const bundle = realBundle();
  const grattan = bundle.cases.find(row => row.packet_id.includes("grattan"));
  grattan.institutional_reading = {
    title: "Out of Gas — Institutional Reading", kind: "preserved_study",
    source: {path: "power-map/research/Institutional reading.md", sha256: "a".repeat(64)},
    note: "Preserved analysis, not a new source inspection or human approval.",
    sections: [
      {id: "central", title: "Central finding", claim_ids: [grattan.case.claims[0].id], blocks: [
        {type: "paragraph", inlines: [{type: "strong", text: "A conditional proposal"},
          {type: "text", text: " is not an adopted reform. "},
          {type: "emphasis", text: "Participation remains unverified."},
          {type: "link", text: "Official source", href: "https://example.com/source", link_kind: "remote"}]}
      ]},
      {id: "argument", title: "1. What Grattan is arguing—and what remains contested", claim_ids: [], blocks: [
        {type: "paragraph", inlines: [{type: "text", text: "<img src=x onerror=alert(1)> is literal text."}]},
        {type: "list", items: [[{type: "text", text: "An unresolved question. "},
          {type: "link", text: "Archived source", href: "power-map/source with space.pdf", link_kind: "local"}],
          [{type: "link", text: "Unsafe citation", href: "javascript:alert(1)", link_kind: "remote"}]]}
      ]},
      {id: "workstreams", title: "2. The seven workstreams, translated into institutions", claim_ids: [], blocks:
        Array.from({length: 7}, (_, index) => ({type: "heading", level: 3,
          inlines: [{type: "text", text: "Workstream " + (index + 1)}]}))}
    ]
  };
  return bundle;
}
test("all nine views and claim dialogs render for all three real cases", () => {
  const ids = mountReader();
  assert.equal(ids.get("navigation").children.length, 9);
  assert.equal(navigation(ids, "reading").attributes["aria-current"], "page");
  for (const caseIndex of [0, 1, 2]) {
    ids.get("case-select").value = String(caseIndex);
    ids.get("case-select").fire("change");
    assert.equal(navigation(ids, "reading").attributes["aria-current"], "page", "case switches start with the reading");
    for (const nav of ids.get("navigation").children) {
      nav.fire("click");
      assert.ok(ids.get("view").children.length > 0, nav.dataset.view + " should render");
      if (nav.dataset.view === "claims") {
        const claimButton = ids.get("view").querySelectorAll("button")
          .find(node => node.className.includes("card-action"));
        assert.ok(claimButton);
        claimButton.fire("click");
        assert.equal(ids.get("claim-dialog").open, true);
        assert.ok(ids.get("dialog-body").children.length > 4);
        ids.get("close-dialog").fire("click");
      }
    }
  }
});
test("Institutional Reading preserves prose, emphasis, lists, seven workstreams and source identity", () => {
  const ids = mountReader(withReading()), view = ids.get("view");
  const text = allText(view);
  assert.match(text, /A conditional proposal is not an adopted reform/);
  assert.match(text, /Participation remains unverified/);
  assert.match(text, /<img src=x onerror=alert\(1\)> is literal text/);
  assert.match(text, /not a new source inspection or human approval/);
  assert.match(text, /SHA-256 a{64}/);
  assert.equal(view.querySelectorAll("h3").length, 7);
  assert.equal(view.querySelectorAll("strong").length, 1);
  assert.equal(view.querySelectorAll("em").length, 1);
  assert.equal(view.querySelectorAll("img").length, 0);
  const links = view.querySelectorAll("a");
  assert.equal(links.find(link => link.textContent === "Official source").href, "https://example.com/source");
  assert.equal(links.find(link => link.textContent === "Archived source").href, "../../../power-map/source%20with%20space.pdf");
  assert.ok(links.some(link => link.href === "../../../power-map/research/Institutional%20reading.md"));
  assert.ok(!links.some(link => link.href.startsWith("javascript:")));
  assert.match(text, /Unsafe citation · link unavailable/);
  const targets = new Set([...view.querySelectorAll("h2"), ...view.querySelectorAll("h3")].map(node => node.id));
  const jumpLinks = links.filter(link => link.href.startsWith("#"));
  assert.equal(jumpLinks.length, 10);
  for (const link of jumpLinks) assert.ok(targets.has(link.href.slice(1)), "each contents link has a rendered target");
});
test("reading remains complete under claim filters and links to existing evidence dialogs", () => {
  const ids = mountReader(withReading());
  navigation(ids, "claims").fire("click");
  ids.get("search").value = "no-matching-claims-expect-full-reading";
  ids.get("search").fire("input");
  navigation(ids, "reading").fire("click");
  assert.equal(ids.get("filter-panel").hidden, true);
  assert.match(ids.get("view-status").textContent, /Complete saved institutional reading/);
  assert.equal(ids.get("view").querySelectorAll("h3").length, 7);
  assert.match(allText(ids.get("view")), /Related claims—not sentence-level verification of this narrative/);
  const related = ids.get("view").querySelectorAll("button").find(node => node.className === "claim-link");
  assert.ok(related);
  related.fire("click");
  assert.equal(ids.get("claim-dialog").open, true);
  assert.match(allText(ids.get("dialog-body")), /Conditions & qualifications/);
});
test("real Grattan reading includes all requested sections and the seven institutional workstreams", () => {
  const bundle = realBundle(), packet = bundle.cases.find(row => row.packet_id.includes("grattan"));
  const reading = packet.institutional_reading;
  assert.equal(reading.kind, "preserved_study");
  assert.equal(reading.sections.length, 3);
  assert.match(reading.sections[0].title, /central finding/i);
  assert.match(reading.sections[1].title, /What Grattan is arguing.*what remains contested/);
  assert.match(reading.sections[2].title, /seven workstreams.*translated into institutions/);
  const workstreams = reading.sections[2].blocks.filter(block => block.type === "heading");
  assert.equal(workstreams.length, 7);
  for (const [index, heading] of workstreams.entries()) {
    assert.ok(heading.inlines.map(inline => inline.text).join("").startsWith("2." + (index + 1)));
  }
  const ids = mountReader(bundle), view = ids.get("view");
  assert.match(allText(view), /A necessary boundary around the modelling/);
  assert.ok(view.querySelectorAll("a").some(link => link.href === reader.safeLocalURL(reading.source.path)));
  assert.ok(allText(view).includes("SHA-256 " + reading.source.sha256));
});
test("every paragraph of each real saved reading is rendered in order without summary truncation", () => {
  const bundle = realBundle(), ids = mountReader(bundle);
  for (const [caseIndex, packet] of bundle.cases.entries()) {
    ids.get("case-select").value = String(caseIndex);
    ids.get("case-select").fire("change");
    assert.ok(packet.institutional_reading.sections.length > 0);
    const expected = packet.institutional_reading.sections.flatMap(section => section.blocks)
      .filter(block => block.type === "paragraph")
      .map(block => block.inlines.map(inline => inline.text).join(""));
    const rendered = ids.get("view").querySelectorAll("p")
      .filter(node => node.className === "reading-prose").map(allText);
    assert.equal(JSON.stringify(rendered), JSON.stringify(expected), packet.packet_id);
    if (packet.institutional_reading.kind === "claim_reading") {
      assert.ok(ids.get("view").querySelectorAll("a").some(link => link.href === reader.safeLocalURL(packet.parent.path)));
    }
  }
});
test("BBC and Regis display full authored studies, not the claim-list fallback", () => {
  const bundle = realBundle(), ids = mountReader(bundle);
  for (const [index, packet] of bundle.cases.entries()) {
    if (packet.packet_id.includes("grattan")) continue;
    const reading = packet.institutional_reading;
    assert.equal(reading.kind, "authored_study");
    assert.equal(reading.sections.length, 7);
    assert.equal(reading.sections[0].title, "The central finding");
    assert.equal(reading.sections.at(-1).title, "Research boundary");
    ids.get("case-select").value = String(index);
    ids.get("case-select").fire("change");
    const view = ids.get("view"), text = allText(view);
    const link = view.querySelectorAll("a").find(a => a.textContent === "Open the full local study ↗");
    assert.ok(link);
    assert.equal(link.href, reader.safeLocalURL(reading.source.path));
    assert.ok(!text.includes("A reading assembled from the exact saved case claims"));
    assert.match(text, /not sentence-level verification/);
    assert.ok(view.querySelectorAll("p").filter(p => p.className === "reading-prose").length >= 15);
    const buttons = view.querySelectorAll("button").filter(b => b.className === "claim-link");
    assert.ok(buttons.length > 0);
    buttons[0].fire("click");
    assert.equal(ids.get("claim-dialog").open, true);
  }
});
test("reading fragments clear on case and view changes, with case scroll reset only", () => {
  const location = {href: "file:///local/index.html?case=local#reading-section-2-heading-32", hash: "#reading-section-2-heading-32"};
  const state = {preserved: true}, historyCalls = [], scrollCalls = [];
  const browser = {location, history: {state, replaceState: (...args) => {
    historyCalls.push(args); location.href = args[2]; location.hash = "";
  }}, scrollTo: options => scrollCalls.push(options)};
  const ids = mountReader(withReading(), browser);
  assert.equal(historyCalls.length, 0, "initial loading preserves an intentional deep link");
  navigation(ids, "reading").fire("click");
  assert.equal(historyCalls.length, 0, "selecting the current view preserves its anchor");
  navigation(ids, "claims").fire("click");
  assert.equal(historyCalls.length, 1);
  assert.equal(historyCalls[0][0], state, "existing browser history state survives");
  assert.equal(historyCalls[0][2], "file:///local/index.html?case=local");
  assert.equal(scrollCalls.length, 0);
  navigation(ids, "reading").fire("click");
  location.hash = "#reading-section-1";
  location.href += location.hash;
  ids.get("case-select").value = "0";
  ids.get("case-select").fire("change");
  assert.equal(historyCalls.length, 2);
  assert.equal(scrollCalls.length, 1);
  assert.equal(scrollCalls[0].top, 0);
  assert.equal(scrollCalls[0].left, 0);
  assert.equal(navigation(ids, "reading").attributes["aria-current"], "page");
  location.hash = "#unrelated-bookmark";
  location.href += location.hash;
  navigation(ids, "claims").fire("click");
  assert.equal(historyCalls.length, 2, "unrelated fragments are untouched");
});
test("older bundles explicitly report an unavailable reading without blocking existing views", () => {
  const bundle = realBundle();
  for (const packet of bundle.cases) delete packet.institutional_reading;
  const ids = mountReader(bundle);
  assert.match(allText(ids.get("view")), /No Institutional Reading is included/);
  ids.get("view").querySelectorAll("button")[0].fire("click");
  assert.equal(navigation(ids, "situation").attributes["aria-current"], "page");
  assert.match(allText(ids.get("view")), /Read the situation through its institutions/);
});
