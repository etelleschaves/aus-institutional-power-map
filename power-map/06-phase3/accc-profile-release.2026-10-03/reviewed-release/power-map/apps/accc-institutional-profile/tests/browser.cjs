/* Offline acceptance; temporary profile, installed Chrome, no live sources. */
const {chromium}=require("playwright"), assert=require("node:assert/strict"), fs=require("node:fs"), path=require("node:path");
const {pathToFileURL}=require("node:url"), model=require("../data/accc-profile.v0.1.0.json"), {shortDate,money}=require("../../institutional-profile/core.js");
(async()=>{
  const app=path.resolve(__dirname,".."), out=path.resolve(process.argv[2]||path.join(app,"verification"));fs.mkdirSync(out,{recursive:true});
  const browser=await chromium.launch({headless:true,executablePath:process.env.ACCC_PROFILE_CHROMIUM_PATH||"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"});
  const errors=[],requests=[],checks=[],noteTargets=new Set(),inspectedNotices=[],inspectedAppointments=[];let evidenceCards=0;
  try{
    const context=await browser.newContext({viewport:{width:1440,height:1050},offline:true}),page=await context.newPage();
    page.on("pageerror",e=>errors.push(e.message));page.on("request",r=>{if(/^https?:/.test(r.url()))requests.push(r.url());});
    await page.goto(pathToFileURL(path.join(app,"index.html")).href);
    assert.equal(await page.locator("#organisation-id").innerText(),model.organisation.id);
    assert.equal(await page.locator("#reform-message").innerText(),model.historical_reform.message);
    assert.equal(await page.locator(".notice-row").count(),18);assert.equal(await page.locator("#body-rows .record-card").count(),13);
    assert.equal(await page.locator("#positions-message").innerText(),model.positions_2026.message);
    assert.match(await page.locator("#body").innerText(),/No canonical organisation–Commission relationship exists/);
    assert.equal(await page.locator("#role-semantics").innerText(),model.body_review_context.role_semantics);
    assert.deepEqual(await page.locator("#excluded-body-ids li").allTextContents(),model.body_review_context.excluded_held_row_ids);
    for(const id of model.body_review_context.excluded_held_row_ids)assert.equal(await page.locator(`[data-row-id="${id}"]`).count(),0);
    checks.push("Exact ACCC identity; two corpus-bounded empty states; 18 notices; 13 separate Commission rows; two holds excluded and associate roles distinct");
    async function recordEvidence(record,scope){
      const group=scope.locator(`details[data-evidence-record="${record.id}"]`);
      assert.equal(await group.count(),1);await group.evaluate(d=>d.open=true);
      assert.equal(await group.locator("a.note-link").getAttribute("href"),record.note_path);
      assert(fs.existsSync(path.resolve(app,record.note_path)));noteTargets.add(record.note_path);
      const expected=record.evidence.map(e=>record.id+"|"+e.anchor_id+"|"+e.source_id).sort();
      assert.deepEqual(await group.locator(".evidence-card").evaluateAll(items=>items.map(e=>e.dataset.recordId+"|"+e.dataset.anchorId+"|"+e.dataset.sourceId).sort()),expected);
      for(const e of record.evidence){const card=group.locator(`[data-anchor-id="${e.anchor_id}"]`);assert.equal(await card.locator("a").getAttribute("href"),e.url);const text=await card.innerText();assert(text.includes(e.locator));assert(text.includes(`Source registration: ${e.source_review_status}`));assert(text.includes(`Capture: ${e.snapshot_status}`));assert(text.includes(`Retrieved: ${e.retrieved_at}`));assert(text.includes(e.content_hash||"No archived content hash recorded."));}
      evidenceCards+=expected.length;
    }
    await recordEvidence(model.organisation.record,page.locator("#identity"));
    checks.push("Organisation identity evidence and source-registration caveats retained; no invented reform evidence");
    for(const n of model.procurement.notices){
      await page.locator(`.notice-row[data-notice-id="${n.notice_id}"]`).click();const detail=page.locator("#notice-detail");
      assert.equal(await detail.getAttribute("data-notice-id"),n.notice_id);assert((await detail.innerText()).includes(n.supplier.name));assert((await detail.innerText()).includes(money(n.reported_value_aud)));
      assert((await detail.innerText()).includes(shortDate(n.start_date)));assert((await detail.innerText()).includes(shortDate(n.end_date)));assert.match(await detail.innerText(),/not actual expenditure/);
      await recordEvidence(n.event_record,detail);await recordEvidence(n.relationship_record,detail);await recordEvidence(n.supplier.record,detail);inspectedNotices.push({notice_id:n.notice_id,supplier_id:n.supplier.id,reported_value_aud:n.reported_value_aud,start_date:n.start_date,end_date:n.end_date,event_id:n.event_record.id,relationship_id:n.relationship_record.id,status:"pass"});
    }
    checks.push("All eighteen notices inspected row-by-row, including exact supplier, dates, reported value, event, relationship and supplier-identity evidence");
    await page.locator("#notice-search").fill("not-a-real-notice");assert.equal(await page.locator(".notice-row").count(),0);assert.equal(await page.locator("#notice-empty").isVisible(),true);assert.equal(await page.locator("#notice-detail").getAttribute("data-notice-id"),null);
    await page.locator("#notice-search").fill(model.procurement.notices[3].notice_id);assert.equal(await page.locator(".notice-row").count(),1);
    await page.locator(".notice-row").focus();await page.keyboard.press("Enter");assert.equal(await page.locator("#notice-inspector-title").evaluate(e=>e===document.activeElement),true);
    await page.locator("#clear-search").click();assert.equal(await page.locator(".notice-row").count(),18);
    checks.push("Search/clear/empty states do not alter the cohort; keyboard activation focuses the inspector");
    await recordEvidence(model.body_review_context.body.record,page.locator("#body-context"));
    for(const row of model.body_review_context.rows){const card=page.locator(`[data-row-id="${row.row_id}"]`);assert((await card.innerText()).includes(shortDate(row.term.from)));assert((await card.innerText()).includes(shortDate(row.term.to)));assert.deepEqual(await card.locator("dd").allTextContents(),row.source_cells);assert.equal(await card.locator("a.note-link").first().getAttribute("href"),row.event_record.note_path);for(const record of [row.person.record,row.event_record,row.membership_record])await recordEvidence(record,card);assert.equal(await card.locator(".tag").innerText(),row.role);assert((await card.innerText()).includes(row.review_assessment));inspectedAppointments.push({row_id:row.row_id,person_id:row.person.id,role:row.role,term:row.term,event_id:row.event_record.id,membership_id:row.membership_record.id,status:"pass"});}
    assert.match(await page.locator("#exclusions").innerText(),/All 29 existing open review items remain unchanged/);
    checks.push("All thirteen Commission appointments reconcile; role qualifiers and original source cells retained; two local holds excluded and 29 global queue items unchanged");
    const localNotes=await page.locator("a.note-link").evaluateAll(a=>a.map(x=>x.getAttribute("href")));for(const target of localNotes)assert(fs.existsSync(path.resolve(app,target)));
    assert.deepEqual(await page.locator("a[href]").evaluateAll(a=>a.filter(x=>! /^(https:|file:)/.test(x.href)).map(x=>x.href)),[]);
    await page.locator("details").evaluateAll(items=>items.forEach(x=>x.open=false));await page.evaluate(()=>scrollTo(0,0));
    await page.screenshot({path:path.join(out,"desktop-top.png")});await page.screenshot({path:path.join(out,"desktop.png"),fullPage:true});await page.locator("#reform").screenshot({path:path.join(out,"empty-reform.png")});await page.locator('aside[aria-label="Excluded held Commission rows"]').screenshot({path:path.join(out,"excluded-holds.png")});await page.locator("#procurement").screenshot({path:path.join(out,"procurement.png")});
    for(const width of [375,320]){await page.setViewportSize({width,height:920});await page.reload();assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await page.locator(".notice-row").first().focus();await page.keyboard.press("Enter");assert.equal(await page.locator("#notice-inspector-title").evaluate(e=>e===document.activeElement),true);await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));if(width===375)await page.screenshot({path:path.join(out,"mobile-notice.png")});await page.locator("#body-row-links a").first().click();assert.equal(await page.locator("#body-rows article").first().evaluate(e=>e===document.activeElement),true);if(width===375)await page.screenshot({path:path.join(out,"mobile-body.png")});}
    checks.push("Canonical-note links exist; desktop and 375px/320px layout and keyboard body navigation pass");
    assert.deepEqual(errors,[]);assert.deepEqual(requests,[]);
    const report={status:"pass",checked_at:new Date().toISOString(),reviewer_codename:"P",actual_actor:"assistant",independent_human_signoff:false,checks,inspected_notices:inspectedNotices,inspected_appointments:inspectedAppointments,excluded_held_row_ids:model.body_review_context.excluded_held_row_ids,evidence_cards_checked:evidenceCards,canonical_note_links_checked:localNotes.length,unique_inspected_record_note_targets:noteTargets.size,browser:await browser.version(),errors,requests,canonical_database_connected:false,canonical_writes:0,deployment_performed:false};
    fs.writeFileSync(path.join(out,"browser-acceptance.json"),JSON.stringify(report,null,2)+"\n");console.log(JSON.stringify(report,null,2));
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
