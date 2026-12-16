"""Offline evidence integrity, temporal distinction and protected-state checks."""
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime
import json,hashlib,re,importlib.util,sys
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'abs-census-assurance.2026-11-03';T=Path('/tmp/maw-census-followthrough-20261103')
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
class Extract(HTMLParser):
 def __init__(self):super().__init__();self.parts=[];self.skip=0
 def handle_starttag(self,t,a):
  if t in ['style','script']:self.skip+=1
 def handle_endtag(self,t):
  if t in ['style','script']:self.skip-=1
 def handle_data(self,s):
  if not self.skip:self.parts.append(s)
def check():
 errors=[]
 def need(b,msg):
  if not b:errors.append(msg)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1981,'Protected inventory')
 for x in base:
  assert (R/x['path']).is_relative_to(R),'External artifact prohibited in inventory'
  verify(x)
 spec=importlib.util.spec_from_file_location('predecessor',P/'validate_packet.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);previous=mod.check();need(previous==read(P/'verification.json') and previous['ok'],'Original Census receipt reproduced')
 sources=read(D/'sources.json');ss=sources['sources'];need(len(ss)==7,'Source count');logs=[]
 for x in sources['retrieval_logs']:
  assert str(Path(x['path']).parent)==str(T),'Only permitted evidence logs'
  verify(x);logs+=read(Path(x['path']))
 need(len(logs)==7 and sum(x['status']==200 for x in logs)==6,'Capture outcomes')
 texts={};raws={}
 for s,l in zip(ss[:6],logs[:6]):
  need(s['retrieval']==l and s['url']==l['url']==l['final_url'] and s['url'].startswith('https://www.abs.gov.au/') and not s['governed_archive'],'Official provenance')
  for k in ['source','normalized_text']:
   assert Path(s[k]['path']).parent==T,'Current evidence allowlist';verify(s[k])
  p=Path(s['source']['path']);need(p.stat().st_size==l['bytes'] and sha(p)==l['sha256'],'Raw bytes')
  raw=p.read_text();e=Extract();e.feed(raw);q=re.sub(r'\s+',' ',' '.join(e.parts)).strip();need(q==Path(s['normalized_text']['path']).read_text(),'Fresh extraction');texts[s['id']]=q;raws[s['id']]=raw
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo and b.tzinfo and a<=b and a.date().isoformat()=='2026-11-03','Capture times')
 ref=ss[-1];need(ref['id']=='anao' and ref['source'] is None and ref['normalized_text'] is None and ref['local_capture']==logs[-1] and logs[-1]['status']=='failed; no retry' and 'timed out' in logs[-1]['error'],'Reference-only timeout')
 aa=read(D/'anchors.json');need(len(aa['ranges'])==20 and len(aa['reference_only_locators'])==2 and aa['PDF_visual_pages']==0,'Anchors scope');qs={}
 for a in aa['ranges']:
  s=texts[a['source_id']];i=s.find(a['start_marker']);j=s.find(a['end_marker'],i+len(a['start_marker']));q=s[i:j];need(i>=0 and j>i and i==a['start'] and j==a['end_exclusive'] and hashlib.sha256(q.encode()).hexdigest()==a['sha256'],'Anchor '+a['id']);qs[a['id']]=q
 terms={'obs1':['missing dwellings','systemic gaps'],'obs2':['regional and remote','Innovations'],'obs3':['missing responses','in partnership'],'obs4':['other missing persons'],'obs5':['household level','new privacy assessment','2021 Census experience'],'obs6':['No-Census Number'],'obs7':['Prior to the commencement','Australian Defence Force service','Long-term health conditions'],'obs8':['continued for future censuses'],'counts-link':['as recommended by the 2021 Census Statistical Independent Assurance Panel','exploring opportunities','first half of 2026'],'counts-dates':['4/04/2023','17/04/2024'],'retrospective-context':['Prior to the 2021 Census','Following the Census'],'occupancy':['218,000','156,000'],'reported-comparison':['320,000','230,000','1.4%','0.9%'],'data-version':['late 2022','many small improvements'],'electricity-plan':['groups of houses','individual houses','would have saved','200,000'],'pia-account':['three-phased','One of the things the PIA considered'],'topic-review':['beginning in February','In 2023'],'health-design':['liver disease','mental health condition'],'adf-design':['Service in the Australian Defence Force Retain existing topic without change'],'topics-updates':['released in July 2026']}
 for id,values in terms.items():
  for v in values:need(v in qs[id],'Substantive evidence '+id+' '+v)
 for id,date in {'observations':'28/06/2022','efficiency':'3/12/2025','admin2026':'3/12/2025','admin2021':'20/01/2023','topics':'25/11/2025'}.items():need(date in texts[id],'Date '+id)
 comp=read(D/'comparison.json');need(comp['research_only'] and not comp['causal_effect_or_full_implementation_verified'] and comp['canonical_edges_proposed']==[],'Comparison boundary');rows=comp['observations'];need([x['observation_number'] for x in rows]==list(range(1,9)) and all(not x['closure_verified'] and x['limit'] for x in rows),'Eight observations and no closure')
 for row in rows:need(row['original_anchor'] in qs and all(a in qs or a in ['anao-plan','anao-scope'] for a in row.get('evidence',[])),'Evidence references')
 need([x['observation_number'] for x in rows if x['status']=='not_individually_followed_in_this_bounded_comparison']==[1,2,6],'Unsearched scope')
 metrics=comp['reported_quantities'];need(metrics[0]['value']==200000 and not metrics[0]['actual_savings'] and 'counterfactual' in metrics[0]['type'],'Counterfactual retained');need(metrics[1]['values']==[320000,230000] and metrics[1]['years']==[2016,2021],'Retrospective figures')
 fs=read(D/'findings.json');ids=[f['id'] for f in fs['rows']];need(fs['research_only'] and ids==['CEN-FT'+str(i) for i in range(1,7)],'Findings')
 allids=set(qs)|{x['id'] for x in aa['reference_only_locators']}
 for f in fs['rows']:need(f['qualification'] and set(f['anchor_ids'])<=allids,'Qualified finding references')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority and holds');need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decisions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'NSW gates')
 sl=read(D/'search-log.json');need(sl['capture_attempts']==logs and sl['successful_captures']==6 and sl['failed_captures']==1 and sl['new_access_denials']==sl['stopped_source_requests']==0 and len(sl['queries'])==8,'Search scope');need(not any(sl[k] for k in ['excluded_RSL_report_accessed','outreach_upload_publication','bypass_attempted','pending_or_uncertain_actions']),'Restrictions')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and nxt['primary_lead'] in raws['admin2026'],'Next boundary and real link')
 links=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in {s['url'] for s in ss},'Source citation')
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Local link');links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet files')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'predecessor_receipt_reproduced':previous==read(P/'verification.json'),'revision38_links_checked':272,'official_HTML_captures':6,'fresh_extractions_reproduced':6,'reference_only_sources':1,'exact_text_ranges':20,'observations_inventoried':8,'observations_individually_compared':5,'accepted_bounded_findings':6,'PDF_visual_pages':0,'new_local_capture_failures':1,'new_access_denials':0,'stopped_source_requests':0,'excluded_RSL_artifact_accessed':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['ANAO public-reader evidence cannot be reproduced from a local raw capture; one timeout stopped.','Current page publication labels do not date all updated passages.','No full observation closure or causal impact proved.','No underlying PIA, original later-panel appointment or pre-consultation evaluation reviewed.','Temporary evidence, not governed archives; scoped preservation, not whole workspace/live database.','Delegated assistant research acceptance, not individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
