"""Offline validation of a blocked search, not a parliamentary evidence check."""
from pathlib import Path
import json,hashlib,re,sys
D=Path(__file__).resolve().parent;R=D.parents[2]
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(ok,message):
  if not ok:errors.append(message)
 def verify(ref):
  p=R/ref['path'];need(p.is_file(),'Missing '+ref['path'])
  if p.is_file():need(sha(p)==ref['sha256'],'Drift '+ref['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1072,'Baseline inventory')
 for x in base:verify(x)
 log=read(D/'search-log.json');f=read(D/'findings.json');dec=read(D/'decisions.json');nxt=read(D/'next-step.json')
 need(log['network_calls']==1 and len(log['queries_requested'])==2 and all(q['domains']==['aph.gov.au'] for q in log['queries_requested']),'Search coverage')
 need(log['response']=='Blocked by robots.txt\nThe following domains cannot be accessed (non-retryable error): aph.gov.au','Exact access response')
 need(log['status']=='access_blocked_stopped' and log['specific_record_url_returned'] is None and log['official_records_opened']==log['reliable_tabling_records_found']==log['retry_count_after_block']==0,'Access disposition')
 for k in ['browser_curl_subdomain_or_mirror_bypass_attempted','failed_defence_download_retried','other_preexisting_denied_targets_requested','pending_or_uncertain_actions','outreach_upload_publication']:need(log[k] is False,'Access boundary '+k)
 need(len(log['local_search']['matching_files'])==6,'Local-match inventory')
 for path in log['local_search']['matching_files']:need((R/path).is_file(),'Local match missing '+path)
 need(len(f['process_findings'])==1 and f['process_findings'][0]['id']=='JT-P1' and f['process_findings'][0]['assertion_type']=='observed','Process assertion')
 need(f['research_only'] and not f['non_tabling_inferred'] and not f['case_outcomes_established'],'Inference boundaries')
 need([q['id'] for q in f['substantive_questions']]==['JT-Q1','JT-Q2','JT-Q3'] and all(q['status']=='unresolved' and q['date'] is None for q in f['substantive_questions']),'Substantive unknowns')
 need(dec['approval_actor']=='assistant_acting_under_delegated_authority' and not dec['individual_user_review'] and not dec['independent_review'],'Attribution')
 need(dec['rows'][0]['finding_id']=='JT-P1' and dec['rows'][0]['status']=='accepted_bounded_process_observation','Process disposition')
 need([q['question_id'] for q in dec['rows'][1:]]==['JT-Q1','JT-Q2','JT-Q3'] and all(q['status']=='unresolved' for q in dec['rows'][1:]),'Unresolved dispositions')
 for x in [dec['authority_ref'],dec['predecessor_ref']]+dec['document_refs']:verify(x)
 holds=['C3','R10','R11','gpo-0648','gpo-0650','gpo-0651','gpo-0652','JI1','JI2','JI3','JI4'];need(dec['retained_holds']==holds and dec['holds_released']==[] and dec['canonical_ids_allocated']==[] and not dec['policy_adopted'] and not dec['catalogue_or_canonical_application'],'Preservation boundary')
 policy=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json');need(len(policy['release_gates'])==7 and all(g['status']=='not_satisfied_by_this_draft' for g in policy['release_gates']),'NSW gates')
 prior=read(R/'power-map/13-government-positions/military-justice-jag-pilot.2026-11-03/temporal-scope.json');need(prior['minister_receipt_date'] is None and prior['house_tabling_dates'] is None and not prior['timely_reporting_or_tabling_compliance_established'],'Predecessor unknowns')
 need(nxt['status']=='stopped_no_reliable_tabling_record' and not nxt['further_work_started'] and not nxt['application_authorized'] and nxt['holds_unchanged'] and nxt['no_unchanged_retry'],'Stop boundary')
 links=[]
 for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  need('://' not in target,'Unexpected new source citation');p=(D/target).resolve();need(p.is_file() or p==D/'verification.json','Broken local link '+target);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json']
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Packet receipt drift')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'local_links_checked':len(links),'parliamentary_records_read':0,'new_source_hashes_or_visual_checks':0,'accepted_process_observations':1,'unresolved_substantive_questions':3,'retained_holds':holds,'policy_release_gates_unsatisfied':7,'canonical_catalogue_schema_queue_production_or_hold_changes':False,'blocked_action':{'action':'APH-domain web search for exact 2023 JAG report tabling','target':'aph.gov.au','reason':'robots.txt, non-retryable','outcome':'stopped; no parliamentary record returned','pending':False},'limits':['Access-limited process record only, not evidence of non-tabling.','Scoped file/link consistency, not independent review, source-byte audit, exhaustive local/remote search or live-database check.'],'packet_files':outputs,'local_link_targets':links}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
