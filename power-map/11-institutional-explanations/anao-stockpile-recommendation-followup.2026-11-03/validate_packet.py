"""Local consistency/preservation only; reference-only evidence is not source-byte verification."""
from pathlib import Path
from datetime import datetime,date
import json,hashlib,re,sys
D=Path(__file__).resolve().parent;R=D.parents[2]
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(ok,msg):
  if not ok:errors.append(msg)
 def verify(x):
  p=R/x['path'];need(p.is_file(),'Missing '+x['path'])
  if p.is_file():need(sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1110,'Protected inventory')
 for x in base:verify(x)
 src=read(D/'sources.json');ss=src['sources'];need(len(ss)==2 and [x['id'] for x in ss]==['NMS-S1','NMS-S2'],'Source inventory');need([x['publisher_page_publication_date'] for x in ss]==['2014-06-26','2021-05-27'],'Publication dates');need([x['report_number'] for x in ss]==['53 of 2013–14','39 of 2020–21'],'Report identities')
 anchors={a['id']:a for s in ss for a in s['anchors']};need(len(anchors)==4,'Anchor inventory')
 for s in ss:need(s['mode']=='reference_only_web_reader' and s['raw_path'] is None and s['sha256'] is None and s['read_on']=='2026-11-03' and bool(s['limits']),'Reference-only boundary')
 need(src['source_files_downloaded_successfully']==0 and not src['source_archives_created'] and not src['visual_review_performed'],'No source/visual claim')
 ref=src['retrieval_log'];need(sha(Path(ref['path']))==ref['sha256'],'Failed-transfer log hash');raw=read(Path(ref['path']));need(len(raw)==2 and [x['url'] for x in raw]==[x['url'] for x in ss],'Transfer targets')
 for x in raw:need(x.get('error')=='The read operation timed out' and 'path' not in x and datetime.fromisoformat(x['started_at'])<datetime.fromisoformat(x['completed_at']),'Failed transfer disposition')
 f=read(D/'findings.json');need([x['id'] for x in f['rows']]==['NMS-F1','NMS-F2','NMS-F3','NMS-F4'],'Finding inventory');need([x['assertion_type'] for x in f['rows']]==['declared','observed','declared','declared'],'Assertion distinction')
 for x in f['rows']:
  need(set(x['source_ids'])<={s['id'] for s in ss} and set(x['anchor_ids'])<=set(anchors) and bool(x['qualification']),'Evidence coverage')
  for aid in x['anchor_ids']:need(x['id'] in anchors[aid]['supports'],'Claim anchor linkage')
 table=f['drill_table_check'];rows=table['dates_and_reported_ratings'];need(len(rows)==table['reported_rows']==8,'Table count');need(sum(x['reported_rating']=='fail' for x in rows)==table['reported_failures']==3,'Failure count');need(sum(x['reported_rating']=='pass' for x in rows)==table['reported_passes']==5,'Pass count');need(len({x['date'] for x in rows})==8 and all(2017<=date.fromisoformat(x['date']).year<=2019 for x in rows),'Table dates');need(rows[-1]=={'date':'2019-12-04','reported_rating':'pass'} and table['december2019_critical_kpi_failure_preserved'],'Mixed December outcome retained');need(table['excludes_desktop_drills'] and not table['original_drill_records_verified'],'Table coverage boundary');need(f['scope']['source_dates_are_not_proven_tabling_dates'] and len(f['gaps'])==4,'Gaps retained');need(not f['analyst_recommendation']['schema_or_predicate_change_proposed'],'No schema proposal')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);need(dec['approval_actor']=='assistant_acting_under_delegated_authority' and not dec['individual_user_review'] and not dec['independent_review'],'Attribution');need([x['finding_id'] for x in dec['rows']]==[x['id'] for x in f['rows']] and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decision coverage')
 holds=['C3','R10','R11','gpo-0648','gpo-0650','gpo-0651','gpo-0652','JI1','JI2','JI3','JI4'];need(dec['retained_holds']==holds and dec['holds_released']==[] and dec['canonical_ids_allocated']==[] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'Holds/application boundary')
 policy=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json');need(len(policy['release_gates'])==7 and all(x['status']=='not_satisfied_by_this_draft' for x in policy['release_gates']),'NSW gates')
 log=read(D/'search-log.json');need(len(log['queries'])==2 and log['selected_official_pages']==[x['url'] for x in ss] and log['failed_downloads']==raw,'Coverage log');need(log['access_denials']==[] and not any(log[x] for x in ['failed_downloads_retried','previously_held_chains_reopened','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Access/action bounds')
 nxt=read(D/'next-step.json');need(nxt['status']=='bounded_recommendation_followup_complete' and not nxt['further_work_started'] and not nxt['application_authorized'] and nxt['holds_unchanged'],'Next task boundary')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in {s['url'] for s in ss},'Unregistered citation')
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Broken link '+link);links.append(str(p.relative_to(R)))
 h=read(R/'power-map/handover-overnight-v6.2026-11-03/verification.json')
 for x in h['output_files']:verify(x)
 for p in h['local_link_targets']:need((R/p).is_file(),'Handover link '+p)
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json']
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt drift')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'reference_only_primary_reports':2,'raw_source_hashes_checked':0,'visual_checks':0,'failed_download_log_hashes_checked':1,'claim_anchors_checked_for_local_consistency':4,'reported_table_rows_recounted':8,'reported_failures_recounted':3,'reported_passes_recounted':5,'accepted_bounded_findings':4,'local_links_checked':len(links),'handover_links_rechecked':len(h['local_link_targets']),'retained_holds':holds,'nsw_gates_unsatisfied':7,'canonical_catalogue_schema_queue_hold_changes':False,'limits':['Local integrity and consistency, not independent source verification or live-database audit.','Two failed byte requests; no source hashes, archives, PDF or visual review.','Selected report passages; no original drill records or complete implementation audit.','No statutory authority, tabling, post-report delivery or health outcomes established.'],'packet_files':outputs,'local_link_targets':links}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
