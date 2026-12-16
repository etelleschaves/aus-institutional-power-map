/* Offline browser acceptance. No server, source acquisition, PDFs or human sign-off.
 * Usage: NODE_PATH=<installed dependencies> node tests/browser.cjs <fresh absolute output directory>
 * The supplied directory must already exist, be empty and not be a symlink.
 */
"use strict";

const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const {pathToFileURL} = require("node:url");
const {chromium} = require("playwright");
const CaseCore = require("../core.js");

const app = path.resolve(__dirname, "..");
const repository = path.resolve(app, "../../..");
const caseDirectory = path.join(repository, "power-map/11-institutional-explanations/case-format.2026-10-05/cases");
const cases = ["yfys-2021", "ndis-therapy-2024"].map(key => ({
  key, data: JSON.parse(fs.readFileSync(path.join(caseDirectory, `${key}.case.json`), "utf8")),
}));
const tidy = value => String(value).replace(/\s+/gu, " ").trim();
const readable = value => String(value).replace(/_/gu, " ");
const attr = value => JSON.stringify(value);
const selector = (base, name, value) => `${base}[data-${name}=${attr(value)}]`;

function freshOutputDirectory(argument) {
  assert(argument && path.isAbsolute(argument), "Supply an explicit absolute, fresh output directory; there is no default output location.");
  const stat = fs.lstatSync(argument);
  assert(stat.isDirectory() && !stat.isSymbolicLink(), "Output must be an existing real directory, not a symlink.");
  assert.equal(fs.readdirSync(argument).length, 0, "Output directory must be empty; existing artifacts will not be overwritten.");
  return fs.realpathSync(argument);
}

function dateBounds(value) {
  if (!value) return null;
  if (value.length === 4) return [`${value}-01-01`, `${value}-12-31`];
  if (value.length === 7) {
    const [year, month] = value.split("-").map(Number);
    const last = new Date(Date.UTC(year, month, 0)).getUTCDate();
    return [`${value}-01`, `${value}-${last}`];
  }
  return [value, value];
}

function period(value, window) {
  const bounds = dateBounds(value);
  if (!bounds) return "undated";
  if (bounds[1] < window.start) return "earlier";
  if (bounds[0] > window.end) return "later";
  if (bounds[0] >= window.start && bounds[1] <= window.end) return "decision";
  return "overlapping";
}

function expectedTimeline(data, kind = "all") {
  return data.records.filter(record => kind === "all" || record.kind === kind).flatMap(record => {
    const dates = record.dates.length ? record.dates : [{role: "undated", value: null}];
    return dates.map(date => [record.id, date.role, date.value || "", period(date.value, data.scope.decision_window)].join("|"));
  }).sort();
}

function contains(text, expected, label) {
  assert(tidy(text).includes(tidy(expected)), `${label}: missing ${JSON.stringify(expected)}`);
}

