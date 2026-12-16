/* Agent-assisted P acceptance checks of the frozen browser, not a source refresh.
 * Writes only a new review-output directory; does not modify app or canonical data.
 * Usage: node review_browser.cjs [new-output-directory]
 */
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const {createHash} = require("node:crypto");
const {pathToFileURL, fileURLToPath} = require("node:url");
const {chromium} = require("playwright");

const root = path.resolve(__dirname, "../../../../.."), app = path.join(root, "power-map/apps/appointments-browser");
const out = process.argv[2] ? path.resolve(process.argv[2]) : path.join(__dirname, "browser-run");
const read = file => JSON.parse(fs.readFileSync(file, "utf8"));
const hash = file => createHash("sha256").update(fs.readFileSync(file)).digest("hex");
const model = read(path.join(app, "data/appointments.v0.1.0.json"));
const canonical = read(path.join(root, "power-map/06-phase3/local-refresh.2026-10-01/canonical-snapshot.json"));
const original = read(path.join(root, "power-map/09-appointments-interlocks/review/outputs/p-review.2026-10-01/p-review.json"));
const {filterRows, shortDate} = require(path.join(app, "core.js"));
const watched = ["index.html", "data/appointments.v0.1.0.json", "build-verification.json", "core.js", "browser.js", "style.css", "template.html"];
const before = Object.fromEntries(watched.map(file => [file, hash(path.join(app, file))]));
const defaultFilter = {view: "reviewed", time: "all", date: model.provenance.snapshot_date, search: "", body: "", role: ""};
const dayOffset = (iso, days) => { const date = new Date(iso + "T12:00:00Z"); date.setUTCDate(date.getUTCDate() + days); return date.toISOString().slice(0, 10); };
const entityById = new Map(canonical.tables.entities.map(row => [row.entity_id, row]));
const relById = new Map(canonical.tables.relationships.map(row => [row.relationship_id, row]));
const eventById = new Map(canonical.tables.events.map(row => [row.event_id, row]));
const evidenceById = new Map(model.evidence.map(row => [row.anchor_id, row]));
const reviewById = new Map(original.rows.map(row => [row.row_id, row]));

