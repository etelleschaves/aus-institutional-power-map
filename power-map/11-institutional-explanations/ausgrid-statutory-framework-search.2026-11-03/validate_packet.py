# coding: utf-8
from pathlib import Path
import json,hashlib,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'ausgrid-partial-lease.2026-11-03'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(ok,msg):
  if not ok:errors.append(msg)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1509,'Inventory')
 for x in base:verify(x)
 prior=json.loads(subprocess.check_output(['python3',str(P/'validate_packet.py')]));need(prior['ok'] and prior==read(P/'verification.json'),'Predecessor receipt')
 ss=read(D/'sources.json');need(ss['sources']==[] and not ss['source_bytes_saved'] and all(ss[k]==0 for k in ['historical_editions_verified','substantive_provisions_verified','source_hashes_or_visual_pages_verified']),'No source verification');need(len(ss['discovery_only'])==3,'Discovery scope')
 sl=read(D/'search-log.json');need(len(sl['queries'])==4 and len(sl['access_observations'])==4 and sl['local_download_attempts']==sl['successful_substantive_source_reads']==0,'Search scope');need(len({a['url'] for a in sl['access_observations']})==4 and 'HTTP403' in sl['access_observations'][0]['reason'] and 'security verification' in sl['access_observations'][3]['reason'],'Exact stopped targets')
 need(not any(sl[k] for k in ['denied_sources_retried','security_challenge_solved','bypass_attempted','prior_report_targets_requested','outreach_upload_publication','pending_or_uncertain_actions']),'Access boundaries')
 fs=read(D/'findings.json');need([x['id'] for x in fs['rows']]==['AUSGRIDLAW-S1','AUSGRIDLAW-S2'] and all(v is False for k,v in fs.items() if k!='rows') and all(x['qualification'] for x in fs['rows']),'Only bounded search findings')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);old=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority/holds unchanged');need([r['finding_id'] for r in dec['rows']]==[f['id'] for f in fs['rows']] and all(r['status']=='accepted_bounded_research' and 'no substantive legal finding' in r['scope'] for r in dec['rows']),'Acceptance scope')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(g['status']=='not_satisfied_by_this_draft' for g in gates),'Gates');need(len(dec['retained_holds'])==11 and not dec['holds_released'],'Holds')
 nxt=read(D/'next-step.json');need(nxt['bounded_search_complete'] and nxt['case_paused'] and nxt['holds_unchanged'] and not any(nxt[k] for k in ['requested_substantive_verification_complete','application_authorized','research_register_changes','routine_user_research_acceptance_required']),'Paused incomplete scope')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' not in link:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Local link '+link);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==8,'Packet inventory')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt hashes')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'predecessor_receipt_reproduced':True,'revision19_links_checked_via_predecessor':173,'search_queries_recorded':4,'official_targets_recorded':4,'new_HTTP403_targets_stopped':1,'new_security_verification_target_stopped':1,'other_unspecified_tool_access_failures':2,'historical_editions_or_substantive_law_verified':0,'source_hashes_extractions_or_visual_pages':0,'bounded_search_findings':2,'requested_legal_verification_complete':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Process and scoped preservation validation only; not substantive legal verification.','Search snippets are discovery leads, not authoritative historical text reviewed.','No original instruments, authority exercise, control, proceeds use or performance established.','Assistant delegated acceptance of bounded search record; no independent human review.','Scoped inventory, not full workspace or live database audit.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
