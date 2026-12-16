# coding: utf-8
"""Scoped offline validation; reference-only primary text is not re-extracted."""
from pathlib import Path
from datetime import date,datetime
import json,hashlib,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'aer-sapn-revenue-decision.2026-11-03'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(ok,msg):
  if not ok:errors.append(msg)
 def verify(x):need((R/x['path']).is_file() and sha(R/x['path'])==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1473,'Inventory')
 for x in base:verify(x)
 prior=json.loads(subprocess.check_output(['python3',str(P/'validate_packet.py')]));need(prior['ok'] and prior==read(P/'verification.json'),'Predecessor receipt')
 ss=read(D/'sources.json');sources=ss['sources'];ids={s['id'] for s in sources};need(ids=={'decision','reasons'} and len(sources)==2,'Sources')
 for s in sources:need(s['evidence_status']=='reference_only_web_reader' and not s['source_bytes_saved'] and s['source_sha256'] is None and not s['governed_archive'] and s['url'].startswith('https://www.aer.gov.au/'),'Source limits')
 need([s['pdf_pages_reported_by_reader'] for s in sources]==[None,3],'Reader page count, not extraction')
 lr=ss['retrieval_log'];need(sha(Path(lr['path']))==lr['sha256'],'Failure log');logs=read(Path(lr['path']));need(len(logs)==2,'New attempts')
 for l in logs:
  need(l.get('error')=='The read operation timed out' and not any(k in l for k in ['path','bytes','sha256','status']),'No captured bytes')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and l['url'] in {s['url'] for s in sources},'Capture chronology')
 need(not any(p.suffix in ['.pdf','.html','.txt'] for p in Path(lr['path']).parent.iterdir()),'No source files claimed')
 oldlogs=read(Path(read(P/'sources.json')['retrieval_log']['path']));need(not ({l['url'] for l in logs}&{l['url'] for l in oldlogs}),'No previous target retry')
 aa=read(D/'anchors.json');need(len(aa['manual_rows'])==8 and aa['visual_review']==aa['raw_page_hashes']==[],'Anchor scope');anchors={a['id'] for a in aa['manual_rows']};need(len(anchors)==8,'Anchor identity')
 for a in aa['manual_rows']:need(a['source_id'] in ids and not a['source_hash_bound'] and a['locator'] and a['analyst_observation'] and (a['pdf_page'] is None or a['pdf_page'] in [1,2,3]),'Manual locator')
 need({a['pdf_page'] for a in aa['manual_rows'] if a['pdf_page'] is not None}=={1,2,3},'PDF text coverage')
 fs=read(D/'findings.json');need([f['id'] for f in fs['rows']]==['SAPNP-F'+str(i) for i in range(1,5)] and all(v is False for k,v in fs.items() if k!='rows'),'Finding limits')
 for f in fs['rows']:need(set(f['source_ids'])<=ids and set(f['anchor_ids'])<=anchors and f['qualification'],'Finding references')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);old=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Mode2 and holds');need([x['finding_id'] for x in dec['rows']]==[f['id'] for f in fs['rows']] and all(x['status']=='accepted_bounded_research' and 'Reference-only' in x['scope'] for x in dec['rows']),'Acceptance scope')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(g['status']=='not_satisfied_by_this_draft' for g in gates),'Gates');need(len(dec['retained_holds'])==11 and not dec['holds_released'],'Holds')
 cc=read(D/'comparison.json');verify(cc['inherited_conflicts_ref']);need(cc['inherited_unresolved_discrepancies']==read(P/'measures.json')['discrepancies'] and len(cc['inherited_unresolved_discrepancies'])==3 and all(not x['resolved'] for x in cc['inherited_unresolved_discrepancies']),'Inherited conflicts exact')
 dates=[x['date'] for x in cc['event_rows']];need(dates==['2025-04-30','2025-05-07','2025-05-21','2025-07-01','2026-06-30'] and dates==sorted(dates),'Event chronology');need(len(cc['estimate_rows'])==2 and [x['assumed_kWh'] for x in cc['estimate_rows']]==[5504,6539] and [x['annual_network_charge_change_AUD'] for x in cc['estimate_rows']]==[-31.02,27.48] and all(not x['observed_retail_bill_change'] for x in cc['estimate_rows']),'Estimate units and scope');need(cc['research_only'] and cc['canonical_edges_proposed']==[],'Research only')
 sl=read(D/'search-log.json');need(len(sl['queries'])==2 and sl['download_attempts']==logs and sl['successful_downloads']==0 and sl['failed_downloads']==2 and sl['new_access_denials']==[],'Search coverage');need(not any(sl[k] for k in ['failed_downloads_retried','prior_revenue_targets_retried','denied_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'No prohibited actions')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not any(nxt[k] for k in ['application_authorized','research_register_changes','user_decision_required_now']),'Next scope')
 links=[];md=(D/'README.md').read_text()
 for token in ['1,473','21 May 2025','1 July 2025–30 June 2026','31.02','27.48','5504','6539','three inherited discrepancies','timed out','reference-only']:need(token in md,'Narrative '+token)
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',md):
  if '://' in link:need(link in {s['url'] for s in sources},'Citation '+link)
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Local link '+link);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet inventory')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt hashes')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'predecessor_receipt_reproduced':True,'handover_links_checked_via_predecessor':163,'reference_only_primary_sources':2,'manual_reference_locators':8,'PDF_text_pages_located':3,'raw_source_hashes_or_fresh_extractions':0,'visual_pages_reviewed':0,'failed_local_capture_attempts':2,'separate_web_overview_timeout':1,'successful_captures':0,'event_dates_checked':5,'conditional_estimate_rows_checked':2,'inherited_discrepancies_preserved_exactly':3,'accepted_bounded_findings':4,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'limits':['Scoped inventory, not full workspace/live database audit.','Two primary sources read as web text; missing raw bytes prevent offline source-text verification. No visual inspection.','Approval evidence does not independently establish historical-law compliance, exact tariffs, bills, collections or expenditure.','Three inherited source conflicts remain unresolved.','Assistant delegated acceptance of bounded reference-only research; no individual user or independent review.'],'packet_files':outputs,'local_link_targets':links}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
