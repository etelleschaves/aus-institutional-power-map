"""Offline bounded source, identity and preservation checks."""
from pathlib import Path
import json,hashlib,re,subprocess,sys,openpyxl
from datetime import datetime
D=Path(__file__).resolve().parent;R=D.parents[3]
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(test,msg):
  if not test:errors.append(msg)
 def verify(ref):
  p=R/ref['path'];need(p.is_file(),'Missing '+ref['path'])
  if p.is_file():need(sha(p)==ref['sha256'],'Drift '+ref['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1087,'Baseline inventory')
 for x in base:verify(x)
 target=read(D/'target.json');reg=read(R/target['register_ref']['path']);identity=read(R/target['identity_decision_ref']['path']);pui='84421446069940';item=next(x for x in reg['items'] if x['product_unique_identifier']==pui)
 for k in ['register_ref','identity_decision_ref','continuity_ref']:verify(target[k])
 need(item==target['existing_item'] and item['product_id']=='ent-9526c7778e605bc8958ec2014812df2a','Inherited target');need(reg['counts']==target['register_counts_preserved']=={'candidates':39,'evidence_backed':0,'pending':39} and all(x['research_status']=='pending' and x['lineage_events']==[] for x in reg['items']),'Frozen pending register')
 need(target['product_lineage_events_proposed']==[] and target['research_status_in_original_register']=='pending','No product event proposal');need(target['existing_identity_decision'] in identity['decisions'] and target['existing_identity_decision']['target_entity_id']==item['product_id'],'Existing accepted mapping')
 sources=read(D/'sources.json');ss=sources['sources'];byid={x['id']:x for x in ss};need(len(ss)==len(byid)==4,'Source inventory');a=read(D/'anchors.json');anchors={x['id']:x for x in a['rows']};need(len(anchors)==4 and len(a['visual_reviews'])==2,'Anchor inventory')
 for sid in ['AV-S1','AV-S2']:
  s=byid[sid];p=Path(s['local_path']);need(p.is_file(),'Raw source missing '+sid)
  if p.is_file():need(sha(p)==s['sha256'] and p.stat().st_size==s['bytes'],'Raw source drift '+sid)
 book=Path(byid['AV-S1']['local_path']);need(sha(book)=='ddc017281d1785fd2ff3dded6383aae621db1bab83afa03f90c94ba1b619de48','Historical expected hash')
 w=openpyxl.load_workbook(book,read_only=True,data_only=True);sheet=w['MySuper Products'];headers=list(next(sheet.values));row=list(sheet.iter_rows(min_row=7,max_row=7,values_only=True))[0];values=dict(zip(headers,row));w.close();need(values==target['historical_register_row']['values'],'Worksheet row');need(values['Product Unique Identifier']==pui and values['Current MySuper Product Name']==item['historical_product_name'] and values['Fund Name']==item['historical_rse'],'Product identity');need(hashlib.sha256(json.dumps(values,sort_keys=True).encode()).hexdigest()==anchors['AV-A1']['row_sha256'],'Row anchor hash')
 s=byid['AV-S2'];pdf=Path(s['local_path']);text=Path(s['text_path']);need(sha(text)==s['text_sha256'],'PDF derivative hash');fresh=subprocess.check_output(['pdftotext','-layout',str(pdf),'-'],text=True);need(fresh==text.read_text(),'Fresh PDF extraction');info=subprocess.check_output(['pdfinfo',str(pdf)],text=True);need(int(re.search(r'^Pages:\s+(\d+)',info,re.M).group(1))==s['pdf_pages']==105,'PDF pages');stamp=datetime.fromisoformat(s['response_completed_at']);need(stamp.tzinfo is not None and stamp.date().isoformat()=='2026-11-03','Capture time');need(s['governed_archive'] is False,'No new governed archive')
 pages=fresh.split('\f')
 for aid in ['AV-A2','AV-A3']:
  x=anchors[aid];page=pages[x['physical_page']-1];need(hashlib.sha256(page.encode()).hexdigest()==x['page_text_sha256'],'Page text hash '+aid)
 norm=lambda s:re.sub(r'\s+',' ',s)
 need('AvSuper Plan (AVSuper) 1 May 2024 2,343' in norm(pages[77]),'Date and amount row');need(anchors['AV-A2']['recorded_date']=='2024-05-01' and anchors['AV-A2']['amount']==2343 and anchors['AV-A2']['unit']=='AUD million','Financial value');need('60 905 115 063' in pages[2] and '88 010 720 840' in pages[2],'Fund and trustee ABNs');need(anchors['AV-A4']['amount']==2.43 and anchors['AV-A4']['unit']=='AUD billion FUM','Reported announcement unit')
 need(len(re.findall(pui,re.sub(r'\s+','',fresh)))==a['normalized_pui_occurrences_in_financial_report']==0,'Bounded PUI screen')
 for v in a['visual_reviews']:need(Path(v['path']).is_file() and sha(Path(v['path']))==v['sha256'] and v['reviewed'],'Selected visual render')
 for sid in ['AV-S3','AV-S4']:need(byid[sid]['evidence_mode']=='web_reader_reference_before_download_block' and byid[sid]['local_source_bytes'] is None and byid[sid]['sha256'] is None,'Reference limitation')
 ref=sources['retrieval_log'];need(sha(Path(ref['path']))==ref['sha256'],'Retrieval log hash');need(len(read(Path(ref['path'])))==3,'Retrieval inventory')
 f=read(D/'findings.json');dec=read(D/'decisions.json');log=read(D/'search-log.json');nxt=read(D/'next-step.json');need([x['id'] for x in f['rows']]==['AV-F1','AV-F2','AV-F3','AV-F4'],'Findings inventory');need([x['assertion_type'] for x in f['rows']]==['observed','observed','hypothesis','observed'],'Assertion types')
 for x in f['rows']:
  need(set(x['source_ids'])<=set(byid) and set(x['anchor_ids'])<=set(anchors) and bool(x['qualification']),'Finding evidence')
  if x['assertion_type']=='hypothesis':need(all(x.get(k) for k in ['rationale','falsification_condition','alternative']),'Hypothesis controls')
 need(all(f[k] is None for k in ['product_authorisation_cancellation_date','receiving_product_pui','product_specific_transfer_date']) and f['fund_transfer_date_as_documented']=='2024-05-01' and f['amount_reconciliation']=='unresolved','Unresolved product/amount fields');need(all(f[k] is False for k in ['absence_equals_closure','performance_failure_caused_transfer','member_outcomes_established']),'No outcome inference')
 need(dec['approval_actor']=='assistant_acting_under_delegated_authority' and not dec['individual_user_review'] and not dec['independent_review'],'Attribution');need([x['finding_id'] for x in dec['rows']]==[x['id'] for x in f['rows']] and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Acceptance coverage')
 for x in [dec['authority_ref'],dec['handover_ref']]+dec['document_refs']:verify(x)
 holds=['C3','R10','R11','gpo-0648','gpo-0650','gpo-0651','gpo-0652','JI1','JI2','JI3','JI4'];need(dec['retained_holds']==holds and dec['holds_released']==[] and dec['canonical_ids_allocated']==[],'Holds/IDs');need(all(dec[k] is False for k in ['policy_adopted','catalogue_or_canonical_application','original_lineage_register_modified','product_lineage_event_accepted']),'Application boundary')
 policy=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json');need(len(policy['release_gates'])==7 and all(x['status']=='not_satisfied_by_this_draft' for x in policy['release_gates']),'NSW gates')
 need(len(log['queries'])==11 and len(log['technical_failures'])==2 and len(log['new_blocked_responses'])==2,'Search inventory')
 for b in log['new_blocked_responses']:
  p=Path(b['path']);need(sha(p)==b['sha256'] and p.stat().st_size==b['bytes'] and 'Request unsuccessful' in p.read_text() and '_Incapsula_Resource' in p.read_text(),'Blocked response verification');need(b['classification']=='blocking_response_not_source' and b['http_status']==200 and not b['retried'] and not b['bypass_attempted'],'Blocked disposition')
 need(not log['prior_denied_or_failed_sources_requested'] and not log['pending_or_uncertain_actions'] and not log['outreach_upload_publication'],'Access boundaries');need(not nxt['further_work_started'] and not nxt['application_authorized'] and nxt['holds_unchanged'],'Continuation boundary')
 urls={s['url'] for s in ss if 'url' in s};links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in urls,'Unregistered citation '+link)
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Broken link '+link);links.append(str(p.relative_to(R)))
 h=read(R/'power-map/handover-overnight-v5.2026-11-03/verification.json')
 for x in h['output_files']:verify(x)
 for link in h['local_link_targets']:need((R/link).is_file(),'Broken handover link '+link)
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json']
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt drift')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'usable_raw_primary_source_hashes_checked':2,'new_usable_downloads':1,'derived_text_hashes_and_fresh_extractions_checked':1,'pdf_pages_checked':105,'historical_worksheet_rows_checked':1,'selected_visual_pages_and_render_hashes_checked':2,'blocked_response_hashes_checked_separately':2,'retrieval_log_hashes_checked':1,'reference_only_sources':2,'accepted_bounded_findings':4,'hypotheses_retained_as_hypotheses':1,'product_lineage_events_accepted':0,'original_register_pending_count_unchanged':39,'local_links_checked':len(links),'handover_links_rechecked':len(h['local_link_targets']),'retained_holds':holds,'policy_release_gates_unsatisfied':7,'canonical_catalogue_schema_queue_production_hold_or_original_register_changes':False,'limits':['Scoped integrity and source inspection, not independent human/legal/financial audit or transaction verification.','Two selected PDF pages, not whole PDF visual review; no new governed archival.','Two HTML responses were blocking pages and are excluded from source-content hashes; prior web reads remain reference-only.','Product cancellation/successor/allocation and amount reconciliation remain unresolved.','No complete registry, whole-workspace or live-database audit.'],'packet_files':outputs,'local_link_targets':links}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
