# coding: utf-8
"""Offline scoped checks. Missing raw source bytes cannot be revalidated here."""
from pathlib import Path
from datetime import datetime,date
from decimal import Decimal
import json,hashlib,re,sys
D=Path(__file__).resolve().parent;R=D.parents[2];M=R/'power-map';H=M/'handover-overnight-v18.2026-11-03'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(ok,msg):
  if not ok:errors.append(msg)
 def verify(x):need((R/x['path']).is_file() and sha(R/x['path'])==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1462,'Inventory')
 for x in base:verify(x)
 hr=read(H/'verification.json');need(hr['ok'] and hr['protected_files_checked']==1459 and hr['dated_case_packets_indexed']==65 and hr['local_links_checked']==163 and hr['all_three_RBA_receipts_reproduced'],'Handover receipt')
 for x in hr['output_files']:verify(x)
 for p in hr['local_link_targets']:need((R/p).is_file(),'Handover link '+p)
 ss=read(D/'sources.json');sources=ss['sources'];ids={s['id'] for s in sources};need(len(sources)==len(ids)==4,'Sources')
 for s in sources:need(s['evidence_status']=='reference_only_web_reader' and not s['source_bytes_saved'] and s['source_sha256'] is None and not s['governed_archive'] and s['url'].startswith('https://www.aer.gov.au/'),'Source limits')
 need([s['pdf_pages_reported_by_reader'] for s in sources]==[None,None,52,22],'Reader page counts, not fresh extraction')
 lr=ss['retrieval_log'];need(sha(Path(lr['path']))==lr['sha256'],'Failure-log hash');logs=read(Path(lr['path']));need(len(logs)==3,'Capture attempts')
 for l in logs:
  need(l.get('error')=='The read operation timed out' and not any(k in l for k in ['path','bytes','sha256','status']),'Timeout/no-bytes outcome')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and l['url'] in {s['url'] for s in sources},'Attempt chronology')
 t=Path(lr['path']).parent;need(not any(p.suffix in ['.pdf','.html','.txt'] for p in t.iterdir()),'No source capture claim')
 aa=read(D/'anchors.json');need(len(aa['manual_rows'])==16 and aa['visual_review']==aa['raw_page_hashes']==[],'Anchor limits');anchors={a['id'] for a in aa['manual_rows']};need(len(anchors)==16,'Anchor identity')
 for a in aa['manual_rows']:
  need(a['source_id'] in ids and not a['source_hash_bound'] and a['locator'] and a['analyst_observation'],'Manual reference scope')
  if a['pdf_page'] is not None:need(a['source_id'] in ['overview','revenue'] and 1<=a['pdf_page']<=({'overview':52,'revenue':22}[a['source_id']]),'Page bounds')
 need(sum(a['pdf_page'] is not None for a in aa['manual_rows'])==14,'Selected PDF locators')
 fs=read(D/'findings.json');need([f['id'] for f in fs['rows']]==['SAPN-F'+str(i) for i in range(1,7)] and all(v is False for k,v in fs.items() if k!='rows'),'Finding limits')
 for f in fs['rows']:need(set(f['source_ids'])<=ids and set(f['anchor_ids'])<=anchors and f['qualification'],'Finding references')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);old=read(D.parent/'rba-bond-consultation-followup.2026-11-03/decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Mode2 and holds');need([x['finding_id'] for x in dec['rows']]==[f['id'] for f in fs['rows']] and all(x['status']=='accepted_bounded_research' and 'reference-only' in x['scope'] for x in dec['rows']),'Bounded acceptance')
 gates=read(M/'13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(g['status']=='not_satisfied_by_this_draft' for g in gates),'Gates');need(len(dec['retained_holds'])==11 and not dec['holds_released'],'Holds')
 mm=read(D/'measures.json');need(mm['unit']=='AUD million' and mm['price_basis']=='nominal' and mm['period_start']=='2025-07-01' and mm['period_end']=='2030-06-30' and date(2025,4,30)<date.fromisoformat(mm['period_start']),'Unit/temporal distinctions');need(len(mm['rows'])==6 and len(mm['discrepancies'])==3 and not mm['actual_revenue_or_expenditure'] and mm['research_only'] and mm['canonical_edges_proposed']==[],'Measure scope')
 values={x['id']:Decimal(str(x['value'])) for x in mm['rows']};need(values['main-final-smoothed']+values['metering-final-smoothed']==values['combined-final-smoothed']==Decimal('5252.6'),'Components');need(values['main-final-smoothed']-values['main-revised-smoothed']==Decimal('38.9'),'Smoothed comparison');need(values['main-final-unsmoothed']-values['main-revised-unsmoothed']==Decimal('38.3'),'Displayed unsmoothed comparison')
 for x in mm['rows']:need(x['source_id'] in ids and x['anchor_id'] in anchors,'Measure references')
 need(all(not d['resolved'] for d in mm['discrepancies']) and mm['discrepancies'][0]['table_year']=='2025-26' and mm['discrepancies'][0]['narrative_year']=='2024-25' and mm['discrepancies'][1]['register_date']=='2024-12-02' and mm['discrepancies'][1]['overview_footnote_label']=='December2025' and mm['discrepancies'][2]['source_stated_difference']==38.2,'Unresolved discrepancies')
 sl=read(D/'search-log.json');need(len(sl['queries'])==2 and sl['download_attempts']==logs and sl['successful_downloads']==0 and sl['failed_downloads']==3 and sl['new_access_denials']==[] and len(sl['screenshot_attempts'])==2,'Search coverage');need(not any(sl[k] for k in ['failed_downloads_retried','denied_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'No prohibited actions')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not any(nxt[k] for k in ['application_authorized','research_register_changes','user_decision_required_now']),'Next scope')
 links=[];md=(D/'README.md').read_text()
 for token in ['1,462','5,252.6','5,207.0','45.6','5,187.8','38.3','38.2','sixteen manual','timed out','reference-only']:need(token in md,'Narrative '+token)
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',md):
  if '://' in link:need(link in {s['url'] for s in sources},'Citation '+link)
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Local link '+link);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet inventory')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt hashes')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'handover_output_hashes_checked':2,'handover_links_checked':163,'reference_only_primary_sources':4,'manual_reference_locators':16,'raw_source_hashes_or_fresh_extractions':0,'visual_pages_reviewed':0,'failed_capture_attempts':3,'successful_captures':0,'numeric_rows_checked':6,'preserved_unresolved_discrepancies':3,'accepted_bounded_findings':6,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'limits':['Scoped inventory, not full workspace/live database audit.','Four primary sources read as web text only; missing raw bytes prevent offline source-text verification.','No inspectable screenshot or PDF visual verification; no original-publication or archive claim.','Only selected decision sections reviewed; incorporated drafts, historical law, original inputs, annual pricing and execution unverified.','Three source discrepancies preserved; arithmetic checks do not resolve rounding or date errors.','Assistant delegated acceptance of bounded reference-only research; no individual user or independent review.'],'packet_files':outputs,'local_link_targets':links}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
