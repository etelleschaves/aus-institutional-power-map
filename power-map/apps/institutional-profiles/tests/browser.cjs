/* Offline, two-profile, row-by-row acceptance against preserved pilot fixtures. */
const {chromium}=require("playwright"),assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path");
const {pathToFileURL}=require("node:url"),bundle=require("../data/profiles.v0.1.0.json"),{getProfile,shortDate,money}=require("../core.js");
const fixtures={apra:require("../../institutional-profile/data/apra-profile.v0.1.0.json"),accc:require("../../accc-institutional-profile/data/accc-profile.v0.1.0.json")};
(async()=>{
  const app=path.resolve(__dirname,".."),out=path.resolve(process.argv[2]||path.join(app,"verification"));fs.mkdirSync(out,{recursive:true});
  for(const key of ["apra","accc"])assert.deepEqual(bundle.profiles[key].payload,fixtures[key]);
  const browser=await chromium.launch({headless:true,executablePath:process.env.PROFILES_CHROMIUM_PATH||"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"});
  const errors=[],requests=[],checks=[],noteTargets=new Set(),profiles={};let evidenceCards=0;
  try{
    const context=await browser.newContext({viewport:{width:1440,height:1050},offline:true}),page=await context.newPage();
    page.on("pageerror",e=>errors.push(e.message));page.on("request",r=>{if(/^https?:/.test(r.url()))requests.push(r.url());});
    const url=pathToFileURL(path.join(app,"index.html")).href;
    await page.goto(url);
    async function recordEvidence(record,scope){
      const group=scope.locator(`details[data-evidence-record="${record.id}"]`);
      assert.equal(await group.count(),1);await group.evaluate(d=>d.open=true);
      assert.equal(await group.locator("a.note-link").getAttribute("href"),record.note_path);
      assert(fs.existsSync(path.resolve(app,record.note_path)));noteTargets.add(record.note_path);
      const expected=record.evidence.map(e=>record.id+"|"+e.anchor_id+"|"+e.source_id).sort();
      assert.deepEqual(await group.locator(".evidence-card").evaluateAll(items=>items.map(e=>e.dataset.recordId+"|"+e.dataset.anchorId+"|"+e.dataset.sourceId).sort()),expected);
      for(const e of record.evidence){const card=group.locator(`[data-anchor-id="${e.anchor_id}"]`);assert.equal(await card.locator("a").getAttribute("href"),e.url);const text=await card.innerText();for(const value of [e.locator,`Source registration: ${e.source_review_status}`,`Capture: ${e.snapshot_status}`,`Retrieved: ${e.retrieved_at}`,`Published: ${e.published_at||"Not recorded"}`,e.content_hash||"No archived content hash recorded."])assert(text.includes(value));}
      evidenceCards+=expected.length;
    }
    for(const key of ["apra","accc"]){
      const {model,adapter,context:body}=getProfile(bundle,key),start=evidenceCards,inspectedNotices=[],inspectedAppointments=[];
      await page.locator("#institution-select").selectOption(key);
      assert.equal(await page.locator("#profile-content").getAttribute("data-institution"),key);
      assert.equal(await page.locator("#organisation-id").innerText(),model.organisation.id);
      assert.equal(await page.locator("#notice-search").inputValue(),"");
      assert.equal(await page.locator(".notice-row").count(),model.procurement.notices.length);
      assert.equal(await page.locator("#body-rows .record-card").count(),body.rows.length);
      assert.equal(await page.locator("#positions-message").innerText(),model.positions_2026.message);
      for(const [id,s] of Object.entries(adapter.sections)){assert.equal(await page.locator("#"+id).getAttribute("data-section-state"),s.state);assert((await page.locator("#"+id+"-inclusion").innerText()).includes(s.inclusion_rule));}
      assert.match(await page.locator("#body-warning").innerText(),/No canonical organisation–body relationship exists/);
      assert.equal(await page.locator("#role-semantics").innerText(),adapter.role_semantics);
      assert.deepEqual(await page.locator("#excluded-body-ids li").allTextContents(),adapter.excluded_held_row_ids);
      for(const id of adapter.excluded_held_row_ids)assert.equal(await page.locator(`[data-row-id="${id}"]`).count(),0);
      checks.push(key+": exact identity, bounded section states, reviewed populations and exclusions");
      await recordEvidence(model.organisation.record,page.locator("#identity"));
      const historical=model.historical_reform;
      assert.equal(await page.locator("#reform-roles .record-card").count(),historical.relationships.length);
      assert.equal(await page.locator("#reform-events .record-card").count(),historical.events.length);
      if(historical.message)assert.equal(await page.locator("#reform-message").innerText(),historical.message);
      for(const r of historical.relationships){const card=page.locator(`[data-relationship-id="${r.record.id}"]`);assert((await card.innerText()).includes(shortDate(r.valid_from)));assert.match(await card.innerText(),/No recorded end—not confirmation/);assert.equal(await card.locator("a.note-link").first().getAttribute("href"),r.object.record.note_path);await recordEvidence(r.record,card);}
      for(const r of historical.events){const card=page.locator(`[data-event-id="${r.record.id}"]`);assert((await card.innerText()).includes(shortDate(r.event_date)));for(const role of r.roles)assert((await card.innerText()).includes(role.replaceAll("_"," ")));await recordEvidence(r.record,card);}
      checks.push(key+": identity and historical evidence or honest reform empty state");
      for(const n of model.procurement.notices){
        await page.locator(`.notice-row[data-notice-id="${n.notice_id}"]`).click();const detail=page.locator("#notice-detail");
        assert.equal(await detail.getAttribute("data-notice-id"),n.notice_id);const text=await detail.innerText();for(const value of [n.supplier.name,n.agency_id,n.supplier.id,money(n.reported_value_aud),shortDate(n.start_date),shortDate(n.end_date)])assert(text.includes(value));assert.match(text,/not actual expenditure/);
        for(const r of [n.event_record,n.relationship_record,n.supplier.record])await recordEvidence(r,detail);
        inspectedNotices.push({notice_id:n.notice_id,event_id:n.event_record.id,relationship_id:n.relationship_record.id,supplier_id:n.supplier.id,status:"pass"});
      }
      checks.push(key+": every notice, supplier, value, date and backing evidence inspected");
      await page.locator("#notice-search").fill("not-a-real-notice");assert.equal(await page.locator(".notice-row").count(),0);assert(await page.locator("#notice-empty").isVisible());assert.equal(await page.locator("#notice-detail").getAttribute("data-notice-id"),null);
      await page.locator("#notice-search").fill(model.procurement.notices[2].notice_id);assert.equal(await page.locator(".notice-row").count(),1);await page.locator(".notice-row").focus();await page.keyboard.press("Enter");assert(await page.locator("#notice-inspector-title").evaluate(e=>e===document.activeElement));await page.locator("#clear-search").click();assert.equal(await page.locator(".notice-row").count(),model.procurement.notices.length);
      checks.push(key+": search, clear, empty and keyboard inspector states");
      await recordEvidence(body.body.record,page.locator("#body-context"));
      for(const row of body.rows){const card=page.locator(`[data-row-id="${row.row_id}"]`);const text=await card.innerText();for(const v of [shortDate(row.term.from),shortDate(row.term.to),row.review_assessment,row.research_rationale])assert(text.includes(v));assert.deepEqual(await card.locator("dd").allTextContents(),row.source_cells);assert.equal(await card.locator(".tag").innerText(),row.role);assert.equal(await card.locator("a.note-link").first().getAttribute("href"),row.event_record.note_path);for(const r of [row.person.record,row.event_record,row.membership_record])await recordEvidence(r,card);inspectedAppointments.push({row_id:row.row_id,person_id:row.person.id,role:row.role,term:row.term,event_id:row.event_record.id,membership_id:row.membership_record.id,status:"pass"});}
      assert.match(await page.locator("#exclusions").innerText(),/All 29 existing open review items remain unchanged/);
      checks.push(key+": every reviewed appointment, original row, role and evidence inspected; holds excluded");
      const localNotes=await page.locator("a.note-link").evaluateAll(a=>a.map(x=>x.getAttribute("href")));for(const target of localNotes)assert(fs.existsSync(path.resolve(app,target)));
      await page.locator("details").evaluateAll(ds=>ds.forEach(d=>d.open=false));await page.evaluate(()=>scrollTo(0,0));
      await page.screenshot({path:path.join(out,key+"-desktop.png")});await page.locator("#reform").screenshot({path:path.join(out,key+"-reform.png")});
      for(const width of [375,320]){await page.setViewportSize({width,height:920});assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await page.locator(".notice-row").first().focus();await page.keyboard.press("Enter");assert(await page.locator("#notice-inspector-title").evaluate(e=>e===document.activeElement));if(width===375)await page.screenshot({path:path.join(out,key+"-mobile-notice.png")});await page.locator("#body-row-links a").first().click();assert(await page.locator("#body-rows article").first().evaluate(e=>e===document.activeElement));if(width===375)await page.screenshot({path:path.join(out,key+"-mobile-body.png")});}
      await page.setViewportSize({width:1440,height:1050});
      checks.push(key+": canonical notes, desktop/mobile layouts and body keyboard navigation");
      profiles[key]={inspected_notices:inspectedNotices,inspected_appointments:inspectedAppointments,excluded_held_row_ids:adapter.excluded_held_row_ids,evidence_cards_checked:evidenceCards-start,final_note_link_occurrences:localNotes.length};
      // Carry an active filter and expanded row into the next selection to exercise reset.
      await page.locator("#notice-search").fill(model.procurement.notices.at(-1).notice_id);
      await page.locator("#body-rows details").first().evaluate(d=>d.open=true);
    }
    for(const key of ["apra","accc","apra","accc","apra"]){await page.locator("#institution-select").selectOption(key);const {model,context:body}=getProfile(bundle,key);assert.equal(await page.locator("#notice-search").inputValue(),"");assert.equal(await page.locator(".notice-row").count(),model.procurement.notices.length);assert.equal(await page.locator("#notice-detail").getAttribute("data-notice-id"),model.procurement.notices[0].notice_id);assert.equal(await page.locator("#body-rows article.record-card").count(),body.rows.length);assert.equal(await page.locator("#body-rows details[open]").count(),0);assert.equal(await page.locator("#reform-roles article.record-card").count(),model.historical_reform.relationships.length);assert.deepEqual(await page.locator("#excluded-body-ids li").allTextContents(),bundle.profiles[key].adapter.excluded_held_row_ids);}
    checks.push("Repeated switching clears filters, selection, expanded row details, old reform records and hold notices without duplicate cards");
    await page.goto(url+"?institution=accc");assert.equal(await page.locator("#organisation-id").innerText(),fixtures.accc.organisation.id);
    await page.goto(url+"?institution=treasury");assert(await page.locator("#selection-error").isVisible());assert(await page.locator("#profile-content").isHidden());await page.locator("#institution-select").selectOption("apra");assert(await page.locator("#profile-content").isVisible());assert(await page.locator("#selection-error").isHidden());
    checks.push("Explicit ACCC entry URL works; unsupported institution fails closed and recovers via selector");
    await page.locator("#institution-select").focus();await page.keyboard.type("accc");await page.keyboard.press("Enter");assert.equal(await page.locator("#institution-select").inputValue(),"accc");assert.equal(await page.locator("#organisation-id").innerText(),fixtures.accc.organisation.id);
    assert.deepEqual(await page.locator("a[href]").evaluateAll(a=>a.filter(x=>! /^(https:|file:)/.test(x.href)).map(x=>x.href)),[]);assert.deepEqual(errors,[]);assert.deepEqual(requests,[]);
    checks.push("Native keyboard institution selection works; zero automatic HTTP requests or JavaScript errors");
    const report={status:"pass",checked_at:new Date().toISOString(),reviewer_codename:"P",actual_actor:"assistant",independent_human_signoff:false,checks,profiles,evidence_cards_checked:evidenceCards,unique_inspected_record_note_targets:noteTargets.size,browser:await browser.version(),errors,requests,canonical_database_connected:false,canonical_writes:0,deployment_performed:false};
    fs.writeFileSync(path.join(out,"browser-acceptance.json"),JSON.stringify(report,null,2)+"\n");console.log(JSON.stringify({status:report.status,scenario_groups:checks.length,evidence_cards_checked:evidenceCards,unique_note_targets:noteTargets.size,errors,requests}));
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
