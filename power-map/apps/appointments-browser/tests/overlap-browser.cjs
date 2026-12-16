/* Local-only D1-D8 acceptance. Playwright uses a temporary profile, offline. */
const {chromium} = require("playwright"), assert = require("node:assert/strict"), fs = require("node:fs"), path = require("node:path");
const {pathToFileURL} = require("node:url");
const inventory = require("../data/appointments-declared-overlap.v0.1.0.json");
const expected = require("../data/appointments-declared-overlap.snapshot-response.v0.1.0.json");
const {shortDate} = require("../core.js");
(async () => {
  const app = path.resolve(__dirname,".."), out = process.argv[2] ? path.resolve(process.argv[2]) : path.join(app,"verification/overlap");
  fs.mkdirSync(out,{recursive:true});
  const browser = await chromium.launch({headless:true, executablePath:process.env.APPOINTMENTS_CHROMIUM_PATH || chromium.executablePath()});
  const errors=[], requests=[], checks=[];
  try {
    const context = await browser.newContext({viewport:{width:1440,height:1100},offline:true}), page = await context.newPage();
    page.on("pageerror",e=>errors.push(e.message)); page.on("request",r=>{if(/^https?:/.test(r.url())) requests.push(r.url());});
    await page.goto(pathToFileURL(path.join(app,"index.html")).href);
    await page.locator("#search").fill("Andrea"); await page.locator("#role").selectOption("Acting Chair");
    await page.locator("#shared-view").click();
    assert.equal(await page.locator("#appointments-panel").isVisible(),false);
    assert.equal(await page.locator("#overlap-from").inputValue(),"2026-10-01");
    assert.equal(await page.locator("#overlap-to").isDisabled(),true);
    assert.equal(await page.locator(".pair-button").count(),2);
    assert.deepEqual(await page.locator("#overlap-metrics strong").allTextContents(),["2","2","2","2"]);
    assert.equal(await page.locator("#overlap-matrix tbody tr").count(),2);
    assert.equal(await page.locator("#overlap-matrix th[scope=col]").count(),6);
    assert.match(await page.locator("#overlap-summary").innerText(),/1 Oct 2026/);
    checks.push("Separate analysis state; snapshot-date default; 2/2/2/2 result counts and five-body matrix");
    for (const group of expected.groups) {
      await page.locator(`.pair-button[data-group="${group.group_key}"]`).click();
      assert.equal(await page.locator("#overlap-inspector-title").evaluate(el=>el===document.activeElement),true);
      assert.equal(await page.locator("#overlap-detail .detail-name").innerText(),group.person_name);
      assert.match(await page.locator("#overlap-detail").innerText(),/Computed · non-canonical/);
      for (const witness of group.witnesses) {
        const part = page.locator(`.witness[data-witness-key="${witness.witness_key}"]`);
        assert.match(await part.locator(".full-overlap").innerText(),new RegExp(shortDate(witness.full_overlap.from)));
        assert.match(await part.locator(".full-overlap").innerText(),new RegExp(shortDate(witness.full_overlap.to)));
        assert.equal(await part.locator(".timeline-lane").count(),2);
        assert.equal(await part.locator(".date-marker").count(),2);
        await part.locator("details").evaluateAll(items=>items.forEach(item=>item.open=true));
        for (const backing of witness.backing_rows) {
          const section=part.locator(`[data-backing-row-id="${backing.row_id}"]`);
          assert.deepEqual(await section.locator("dd").allTextContents(),backing.source.cells);
          const actual=await section.locator(".evidence-card").evaluateAll(cards=>cards.map(c=>c.dataset.recordId+"|"+c.dataset.anchorId).sort());
          const ids=backing.record_specific_evidence.flatMap(link=>link.anchor_ids.map(id=>link.record_id+"|"+id)).sort();
          assert.deepEqual(actual,ids);
          assert.match(await section.innerText(),/Source registration: proposed/);
          assert.match(await section.innerText(),/input confidence: medium/);
        }
      }
    }
    checks.push("Both people and pair timelines reconcile; all displayed backing-record evidence is correctly typed and anchored; no source-status promotion");
    await page.locator("#overlap-reset").click();
    await page.locator("#overlap-mode").selectOption("within_window");
    for (const [id,value] of [["from","2026-01-01"],["to","2026-12-31"]]) {await page.locator("#overlap-"+id).fill(value);await page.locator("#overlap-"+id).dispatchEvent("change");}
    assert.equal(await page.locator(".pair-button").count(),2);
    assert.match(await page.locator(".effective-overlap").innerText(),/1 Jan 2026 — 31 Dec 2026/);
    assert.match(await page.locator("#overlap-window-note").innerText(),/does not establish joint simultaneity/);
    await page.locator("#overlap-from").fill("2027-01-01"); await page.locator("#overlap-from").dispatchEvent("change");
    assert.equal(await page.locator("#overlap-error").isVisible(),true);
    assert.deepEqual(await page.locator("#overlap-metrics strong").allTextContents(),["—","—","—","—"]);
    assert.equal(await page.locator("#overlap-results").isVisible(),false);
    checks.push("Window clipping is separate from full terms; reversed dates are errors, not zero-result claims");
    await page.locator("#overlap-reset").click(); await page.locator("#overlap-search").fill("John");
    for (const [date,count] of [["2022-10-31",0],["2022-11-01",1],["2027-10-30",1],["2027-10-31",0]]) {
      await page.locator("#overlap-from").fill(date); await page.locator("#overlap-from").dispatchEvent("change"); assert.equal(await page.locator(".pair-button").count(),count);
    }
    assert.equal(await page.locator("#overlap-empty").innerText(),"No qualifying reviewed declared-term overlap in this selected scope");
    await page.locator("#overlap-reset").click();
    const pair=inventory.witnesses[0].body_ids;
    await page.locator("#overlap-body-a").selectOption(pair[0]); assert((await page.locator(".pair-button").count())>=1);
    await page.locator("#overlap-body-b").selectOption(pair[1]); assert.equal(await page.locator(".pair-button").count(),1);
    await page.locator("#overlap-body-b").selectOption(pair[0]); assert.equal(await page.locator("#overlap-error").isVisible(),true);
    checks.push("Inclusive John Lonsdale dates, honest zero-result text, one/two-body semantics and duplicate-body rejection");
    await page.locator("#overlap-reset").click(); await page.locator("#overlap-search").fill("Gina");
    const backingId=await page.locator("#overlap-detail .backing-link").first().getAttribute("data-row-id");
    await page.locator("#overlap-detail .backing-link").first().click();
    assert.equal(await page.locator("#shared-panel").isVisible(),false);
    assert.equal(await page.locator('.row[aria-pressed="true"]').getAttribute("data-row-id"),backingId);
    assert.equal(await page.locator("#role").inputValue(),"");
    assert.match(await page.locator("#backing-navigation-note").innerText(),/incompatible browser filters were cleared/);
    await page.locator("#shared-view").click(); assert.equal(await page.locator("#overlap-search").inputValue(),"Gina");
    checks.push("Backing appointment navigation clears incompatible record filters explicitly, selects exact row and preserves analysis filters");
    await page.locator("#overlap-reset").click();
    await page.locator(".overlap-exclusions summary").click();
    assert.equal(await page.locator(".excluded-row").count(),6);
    await page.locator(".excluded-row").filter({hasText:"Kate Symons"}).locator("button").click();
    assert.match(await page.locator("#detail").innerText(),/25 September 2029/);
    assert.equal((await page.locator("#detail").innerText()).includes("A 2099 endpoint"),false);
    await page.locator("#search").fill("Lynne"); assert.equal((await page.locator("#detail").innerText()).includes("A 2099 endpoint"),false);
    await page.locator("#search").fill("Jenny"); assert.match(await page.locator("#detail").innerText(),/A 2099 endpoint/);
    assert.equal(await page.locator("#date").isDisabled(),true);
    checks.push("Six exclusions remain held; P-01 fixed for Kate/Lynne while Jenny retains the specific sentinel warning");
    await page.locator("#shared-view").click(); await page.locator("#overlap-reset").click();
    await page.locator("#overlap-search").fill("Andrea"); assert.equal(await page.locator(".pair-button").count(),0);
    await page.locator("#overlap-search").fill("Jenny"); assert.equal(await page.locator(".pair-button").count(),0);
    await page.locator("#overlap-reset").click();
    // Keep evidence collapsed for layout captures; all dates remain visible in text.
    await page.locator("#shared-panel details").evaluateAll(items=>items.forEach(item=>item.open=false));
    await page.locator("#shared-title").scrollIntoViewIfNeeded();
    await page.screenshot({path:path.join(out,"shared-desktop.png"),fullPage:true});
    await page.locator("#shared-panel").screenshot({path:path.join(out,"shared-panel.png")});
    for (const width of [375,320]) {
      await page.setViewportSize({width,height:920});
      // Reload at the target size so screenshots do not retain stale resized
      // compositor tiles. Desktop-to-mobile behaviour is also checked above.
      await page.reload(); await page.locator("#shared-view").click();
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
      await page.locator(".pair-button").first().focus(); await page.keyboard.press("Enter");
      assert.equal(await page.locator("#overlap-inspector-title").evaluate(el=>el===document.activeElement),true);
      assert.equal(await page.locator("#overlap-inspector").count(),1);
      assert.equal(await page.locator("#overlap-detail .backing-record").count(),2);
      await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
      if(width===375) await page.screenshot({path:path.join(out,"shared-mobile.png")});
    }
    checks.push("Same-body and held-person searches cannot create pairs; narrow 375px/320px layout and keyboard timeline inspection work");
    assert.deepEqual(errors,[]); assert.deepEqual(requests,[]);
    const report={status:"pass",checked_at:new Date().toISOString(),reviewer_codename:"P",actual_actor:"assistant",independent_human_signoff:false,
      browser:await browser.version(),checks,javascript_errors:errors,http_requests:requests,canonical_database_connected:false,canonical_writes:0,deployment_performed:false};
    fs.writeFileSync(path.join(out,"overlap-browser-acceptance.json"),JSON.stringify(report,null,2)+"\n");
    console.log(JSON.stringify({status:"pass",checks:checks.length,errors,requests}));
  } finally {await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
