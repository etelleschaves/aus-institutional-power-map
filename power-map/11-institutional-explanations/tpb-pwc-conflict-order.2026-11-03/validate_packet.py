"""Offline validation; no network, canonical writes or excluded artifact access."""
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime
import hashlib,json,re,importlib.util,sys
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];M=R/'power-map';H=M/'handover-overnight-v39.2026-11-03';P=D.parent/'abs-census-evaluation-search.2026-11-03';T=Path('/tmp/maw-tpb-pwc-20261103')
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
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==2017,'Inventory')
 for x in base:
  assert (R/x['path']).is_relative_to(R);verify(x)
 hv=read(H/'verification.json');need(hv['ok'] and hv['protected_files_checked']==2014,'Handover receipt')
 for x in hv['output_files']:verify(x)
 hand=M/'Project_handover_overnight_v39.2026-11-03.md';hl=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',hand.read_text()):
  if '://' not in t:
   p=(M/t).resolve();need(p.is_file(),'Handover link '+t);hl.append(str(p.relative_to(R)))
 need(hl==hv['local_link_targets'] and len(hl)==281,'Handover links')
 spec=importlib.util.spec_from_file_location('census',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);pr=m.check();need(pr==read(P/'verification.json') and pr['ok'],'Four Census receipts')
 src=read(D/'sources.json');assert src['retrieval_log']['path']==str(T/'retrieval-log.json');verify(src['retrieval_log']);logs=read(T/'retrieval-log.json');need(len(logs)==len(src['sources'])==5,'Source count');texts={}
 for s,l in zip(src['sources'],logs):
  need(s['retrieval']==l and s['url']==l['url'] and s['web_reader_read'] and not s['governed_archive'],'Provenance')
  need(s['url'].startswith(('https://www.tpb.gov.au/','https://myprofile.tpb.gov.au/')),'Primary domain')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo and b.tzinfo and a<=b and a.date().isoformat()=='2026-11-03','Time')
  if l['status']==200:
   need(s['id']=='register' and l['final_url']==l['url'],'Captured scope')
   for k in ['source','normalized_text']:
    assert Path(s[k]['path']).parent==T;verify(s[k])
   p=Path(s['source']['path']);need(p.stat().st_size==l['bytes'] and sha(p)==l['sha256'],'Source bytes');e=Extract();e.feed(p.read_text());q=re.sub(r'\s+',' ',' '.join(e.parts)).strip();need(q==Path(s['normalized_text']['path']).read_text(),'Fresh HTML extraction');texts[s['id']]=q
  else:need(l['status']=='failed; no retry' and 'timed out' in l['error'] and 'source' not in s and 'reference-only' in s['evidence_status'],'Failure limit')
 aa=read(D/'anchors.json');need(len(aa['ranges'])==3 and len(aa['reference_only_locators'])==6 and aa['PDF_visual_pages']==0,'Anchor scope');qs={}
 for a in aa['ranges']:
  s=texts[a['source_id']];i=s.find(a['start_marker']);j=s.find(a['end_marker'],i+len(a['start_marker']));q=s[i:j];need(i>=0 and j>i and i==a['start'] and j==a['end_exclusive'] and hashlib.sha256(q.encode()).hexdigest()==a['sha256'],'Anchor '+a['id']);qs[a['id']]=q
 for id,terms in {'identity':['16226000','Tax Agent | Registered'],'finding':['16 November 2022','30-20','30-10(5)'],'requirements':['2023 and 2024','6-monthly','Head of Regulatory Affairs','Chief Strategy, Risk and Reputation Officer','compliance statement']}.items():
  for v in terms:need(v in qs[id],'Anchor substance '+v)
 need('You’re offline. This is a read only version' in texts['register'],'Register limitation')
 fs=read(D/'findings.json');ids=[f['id'] for f in fs['rows']];need(fs['research_only'] and ids==['TPB-P'+str(i) for i in range(1,5)],'Finding count');aids=set(qs)|{x['id'] for x in aa['reference_only_locators']}
 for f in fs['rows']:need(f['qualification'] and set(f['anchor_ids'])<=aids,'Finding refs')
 combined=json.dumps(fs);need(all(x in combined for x in ['30 November 2023','3 November','1622600','16226000','90 uncompleted','four tax-agent']),'Discrepancies preserved')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority and holds');need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Delegated decisions')
 gates=read(M/'13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 sl=read(D/'search-log.json');need(sl['capture_attempts']==logs and len(sl['queries'])==2 and sl['successful_captures']==1 and sl['failed_captures']==4 and sl['new_access_denials']==sl['stopped_source_requests']==0,'Search record');need(not any(sl[k] for k in ['excluded_RSL_report_accessed','outreach_upload_publication','bypass_attempted','pending_or_uncertain_actions']),'Restrictions')
 proc=read(D/'process.json');need(not any(proc[k] for k in ['application','compliance_established','impact_established']) and '16 November' in proc['order_decision'] and '25 November' in proc['order_date'],'Process boundaries')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'],'Next boundary')
 links=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in {s['url'] for s in src['sources']},'Citation')
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Packet link');links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Output count')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':2017,'handover39_links_checked':len(hl),'four_Census_receipts_reproduced':pr==read(P/'verification.json'),'official_sources_read':5,'new_HTML_captures':1,'fresh_extractions_reproduced':1,'exact_text_ranges':3,'reference_only_locators':6,'PDF_visual_pages':0,'accepted_bounded_findings':4,'failed_local_captures':4,'new_access_denials':0,'stopped_source_requests':0,'excluded_RSL_artifact_accessed':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Scoped inventory, not whole workspace or live database audit.','Four text-readable sources could not be captured locally; reference locators not byte-verified.','No PDF visual review, signed-original authentication or governed archival.','Historical statutory edition and delegation unverified; compliance and impact not established.','Assistant delegated research findings, not individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
