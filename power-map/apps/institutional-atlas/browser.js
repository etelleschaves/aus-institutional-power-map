(() => {
  "use strict";
  const C = window.AtlasCore, $ = id => document.getElementById(id);
  let data;
  try { data = JSON.parse($("atlas-data").textContent); C.validate(data); }
  catch (error) { $("main").textContent = "The local atlas could not validate its data: " + error.message; return; }
  const state = {view:"model", type:"office", predicate:null, node:data.neighborhood.center_id, edge:null,
    record:null, context:false, region:null, query:"", lens:"all", expanded:false, zoom:1, panX:0, panY:0, tour:-1,
    storyOpen:false, storyCitation:null};
  const symbols = {organisation:"□",office:"◇",person:"○",arrangement:"⋈",scheme:"◎",product:"▱",asset:"△",place:"⌾",reform:"↗"};
  const typeOrder = ["person","office","place","arrangement","organisation","scheme","asset","reform","product"];
  const byID = new Map(data.neighborhood.nodes.map(n=>[n.id,n]));
  const scenes = C.tour(data);
  let graph = {nodes:[],edges:[]}, drag = null;
  function el(tag, cls, content) {
    const node=document.createElement(tag);
    if(cls)node.className=cls;
    if(content!=null)node.textContent=String(content);
    return node;
  }
  function button(label, action, cls="", key=null) {
    const b=el("button",cls,label);b.type="button";
    if(key)b.dataset.focus=key;
    b.addEventListener("click",action);return b;
  }
  function update(action, keepFocus=true) {
    const active=document.activeElement, key=active?.dataset?.focus;
    action();render();
    if(keepFocus && key) {
      const replacement=[...document.querySelectorAll("[data-focus]")].find(n=>n.dataset.focus===key);
      (replacement||$("detail").querySelector("h2"))?.focus({preventScroll:true});
    }
  }
  function title(tag, heading, description, research=false) {
    const box=$("detail");box.replaceChildren();
    const headingNode=el("h2","",heading);headingNode.tabIndex=-1;
    box.append(el("span","tag"+(research?" research":""),tag),headingNode);
    if(description)box.append(el("p","",description));
  }
  function note(text){$("detail").append(el("p","qualifier",text));}
  function facts(entries, target=$("detail")) {
    const list=el("dl","facts");
    for(const [key,value] of entries) {
      const row=el("div");row.append(el("dt","",key),el("dd","",C.dateLabel(value)));list.append(row);
    }
    target.append(list);
  }
  function rawDetails(value,label="Original saved record", target=$("detail")){
    const d=el("details");d.append(el("summary","",label),el("pre","",JSON.stringify(value,null,2)));target.append(d);
  }
  function evidence(items, {openFirst=false, entity=false}={}) {
    $("detail").append(el("h3","",`Supporting evidence · ${items.length} anchors`));
    if(entity)note("These anchors support this entity’s identity or description. They do not all support each relationship shown in the graph.");
    if(!items.length){$("detail").append(el("p","", "No evidence anchors supplied in this wrapper."));return;}
    const list=el("div","evidence-grid");
    items.forEach((item,index)=>{
      const d=el("details","evidence-card");d.open=openFirst&&index===0;
      const summary=el("summary","",`${index+1}. ${item.title || "Untitled source"}`);d.append(summary);
      d.append(el("p","locator",item.locator || "Locator not recorded"),el("p","",item.paraphrase || "No paraphrase recorded."));
      facts([["Publisher",item.publisher],["Source review state",item.source_review_status],
        ["Source status",item.snapshot_status],["Published",item.published_at],["Retrieved",item.retrieved_at]],d);
      const url=C.safeURL(item.url);
      if(url){const a=el("a","source-link","Open original source ↗");a.href=url;a.target="_blank";a.rel="noopener noreferrer";d.append(a,el("p","small","External website · internet required · opens only on click"));}
      else if(item.url)d.append(el("p","small","Source address is retained in the metadata, but not opened by this reader."));
      rawDetails(item,"Source IDs, hash and full metadata",d);list.append(d);
    });
    $("detail").append(list);
  }
  function resetView(view){
    state.view=view;state.query="";state.lens="all";state.predicate=null;state.edge=null;state.record=null;
    state.context=false;state.expanded=false;state.node=data.neighborhood.center_id;state.region=null;state.storyCitation=null;
    state.storyOpen=false;
    state.zoom=1;state.panX=0;state.panY=0;$("search").value="";$("lens").value="all";
  }
  function selectType(id){update(()=>{state.tour=-1;state.type=id;state.predicate=null;state.expanded=false;});}
  function selectNode(id){update(()=>{state.tour=-1;state.node=id;state.edge=null;state.record=null;state.context=false;state.storyCitation=null;});}
  function selectEdge(id){update(()=>{state.tour=-1;state.edge=id;state.record=null;state.context=false;state.storyCitation=null;});}
  function selectRecord(id){update(()=>{state.tour=-1;state.record=id;state.edge=null;state.context=false;state.storyCitation=null;});}
  function storyCitations(item,key){
    const group=el("div","story-citations");
    item.citations.forEach((ref,index)=>{
      const resolved=C.resolveNarrativeCitation(data,ref),focusKey=`story-${key}-${index}`;
      const sourceLabels={ACT:"Act",REG:"Regulations",SCA:"SCA submission",ASFA:"ASFA submission",
        ACTU:"ACTU submission",CONEXUS:"Conexus submission",ASIC729:"ASIC review"};
      const label=ref.kind==="case"?(sourceLabels[resolved.source.id]||resolved.source.id):"APRA results";
      const b=button("Evidence · "+label,()=>{
        update(()=>{state.tour=-1;state.storyCitation={ref,focusKey};state.context=false;state.edge=null;state.record=null;},false);
        $("detail").querySelector("h2")?.focus({preventScroll:true});
        $("inspector").scrollIntoView({block:"nearest"});
      },"story-citation",focusKey);
      b.setAttribute("aria-label",`Evidence for ${item.heading||key}: ${resolved.source?.title||resolved.evidence.title} (${index+1})`);
      b.title=(resolved.source?.title||resolved.evidence.title)+" · "+(resolved.evidence.locators?.join("; ")||resolved.evidence.locator);
      b.setAttribute("aria-pressed",String(state.storyCitation?.focusKey===focusKey));
      group.append(b);
    });
    return group;
  }
  function renderNarrative(){
    const section=$("story-section");section.replaceChildren();
    section.hidden=state.view!=="neighborhood";
    if(section.hidden)return;
    if(state.lens==="procurement"){
      const h=el("h2","","A different part of APRA’s activity.");h.id="story-title";
      section.append(el("span","eyebrow","PROCUREMENT CONTEXT"),h,
        el("p","story-lede","These saved contract notices describe APRA buying services from suppliers. They are a separate example of an institutional relationship—not evidence of who shaped or implemented the 2021 superannuation reform."),
        el("p","story-boundary","The notices report contract values and dates, not payments, delivery or policy influence. Select a relationship below for its exact notice and source."),
        button("Read the 2021 reform story",()=>{
          update(()=>{resetView("neighborhood");state.tour=-1;state.lens="historical";$("lens").value="historical";state.storyOpen=true;},false);
          $("story-title").focus({preventScroll:true});$("story-title").scrollIntoView({block:"start"});
        },
          "text-button","story-switch-historical"));
      return;
    }
    const story=data.narrative,lead=story.paragraphs[0];
    const h=el("h2","",story.title);h.id="story-title";h.tabIndex=-1;
    section.append(el("span","eyebrow","THE STORY BEHIND THE EXAMPLE"),h,
      el("p","story-scope",story.subtitle+" · "+story.basis_label),
      el("p","story-lede",lead.text),storyCitations(lead,lead.id));
    section.append(el("p","story-boundary","A selected historical account, not the whole reform or today’s law. Additional players described here remain case-local references; they are not added to the graph. Procurement is outside this story."));
    const toggle=button(state.storyOpen?"Close full account ↑":"Read the story & meet the players ↓",()=>update(()=>{
      state.storyOpen=!state.storyOpen;if(!state.storyOpen)state.storyCitation=null;
    }),"story-toggle","story-toggle");
    toggle.setAttribute("aria-expanded",String(state.storyOpen));toggle.setAttribute("aria-controls","story-body");
    section.append(toggle);
    const body=el("div","story-body");body.id="story-body";body.hidden=!state.storyOpen;
    story.paragraphs.slice(1).forEach((paragraph,index)=>{
      const block=el("article","story-chapter"),number=el("span","story-number",String(index+1).padStart(2,"0"));
      number.setAttribute("aria-hidden","true");
      const copy=el("div");copy.append(el("h3","",paragraph.heading),el("p","",paragraph.text),storyCitations(paragraph,paragraph.id));
      block.append(number,copy);body.append(block);
    });
    body.append(el("h3","players-title","Who did what?"),
      el("p","story-boundary","Selected actors in the saved case—not a complete list of participants. A submission records a request, not proof of persuasion."));
    const players=el("div","story-players");
    story.players.forEach(player=>{
      const actor=story.raw_case.actors.find(a=>a.id===player.actor_id),card=el("article","story-player");
      card.append(el("h4","",actor.label),el("p","player-role",actor.role),el("p","",player.summary),
        storyCitations(player,"player-"+actor.id),el("p","player-limit",actor.limit));
      players.append(card);
    });
    body.append(players);
    const limits=el("div","story-limits");limits.append(el("h3","","What this account cannot tell us"));
    const list=el("ul");story.boundaries.forEach(text=>list.append(el("li","",text)));limits.append(list);
    body.append(limits);section.append(body);
  }
  function narrativeDetail(){
    const selected=state.storyCitation,{kind,record,evidence:anchor,source}=C.resolveNarrativeCitation(data,selected.ref);
    if(kind==="profile"){
      title("Canonical event · story evidence",record.label,record.description);
      facts([["Record ID",record.id],["Event date",record.event_date],["Event end",record.event_end_date]]);
      note(record.date_meaning);
      evidence([anchor],{openFirst:true});rawDetails(record.raw);
    }else{
      title("Case-local research · story evidence",source.title,record.statement,true);
      facts([["Case record",record.id],["Record kind",record.kind],["Source ID",source.id],
        ["Source locator",anchor.locators.join("; ")],["Evidence role",anchor.role]]);
      note("This is a citation in the saved research case, not a canonical evidence anchor or a new graph assertion.");
      record.dates.forEach(date=>facts([["Date role",date.role],["Value",date.value],["Precision",date.precision],["Meaning",date.basis]]));
      $("detail").append(el("h3","","Source and inspection limits"));
      facts([["Temporal use",source.temporal_use],["Availability at decision cutoff",source.availability_at_decision_end],
        ["Source mode",source.metadata.mode],["Text inspected",source.metadata.text_inspected],
        ["Visual check completed",source.metadata.visual_check_completed],
        ["Pages visually checked",source.metadata.pages_visually_checked?.join(", ")]]);
      if(source.asset_path)facts([["Archived file in this project",source.asset_path]]);
      const url=C.safeURL(source.metadata.url);
      if(url){
        const a=el("a","source-link","Open original source ↗");a.href=url;a.target="_blank";a.rel="noopener noreferrer";
        $("detail").append(a,el("p","small","External website · internet required · opens only on click"));
      }
      record.limits.forEach(note);
      const questions=data.narrative.raw_case.questions.filter(q=>q.record_ids.includes(record.id));
      rawDetails(questions,"Related questions and original review statuses");
      rawDetails(record,"Original case record, dates and limits");
      rawDetails(source,"Full source metadata and recorded dates");
      rawDetails({source_ref:data.narrative.source_ref,scope:data.narrative.raw_case.scope,controls:data.narrative.raw_case.controls},
        "Frozen case provenance and scope");
    }
    $("detail").append(button("← Back to the story",()=>{
      state.storyCitation=null;render();
      const origin=[...$("story-section").querySelectorAll("[data-focus]")].find(n=>n.dataset.focus===selected.focusKey);
      origin?.focus();origin?.scrollIntoView({block:"center"});
    },"","back-to-story"));
  }
  function modelPredicates(){
    const query=state.query.trim().toLowerCase();
    return data.ontology.predicates.filter(p=>(p.subject_types.includes(state.type)||p.object_types.includes(state.type)) &&
      (!query || [p.name,p.description,...p.subject_types,...p.object_types].join(" ").toLowerCase().includes(query)));
  }
  function renderIndex(){
    const list=$("index-list");list.replaceChildren();
    const q=state.query.trim().toLowerCase();
    if(state.view==="model"){
      $("rail-kicker").textContent="MODEL INDEX";$("search").placeholder="Types or relationships…";
      const types=data.ontology.types.filter(t=>!q || `${t.label} ${t.description}`.toLowerCase().includes(q) ||
        data.ontology.predicates.some(p=>`${p.name} ${p.description}`.toLowerCase().includes(q) && (p.subject_types.includes(t.id)||p.object_types.includes(t.id))));
      $("rail-count").textContent=`${types.length} of 9 entity types`;
      types.forEach(t=>{
        const b=button("",()=>selectType(t.id),"index-item","type-"+t.id);b.setAttribute("aria-pressed",String(state.type===t.id));
        const s=el("span","type-symbol",symbols[t.id]);s.setAttribute("aria-hidden","true");
        b.append(s,el("span","",t.label));list.append(b);
      });
      if(!types.length)list.append(el("p","empty","No matching types or relationships."));
    }else if(state.view==="neighborhood"){
      $("rail-kicker").textContent="CANONICAL EXAMPLE";$("search").placeholder="Supplier, notice or record…";
      const filtered=C.filterNeighborhood(data,state);
      $("rail-count").textContent=`${filtered.edges.length} of ${data.neighborhood.edges.length} relationships`;
      filtered.nodes.forEach(n=>{
        const b=button("",()=>selectNode(n.id),"index-item","node-"+n.id);b.setAttribute("aria-pressed",String(state.node===n.id&&!state.edge&&!state.record&&!state.storyCitation));
        const label=el("span","",n.id===data.neighborhood.center_id?"APRA":n.label);label.append(el("small","",C.typeLabel(n.type)));
        const symbol=el("span","type-symbol",symbols[n.type]);symbol.setAttribute("aria-hidden","true");b.append(symbol,label);list.append(b);
      });
      if(!filtered.edges.length)list.append(el("p","empty","No matching relationship records."));
    }else{
      $("rail-kicker").textContent="RESEARCH LAYER";$("search").placeholder="Jurisdiction level…";
      const levels=Object.keys(data.research.coverage.by_level).filter(k=>!q||k.includes(q));
      $("rail-count").textContent="Summary only · no new graph edges";
      levels.forEach(level=>{const b=button(C.typeLabel(level),()=>update(()=>{state.region=level;}),"index-item","region-"+level);b.setAttribute("aria-pressed",String(state.region===level));list.append(b);});
      if(!levels.length)list.append(el("p","empty","No matching jurisdiction levels."));
    }
  }
  function modelDetail(){
    if(state.predicate){
      const p=data.ontology.predicates.find(p=>p.name===state.predicate);
      title("Allowed relationship · schema",C.humanPredicate(p.name),p.description);
      facts([["Permitted subjects",p.subject_types.map(C.typeLabel).join(", ")],["Permitted objects",p.object_types.map(C.typeLabel).join(", ")]]);
      note("This is the relationship grammar. A permitted pairing is not evidence that an instance exists.");
      rawDetails(p,"Exact vocabulary definition");return;
    }
    const t=data.ontology.types.find(t=>t.id===state.type);
    title("Entity type · not an instance",t.label,t.description);
    const ps=data.ontology.predicates.filter(p=>p.subject_types.includes(t.id)||p.object_types.includes(t.id));
    facts([["Allowed relationship kinds involving this type",ps.length],["Ontology release",data.metadata.ontology_release_version],["Vocabulary file version",data.metadata.vocabulary_version]]);
    note("Select a relationship below the map to inspect its exact direction and permitted endpoint types. Similar-looking nodes are not interchangeable.");
    $("detail").append(el("h3","","Beyond entities"),el("p","","Events, claims and source documents are different record kinds. They are not additional institutional entity types."));
    rawDetails(t,"Saved type definition");
  }
  function neighborhoodOverview(){
    title("Canonical example · bounded corpus","APRA", "An institutional neighbourhood assembled from the frozen APRA profile. It is not a complete or current map of the regulator.");
    facts([["Canonical snapshot",data.metadata.snapshot_date],["Included entities",data.neighborhood.nodes.length],["Included relationships",data.neighborhood.edges.length],["Selected 2026 position corpus",data.neighborhood.empty_sections.positions_2026.message]]);
    note("Shared endpoints do not establish a causal connection. The procurement notices are not asserted to implement the historical reform.");
    const actions=el("div","detail-buttons");actions.append(button("Separate Executive Board context",()=>update(()=>{state.context=true;state.edge=null;state.record=null;state.storyCitation=null;}),"","board-context"));
    $("detail").append(actions);
    const events=data.neighborhood.records.filter(r=>r.event_date);
    $("detail").append(el("h3","","Separate historical events"));
    events.forEach(r=>$("detail").append(button(r.label,()=>selectRecord(r.id),"connection","record-"+r.id)));
    note("Events remain separate records. Their appearance here does not create a new edge to every historical relationship.");
    rawDetails(data.metadata,"Frozen input provenance");
  }
  function contextDetail(){
    const context=data.neighborhood.context.board_review.raw;
    title("Review context · not a graph edge",context.body.name,context.rationale);
    note("No canonical APRA-to-Board parent relationship is asserted. Powers, contracts and stances are not transferred to members.");
    facts([["Body type",context.body.type],["Saved reviewed appointment rows",context.rows.length],["Canonical parent relationship","Not asserted"]]);
    $("detail").append(el("p","record-id",context.body.id));
    rawDetails(context,"Full separate Board review context");return;
  }
  function edgeDetail(edge){
    const from=byID.get(edge.source),to=byID.get(edge.target),procurement=edge.predicate==="PROCURES_FROM";
    title("Canonical relationship",C.humanPredicate(edge.predicate),edge.summary);
    $("detail").append(el("p","record-id",edge.id));
    facts([["From",from.label],["To",to.label],["Assertion review state",edge.review_status],["Assertion kind",edge.assertion_type],
      [procurement?"Contract start":"Valid from",edge.valid_from],[procurement?"Contract end":"Valid to",edge.valid_to]]);
    note(edge.date_meaning);
    if(procurement){
      facts([["Reported contract value (AUD; not expenditure)",edge.raw.reported_value_aud],["Notice publication date",edge.raw.publish_date],["Standing offer cohort",edge.raw.standing_offer_id]]);
      note("Reported value is not a payment, delivery or influence measure. Selection is the frozen SON3751667 notice cohort, not all APRA procurement.");
    }else note("A recorded formal function is not evidence of each exercise. An absent end date does not establish present validity.");
    if(edge.record_ids.length){
      $("detail").append(el("h3","","Explicitly linked records"));
      edge.record_ids.forEach(id=>{
        const r=data.neighborhood.records.find(r=>r.id===id);
        if(r)$("detail").append(button(r.label,()=>selectRecord(id),"connection","record-"+id));
      });
    }
    evidence(edge.evidence,{openFirst:true});
    rawDetails(edge.raw);
  }
  function recordDetail(record){
    title("Separate event record",record.label,record.description);
    $("detail").append(el("p","record-id",record.id));
    if(record.reported_dates)facts([["Contract start",record.reported_dates.contract_start],["Contract end",record.reported_dates.contract_end],["Notice published",record.reported_dates.publish_date]]);
    else facts([["Event type",record.event_type],["Event date",record.event_date],["Event end",record.event_end_date]]);
    note(record.date_meaning);
    if(record.linkage_limit)note(record.linkage_limit);
    if(record.relationship_ids.length){
      $("detail").append(el("h3","","Explicitly linked relationships"));
      record.relationship_ids.forEach(id=>{const e=data.neighborhood.edges.find(e=>e.id===id);if(e)$("detail").append(button(e.summary,()=>selectEdge(id),"connection","edge-"+id));});
    }
    evidence(record.evidence,{openFirst:true});rawDetails(record.raw);
  }
  function nodeDetail(node){
    if(node.id===data.neighborhood.center_id){neighborhoodOverview();return;}
    title("Canonical "+node.type,node.label,node.description||"Saved identity in this bounded institutional neighbourhood.");
    $("detail").append(el("p","record-id",node.id));
    const record=node.raw.record||{};
    facts([["Entity type",node.type],["Entity review state",record.review_status]]);
    const edges=C.filterNeighborhood(data,state).edges.filter(e=>e.source===node.id||e.target===node.id);
    $("detail").append(el("h3","","Included connections"));
    edges.forEach(e=>$("detail").append(button(e.summary,()=>selectEdge(e.id),"connection","edge-"+e.id)));
    evidence(node.evidence||[],{entity:true});rawDetails(node.raw);
  }
  function researchDetail(){
    const r=data.research, s=r.summary, region=state.region;
    title("Research summary · not imported",region?C.typeLabel(region):"The work still taking shape.",
      region?`${r.coverage.by_level[region]} source-described positions and pools in this government-level slice.`:
      "A separate offices-first catalogue and claim-specific acceptance ledgers. These are not extra canonical graph entities.",true);
    facts([["Catalogue descriptions",s.position_descriptions],["Identifiable descriptions",s.identifiable_descriptions],["Pools",s.pools],
      ["Canonical IDs assigned to these rows",s.canonical_ids_assigned],["Accepted research decisions",s.accepted_decisions],["Retained spine holds",s.retained_holds]]);
    note("Acceptance is scoped to particular research claims. It does not establish current legal validity or silently apply a canonical identity or authority relationship.");
    $("detail").append(el("h3","","Remaining boundaries"));
    const ul=el("ul");r.boundaries.forEach(b=>ul.append(el("li","",b)));$("detail").append(ul);
    rawDetails(r.acceptance_summary,"Five accepted research cohorts");
    rawDetails(r.retained_hold_ids,"Eleven retained spine holds");
    rawDetails(r.catalogue_source_ref,"Frozen catalogue provenance");
  }
  function renderDetail(){
    if(state.view==="model")modelDetail();
    else if(state.view==="research")researchDetail();
    else if(state.storyCitation)narrativeDetail();
    else if(state.context)contextDetail();
    else if(state.record)recordDetail(data.neighborhood.records.find(r=>r.id===state.record));
    else if(state.edge)edgeDetail(data.neighborhood.edges.find(e=>e.id===state.edge));
    else nodeDetail(byID.get(state.node));
  }
  function renderConnections(){
    const list=$("connection-list");list.replaceChildren();
    $("connection-section").hidden=state.view==="research";
    if(state.view==="research")return;
    if(state.view==="model"){
      const ps=modelPredicates(),show=state.expanded?ps:ps.slice(0,8);
      $("connection-title").textContent="Relationship grammar";
      $("connection-count").textContent=`${ps.length} kinds for ${state.type}`;
      show.forEach(p=>{
        const b=button("",()=>update(()=>{state.predicate=state.predicate===p.name?null:p.name;}),"connection","predicate-"+p.name);
        b.setAttribute("aria-pressed",String(state.predicate===p.name));
        const text=el("span","",C.humanPredicate(p.name));
        text.append(el("small","",`${p.subject_types.length} subject type${p.subject_types.length===1?"":"s"} → ${p.object_types.length} object type${p.object_types.length===1?"":"s"}`));
        b.append(text,el("span","","↗"));list.append(b);
      });
      if(!ps.length)list.append(el("p","empty","No matching relationship kinds. Clear the search to restore them."));
      if(ps.length>8)list.append(button(state.expanded?"Show fewer":"Show all "+ps.length+" relationship kinds",()=>update(()=>{state.expanded=!state.expanded;}),"text-button","more-connections"));
    }else{
      const edges=C.filterNeighborhood(data,state).edges;
      $("connection-title").textContent="Inspect a relationship";
      $("connection-count").textContent=`${edges.length} included records`;
      edges.forEach(e=>{
        const b=button("",()=>selectEdge(e.id),"connection","edge-"+e.id);b.setAttribute("aria-pressed",String(state.edge===e.id));
        const label=el("span","",e.raw.notice_id?`${e.raw.notice_id} · ${byID.get(e.target).label}`:C.humanPredicate(e.predicate)+" → "+byID.get(e.target).label);
        label.append(el("small","",e.raw.notice_id?C.humanPredicate(e.predicate):"Historical reform · 2021"));
        b.append(label,el("span","","↗"));list.append(b);
      });
      if(!edges.length)list.append(el("p","empty","No relationships match this search and lens. Reset the view to restore the saved population."));
    }
  }
  function renderResearch(){
    const section=$("research-section");section.replaceChildren();
    if(state.view!=="research")return;
    const r=data.research,s=r.summary,intro=el("div","research-intro");
    intro.append(el("h2","",`${s.position_descriptions} descriptions. Not ${s.position_descriptions} proven offices.`),
      el("p","",`${s.identifiable_descriptions} identifiable descriptions and ${s.pools} pools. Source labels, office identities, capacities and legal authority remain separate questions.`));section.append(intro);
    const grid=el("div","coverage-grid");
    ["commonwealth","state","territory","local"].filter(k=>!state.query||k.includes(state.query.toLowerCase().trim())).forEach(level=>{
      const b=button("",()=>update(()=>{state.region=level;}),"coverage-tile","coverage-"+level);b.setAttribute("aria-pressed",String(state.region===level));
      b.append(el("span","",C.typeLabel(level)),el("strong","",r.coverage.by_level[level]),el("small","","research descriptions, including pools"));grid.append(b);
    });section.append(grid);
    if(!grid.children.length)section.append(el("p","empty","No matching jurisdiction levels. Clear the search to restore them."));
    const status=el("div","coverage-states");status.append(el("h3","",`${s.coverage_cells} declared research coverage cells`));
    [["sampled","Sampled",""],["not_surveyed","Not surveyed","unsurveyed"],["route_only","Route only","route"]].forEach(([key,label,cls])=>{
      const line=el("div","coverage-line "+cls),dot=el("span","state-dot");dot.setAttribute("aria-hidden","true");
      line.append(dot,el("span","",label),el("strong","",r.coverage.states[key]));status.append(line);
    });status.append(el("p","small","Sampled is not complete. These counts do not provide a national completion percentage."));section.append(status);
  }
  function renderGraph(){
    if(state.view==="research")return;
    const nodes=$("map-nodes");nodes.replaceChildren();
    if(state.view==="model"){
      const matched=new Set(modelPredicates().map(p=>p.name));
      const connections=C.schemaConnections(data,state.type,state.predicate||"all").filter(e=>matched.has(e.predicate));
      graph={nodes:typeOrder.map(id=>data.ontology.types.find(t=>t.id===id)),edges:connections};
    }else graph=C.filterNeighborhood(data,state);
    const neighbors=new Set(graph.edges.flatMap(e=>[e.source,e.target]));
    graph.nodes.forEach(n=>{
      const model=state.view==="model",selected=model?state.type===n.id:state.node===n.id&&!state.edge&&!state.record&&!state.storyCitation;
      const b=button("",()=>model?selectType(n.id):selectNode(n.id),"graph-node","map-"+n.id);
      b.dataset.node=n.id;b.setAttribute("aria-pressed",String(selected));
      b.setAttribute("aria-label",(model?n.label: n.label)+" · "+(model?"entity type":n.type));
      if(!selected&&neighbors.has(n.id))b.classList.add("is-neighbor");
      if(model&&!neighbors.has(n.id)&&!selected)b.classList.add("is-dim");
      const center=!model&&n.id===data.neighborhood.center_id;if(center)b.classList.add("center");
      const glyph=el("span","node-glyph",symbols[model?n.id:n.type]);glyph.setAttribute("aria-hidden","true");
      const name=el("span","node-name",center?"APRA":n.label);name.title=n.label;
      b.append(glyph,name);
      if(!model)b.append(el("small","",n.type));nodes.append(b);
    });
    drawGraph();applyTransform();
  }
  function drawGraph(){
    if(state.view==="research")return;
    const host=$("map-viewport"),w=host.clientWidth,h=host.clientHeight,positions=new Map();
    if(!w||!h)return;
    if(state.view==="model"){
      graph.nodes.forEach(n=>{const i=typeOrder.indexOf(n.id);positions.set(n.id,{x:w*[.16,.5,.84][i%3],y:h*[.15,.5,.85][Math.floor(i/3)]});});
    }else{
      positions.set(data.neighborhood.center_id,{x:w*.5,y:h*.5});
      // Fixed slots from the full population keep surviving nodes in place when a lens changes.
      const others=data.neighborhood.nodes.filter(n=>n.id!==data.neighborhood.center_id);
      others.forEach((n,i)=>{const column=i%2,row=Math.floor(i/2);positions.set(n.id,{x:w*(column?.84:.16),y:h*(.1+row*.2)});});
    }
    const buttons=[...$("map-nodes").children];
    buttons.forEach(b=>{
      const p=positions.get(b.dataset.node);b.style.left=p.x+"px";b.style.top=p.y+"px";
      b.style.width=Math.min(state.view==="model"?112:150,w*.27)+"px";
    });
    const paths=$("edge-paths");paths.replaceChildren();$("map-links").setAttribute("viewBox",`0 0 ${w} ${h}`);
    const groups=C.groupEdges(graph.edges),ns="http://www.w3.org/2000/svg";
    groups.forEach(g=>{
      const a=positions.get(g.source),b=positions.get(g.target);if(!a||!b)return;
      const path=document.createElementNS(ns,"path");
      if(g.source===g.target){path.setAttribute("d",`M${a.x-25},${a.y-28} C${a.x-90},${a.y-80} ${a.x+90},${a.y-80} ${a.x+25},${a.y-28}`);}
      else{
        const dx=b.x-a.x,dy=b.y-a.y,len=Math.hypot(dx,dy);
        const source=buttons.find(n=>n.dataset.node===g.source),target=buttons.find(n=>n.dataset.node===g.target);
        const trim=(node)=>Math.min((node.offsetWidth/2+5)/(Math.abs(dx)/len||.001),(node.offsetHeight/2+5)/(Math.abs(dy)/len||.001));
        const ta=trim(source),tb=trim(target),sx=a.x+dx/len*ta,sy=a.y+dy/len*ta,tx=b.x-dx/len*tb,ty=b.y-dy/len*tb;
        const bend=state.view==="model"?13:0;
        path.setAttribute("d",`M${sx},${sy} Q${(sx+tx)/2-dy/len*bend},${(sy+ty)/2+dx/len*bend} ${tx},${ty}`);
      }
      if(g.edges.some(e=>e.id===state.edge))path.classList.add("active");paths.append(path);
      const hit=document.createElementNS(ns,"path");hit.setAttribute("d",path.getAttribute("d"));hit.classList.add("edge-hit");
      const label=document.createElementNS(ns,"title");
      label.textContent=[...new Set(g.edges.map(e=>C.humanPredicate(e.predicate)))].join(", ")+" · "+g.edges.length+" record(s); inspect via click or relationship list";
      hit.append(label);
      hit.addEventListener("click",()=>{
        if(state.view==="model") {
          update(()=>{state.tour=-1;state.expanded=true;state.predicate=g.edges.length===1?g.edges[0].predicate:null;});
        }else if(g.edges.length===1)selectEdge(g.edges[0].id);
        else selectNode(g.target);
      });paths.append(hit);
    });
  }
  function applyTransform(){
    $("map-content").style.transform=`translate(${state.panX}px,${state.panY}px) scale(${state.zoom})`;
    $("zoom-label").textContent=Math.round(state.zoom*100)+"%";
    $("zoom-in").disabled=state.zoom>=1.8;$("zoom-out").disabled=state.zoom<=.7;
  }
  function render(){
    const model=state.view==="model",research=state.view==="research";
    document.querySelectorAll("[data-view]").forEach(b=>b.setAttribute("aria-pressed",String(b.dataset.view===state.view)));
    $("lens-control").hidden=model||research;$("graph-section").hidden=research;$("research-section").hidden=!research;
    $("graph-section").classList.toggle("neighborhood",state.view==="neighborhood");
    $("view-kicker").textContent=model?"ONTOLOGY / RELEASE "+data.metadata.ontology_release_version:research?"SEPARATE RESEARCH POPULATION":"FROZEN CANONICAL EXAMPLE / 1 OCTOBER 2026";
    $("view-title").textContent=model?"The building blocks of power.":research?"An unfinished atlas.":"One institution. Different mechanisms.";
    $("view-subtitle").textContent=model?"Nine entity types, connected by precise verbs. Select a type, then explore its relationship grammar.":research?"What we have described, what we have accepted, and what remains unestablished.":"APRA’s saved historical reform and procurement records. Explore a node, then inspect the evidence for a connection.";
    $("graph-label").textContent=model?"NINE-TYPE SCAFFOLD · MATCHING SCHEMA RELATIONSHIPS":"APRA · 11 ENTITIES IN THE FULL INCLUDED NEIGHBOURHOOD";
    $("map-boundary").textContent=model?"Arrows show allowed type pairings, not observed connections.":"Arrows show included canonical relationships, not influence.";
    $("snapshot-label").textContent="Canonical evidence snapshot: "+data.metadata.snapshot_date;
    renderIndex();renderNarrative();renderConnections();renderGraph();renderResearch();renderDetail();
    $("tour-bar").hidden=state.tour<0;$("tour-start").hidden=state.tour>=0;
    if(state.tour>=0){
      $("tour-step").textContent=`${state.tour+1} / ${scenes.length}`;$("tour-title").textContent=scenes[state.tour].title;
      $("tour-body").textContent=scenes[state.tour].body;$("tour-prev").disabled=state.tour===0;
      $("tour-next").textContent=state.tour===scenes.length-1?"Finish tour":"Next →";
    }
  }
  function enterScene(index){
    if(index<0||index>=scenes.length)return;
    const s=scenes[index];resetView(s.mode);state.tour=index;
    if(s.type)state.type=s.type;if(s.lens){state.lens=s.lens;$("lens").value=s.lens;}if(s.edge)state.edge=s.edge;
    render();
  }
  document.querySelectorAll("[data-view]").forEach(b=>b.addEventListener("click",()=>{state.tour=-1;resetView(b.dataset.view);render();}));
  $("search").addEventListener("input",()=>{
    state.tour=-1;state.query=$("search").value;state.edge=null;state.record=null;state.context=false;state.predicate=null;state.storyCitation=null;
    state.node=data.neighborhood.center_id;state.region=null;state.expanded=false;render();
  });
  $("lens").addEventListener("change",()=>{state.tour=-1;state.lens=$("lens").value;state.node=data.neighborhood.center_id;state.edge=null;state.record=null;state.context=false;state.storyCitation=null;state.zoom=1;state.panX=state.panY=0;render();});
  $("view-reset").addEventListener("click",()=>{state.tour=-1;resetView(state.view);state.type="office";render();});
  $("inspector-reset").addEventListener("click",()=>{state.edge=null;state.record=null;state.predicate=null;state.context=false;state.region=null;state.storyCitation=null;state.node=data.neighborhood.center_id;render();});
  $("tour-start").addEventListener("click",()=>{enterScene(0);$("tour-next").focus({preventScroll:true});});
  $("tour-prev").addEventListener("click",()=>{enterScene(state.tour-1);if(state.tour===0)$("tour-next").focus({preventScroll:true});});
  function exitTour(){state.tour=-1;render();$("tour-start").focus({preventScroll:true});}
  $("tour-next").addEventListener("click",()=>{if(state.tour===scenes.length-1)exitTour();else enterScene(state.tour+1);});
  $("tour-close").addEventListener("click",exitTour);
  document.addEventListener("keydown",event=>{if(event.key==="Escape"&&state.tour>=0)exitTour();});
  $("theme-toggle").addEventListener("click",()=>{const dark=document.documentElement.dataset.theme!=="dark";document.documentElement.dataset.theme=dark?"dark":"light";$("theme-toggle").setAttribute("aria-label","Switch to "+(dark?"light":"dark")+" appearance");});
  $("present-toggle").addEventListener("click",()=>{const on=$("app").classList.toggle("presenting");$("present-toggle").setAttribute("aria-pressed",String(on));$("present-toggle").textContent=on?"Exit presentation":"Present";drawGraph();});
  $("zoom-in").addEventListener("click",()=>{state.zoom=Math.min(1.8,Math.round((state.zoom+.15)*100)/100);applyTransform();});
  $("zoom-out").addEventListener("click",()=>{state.zoom=Math.max(.7,Math.round((state.zoom-.15)*100)/100);applyTransform();});
  $("zoom-reset").addEventListener("click",()=>{state.zoom=1;state.panX=state.panY=0;applyTransform();});
  const viewport=$("map-viewport");
  viewport.addEventListener("pointerdown",event=>{
    if(event.target.closest("button,.edge-hit")||event.button!==0)return;
    drag={x:event.clientX,y:event.clientY,panX:state.panX,panY:state.panY,id:event.pointerId};
    viewport.setPointerCapture(event.pointerId);viewport.classList.add("dragging");
  });
  viewport.addEventListener("pointermove",event=>{
    if(!drag)return;state.panX=Math.max(-viewport.clientWidth,Math.min(viewport.clientWidth,drag.panX+event.clientX-drag.x));
    state.panY=Math.max(-viewport.clientHeight,Math.min(viewport.clientHeight,drag.panY+event.clientY-drag.y));applyTransform();
  });
  function stopDrag(){drag=null;viewport.classList.remove("dragging");}
  viewport.addEventListener("pointerup",stopDrag);viewport.addEventListener("pointercancel",stopDrag);
  new ResizeObserver(drawGraph).observe(viewport);
  render();
})();
