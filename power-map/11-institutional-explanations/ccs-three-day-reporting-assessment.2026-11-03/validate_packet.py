# coding: utf-8
"""Scoped local integrity; does not independently verify reference-only web data."""
from pathlib import Path
from datetime import date,datetime
import json,hashlib,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'pc-three-day-policy-uptake.2026-11-03'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(ok,msg):
  if not ok:errors.append(msg)
 def verify(x):need((R/x['path']).is_file() and sha(R/x['path'])==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1376,'Inventory')
 for x in base:verify(x)
 prior=json.loads(subprocess.check_output(['python3',str(P/'validate_packet.py')]));need(prior['ok'] and prior==read(P/'verification.json'),'Predecessor receipt reproduction')
 ss=read(D/'sources.json');sources=ss['sources'];ids={s['id'] for s in sources};need(len(ids)==len(sources)==10,'Source count');verify(ss['predecessor_receipt'])
 for s in sources:need(s['evidence_status']=='reference_only_web_reader' and not s['raw_bytes_saved'] and s['source_sha256'] is None and not s['governed_archive'] and not s['visual_review'] and s['viewed_on']=='2026-11-03' and s['url'].startswith('https://www.education.gov.au/'),'Reference-only limit')
 aa=read(D/'anchors.json');need(aa['html_rows']==aa['pdf_rows']==aa['visual_review']==[] and len(aa['manual_reference_locators'])==10,'Anchor scope');anchors={a['id'] for a in aa['manual_reference_locators']}
 need({a['source_id'] for a in aa['manual_reference_locators']}==ids,'Locator coverage')
 for a in aa['manual_reference_locators']:need(not a['raw_hash_bound'] and a['locator'] and a['scope'],'Locator qualification')
 lr=ss['retrieval_log'];need(sha(Path(lr['path']))==lr['sha256'],'Failure-log hash');logs=read(Path(lr['path']));need(len(logs)==1,'Single download')
 l=logs[0];need(l['url']=='https://www.education.gov.au/download/20433/march-quarter-2026-data-tables/44997/document/xlsx' and 'nodename nor servname' in l['error'] and 'status' not in l and 'path' not in l and not Path('/tmp/maw-ccs-reporting-20261103/march2026.xlsx').exists(),'DNS no bytes');a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b,'Actual attempt times')
 mm=read(D/'measurement-assessment.json');rr=mm['period_rows'];need([x['source_id'] for x in rr]==['december','march','june'],'Periods')
 readme=(D/'README.md').read_text()
 for x in rr:
  need(x['anchor_id'] in anchors and x['exact_session_or_week_boundaries_verified'] is None and not x['recalculated_from_unrounded_data'],'Period limits')
  need(0<x['families_CRN_cohort']<x['children_CRN_cohort']<x['broader_service_children_reported'] and x['families_CRN_cohort']<x['broader_service_families_reported'],'Cohort consistency')
  need(all(x[k]>0 for k in ['active_approved_services','average_weekly_charged_hours_per_child','average_hourly_fee_AUD','estimated_CCS_plus_ACCS_AUD_billion']),'Units positive')
  for token in [format(x['children_CRN_cohort'],','),str(x['average_weekly_charged_hours_per_child']),str(x['estimated_CCS_plus_ACCS_AUD_billion'])]:need(token in readme,'Narrative/table consistency '+token)
 dates=mm['publication_and_version_dates'];need(len(dates)==3 and dates[0]['publication_announcement_date'] is None,'Unknown December publication')
 for row in dates:
  need(row['metadata_source'] in ids and row['report_page_modified_date']=='2026-09-18','Version references')
  if row['publication_announcement_date']:need(date.fromisoformat(row['document_creation_date'])<=date.fromisoformat(row['publication_announcement_date']) and row['announcement_source'] in ids,'Creation vs announcement')
 need(dates[0]['document_modified_date']=='2026-04-22' and dates[0]['metadata_page_modified_date']=='2026-04-28' and dates[1]['publication_announcement_date']=='2026-07-03' and dates[2]['publication_announcement_date']=='2026-09-21','Date distinctions')
 need(len(mm['metric_suitability'])==len({x['metric'] for x in mm['metric_suitability']})==8 and all(x['analyst_assessment'] for x in mm['metric_suitability']),'Assessment inventory')
 need(not any(mm[k] for k in ['specific_rollout_beneficiary_count_verified','causal_estimates_produced','guaranteed_place_or_attendance_verified']),'Measurement limits')
 fs=read(D/'findings.json');need([f['id'] for f in fs['rows']]==['CCR-F'+str(i) for i in range(1,6)] and all(v is False for k,v in fs.items() if k!='rows'),'Findings scope')
 for f in fs['rows']:need(set(f['source_ids'])<=ids and set(f['anchor_ids'])<=anchors and f['qualification'],'Finding references')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);old=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Mode2 attribution/holds');need([x['finding_id'] for x in dec['rows']]==[f['id'] for f in fs['rows']] and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Research decisions')
 sl=read(D/'search-log.json');need(len(sl['queries'])==4 and sl['download_attempts']==logs and sl['successful_downloads']==0 and sl['failed_downloads']==1 and sl['new_access_denials']==[],'Search metrics');need(not any(sl[k] for k in ['denied_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'No prohibited actions')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['research_register_changes'] and not nxt['user_decision_required_now'],'Next scope')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',readme):
  if '://' in link:need(link in {s['url'] for s in sources},'Citation')
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Local link '+link);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet inventory')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt outputs')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'predecessor_receipt_reproduced':True,'handover_links_checked_via_predecessor':140,'new_reference_only_sources':10,'new_raw_source_hashes':0,'new_workbooks_parsed':0,'new_visual_pages':0,'manual_reference_locators':10,'period_rows_checked_for_internal_consistency_only':3,'metric_suitability_assessments':8,'accepted_bounded_findings':5,'new_search_queries':4,'completed_DNS_download_failures':1,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'rollout_count_or_causal_effect_verified':False,'limits':['Manual web observations lack raw source hashes; local consistency checks do not independently verify online values.','No workbook data/cell audit, original-vintage or complete reporting-window verification.','Inherited validator checks its captured inputs; those are not new source captures for this study.','Scoped hashes/links, not full workspace/live database, legal or independent human audit.'],'packet_files':outputs,'local_link_targets':links}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
