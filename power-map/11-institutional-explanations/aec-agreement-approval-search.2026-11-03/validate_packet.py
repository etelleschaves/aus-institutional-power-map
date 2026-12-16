"""Offline process and scoped preservation checks; no substantive approval validation."""
from pathlib import Path
import json,hashlib,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'aec-enterprise-agreement-undertaking.2026-11-03'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1896,'Inventory')
 for x in base:verify(x)
 prior=json.loads(subprocess.check_output([sys.executable,str(P/'validate_packet.py')]));need(prior['ok'] and prior==read(P/'verification.json') and prior['revision35_links_checked']==255,'Predecessor receipt reproduced')
 ss=read(D/'sources.json');need(ss['sources']==[] and ss['source_bytes_saved'] is False and ss['original_approval_or_undertaking_acceptance_verified'] is False and ss['source_hashes_extractions_or_visual_pages_verified']==0,'No new primary verification')
 leads=ss['discovery_only'];need(len(leads)==2 and leads[0]['candidate_identifiers']=={'agreement':'Australian Electoral Commission Enterprise Agreement 2024-2027','agreement_id':'AE524191','print_reference':'PR773426','matter':'AG2024/1001'},'Discovery identifiers')
 need(leads[0]['displayed_dates']==['22 April 2024','28 February 2027'] and leads[1]['secondary_reported_date']=='15 April 2024' and leads[1]['candidate_citation']=='[2024] FWCA 1314' and all(x['limit'] for x in leads),'Qualified leads')
 sl=read(D/'search-log.json');verify(sl['tool_observations']);obs=read(D/'tool-observations.json')
 need(len(sl['queries'])==7 and [x['engine'] for x in sl['queries']]==['system2','system2','system1','system1','system2','system2','system2'],'Search coverage')
 a=sl['access_observations'];need(len(a)==2 and [x['url'] for x in a]==[x['url'] for x in leads] and all(x['attempts']==1 for x in a),'Targets and attempts')
 need(a[0]['reason']=='HTTP403 Forbidden' and '(403) Forbidden' in obs['list_attempt'] and a[0]['url'] in obs['list_attempt'],'403 evidence')
 txt='\n'.join(x.get('text','') for x in obs['decision_attempt']['content']);need(a[1]['url'] in txt and 'not accessible via this tool' in txt and 'no HTTP status supplied' in a[1]['reason'],'Unspecified tool failure')
 need(sl['local_download_attempts']==sl['successful_substantive_source_reads']==0,'No successful access')
 need(not any(sl[k] for k in ['denied_sources_retried','bypass_attempted','previous_FWC_wage_targets_requested','outreach_upload_publication','pending_or_uncertain_actions']),'Restrictions')
 f=read(D/'findings.json');ids=[x['id'] for x in f['rows']];need(ids==['AECAPP-S1','AECAPP-S2'] and all(v is False for k,v in f.items() if k!='rows') and all(x['qualification'] for x in f['rows']),'Process-only findings')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);old=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority and holds')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and 'no substantive legal finding' in x['scope'] for x in dec['rows']),'Decision scope')
 need(len(dec['retained_holds'])==11 and not dec['holds_released'],'Holds')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Gates')
 discrep=read(P/'mechanism.json')['discrepancies'];need(len(discrep)==1 and discrep[0]['narrative']==44 and discrep[0]['table37']==43 and not discrep[0]['resolved'],'Prior discrepancy unchanged')
 nxt=read(D/'next-step.json');need(nxt['bounded_search_complete'] and nxt['case_paused'] and nxt['holds_unchanged'] and not any(nxt[k] for k in ['requested_substantive_verification_complete','application_authorized','research_register_changes','routine_user_research_acceptance_required']),'Continuation scope')
 links=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in [x['url'] for x in leads],'Source citation')
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Local link '+t);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==9,'Packet files')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'predecessor_receipt_reproduced':prior['ok'],'revision35_links_checked_via_predecessor':255,'search_queries_recorded':7,'official_targets_attempted':2,'new_HTTP403_targets_stopped':1,'other_unspecified_tool_access_failures':1,'new_source_bytes_extractions_or_visual_pages':0,'bounded_search_findings':2,'original_approval_acceptance_commencement_verified':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Process and scoped preservation checks, not legal validation.','Search excerpts and candidate URL are discovery leads only; no original decision obtained.','Previous temporary source captures reproduced; no new source captures.','No conclusion that approval or undertaking acceptance was absent; actual individual compliance unverified.','Assistant delegated process acceptance, not individual user or independent review.','Scoped inventory, not full workspace or live database audit.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
