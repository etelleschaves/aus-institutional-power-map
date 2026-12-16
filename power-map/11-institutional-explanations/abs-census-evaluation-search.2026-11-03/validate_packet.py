"""Offline checks of the bounded search evidence and protected project inventory."""
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime
import json,hashlib,re,importlib.util,sys
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'abs-census-electricity-privacy.2026-11-03';T=Path('/tmp/maw-census-evaluation-search-20261103')
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
class Extract(HTMLParser):
 def __init__(self):super().__init__();self.parts=[];self.skip=0
 def handle_starttag(self,t,a):
  if t in ['script','style']:self.skip+=1
 def handle_endtag(self,t):
  if t in ['script','style']:self.skip-=1
 def handle_data(self,s):
  if not self.skip:self.parts.append(s)
def check():
 errors=[]
 def need(b,msg):
  if not b:errors.append(msg)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==2003,'Inventory')
 for x in base:
  assert (R/x['path']).is_relative_to(R),'External artifacts prohibited in inventory';verify(x)
 spec=importlib.util.spec_from_file_location('prev',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior==read(P/'verification.json') and prior['ok'],'Predecessor receipt reproduced')
 src=read(D/'sources.json');assert src['retrieval_log']['path']==str(T/'retrieval-log.json');verify(src['retrieval_log']);logs=read(T/'retrieval-log.json');need(len(logs)==len(src['sources'])==3 and all(l['status']==200 for l in logs),'Capture scope');texts={}
 for s,l in zip(src['sources'],logs):
  need(s['retrieval']==l and s['url']==l['url']==l['final_url'] and s['url'].startswith('https://www.abs.gov.au/') and not s['governed_archive'],'Official provenance')
  for k in ['source','normalized_text']:
   assert Path(s[k]['path']).parent==T,'Current permitted evidence';verify(s[k])
  p=Path(s['source']['path']);need(sha(p)==l['sha256'] and p.stat().st_size==l['bytes'],'Raw bytes');e=Extract();e.feed(p.read_text());q=re.sub(r'\s+',' ',' '.join(e.parts)).strip();need(q==Path(s['normalized_text']['path']).read_text(),'Fresh extraction');texts[s['id']]=q
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo and b.tzinfo and a<=b and a.date().isoformat()=='2026-11-03','Capture times')
 aa=read(D/'anchors.json');need(len(aa['ranges'])==6 and aa['PDF_visual_pages']==0,'Anchor scope');qs={}
 for a in aa['ranges']:
  s=texts[a['source_id']];i=s.find(a['start_marker']);j=s.find(a['end_marker'],i+len(a['start_marker']));q=s[i:j];need(i>=0 and j>i and i==a['start'] and j==a['end_exclusive'] and hashlib.sha256(q.encode()).hexdigest()==a['sha256'],'Anchor '+a['id']);qs[a['id']]=q
 terms={'release-account':['will implement','already begun implementing','since February 2024'],'test-scope':['August 2025','will undertake'],'test-admin':['being tested across three key areas','Supporting enumeration'],'register-scope':['approved projects','project status (open or closed)'],'register-version':['point‑in‑time','may change'],'cadv':['plans to use','2026 Census','Australian Bureau of Statistics OPEN PLIDA']}
 for id,values in terms.items():
  for v in values:need(v in qs[id],'Substantive anchor '+id+' '+v)
 for id,date in {'release':'26/09/2025','test-notice':'23/06/2025','register':'13/12/2021'}.items():need(date in texts[id],'Date '+id)
 need('2026 Projects' in texts['register'],'Current register dates distinguished')
 fs=read(D/'findings.json');ids=[f['id'] for f in fs['rows']];need(fs['research_only'] and ids==['CEN-ES'+str(i) for i in range(1,5)],'Finding scope')
 for f in fs['rows']:need(f['qualification'] and set(f['anchor_ids'])<=set(qs),'Finding references')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority/holds');need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decisions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 sl=read(D/'search-log.json');need(len(sl['queries'])==11 and sl['capture_attempts']==logs and sl['successful_captures']==3 and sl['failed_captures']==sl['new_access_denials']==sl['stopped_source_requests']==0,'Search coverage');need(not any(sl[k] for k in ['excluded_RSL_report_accessed','outreach_upload_publication','bypass_attempted','pending_or_uncertain_actions']),'Restrictions')
 out=read(D/'outcome.json');need(not any(out[k] for k in ['separate_evaluation_attachment_located','electricity_specific_2026_actual_use_established','provider_specific_approval_established','impact_established','causality_established','nonexistence_or_noncompletion_claimed']) and out['phase2_recommendation6_status']=='Agreed in principle' and out['canonical_edges_proposed']==[],'Non-inference boundaries')
 pr=read(P/'process.json');need(next(x for x in pr['recommendation_responses'] if x['phase']==2 and x['number']==6)['status']==out['phase2_recommendation6_status'],'Inherited in-principle limitation')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and 'Stopped pending' in nxt['research_chain_status'],'Stop boundary')
 links=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in {s['url'] for s in src['sources']},'Source citation')
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Local link');links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet count')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':2003,'predecessor_receipt_reproduced':prior==read(P/'verification.json'),'revision38_links_checked':272,'new_official_HTML_captures':3,'fresh_extractions_reproduced':3,'exact_text_ranges':6,'queries_recorded':11,'accepted_bounded_findings':4,'PDF_visual_pages':0,'new_access_denials_or_capture_failures':0,'stopped_source_requests':0,'excluded_RSL_artifact_accessed':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Bounded incomplete search; no evidence of nonexistence or non-completion.','Generic reported implementation and approved-project status do not establish electricity-specific approval/use/impact.','Current register row update/approval date unknown; 2021 page header is not that date.','All Projects download and separate evaluation attachment not inspected.','Current temporary evidence, not governed archives; scoped preservation, not whole workspace/live database.','Assistant delegated findings, not individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
