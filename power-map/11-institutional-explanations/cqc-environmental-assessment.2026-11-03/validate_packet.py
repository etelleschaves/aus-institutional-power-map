# coding: utf-8
from pathlib import Path
from datetime import datetime
import json,hashlib,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2];H=R/'power-map/handover-overnight-v27.2026-11-03';P=D.parent/'skills-act-milestone-search.2026-11-03'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1685,'Inventory')
 for x in base:verify(x)
 prior=json.loads(subprocess.check_output(['python3',str(P/'validate_packet.py')]));need(prior==read(P/'verification.json') and prior['ok'],'Predecessor receipt')
 hv=read(H/'verification.json');need(hv['ok'] and hv['protected_files_checked']==1682 and hv['local_links_checked']==216,'v27 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link')
 ss=read(D/'sources.json');verify(ss['retrieval_log']);logs=read(R/ss['retrieval_log']['path']);need(len(logs)==len(ss['sources'])==5,'Source count');need([x['id'] for x in logs]==['qld-project','minister','iesc-index','qld-report','iesc-advice'],'Source identity')
 for s,l in zip(ss['sources'],logs):
  need(s['id']==l['id'] and s['url']==l['url'] and s['retrieval']==l and 'source' not in s and not s['governed_archive'] and l['status']=='failed; no retry','Reference-only provenance')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and a.date().isoformat()=='2026-11-03','Failure time')
 need([x['id'] for x in logs if '403' in x['error']]==['qld-project','qld-report'],'Denials');need([x['id'] for x in logs if 'timed out' in x['error']]==['minister','iesc-index','iesc-advice'],'Timeouts');need(ss['visual_review']==[],'No visual review')
 aa=read(D/'anchors.json');need(len(aa['observations'])==8 and aa['local_pages']==aa['local_HTML_ranges']==[],'Reference-only anchors');ids={x['id'] for x in aa['observations']};sourceids={s['id'] for s in ss['sources']}
 for x in aa['observations']:need(x['source_id'] in sourceids and x['location'] and x['observation'],'Anchor references')
 need('2017/8007' in aa['observations'][3]['observation'] and '2016/7851' in aa['observations'][3]['observation'],'ID discrepancy')
 fs=read(D/'findings.json');fids=[x['id'] for x in fs['rows']];need(fids==['CQC-F'+str(i) for i in range(1,7)] and fs['research_only'],'Findings scope');need(all(v is False for k,v in fs.items() if k not in ['rows','research_only']),'Unverified original/outcomes')
 for f in fs['rows']:need(set(f['anchor_ids'])<=ids and bool(f['qualification']),'Qualified references')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);old=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority and holds');need([x['finding_id'] for x in dec['rows']]==fids and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decision scope')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Gates')
 m=read(D/'mechanism.json');need([x['date'] for x in m['stages']]==['2017-12-15','2021-04-28','2023-02-08'],'Qualified chronology');need('reported' in m['stages'][2]['status'] and not m['unresolved_reference']['resolved'] and m['canonical_edges_proposed']==[],'Event/identity limits')
 sl=read(D/'search-log.json');need(len(sl['queries'])==7 and sl['download_attempts']==logs and len(sl['new_denials'])==2 and len(sl['technical_failures'])==3,'Search log');need(not any(sl[k] for k in ['denied_targets_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Action scope')
 need(sl['legacy_link_failure']['target']=='https://epbcnotices.environment.gov.au/referralslist' and not sl['legacy_link_failure']['retry'],'Legacy stop')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['user_decision_required_now'],'Next scope')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in [x['url'] for x in ss['sources']],'Source citation')
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Local link');links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet count')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt files')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'predecessor_receipt_reproduced':True,'revision27_links_checked':216,'search_queries_recorded':7,'reference_only_sources':5,'source_bytes_or_fresh_extractions_verified':0,'reference_observations_checked_for_consistency':8,'visual_pages_reviewed':0,'accepted_bounded_findings':6,'new_direct_capture_403s':2,'direct_capture_timeouts':3,'legacy_link_timeout':1,'original_refusal_or_delegation_verified':False,'historical_law_or_delivery_outcomes_verified':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Scoped hashes and reference consistency, not full workspace/live database or independent source verification.','All five sources are web-reader references; direct captures failed. No raw original source bytes, fresh extraction or visual review.','Report cross-reference discrepancy preserved, no correction or identity merge.','Reported refusal is not original instrument or complete current/review history.','Historical authority, original delegation, later advice, performance and environmental outcomes unverified.','Assistant delegated acceptance, no individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
