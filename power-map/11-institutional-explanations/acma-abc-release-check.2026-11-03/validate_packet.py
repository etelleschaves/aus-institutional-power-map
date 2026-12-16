from pathlib import Path
from datetime import datetime
import json,hashlib,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'acma-abc-followthrough-search.2026-11-03'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1746,'Inventory')
 for x in base:verify(x)
 prior=json.loads(subprocess.check_output(['python3',str(P/'validate_packet.py')]));need(prior==read(P/'verification.json') and prior['ok'],'Predecessor receipt')
 s=read(D/'sources.json');verify(s['observed_link_ref']);verify(s['prior_stopped_source_ref']);a=read(R/s['observed_link_ref']['path']);old=read(R/s['prior_stopped_source_ref']['path']);need(s['target']==read(P/'next-step.json')['new_primary_lead']==a['observed_replay_links'][0]['url'] and not a['observed_replay_links'][0]['requested'],'Observed unrequested target')
 stops=[x['url'] for x in old['sources'] if x['id'] in ['report','index']];need(s['prior_stopped_targets']==stops and s['target'] not in stops,'Independent target')
 z=s['attempt'];need(z['method']=='web.open' and z['requested_url']==s['target'] and z['http_status']==503 and z['result']=='Failed to fetch: (503) Service Unavailable','Failure status');need(not any(z[k] for k in ['source_body_obtained','original_response_bytes_saved','exact_response_headers_available']) and not s['governed_archive'],'No source capture claim');dt=datetime.fromisoformat(z['recorded_at']);need(dt.tzinfo is not None and dt.date().isoformat()=='2026-11-03','Record time')
 aa=read(D/'anchors.json');need(aa['source_content_anchors']==[],'No text anchors')
 for p in aa['prior_refs']:verify(p)
 cov=read(D/'coverage.json');need(cov['requests']==cov['HTTP503_results']==1 and all(cov[k]==0 for k in ['source_captures','fresh_extractions','visual_pages']),'Coverage');need(not cov['new_source_content_reviewed'] and not cov['absence_of_remedial_action_inferred'],'No inference')
 original=read(D.parent/'acma-abc-editorial-review.2026-11-03/mechanism.json');need(cov['case_outcomes_preserved']==original['standard_outcomes'],'Original findings preserved')
 fs=read(D/'findings.json');need(fs['research_only'] and fs['process_only'] and fs['new_substantive_findings']==0 and not fs['release_content_verified'] and not fs['case_corrective_action_verified'],'Process-only scope');need(len(fs['rows'])==1 and fs['rows'][0]['id']=='ACMAR-F1' and fs['rows'][0]['anchor_ids']==[],'Outcome')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);pd=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in pd.items() if k!='rows'},'Authority/holds');need(len(dec['rows'])==1 and dec['rows'][0]['finding_id']=='ACMAR-F1' and dec['rows'][0]['status']=='accepted_bounded_research','Decision')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(g['status']=='not_satisfied_by_this_draft' for g in gates),'Gates')
 sl=read(D/'search-log.json');need(sl['queries']==[] and sl['request']['url']==s['target'] and sl['request']['result']=='HTTP503 Service Unavailable','Search log');need(not any(sl[k] for k in ['HTTP403_or_robots_denial_reported','stopped_report_or_index_retried','release_retried_after_failure','alternate_route_or_bypass','outreach_upload_publication','pending_or_uncertain_actions']),'Source restrictions')
 n=read(D/'next-step.json');need(n['bounded_check_complete'] and n['holds_unchanged'] and not n['application_authorized'] and not n['user_decision_required_now'],'Next scope')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link==s['target'],'Failed target citation')
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Local link');links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet files')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'predecessor_receipt_reproduced':True,'independent_previously_unrequested_target_checked':True,'HTTP503_recorded':1,'source_bytes_extractions_or_visual_checks':0,'accepted_process_only_outcomes':1,'new_substantive_findings':0,'case_impartiality_no_breach_preserved':True,'stopped_report_index_or_failed_release_retried':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Recorded tool failure consistency, not source-content verification. No raw HTTP response or headers saved.','Scoped inventory, not full workspace/live database audit.','Release content and actual remedy unresolved; no absence inference.','Delegated process-only acceptance, not individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
