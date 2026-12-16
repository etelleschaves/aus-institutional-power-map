"""Offline provenance, temporal assertions and scoped preservation checks."""
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime,date,timedelta
import json,hashlib,re,subprocess,importlib.util,sys
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'cgc-gst-relativities-determination.2026-11-03';T=Path('/tmp/maw-cgc-statute-20261103')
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
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==2054,'Inventory')
 for x in base:
  assert (R/x['path']).is_relative_to(R);verify(x)
 spec=importlib.util.spec_from_file_location('prev_cgc',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior==read(P/'verification.json') and prior['ok'],'Prior CGC/TPB/Census receipts')
 src=read(D/'sources.json');verify(src['retrieval_log']);logs=read(T/'retrieval-log.json');need(len(logs)==len(src['sources'])==4,'Source count');texts={}
 for s,l in zip(src['sources'],logs):
  need(s['retrieval']==l and s['url']==l['url']==l['final_url'] and l['status']==200 and not s['governed_archive'],'Provenance')
  need(s['url'].startswith('https://www.legislation.gov.au/'),'Official source')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo and b.tzinfo and a<=b and a.date().isoformat()=='2026-11-03','Capture time')
  for k in ['source','normalized_text']:
   assert Path(s[k]['path']).parent==T;verify(s[k])
  p=Path(s['source']['path']);need(sha(p)==l['sha256'] and p.stat().st_size==l['bytes'],'Raw capture')
  if p.suffix=='.pdf':q=subprocess.check_output(['pdftotext','-layout',str(p),'-']).decode()
  else:
   e=Extract();e.feed(p.read_text());q=re.sub(r'\s+',' ',' '.join(e.parts)).strip()
  need(q==Path(s['normalized_text']['path']).read_text(),'Fresh extraction');texts[s['id']]=q
 aa=read(D/'anchors.json');need(len(aa['pages'])==28 and len(aa['ranges'])==2 and len(aa['visual_review'])==4,'Anchor counts');qs={}
 for k,n in [('cgc',29),('ffr',41)]:need(len(texts[k].split('\f'))==n+1,'PDF pages')
 for a in aa['pages']:
  q=texts[a['source_id']].split('\f')[a['physical_page_1based']-1];need(hashlib.sha256(q.encode()).hexdigest()==a['sha256'],'PDF anchor');qs[a['id']]=re.sub(r'\s+',' ',q)
 for a in aa['ranges']:
  s=texts[a['source_id']];i=s.index(a['start_marker']);j=s.index(a['end_marker'],i);q=s[i:j];need((i,j)==(a['start'],a['end_exclusive']) and hashlib.sha256(q.encode()).hexdigest()==a['sha256'],'Metadata anchor');qs[a['id']]=q
 for v in aa['visual_review']:
  assert Path(v['image']['path']).parent==T;verify(v['image'])
 verify(aa['inherited_evidence']['receipt']);aids=set(qs)|{'inherited:'+s for s in aa['inherited_evidence']['anchors']}
 checks={'cgc-edition-scope':['C2021C00039 C15 18 December 2020','30 Nov 2018 - 17 Dec 2020'],'ffr-edition-scope':['C2024C00843 C14 11 December 2024'],'cgc-p14':['first 5 payment years','section 16, 16A or 16AA'],'cgc-p15':['2025-26 1/6 5/6'],'cgc-p20':['The Minister may','Before a proposed law'],'ffr-p9':['State includes the Australian Capital Territory and the Northern Territory.'],'ffr-p14':['must consult each of the States','greater than or equal to 0.75','section 42 (disallowance)','before 31 August'],'ffr-p12':['consult with each of the States','have regard to any report'],'ffr-p30':['may make advances','must deduct','must add'],'ffr-p31':['determines in writing','not a legislative instrument'],'ffr-p33':['Consolidated Revenue Fund','under section 17 or 19','directions of the Minister']}
 for k,vs in checks.items():
  for v in vs:need(v in qs[k],'Substance '+k+' '+v)
 editions=src['editions'];need([(e['compilation'],e['compiled']) for e in editions]==[('C2021C00039','2020-12-18'),('C2024C00843','2024-12-11')],'Edition scope')
 proc=read(D/'process.json');need((date.fromisoformat(proc['registered'])+timedelta(days=1)).isoformat()==proc['derived_commencement']=='2025-06-21' and proc['metadata_effective']=='2025-06-20' and proc['date_conflict_unresolved'],'Date discrepancy')
 need(proc['population_determination_deadline_exclusive']=='2026-08-31' and proc['CGC_transition_weights']['previous']=='1/6' and proc['CGC_transition_weights']['new']=='5/6','Temporal distinctions')
 need(not any(proc[k] for k in ['original_consultation_verified','actual_delegation_verified','actual_payment_verified','outcomes_verified','canonical_application']),'Non-inference')
 fs=read(D/'findings.json');ids=[f['id'] for f in fs['rows']];need(fs['research_only'] and ids==['CGCS'+str(i) for i in range(1,7)],'Findings')
 for f in fs['rows']:need(f['qualification'] and set(f['anchor_ids'])<=aids,'Finding references')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority/holds');need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decisions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Gates')
 sl=read(D/'search-log.json');need(sl['capture_attempts']==logs and len(sl['reader_failures'])==5 and sl['successful_captures']==4 and sl['failed_captures']==sl['new_access_denials']==sl['stopped_source_requests']==0,'Search scope')
 need(not any(sl[k] for k in ['excluded_RSL_artifact_accessed','outreach_upload_publication','bypass_attempted','pending_or_uncertain_actions']),'Restrictions')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'],'Next boundary');pl=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in {s['url'] for s in src['sources']},'Citation')
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Packet link');pl.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet count')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':2054,'prior_CGC_TPB_Census_receipts_reproduced':prior==read(P/'verification.json'),'handover40_links_checked':prior['handover40_links_checked'],'new_official_captures':4,'fresh_extractions_reproduced':4,'PDF_page_anchors':28,'HTML_ranges':2,'PDF_visual_pages':4,'accepted_bounded_findings':6,'reader_route_errors':5,'failed_captures':0,'new_access_denials':0,'stopped_source_requests':0,'excluded_RSL_artifact_accessed':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(pl),'limits':['Scoped preservation inventory, not whole workspace/live database.','Two historical enabling Acts; not a complete external modifications/administrative-arrangements or Legislation Act audit.','20/21June discrepancy retained. Original consultation, referral scans, payment inputs/directions, delegation and outcomes remain unverified.','Prior CGC reference-only source limits and stopped captures unchanged.','Temporary captures, not governed archives; assistant delegated research acceptance, not individual user/independent review.'],'packet_files':outputs}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