(async () => {
  assert(!fs.existsSync(out), "Use a new output directory; prior review outputs are preserved");
  const browser = await chromium.launch({headless: true, executablePath: process.env.APPOINTMENTS_CHROMIUM_PATH || chromium.executablePath()});
  const rowChecks = [], scenarios = [], errors = [], requests = [], notePaths = new Set();
  let termBoundaryChecks = 0, inspectedEvidenceCards = 0;
  try {
    const context = await browser.newContext({viewport: {width: 1440, height: 1040}, offline: true});
    const page = await context.newPage();
    page.on("pageerror", error => errors.push(error.message));
    page.on("request", request => { if (/^https?:/.test(request.url())) requests.push(request.url()); });
    await page.goto(pathToFileURL(path.join(app, "index.html")).href);
    const embedded = await page.locator("#appointments-data").textContent();
    assert.deepEqual(JSON.parse(embedded), model);
    assert.equal(model.provenance.snapshot_sha256, hash(path.join(root, "power-map/06-phase3/local-refresh.2026-10-01/canonical-snapshot.json")));
    assert.equal(await page.locator(".row").count(), 36);

    for (const [view, rows] of [["reviewed", model.reviewed_rows], ["held", model.held_rows]]) {
      await page.locator("#" + view + "-view").click();
      await page.locator("#reset").click();
      assert.equal(await page.locator(".row").count(), rows.length);
      for (const row of rows) {
        const source = reviewById.get(row.row_id);
        assert.deepEqual(row.source.cells, source.source_cells);
        assert.equal(row.source.row_sha256, source.source_row_sha256);
        assert.equal(row.review_assessment, source.p_review.assessment);
        const button = page.locator(`.row[data-row-id="${row.row_id}"]`);
        await button.click();
        assert.equal(await button.getAttribute("aria-pressed"), "true");
        assert.equal(await page.locator("#detail .detail-name").textContent(), row.name);
        await page.locator("#detail > details").evaluateAll(items => items.forEach(item => item.open = true));
        assert.deepEqual(await page.locator("#detail dd").allTextContents(), row.source.cells);
        const detailText = await page.locator("#detail").textContent();
        assert(detailText.includes(row.review_assessment));
        assert(detailText.includes(row.identity_rationale));
        assert(detailText.includes("Agent-assisted for P"));
        const cards = page.locator("#detail > details").nth(1).locator(".evidence-card");
        assert.equal(await cards.count(), row.evidence_anchor_ids.length);
        for (let i = 0; i < row.evidence_anchor_ids.length; i++) {
          const expected = evidenceById.get(row.evidence_anchor_ids[i]);
          const text = await cards.nth(i).textContent();
          assert(text.includes(expected.anchor_id) && text.includes(expected.source_id) && text.includes(expected.locator));
          assert(text.includes(`Source registration: ${expected.source_review_status}`));
          assert(text.includes(expected.content_hash || "No archived content hash recorded"));
          assert.equal(await cards.nth(i).locator("a").getAttribute("href"), new URL(expected.url).href);
          assert.equal(await cards.nth(i).locator("a").getAttribute("rel"), "noopener noreferrer");
          inspectedEvidenceCards++;
        }
        const paths = await page.locator('#detail a[href$=".md"]').evaluateAll(links => links.map(link => link.href));
        assert.equal(paths.length, row.held ? 1 : 4);
        for (const url of paths) { const filename = fileURLToPath(url); assert(fs.existsSync(filename)); notePaths.add(filename); }
        if (row.held) {
          assert.equal(row.canonical, null); assert.equal(row.interval, null);
          assert(detailText.includes(row.release_condition));
          assert(detailText.includes("Staged evidence only"));
          assert.equal(await page.locator("#time").isDisabled(), true);
          assert.equal(await page.locator("#date").isDisabled(), true);
          for (const item of row.staged_items) assert(detailText.includes(item.queue_item_id));
          assert.equal(await page.locator(".related").count(), 0);
        } else {
          const membership = relById.get(row.canonical.relationship_id), event = eventById.get(row.canonical.event_id);
          assert.equal(entityById.get(membership.subject_id).canonical_name, row.name);
          assert.equal(membership.object_id, row.body_id);
          assert.equal(event.attributes.recommended_role, row.role);
          assert.deepEqual(row.interval, {from: membership.valid_from, to: membership.valid_to});
          assert.deepEqual(row.interval, {from: event.event_date, to: event.event_end_date});
          assert(detailText.includes(shortDate(row.interval.from)) && detailText.includes(shortDate(row.interval.to)));
          const otherRows = model.reviewed_rows.filter(other => other.row_id !== row.row_id && other.canonical.person_id === row.canonical.person_id);
          assert.equal(await page.locator(".related").count(), otherRows.length);
          // Exhaustive pure-filter boundary check, independent calendar-day oracle.
          for (const [date, expected] of [[dayOffset(row.interval.from, -1), false], [row.interval.from, true], [row.interval.to, true], [dayOffset(row.interval.to, 1), false]]) {
            const result = filterRows(model, {...defaultFilter, time: "on", date});
            assert.equal(result.rows.some(item => item.row_id === row.row_id), expected); termBoundaryChecks++;
          }
        }
        rowChecks.push({row_id: row.row_id, name: row.name, page_id: row.page_id, role: row.role, held: row.held,
          browser_inspection: "pass", frozen_record_reconciliation: "pass", original_row_and_review: "pass",
          evidence_anchor_ids: row.evidence_anchor_ids, canonical_targets: row.canonical ? [row.canonical.person_id, row.canonical.event_id, row.canonical.relationship_id] : [],
          related_reviewed_rows: await page.locator(".related").count(), canonical_note_links: paths.length,
          date_calculation: row.held ? "excluded" : "four_endpoint_checks_pass"});
      }
    }
    scenarios.push("All 42 occupied rows inspected in rendered browser; original values and review attribution preserved");
    scenarios.push("Every row evidence card checked for exact anchor, source, locator, status, hash and URL; all local note targets exist");
    scenarios.push("All 36 reviewed rows independently reconciled with frozen entity/event/membership records; 144 pure-filter endpoint checks pass");
    await page.locator("#reviewed-view").click(); await page.locator("#reset").click();
    for (const body of model.bodies) {
      await page.locator("#body").selectOption(body.entity_id);
      assert.equal(await page.locator(".row").count(), model.reviewed_rows.filter(row => row.body_id === body.entity_id).length);
    }
    await page.locator("#reset").click(); await page.locator("#search").fill("renee fry");
    assert.equal(await page.locator(".row").count(), 1);
    assert.match(await page.locator("#detail").innerText(), /Renée Fry-McKibbin/);
    assert.match(await page.locator("#detail").innerText(), /Renee Fry-McKibbon/);
    assert.match(await page.locator("#detail").innerText(), /2030/);
    assert.match(await page.locator("#detail").innerText(), /2028/);
    scenarios.push("All five body filters and corrected/source-spelling search work");
    await page.locator("#search").fill("Andrea"); await page.locator("#role").selectOption("Acting Chair");
    await page.locator("#time").selectOption("on");
    for (const [date, count] of [["2026-08-31", 0], ["2026-09-01", 1], ["2026-11-30", 1], ["2026-12-01", 0]]) {
      await page.locator("#date").fill(date); await page.locator("#date").dispatchEvent("change");
      assert.equal(await page.locator(".row").count(), count);
    }
    await page.locator("#role").selectOption(""); assert.equal(await page.locator(".row").count(), 1);
    await page.locator("#date").fill(""); await page.locator("#date").dispatchEvent("change");
    assert.equal(await page.locator("#filter-error").isVisible(), true);
    await page.locator("#held-view").click();
    assert.equal(await page.locator("#filter-error").isVisible(), false);
    await page.locator("#reset").click(); assert.equal(await page.locator(".row").count(), 6);
    scenarios.push("Acting-chair start/end boundaries, ordinary-member continuation, empty-date error and held-view date exclusion work");
    await page.locator("#search").fill("Jenny"); assert.equal(await page.locator(".row").count(), 2);
    assert.match(await page.locator("#detail").innerText(), /2099/);
    assert.match(await page.locator("#detail").innerText(), /not usable terms/);
    scenarios.push("Both Jenny Wilkinson rows remain held and unusable for date/identity overlap computation");
    await page.locator("#reset").click(); await page.locator("#reviewed-view").click();
    await page.locator("#search").fill("Gina");
    await page.locator(".row").first().focus(); await page.keyboard.press("Enter");
    assert.equal(await page.locator("#inspector-title").evaluate(el => el === document.activeElement), true);
    await page.getByText("Person identity & other reviewed rows", {exact: true}).click();
    const initial = await page.locator('.row[aria-pressed="true"]').getAttribute("data-row-id");
    await page.locator(".related").click();
    assert.notEqual(await page.locator('.row[aria-pressed="true"]').getAttribute("data-row-id"), initial);
    assert.equal(await page.locator(".row").count(), 2);
    scenarios.push("Keyboard activation and exact-canonical-person cross-body navigation work without inferring an overlap");
    fs.mkdirSync(out, {recursive: true});
    await page.locator("#reset").click(); await page.locator("#search").fill("renee fry");
    await page.screenshot({path: path.join(out, "correction-desktop.png"), fullPage: true});
    await page.locator("#reset").click(); await page.locator("#held-view").click(); await page.locator("#search").fill("Kate");
    assert.match(await page.locator("#detail").innerText(), /25 September 2029/);
    assert.match(await page.locator("#detail").innerText(), /26 September 2029/);
    assert(await page.locator('#detail a[href$="#page=165"]').count());
    for (const width of [375, 320]) {
      await page.setViewportSize({width, height: 920});
      assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
      await page.locator(".row").first().click();
      if (width === 375) await page.screenshot({path: path.join(out, "hold-mobile.png")});
    }
    scenarios.push("Kate Symons conflict and explicit PDF page 165 are preserved; 375px/320px layouts have no horizontal overflow");
    assert.deepEqual(errors, []); assert.deepEqual(requests, []);
    for (const file of watched) assert.equal(hash(path.join(app, file)), before[file]);
    const result = {version: "0.1.0", status: "pass", completed_at: new Date().toISOString(), reviewer_codename: "P",
      actual_actor: "assistant", review_kind: "agent_assisted_acceptance_of_frozen_local_browser", independent_human_signoff: false,
      fresh_source_research: false, source_availability_rechecked: false, canonical_database_connected: false, canonical_writes: 0,
      application_files_changed: false, deployment_performed: false, browser: await browser.version(), input_hashes: before,
      snapshot_sha256: model.provenance.snapshot_sha256, counts: {reviewed_rows: 36, held_rows: 6, row_checks: rowChecks.length,
        term_boundary_checks: termBoundaryChecks, inspected_row_evidence_cards: inspectedEvidenceCards, unique_canonical_note_targets: notePaths.size},
      scenarios, rows: rowChecks, javascript_errors: errors, http_requests: requests};
    fs.writeFileSync(path.join(out, "browser-acceptance.json"), JSON.stringify(result, null, 2) + "\n", {flag: "wx"});
    console.log(JSON.stringify({status: result.status, counts: result.counts, scenarios: scenarios.length, application_files_changed: false}, null, 2));
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
