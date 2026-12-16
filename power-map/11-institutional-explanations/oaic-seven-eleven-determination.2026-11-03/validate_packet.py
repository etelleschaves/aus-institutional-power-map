"""Check reference-only research structure and scoped preservation, not source-byte truth."""
from pathlib import Path
from datetime import date,datetime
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
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1157,'Protected inventory')
 for x in base:verify(x)
 src=read(D/'sources.json');ss=src['sources'];need([s['id'] for s in ss]==['determination','announcement'],'Source inventory');urls={s['url'] for s in ss}
 for s in ss:need(s['raw_sha256'] is None and s['local_source_path'] is None and not s['governed_archive'] and not s['visual_review'],'Reference-only limits')
 need(ss[0]['case_reference']=='CII20/00004' and ss[0]['pages_reported_by_reader']==30 and not ss[0]['original_uncorrected_edition_compared'],'Edition scope');need([ss[0]['decision_date'],ss[0]['corrigendum_date'],ss[1]['publication_date']]==['2021-09-29','2021-10-12','2021-10-14'],'Date labels');need(date.fromisoformat(ss[0]['decision_date'])<date.fromisoformat(ss[0]['corrigendum_date'])<date.fromisoformat(ss[1]['publication_date']),'Date order')
 logref=src['failed_retrieval_log'];lp=Path(logref['path']);need(lp.is_file() and sha(lp)==logref['sha256'],'Failed-request log');failed=read(lp);need(len(failed)==2 and {x['url'] for x in failed}==urls,'Failed target inventory')
 for row in failed:need('nodename nor servname provided' in row['error'] and 'sha256' not in row and 'status' not in row and datetime.fromisoformat(row['started_at'])<=datetime.fromisoformat(row['completed_at']),'Failure evidence')
 need(not (lp.parent/'determination.pdf').exists() and not (lp.parent/'announcement.html').exists(),'No captured source claimed')
 aa=read(D/'anchors.json')['rows'];need([a['id'] for a in aa]==['O7-A'+str(i) for i in range(1,7)],'Anchor inventory');need([a['printed_pages_one_based'] for a in aa]==[[1],[1,2],[3,4,5],[23,24],[24,25],[]],'Page locators')
 for a in aa:need(a['source_id'] in {'determination','announcement'} and a['mode']=='manual_reference_to_web_reader_text' and not a['page_visual_checked'] and bool(a['locator']),'Anchor scope')
 f=read(D/'findings.json');need([x['id'] for x in f['rows']]==['O7-F'+str(i) for i in range(1,5)],'Findings');need([x['assertion_type'] for x in f['rows']]==['observed','observed','declared','declared'],'Assertion distinction')
 for x in f['rows']:need(set(x['source_ids'])<={'determination','announcement'} and set(x['anchor_ids'])<={a['id'] for a in aa} and bool(x['qualification']),'Evidence references')
 need(not any(f[k] for k in ['actual_destruction_confirmed','written_confirmation_received_verified','original_private_case_material_inspected','historical_legislation_independently_verified','current_status_verified','review_or_enforcement_history_verified','corrigendum_effect_on_deadline_resolved','adverse_living_person_conclusion']),'Unsupported conclusions');need(len(f['interpretation_controls'])==6,'Interpretation controls')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);need(dec['approval_actor']=='assistant_acting_under_delegated_authority' and not dec['individual_user_review'] and not dec['independent_review'],'Attribution');need([x['finding_id'] for x in dec['rows']]==[x['id'] for x in f['rows']] and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Acceptance scope')
 holds=['C3','R10','R11','gpo-0648','gpo-0650','gpo-0651','gpo-0652','JI1','JI2','JI3','JI4'];need(dec['retained_holds']==holds and dec['holds_released']==[] and dec['canonical_ids_allocated']==[] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'Protected actions')
 policy=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json');need(len(policy['release_gates'])==7 and all(x['status']=='not_satisfied_by_this_draft' for x in policy['release_gates']),'NSW gates')
 log=read(D/'search-log.json');need(len(log['query_requests'])==1 and log['query_requests'][0]['domain_filter']==['oaic.gov.au'] and set(log['primary_records_opened'])==urls,'Search coverage');need(log['failed_downloads']==failed and log['download_retries']==0 and log['new_access_denials']==[],'Failed actions');screen=log['screenshot_attempts'];need(screen['unique_zero_based_pages']==[0,1,3,22,23] and screen['requests']==6 and not screen['visual_review_completed'],'Screenshot limitations');need(not any(log[k] for k in ['prior_blocked_or_failed_targets_requested','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Access boundaries')
 nxt=read(D/'next-step.json');need(not nxt['further_work_started'] and not nxt['application_authorized'] and nxt['holds_unchanged'],'Next-step scope')
 links=[]
 def checklinks(p,allow_receipt=False):
  out=[]
  for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',p.read_text()):
   if '://' in link:
    if p==D/'README.md':need(link in urls,'Unregistered citation')
   else:
    target=(p.parent/link).resolve();need(target.is_file() or (allow_receipt and target==D/'verification.json'),'Broken link '+link);out.append(str(target.relative_to(R)))
  return out
 links=checklinks(D/'README.md',True);handover=R/'power-map/Project_handover_overnight_v8.2026-11-03.md';hlinks=checklinks(handover);hreceipt=read(R/'power-map/handover-overnight-v8.2026-11-03/verification.json');need(hreceipt['ok'] and hreceipt['protected_files_checked']==1154 and hreceipt['local_link_targets']==hlinks and hreceipt['local_links_checked']==len(hlinks)==77,'Handover receipt')
 for x in hreceipt['output_files']:verify(x)
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json']
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt drift')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'reference_only_primary_sources':2,'raw_source_hashes_checked':0,'source_extractions_reproduced':0,'pdf_pages_visually_reviewed':0,'manual_reference_anchors_checked_for_structure':6,'accepted_bounded_findings':4,'failed_download_records_checked':2,'local_links_checked':len(links),'handover_links_rechecked':len(hlinks),'retained_holds':holds,'nsw_gates_unsatisfied':7,'canonical_catalogue_schema_queue_hold_changes':False,'limits':['Structural checks do not independently verify source text or legal truth.','No raw-source or screenshot artifact; exact successful retrieval times unavailable.','No historical statutory verification, actual compliance, review history or current-status conclusion.','Scoped file preservation; not whole-workspace/live-database or independent human/legal audit.'],'packet_files':outputs,'local_link_targets':links}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
