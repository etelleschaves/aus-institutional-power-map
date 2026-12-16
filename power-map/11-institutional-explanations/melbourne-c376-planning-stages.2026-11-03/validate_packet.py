"""Check reference-only scope, access record, links and protected files."""
from pathlib import Path
from datetime import datetime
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
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1181,'Protected inventory')
 for x in base:verify(x)
 src=read(D/'sources.json');ss=src['sources'];need([s['id'] for s in ss]==['panel','announcement','overview'],'Source inventory');urls={s['url'] for s in ss}
 for s in ss:need(s['raw_sha256'] is None and s['local_source_path'] is None and not s['visual_review'] and not s['governed_archive'],'Reference-only scope')
 need(ss[0]['report_date']=='2024-10-18' and ss[0]['pages_reported_by_reader']==164 and ss[1]['publication_date']=='2025-08-06' and ss[2]['publication_date'] is None,'Document metadata')
 unread=src['unread_targets'];need([x['id'] for x in unread]==['adopted-package','meeting'] and all(not x['content_verified'] for x in unread) and unread[0]['reported_content_length']==18987050,'Unread targets')
 ref=src['failed_retrieval_log'];lp=Path(ref['path']);need(sha(lp)==ref['sha256'],'Request log hash');failed=read(lp);need(len(failed)==4 and {x['url'] for x in failed}==urls|{unread[0]['url']},'Failed target inventory')
 for row in failed:need(row['error']=='HTTP Error 403: Forbidden' and 'sha256' not in row and 'status' not in row and datetime.fromisoformat(row['started_at'])<=datetime.fromisoformat(row['completed_at']),'403 record')
 need(not any((lp.parent/n).exists() for n in ['panel.pdf','adopted.pdf','announcement.html','overview.html']),'No local source bytes')
 aa=read(D/'anchors.json')['rows'];need([a['id'] for a in aa]==['MC-A'+str(i) for i in range(1,7)] and [a['printed_pages_one_based'] for a in aa]==[[1,2],[2],[],[],[],[]],'Anchor inventory')
 for a in aa:need(a['source_id'] in {s['id'] for s in ss} and a['mode']=='manual_reference_to_web_reader_text' and not a['page_visual_checked'] and bool(a['locator']),'Anchor scope')
 f=read(D/'findings.json');need([x['id'] for x in f['rows']]==['MC-F1','MC-F2','MC-F3'] and [x['assertion_type'] for x in f['rows']]==['observed','declared','declared'],'Finding inventory')
 for x in f['rows']:need(set(x['source_ids'])<={s['id'] for s in ss} and set(x['anchor_ids'])<={a['id'] for a in aa} and bool(x['qualification']),'Finding references')
 need(not any(f[k] for k in ['meeting_minutes_verified','adopted_package_contents_verified','complete_recommendation_disposition_verified','ministerial_approval_verified','gazettal_or_commencement_verified','actual_development_or_benefits_verified','historical_legislation_verified','current_status_verified','causal_stakeholder_influence_established']),'Finding limits');need(len(f['interpretation_controls'])==6,'Controls')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);need(dec['approval_actor']=='assistant_acting_under_delegated_authority' and not dec['individual_user_review'] and not dec['independent_review'],'Attribution');need([x['finding_id'] for x in dec['rows']]==[x['id'] for x in f['rows']] and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Acceptance scope')
 holds=['C3','R10','R11','gpo-0648','gpo-0650','gpo-0651','gpo-0652','JI1','JI2','JI3','JI4'];need(dec['retained_holds']==holds and dec['holds_released']==[] and dec['canonical_ids_allocated']==[] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'Protected actions')
 policy=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json');need(len(policy['release_gates'])==7 and all(x['status']=='not_satisfied_by_this_draft' for x in policy['release_gates']),'NSW gates')
 log=read(D/'search-log.json');need(len(log['query_requests'])==3 and log['failed_downloads']==failed and log['successful_downloads']==0 and log['download_retries']==0,'Search inventory');need(log['meeting_denial']['target']==unread[1]['url'] and not log['meeting_denial']['retried'] and log['adopted_package_web_failure']['target']==unread[0]['url'],'Access stops');need(len(log['new_access_denials'])==5 and set(log['new_access_denials'])==urls|{x['url'] for x in unread} and bool(log['same_batch_read_disclosure']),'Complete denial disclosure');need(not any(log[k] for k in ['prior_held_chains_reopened','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Access boundaries')
 nxt=read(D/'next-step.json');need(not nxt['further_work_started'] and not nxt['application_authorized'] and nxt['holds_unchanged'],'Next-step scope')
 def checklinks(p,allow_receipt=False):
  out=[]
  for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',p.read_text()):
   if '://' in link:
    if p==D/'README.md':need(link in urls,'Unregistered citation')
   else:
    target=(p.parent/link).resolve();need(target.is_file() or (allow_receipt and target==D/'verification.json'),'Broken link '+link);out.append(str(target.relative_to(R)))
  return out
 links=checklinks(D/'README.md',True);hlinks=checklinks(R/'power-map/Project_handover_overnight_v9.2026-11-03.md');hr=read(R/'power-map/handover-overnight-v9.2026-11-03/verification.json');need(hr['ok'] and hr['protected_files_checked']==1178 and hr['local_link_targets']==hlinks and hr['local_links_checked']==len(hlinks)==85,'Handover receipt')
 for x in hr['output_files']:verify(x)
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json']
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt drift')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'reference_only_primary_sources':3,'unread_primary_targets':2,'raw_source_hashes_checked':0,'source_extractions_reproduced':0,'pdf_pages_visually_reviewed':0,'manual_reference_anchors_checked_for_structure':6,'accepted_bounded_findings':3,'failed_download_records_checked':4,'new_exact_source_denial_targets':5,'local_links_checked':len(links),'handover_links_rechecked':len(hlinks),'retained_holds':holds,'nsw_gates_unsatisfied':7,'canonical_catalogue_schema_queue_hold_changes':False,'limits':['Local structural checks do not independently reproduce source readings or verify legal truth.','Reference-only evidence; minutes and adopted package unread.','No historical legislation, current operation, implementation or causal influence verified.','Scoped file preservation, not live-database or independent human/legal audit.'],'packet_files':outputs,'local_link_targets':links}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
