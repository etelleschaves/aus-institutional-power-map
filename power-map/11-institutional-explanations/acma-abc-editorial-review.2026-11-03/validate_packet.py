# coding: utf-8
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime
import json,hashlib,re,sys
D=Path(__file__).resolve().parent;R=D.parents[2];H=R/'power-map/handover-overnight-v28.2026-11-03'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
class Extract(HTMLParser):
 def __init__(self):super().__init__();self.skip=0;self.parts=[]
 def handle_starttag(self,t,a):
  if t in ['script','style','noscript']:self.skip+=1
 def handle_endtag(self,t):
  if t in ['script','style','noscript'] and self.skip:self.skip-=1
 def handle_data(self,d):
  if not self.skip and d.strip():self.parts.append(d.strip())
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1710,'Inventory')
 for x in base:verify(x)
 hv=read(H/'verification.json');need(hv['ok'] and hv['protected_files_checked']==1707 and hv['local_links_checked']==221 and hv['both_CQC_receipts_reproduced'],'v28 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link '+p)
 ss=read(D/'sources.json');verify(ss['retrieval_log']);logs=read(R/ss['retrieval_log']['path']);need(len(logs)==len(ss['sources'])==3,'Sources')
 for s,l in zip(ss['sources'],logs):
  need(s['id']==l['id'] and s['url']==l['url'] and s['retrieval_attempt']==l and not s['governed_archive'],'Provenance')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and a.date().isoformat()=='2026-11-03','Capture dates')
  if s['id']=='abc-response':
   for k in ['source','extracted_text','extraction_script']:verify(s[k])
   need(l['error']=="No module named 'bs4'" and l['path']==s['source']['path'],'Parser outcome preserved')
   h=Extract();h.feed((R/s['source']['path']).read_text());fresh='\n'.join(h.parts)+'\n';need(fresh==(R/s['extracted_text']['path']).read_text(),'Fresh extraction')
   need('21 Dec 2022' in fresh and 'three findings' in fresh,'Statement date and scope')
  else:need('timed out' in l['error'] and 'source' not in s,'Timeout reference-only')
 need(ss['visual_review']==[],'No visual claim')
 aa=read(D/'anchors.json');need(len(aa['observations'])==5 and len(aa['local_ranges'])==1,'Anchors');ids={a['id'] for a in aa['observations']}
 for a in aa['local_ranges']:
  start=fresh.index(a['start_marker']);end=fresh.index(a['end_marker_exclusive'],start);need(start==a['start'] and end==a['end'] and hashlib.sha256(fresh[start:end].encode()).hexdigest()==a['sha256'],'Exact ABC range')
 fs=read(D/'findings.json');fids=[f['id'] for f in fs['rows']];need(fids==['ACMA-F'+str(i) for i in range(1,6)] and fs['research_only'] and not fs['historical_statutory_framework_verified'] and not fs['remedy_or_implementation_verified'],'Findings scope')
 for f in fs['rows']:need(set(f['anchor_ids'])<=ids and bool(f['qualification']),'Qualified support')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);prior=read(D.parent/'cqc-statutory-framework.2026-11-03/decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in prior.items() if k!='rows'},'Authority/holds');need([d['finding_id'] for d in dec['rows']]==fids and all(d['status']=='accepted_bounded_research' for d in dec['rows']),'Decisions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(g['status']=='not_satisfied_by_this_draft' for g in gates),'Gates')
 m=read(D/'mechanism.json');need(m['standard_outcomes']=={'breach':['2.2','5.1'],'no_breach':['2.1','4.1','4.5','5.2','5.3','5.8']} and m['canonical_edges_proposed']==[] and not m['causation_or_sanction_inferred'],'Mechanism')
 sl=read(D/'search-log.json');need(sl['download_attempts']==logs and sl['network_timeouts']==['report','index'] and sl['new_access_denials']==[],'Search outcomes');need(not any(sl[k] for k in ['denied_targets_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Action scope')
 n=read(D/'next-step.json');need(n['bounded_check_complete'] and n['holds_unchanged'] and not n['application_authorized'] and not n['user_decision_required_now'],'Next scope')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in [s['url'] for s in ss['sources']],'Citation')
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Local link');links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet count')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'revision28_links_checked':221,'prior_CQC_receipts':'v28 recorded reproduction verified by pinned receipt; no redundant rerun here','temporary_HTML_captures_verified':1,'fresh_extractions_verified':1,'exact_text_ranges_verified':1,'reference_only_sources':2,'reference_observations_checked_for_consistency':5,'visual_pages_reviewed':0,'accepted_bounded_findings':5,'network_timeouts':2,'local_parser_failures_repaired_without_recapture':1,'new_denials':0,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Scoped files/links, not full workspace/live database audit.','Report/index reference-only; no saved PDF, fresh PDF extraction or visual review.','Temporary ABC HTML is current capture, not historical snapshot or governed archive.','No historical statutory verification, remedy or implementation finding.','Assistant delegated acceptance, not individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