async function main() {
  const out = freshOutputDirectory(process.argv[2]);
  const report = {
    status: "running", checked_at: new Date().toISOString(), actual_actor: "assistant",
    independent_human_signoff: false, canonical_database_connected: false,
    canonical_writes: 0, source_acquisition: false, deployment_performed: false,
    pdfs_created: 0, checks: [], counts: {records: 0, sources: 0, gaps: 0, actors: 0, evidence_links: 0},
    errors: [], console_errors: [], automatic_http_requests: [], blocked_http_requests: [], browser: null,
  };
  let browser;
  try {
    assert(fs.existsSync(path.join(app, "index.html")), "Build the offline index.html before running browser acceptance.");
    assert.deepEqual(cases.reduce((totals, {data}) => ["records", "sources", "gaps", "actors"].map((key, i) => totals[i] + data[key].length), [0, 0, 0, 0]), [29, 18, 17, 15], "Fixture cohort changed; review these acceptance expectations.");
    browser = await chromium.launch({headless: true, executablePath: process.env.DECISION_CASE_CHROMIUM_PATH || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"});
    report.browser = await browser.version();
    const context = await browser.newContext({viewport: {width: 1440, height: 1050}, offline: true, serviceWorkers: "block", acceptDownloads: false});
    await context.route(/^https?:/u, async route => {
      report.blocked_http_requests.push(route.request().url());
      await route.abort("blockedbyclient");
    });
    context.on("request", request => {
      if (/^https?:/u.test(request.url())) report.automatic_http_requests.push(request.url());
    });
    await context.addInitScript(() => {
      window.__acceptanceAudit = {networkAPIs: [], storageAPIs: [], printCalls: 0};
      const audit = window.__acceptanceAudit;
      const deny = name => function () { audit.networkAPIs.push(name); throw new Error(`Offline acceptance forbids ${name}`); };
      window.fetch = deny("fetch");
      XMLHttpRequest.prototype.send = deny("XMLHttpRequest.send");
      if (navigator.sendBeacon) navigator.sendBeacon = deny("sendBeacon");
      for (const name of ["getItem", "setItem", "removeItem", "clear", "key"]) {
        const original = Storage.prototype[name];
        Storage.prototype[name] = function (...args) { audit.storageAPIs.push(name); return original.apply(this, args); };
      }
      for (const name of ["open", "deleteDatabase"]) {
        const original = IDBFactory.prototype[name];
        IDBFactory.prototype[name] = function (...args) { audit.storageAPIs.push(`indexedDB.${name}`); return original.apply(this, args); };
      }
      window.print = () => { audit.printCalls += 1; };
    });
    const page = await context.newPage();
    page.on("pageerror", error => report.errors.push(error.message));
    page.on("console", message => { if (message.type() === "error") report.console_errors.push(message.text()); });
    const url = pathToFileURL(path.join(app, "index.html")).href;
    await page.goto(url);
    await page.locator("#case-select").waitFor();
    assert.deepEqual(await page.locator("#case-select option").evaluateAll(options => options.map(option => option.value).filter(Boolean).sort()), cases.map(item => item.key).sort());

    async function auditAPIs() {
      const audit = await page.evaluate(() => window.__acceptanceAudit);
      assert.deepEqual(audit.networkAPIs, [], "No fetch/XHR/beacon calls, including blocked calls.");
      assert.deepEqual(audit.storageAPIs, [], "No browser storage API use.");
    }

    async function inspector(type, id) {
      assert.equal(await page.locator("#inspector").getAttribute("data-inspector-type"), type);
      assert.equal(await page.locator("#inspector").getAttribute(`data-${type}-id`), id);
      assert.equal(await page.locator("#inspector-title").getAttribute("tabindex"), "-1");
      assert.equal(await page.locator("#inspector-title").evaluate(element => element === document.activeElement), true, `${type} ${id}: inspector receives focus`);
      assert.equal(await page.locator("#inspector-clear").isDisabled(), false, "Return to reading is enabled while inspecting a selection.");
      return page.locator("#inspector-body");
    }

    async function exactJSON(container, expected, label) {
      const blocks = await container.locator("pre").allTextContents();
      const parsed = blocks.flatMap(block => { try { return [JSON.parse(block)]; } catch { return []; } });
      assert(parsed.some(value => { try { assert.deepEqual(value, expected); return true; } catch { return false; } }), `${label}: exact JSON must remain available without rounded units or dropped nulls/booleans.`);
    }

    async function sourceLinks(container, source) {
      const hrefs = await container.locator("a[href]").evaluateAll(links => links.map(link => link.href));
      if (source.metadata.url) assert(hrefs.includes(source.metadata.url), `Exact source URL missing for ${source.id}`);
      if (source.asset_path) {
        const target = path.resolve(repository, source.asset_path);
        assert(fs.existsSync(target), `Missing existing local asset: ${source.asset_path}`);
        assert(hrefs.some(href => href.split("#")[0] === pathToFileURL(target).href), `Existing archive link missing for ${source.id}`);
      }
      assert.deepEqual(hrefs.filter(href => !/^(?:https?:|file:)/u.test(href)), [], "Source links must be local or explicit HTTP(S) references, never script URLs.");
    }

    async function anchors(container, evidence, data, navigate = false) {
      const nodes = container.locator(".evidence-anchor");
      assert.deepEqual(await nodes.evaluateAll(items => items.map(item => item.dataset.sourceId)), evidence.map(item => item.source_id));
      for (let i = 0; i < evidence.length; i += 1) {
        const item = evidence[i], node = nodes.nth(i), text = await node.innerText();
        for (const locator of item.locators) contains(text, locator, `${item.source_id} locator`);
        contains(text.toLowerCase(), readable(item.role), `${item.source_id} evidence role`);
        assert.equal(await node.locator("[data-inspect-source]").getAttribute("data-inspect-source"), item.source_id);
      }
      if (navigate) {
        // One transition per anchor verifies case-local lookup, not merely the presence of a button.
        for (let i = 0; i < evidence.length; i += 1) {
          const item = evidence[i];
          await nodes.nth(i).locator("[data-inspect-source]").click();
          const body = await inspector("source", item.source_id);
          const source = data.sources.find(row => row.id === item.source_id);
          await sourceLinks(body, source);
          report.counts.evidence_links += 1;
          await page.locator(selector("#records-list .record-button", "record-id", navigate)).click();
          await inspector("record", navigate);
        }
      }
    }

    async function timeline(data, kind = "all") {
      const rows = page.locator("#timeline .timeline-row");
      assert.deepEqual(await rows.evaluateAll(items => items.map(item => [item.dataset.recordId, item.dataset.dateRole, item.dataset.dateValue || "", item.dataset.period].join("|")).sort()), expectedTimeline(data, kind));
      for (const record of data.records.filter(item => kind === "all" || item.kind === kind)) {
        for (const date of record.dates) {
          // Several rows may belong to one record; retain every distinct date basis.
          const candidates = page.locator(selector("#timeline .timeline-row", "record-id", record.id)).filter({hasText: date.basis});
          assert(await candidates.count() > 0, `${record.id}: preserve date basis ${date.basis}`);
        }
      }
    }

    async function comparisonCards(data, root = page.locator("#comparisons"), referencesOnly = false) {
      for (const comparison of data.comparisons) {
        const card = root.locator(selector(".comparison-card", "comparison-id", comparison.id));
        assert.equal(await card.count(), 1);
        for (const [stage, recordIds] of [["request", comparison.request_record_ids], ["recommendation", comparison.recommendation_record_ids], ["response", comparison.documented_response.record_ids], ["outcome", comparison.outcome_record_ids]]) {
          const node = card.locator(`[data-stage=${attr(stage)}]`);
          assert.equal(await node.count(), 1, `${comparison.id}: ${stage} stays a separate stage`);
          const text = referencesOnly ? await node.textContent() : await node.innerText();
          for (const id of recordIds) {
            const record = data.records.find(item => item.id === id);
            contains(text, referencesOnly ? record.id : record.statement, `${comparison.id}: ${stage} ${referencesOnly ? "record reference" : "statement"}`);
            contains(text.toLowerCase(), readable(record.kind), `${comparison.id}: ${stage} record kind`);
          }
          if (stage === "response" && comparison.documented_response.state === "not_established") assert.match(text, /not established|not documented|no (?:documented |individual |official )*response/iu);
          if (stage !== "request") assert.equal(await node.locator(".request-authors").count(), 0, "Request authors must not be inferred for another comparison stage.");
        }
        const authorIds = [...new Set(comparison.request_record_ids.flatMap(id => data.records.find(record => record.id === id).actor_ids))];
        const authorBlocks = card.locator('[data-stage="request"] .request-authors');
        assert(await authorBlocks.count() > 0, `${comparison.id}: request attribution is visible without opening an inspector`);
        const authorText = await authorBlocks.allTextContents();
        for (const id of authorIds) contains(authorText.join(" "), data.actors.find(actor => actor.id === id).label, `${comparison.id}: recorded request author`);
        if (!referencesOnly) {
          const links = authorBlocks.locator("[data-inspect-actor]");
          assert.deepEqual(await links.evaluateAll(items => items.map(item => item.dataset.inspectActor)), authorIds, "Only the recorded request actor associations become author links.");
          for (let i = 0; i < authorIds.length; i += 1) {
            await links.nth(i).click();
            const body = await inspector("actor", authorIds[i]);
            const actor = data.actors.find(item => item.id === authorIds[i]);
            contains(await body.innerText(), actor.limit, `${comparison.id}: author link opens the correct case-local actor`);
            await page.locator("#inspector-clear").click();
            await emptyInspector();
            await focusedInViewport(links.nth(i), `${comparison.id}: return to request author`);
          }
        }
        assert.match(referencesOnly ? await card.textContent() : await card.innerText(), /causal influence.{0,30}(?:not established|false)|(?:no|not).{0,30}causal influence/iu, "A comparison must not imply influence.");
      }
    }

    async function descriptiveRecordLabels(data) {
      assert.equal(typeof CaseCore.recordLabel, "function", "Shared descriptive record labels must be available.");
      for (const root of ["#questions", "#records-list", "#timeline", "#mechanisms-list"]) {
        const buttons = page.locator(`${root} [data-inspect-record]`);
        assert(await buttons.count() > 0, `${root}: record controls remain available`);
        for (let i = 0; i < await buttons.count(); i += 1) {
          const button = buttons.nth(i), id = await button.getAttribute("data-inspect-record");
          const record = data.records.find(item => item.id === id);
          assert(record, `${root}: record label refers to this case only`);
          const label = CaseCore.recordLabel(record, data);
          contains(label, record.statement, `${id}: exact original statement in descriptive label`);
          contains(label, CaseCore.kindLabel(record.kind), `${id}: evidence kind in descriptive label`);
          contains(label, id, `${id}: secondary exact ID in descriptive label`);
          assert.equal(tidy(await button.innerText()), tidy(label), `${root}/${id}: shared descriptive label`);
          assert(await page.locator(root).getByRole("button", {name: tidy(label), exact: true}).count() > 0, `${root}/${id}: descriptive accessible name`);
        }
      }
    }

    async function noOverflow(label) {
      const dimensions = await page.evaluate(() => ({width: innerWidth, root: document.documentElement.scrollWidth, body: document.body.scrollWidth}));
      assert(dimensions.root <= dimensions.width + 1 && dimensions.body <= dimensions.width + 1, `${label}: horizontal overflow ${JSON.stringify(dimensions)}`);
    }

    async function focusedInViewport(target, label) {
      assert.equal(await target.isVisible(), true, `${label}: initiating control remains visible`);
      const state = await target.evaluate(element => {
        const box = element.getBoundingClientRect();
        const x = Math.max(0, Math.min(innerWidth - 1, box.left + box.width / 2));
        const y = Math.max(0, Math.min(innerHeight - 1, box.top + box.height / 2));
        const top = document.elementFromPoint(x, y);
        return {connected: element.isConnected, focused: element === document.activeElement,
          inside: box.top >= -1 && box.bottom <= innerHeight + 1 && box.left >= -1 && box.right <= innerWidth + 1,
          uncovered: top === element || element.contains(top)};
      });
      assert.deepEqual(state, {connected: true, focused: true, inside: true, uncovered: true}, `${label}: return restores focus and visible reading context, not only a connected DOM node`);
    }

    async function emptyInspector() {
      assert.equal(await page.locator("#inspector").getAttribute("data-inspector-type"), "empty");
      for (const type of ["record", "source", "gap", "actor"]) assert.equal(await page.locator("#inspector").getAttribute(`data-${type}-id`), null);
      assert.equal(await page.locator("#inspector-back").isVisible(), false);
      assert.equal(await page.locator("#inspector-clear").isDisabled(), true, "Return to reading is disabled without a current selection.");
      assert.equal(await page.locator("#inspector-body .record-statement, #inspector-body .evidence-anchor, #inspector-body pre").count(), 0);
    }

    async function inspectorNavigation(data) {
      const record = data.records.find(item => item.evidence.length && item.actor_ids.length && item.gap_ids.length && data.questions.some(question => question.record_ids.includes(item.id)));
      assert(record, "Navigation fixture needs source, actor and gap links from a question-linked record.");
      const opener = page.locator(`#questions [data-inspect-record=${attr(record.id)}]`).first();
      assert.equal(tidy(await page.locator("#inspector-clear").innerText()), "Return to reading");
      for (const width of [1440, 375, 320]) {
        await page.setViewportSize({width, height: 950});
        for (const [type, id, keyboard, goBack] of [
          ["source", record.evidence[0].source_id, false, true],
          ["actor", record.actor_ids[0], true, false],
          ["gap", record.gap_ids[0], false, true],
          [null, null, true, false],
        ]) {
          if (keyboard) { await opener.focus(); await page.keyboard.press("Enter"); } else await opener.click();
          await inspector("record", record.id);
          assert.equal(await page.locator("#inspector-back").isVisible(), false);
          if (type) {
            const nested = page.locator(`#inspector-body [data-inspect-${type}=${attr(id)}]`).first();
            if (keyboard) { await nested.focus(); await page.keyboard.press("Enter"); } else await nested.click();
            await inspector(type, id);
            assert.equal(await page.locator("#inspector-back").isVisible(), true);
          }
          if (goBack) {
            await page.locator("#inspector-back").focus();
            await page.keyboard.press("Enter");
            const restored = await inspector("record", record.id);
            assert.equal(tidy(await restored.locator(".record-statement").innerText()), tidy(record.statement));
            assert.deepEqual((await restored.locator(".record-limits li").allTextContents()).map(tidy), record.limits.map(tidy));
            assert.equal(await page.locator("#inspector-back").isVisible(), false, "Back consumes exactly one history entry without replacing the initiating question control.");
          }
          if (keyboard) await page.locator("#inspector-clear").click();
          else { await page.locator("#inspector-clear").focus(); await page.keyboard.press("Enter"); }
          await emptyInspector();
          await focusedInViewport(opener, `${width}px ${type || "direct record"} journey`);
        }
      }
      // A genuinely removed external control, unlike an inspector-internal button,
      // must fall back safely. Changing the real timeline filter removes this row.
      await page.locator("#timeline-kind").selectOption("all");
      const timelineOpener = page.locator(`#timeline .timeline-row[data-record-id=${attr(record.id)}] [data-inspect-record]`).first();
      const original = await timelineOpener.elementHandle();
      await timelineOpener.click();
      await page.locator("#inspector-body .evidence-anchor [data-inspect-source]").first().click();
      await inspector("source", record.evidence[0].source_id);
      const otherKind = data.records.find(item => item.kind !== record.kind).kind;
      await page.locator("#timeline-kind").selectOption(otherKind);
      assert.equal(await original.evaluate(element => element.isConnected), false, "Fallback test really disconnects the original external opener.");
      await page.locator("#inspector-clear").click();
      await emptyInspector();
      await focusedInViewport(page.locator("#case-select"), "Removed timeline opener fallback");
      await original.dispose();
      await page.locator("#timeline-kind").selectOption("all");
      const indexOpener = page.locator(selector("#records-list .record-button", "record-id", record.id));
      await indexOpener.click();
      await inspector("record", record.id);
      await page.locator("#inspector-clear").click();
      await emptyInspector();
      await focusedInViewport(indexOpener, "Direct external record-index opener");
      await page.setViewportSize({width: 1440, height: 1050});
    }

    async function selectCase(key, data) {
      await page.locator("#case-select").selectOption(key);
      assert.equal(await page.locator("#case-content").getAttribute("data-case-id"), data.case_id);
      assert.equal(tidy(await page.locator("#case-title").innerText()), tidy(data.title));
      assert.equal(await page.locator("#selection-error").isVisible(), false);
      assert.equal(await page.locator("#timeline-kind").inputValue(), "all");
      await emptyInspector();
      const other = cases.find(item => item.key !== key).data;
      for (const [plural, css, name] of [["records", "#records-list .record-button", "record-id"], ["sources", "#sources-list .source-button", "source-id"], ["gaps", "#gaps-list .gap-button", "gap-id"], ["actors", "#actors-list .actor-button", "actor-id"]]) {
        const expected = data[plural].map(item => item.id).sort();
        assert.deepEqual(await page.locator(css).evaluateAll((items, attribute) => items.map(item => item.getAttribute(attribute)).sort(), `data-${name}`), expected);
        for (const old of other[plural].filter(item => !expected.includes(item.id))) assert.equal(await page.locator(selector("", name, old.id)).count(), 0, `Stale ${plural} from another case, including the print brief`);
      }
    }

    async function printScope() {
      assert.equal(tidy(await page.locator("#print-button").innerText()), "Print full case and evidence appendix");
      const note = page.locator("#print-scope-note");
      assert.equal(await note.isVisible(), true, "Print scope is explained before activation.");
      const text = tidy(await note.innerText());
      assert.match(text, /all records|complete (?:selected )?case/iu);
      assert.match(text, /filter/iu);
      assert.match(text, /selection|inspector/iu);
      assert.match(text, /independent|regardless|ignore|not affected/iu, "Print scope explains independence from filters and the inspector selection.");
    }

    for (const {key, data} of cases) {
      await selectCase(key, data);
      await inspectorNavigation(data);
      report.checks.push(`${key}: direct and nested source/actor/gap journeys retain the initiating question button across Back and Return to reading at 1440/375/320px; focus and visible context return; only a genuinely filter-removed timeline opener falls back to the case selector`);
      assert.equal(await page.locator("#questions .question-card").count(), 6);
      for (const question of data.questions) {
        const card = page.locator(selector("#questions .question-card", "question-id", question.id));
        assert.equal(tidy(await card.locator(".question-answer").innerText()), tidy(question.answer));
        contains(await card.innerText(), question.question, `${key}/${question.id}`);
        contains((await card.innerText()).toLowerCase(), readable(question.status), `${key}/${question.id} scoped status`);
      }
      await timeline(data);
      await descriptiveRecordLabels(data);
      await comparisonCards(data);
      await printScope();
      report.checks.push(`${key}: six exact scoped answers, complete date roles, descriptive statement/kind/ID record controls with accessible names, typed comparison stages and exact recorded request-author links`);

      for (const record of data.records) {
        await page.locator(selector("#records-list .record-button", "record-id", record.id)).click();
        const body = await inspector("record", record.id);
        assert.equal(tidy(await body.locator(".record-statement").innerText()), tidy(record.statement));
        assert.deepEqual((await body.locator(".record-limits li").allTextContents()).map(tidy), record.limits.map(tidy));
        for (const date of record.dates) contains(await body.innerText(), date.basis, `${record.id} date meaning`);
        if (record.metrics) await exactJSON(body, record.metrics, `${record.id} raw metrics`);
        await anchors(body, record.evidence, data, record.id);
        report.counts.records += 1;
      }
      for (const source of data.sources) {
        await page.locator(selector("#sources-list .source-button", "source-id", source.id)).click();
        const body = await inspector("source", source.id);
        const metadata = body.locator("details").filter({has: page.getByText("Full original source metadata", {exact: true})});
        assert.equal(await metadata.locator("pre").isVisible(), false, "Original metadata starts collapsed.");
        await metadata.locator("summary").focus();
        await page.keyboard.press("Enter");
        assert.equal(await metadata.evaluate(element => element.open), true);
        assert.equal(await metadata.locator("pre").isVisible(), true, "Keyboard activation exposes full original metadata.");
        await exactJSON(body, source.metadata, `${source.id} original metadata`);
        const text = await body.innerText();
        contains(await page.locator("#inspector").innerText(), source.title, `${source.id} title`);
        contains(text.toLowerCase(), readable(source.temporal_use), `${source.id} temporal use`);
        assert.match(text, /access|inspect|read|reference|archive/iu, `${source.id} readable inspection label`);
        await sourceLinks(body, source);
        report.counts.sources += 1;
      }
      for (const gap of data.gaps) {
        await page.locator(selector("#gaps-list .gap-button", "gap-id", gap.id)).click();
        const body = await inspector("gap", gap.id), text = await body.innerText();
        contains(text, gap.description, `${gap.id} description`);
        contains(text, gap.boundary, `${gap.id} boundary`);
        contains(text.toLowerCase(), readable(gap.status), `${gap.id} status`);
        if (gap.next_evidence) contains(text, gap.next_evidence, `${gap.id} next evidence`);
        report.counts.gaps += 1;
      }
      for (const actor of data.actors) {
        await page.locator(selector("#actors-list .actor-button", "actor-id", actor.id)).click();
        const body = await inspector("actor", actor.id), text = await body.innerText();
        contains(await page.locator("#inspector").innerText(), actor.label, `${actor.id} actor label`);
        for (const value of [actor.role, actor.limit]) contains(text, value, `${actor.id} actor scope`);
        await anchors(body, actor.evidence, data);
        report.counts.actors += 1;
      }
      report.checks.push(`${key}: every record, source, gap and actor inspected with exact statements, limits, keyboard-expanded metadata, raw metrics and source-anchor navigation`);

      const print = page.locator("#print-brief");
      assert.equal(await print.isVisible(), false, "Print brief is hidden on screen.");
      const completePrint = tidy(await print.textContent());
      await comparisonCards(data, print, true);
      for (const question of data.questions) contains(completePrint, question.answer, `${key} printed answer`);
      for (const record of data.records) {
        contains(completePrint, record.statement, `${record.id} printed statement`);
        for (const limit of record.limits) contains(completePrint, limit, `${record.id} printed limit`);
        for (const evidence of record.evidence) for (const locator of evidence.locators) contains(completePrint, locator, `${record.id} printed locator`);
        for (const date of record.dates) contains(completePrint, date.basis, `${record.id} printed date basis`);
        if (record.metrics) await exactJSON(print, record.metrics, `${record.id} printed raw metrics`);
      }
      for (const gap of data.gaps) for (const value of [gap.description, gap.boundary]) contains(completePrint, value, `${gap.id} printed gap`);
      for (const source of data.sources) {
        contains(completePrint, source.title, `${source.id} printed source`);
        await sourceLinks(print, source);
        for (const key of ["date_caveat", "date_limit", "read_scope"]) if (source.metadata[key]) contains(completePrint, source.metadata[key], `${source.id} printed ${key}`);
      }
      const kind = data.records.find(record => record.kind === "request").kind;
      await page.locator("#timeline-kind").selectOption(kind);
      await timeline(data, kind);
      await printScope();
      assert(expectedTimeline(data, kind).length < expectedTimeline(data).length);
      assert.equal(tidy(await print.textContent()), completePrint, "Filtering must not change the full print brief.");
      await page.emulateMedia({media: "print"});
      assert.equal(await print.isVisible(), true);
      assert.equal(tidy(await print.innerText()), completePrint, "Print media must preserve complete text, not a hidden/filtered subset.");
      await page.screenshot({path: path.join(out, `${key}-print-media.png`)});
      await page.emulateMedia({media: "screen"});
      await page.locator("#print-button").click();
      assert.equal(await page.evaluate(() => window.__acceptanceAudit.printCalls), cases.findIndex(item => item.key === key) + 1, "Print button delegates to native window.print; intercepted here, no PDF created.");
      report.checks.push(`${key}: clearly labelled full-case print retains every record/limit/date/locator, raw metric, question, recorded request author, gap and source appendix despite request-only filter; native print hook called`);

      await page.locator("#timeline-kind").selectOption("all");
      for (const [list, type, id, keypress] of [["records", "record", data.records[0].id, "Enter"], ["sources", "source", data.sources[0].id, "Space"], ["gaps", "gap", data.gaps[0].id, "Enter"], ["actors", "actor", data.actors[0].id, "Space"]]) {
        await page.locator(selector(`#${list}-list .${type}-button`, `${type}-id`, id)).focus();
        await page.keyboard.press(keypress);
        await inspector(type, id);
      }
      for (const width of [1440, 375, 320]) {
        await page.setViewportSize({width, height: 950});
        if (width !== 1440) {
          await selectCase(key, data);
          await page.evaluate(() => scrollTo(0, 0));
          await printScope();
          await noOverflow(`${key} unselected reading header at ${width}px`);
          await page.screenshot({path: path.join(out, `${key}-${width}-reading-top.png`)});
          await page.locator("#records-list .record-button").last().scrollIntoViewIfNeeded();
          await emptyInspector();
          await noOverflow(`${key} unselected lower record labels at ${width}px`);
          await page.screenshot({path: path.join(out, `${key}-${width}-reading-records.png`)});
        }
        await page.locator(selector("#sources-list .source-button", "source-id", data.sources[data.sources.length - 1].id)).click();
        await noOverflow(`${key} source inspector at ${width}px`);
        await page.locator(selector("#records-list .record-button", "record-id", data.records[data.records.length - 1].id)).click();
        await noOverflow(`${key} record inspector at ${width}px`);
        await page.screenshot({path: path.join(out, `${key}-${width}.png`), fullPage: width === 1440});
      }
      report.checks.push(`${key}: Enter/Space activation focuses each inspector; 1440px and 375px/320px layouts have no horizontal overflow; new narrow-screen header and lower record-label screenshots captured before inspection`);
      await auditAPIs();
      // Leave both a filter and a selected inspector to prove the next switch resets them.
      await page.locator("#timeline-kind").selectOption(kind);
    }

    await selectCase(cases[0].key, cases[0].data);
    await auditAPIs();
    const unknown = new URL(url); unknown.searchParams.set("case", "unknown");
    await page.goto(unknown.href);
    assert.equal(await page.locator("#selection-error").isVisible(), true);
    assert.equal(await page.locator("#selection-error").getAttribute("role"), "alert");
    assert(!await page.locator("#case-content").getAttribute("data-case-id"), "Unknown case must not silently render a default case.");
    await emptyInspector();
    for (const css of ["#questions .question-card", "#timeline .timeline-row", "#records-list .record-button", "#sources-list .source-button", "#comparisons .comparison-card"]) assert.equal(await page.locator(css).count(), 0, "Unknown case must fail closed without case content.");
    await selectCase(cases[1].key, cases[1].data);
    await auditAPIs();
    report.checks.push("Switches clear filters/inspector/stale case rows; unknown query fails closed with an alert and recovers through the selector");
    const direct = new URL(url); direct.searchParams.set("case", "ndis-therapy-2024");
    await page.goto(direct.href);
    assert.equal(await page.locator("#case-select").inputValue(), "ndis-therapy-2024", "A valid query must select NDIS without a later selector change.");
    assert.equal(await page.locator("#case-content").getAttribute("data-case-id"), cases[1].data.case_id);
    assert.equal(tidy(await page.locator("#case-title").innerText()), tidy(cases[1].data.title));
    assert.equal(await page.locator("#selection-error").isVisible(), false);
    assert.equal(await page.locator("#records-list .record-button").count(), cases[1].data.records.length);
    await emptyInspector();
    let selected = cases[1];
    for (const target of [cases[0], cases[1], cases[0], cases[1]]) {
      const record = selected.data.records.find(item => item.evidence.length);
      await page.locator(selector("#records-list .record-button", "record-id", record.id)).click();
      await page.locator("#inspector-body .evidence-anchor [data-inspect-source]").first().click();
      assert.equal(await page.locator("#inspector-back").isVisible(), true, "Seed real inspector history before switching.");
      await selectCase(target.key, target.data);
      const fresh = target.data.records[0];
      const freshOpener = page.locator(selector("#records-list .record-button", "record-id", fresh.id));
      await freshOpener.click();
      await inspector("record", fresh.id);
      assert.equal(await page.locator("#inspector-back").isVisible(), false, "Repeated switches cannot restore an old-case history entry.");
      await page.locator("#inspector-clear").click();
      await emptyInspector();
      await focusedInViewport(freshOpener, "Switched case has its own new initiating control");
      selected = target;
    }
    await auditAPIs();
    report.checks.push("Direct ?case=ndis-therapy-2024 loads NDIS; four history-seeded switches reset Back history with no stale record or lost inspector focus");
    assert.deepEqual(report.errors, []);
    assert.deepEqual(report.console_errors, []);
    assert.deepEqual(report.automatic_http_requests, []);
    assert.deepEqual(report.blocked_http_requests, []);
    report.checks.push("Zero browser JavaScript/console errors, automatic HTTP(S) requests, fetch/XHR/beacon or browser-storage API use; external requests blocked throughout");
    report.status = "pass";
  } catch (error) {
    report.status = "fail";
    report.failure = {message: error.message, stack: error.stack};
    throw error;
  } finally {
    if (browser) await browser.close();
    report.finished_at = new Date().toISOString();
    fs.writeFileSync(path.join(out, "browser-acceptance.json"), JSON.stringify(report, null, 2) + "\n", {flag: "wx"});
    console.log(JSON.stringify(report, null, 2));
  }
}

main().catch(error => { console.error(error); process.exitCode = 1; });
