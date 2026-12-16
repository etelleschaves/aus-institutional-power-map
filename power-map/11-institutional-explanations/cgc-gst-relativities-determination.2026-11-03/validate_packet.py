"""Offline provenance, numeric, date and protected-state checks."""
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime,date,timedelta
import json,hashlib,re,subprocess,importlib.util,sys
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];M=R/'power-map';P=D.parent/'tpb-pwc-statutory-framework.2026-11-03';H=M/'handover-overnight-v40.2026-11-03';T=Path('/tmp/maw-cgc-20261103')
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
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==2042,'Inventory')
 for x in base:
  assert (R/x['path']).is_relative_to(R);verify(x)
 hv=read(H/'verification.json');need(hv['ok'] and hv['protected_files_checked']==2039,'Handover receipt')
 for x in hv['output_files']:verify(x)
 links=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(M/'Project_handover_overnight_v40.2026-11-03.md').read_text()):
  if '://' not in t:
   p=(M/t).resolve();need(p.is_file(),'Handover link');links.append(str(p.relative_to(R)))
 need(links==hv['local_link_targets'] and len(links)==286,'Handover links')
 spec=importlib.util.spec_from_file_location('prev',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior==read(P/'verification.json') and prior['ok'],'TPB/Census receipts')
 src=read(D/'sources.json');assert src['retrieval_log']['path']==str(T/'retrieval-log.json');verify(src['retrieval_log']);logs=read(T/'retrieval-log.json');need(len(logs)==len(src['sources'])==7,'Source count');texts={}
 for s,l in zip(src['sources'],logs):
  need(s['retrieval']==l and s['url']==l['url'] and not s['governed_archive'],'Provenance')
  need(s['url'].startswith(('https://www.cgc.gov.au/','https://www.legislation.gov.au/')),'Primary domains')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo and b.tzinfo and a<=b and a.date().isoformat()=='2026-11-03','Time')
  if l['status']==200:
   need(s['id'] in ['determination','explanation','details'] and l['final_url']==l['url'],'Capture scope')
   for k in ['source','normalized_text']:
    assert Path(s[k]['path']).parent==T;verify(s[k])
   p=Path(s['source']['path']);need(sha(p)==l['sha256'] and p.stat().st_size==l['bytes'],'Raw capture')
   if p.suffix=='.pdf':q=subprocess.check_output(['pdftotext','-layout',str(p),'-']).decode()
   else:
    e=Extract();e.feed(p.read_text());q=re.sub(r'\s+',' ',' '.join(e.parts)).strip()
   need(q==Path(s['normalized_text']['path']).read_text(),'Fresh extraction');texts[s['id']]=q
  else:need(l['status']=='failed; no retry' and 'timed out' in l['error'] and 'source' not in s and 'reference-only' in s['evidence_status'],'Timeout limit')
 aa=read(D/'anchors.json');need(len(aa['pages'])==6 and len(aa['ranges'])==2 and len(aa['reference_only_locators'])==5 and len(aa['visual_review'])==4,'Anchor scope');pages={id:s.split('\f') for id,s in texts.items() if id!='details'};qs={}
 need(len(pages['determination'])==7 and len(pages['explanation'])==5,'PDF page counts')
 for a in aa['pages']:
  q=pages[a['source_id']][a['physical_page_1based']-1];need(hashlib.sha256(q.encode()).hexdigest()==a['sha256'],'PDF anchor');qs[a['id']]=re.sub(r'\s+',' ',q)
 for a in aa['ranges']:
  s=texts[a['source_id']];i=s.find(a['start_marker']);j=s.find(a['end_marker'],i+len(a['start_marker']));q=s[i:j];need(i==a['start'] and j==a['end_exclusive'] and hashlib.sha256(q.encode()).hexdigest()==a['sha256'],'HTML anchor');qs[a['id']]=q
 for v in aa['visual_review']:
  assert Path(v['image']['path']).parent==T;verify(v['image'])
 for id,vs in {'determination-p1':['Dated 18 June 2025','F2025L00709','20/06/2025'],'determination-p5':['The day after this instrument is registered.'],'determination-p6':['subsection 8(1)','2025-26 payment year'],'explanation-p2':['27 March 2025','28 February 2025','has accepted the recommendations'],'metadata-dates':['Registered 20 June 2025 Effective 20 June 2025'],'metadata-tabling':['House of Representatives','Senate','22 July 2025']}.items():
  for v in vs:need(v in qs[id],'Source substance '+id+' '+v)
 comp=read(D/'comparison.json');parsed=re.findall(r'^\s*([1-8])\s+(.+?)\s+(\d\.\d{5})\s*$',pages['determination'][5],re.M);need(len(parsed)==len(comp['rows'])==8,'Eight factors')
 for r,(n,state,value) in zip(comp['rows'],parsed):need(r['state']==state and r['determined']==value and r['recommended']==value and r['match'],'Factor '+state)
 need(comp['all_eight_match'] and comp['sum_of_relativities_not_interpreted_as_total'] and 'Manual transcription' in comp['recommendation_transcription'],'Comparison scope')
 proc=read(D/'process.json');need((date.fromisoformat(proc['registration_date'])+timedelta(days=1)).isoformat()==proc['derived_commencement_date']=='2025-06-21' and proc['metadata_effective_date']=='2025-06-20','Date conflict')
 need(not any(proc[k] for k in ['actual_payments_verified','outcomes_verified','consultation_compliance_verified','signature_authentication','canonical_application']),'Non-inference')
 fs=read(D/'findings.json');ids=[f['id'] for f in fs['rows']];need(fs['research_only'] and ids==['CGC'+str(i) for i in range(1,6)],'Findings');aids=set(qs)|{x['id'] for x in aa['reference_only_locators']}
 for f in fs['rows']:need(f['qualification'] and set(f['anchor_ids'])<=aids,'Finding references')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority/holds');need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decisions')
 gates=read(M/'13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 sl=read(D/'search-log.json');need(len(sl['queries'])==5 and sl['capture_attempts']==logs and sl['successful_captures']==3 and sl['failed_captures']==4 and sl['new_access_denials']==sl['stopped_source_requests']==0,'Search coverage');need(not any(sl[k] for k in ['excluded_RSL_report_accessed','outreach_upload_publication','bypass_attempted','pending_or_uncertain_actions']),'Restrictions')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'],'Next boundary');pl=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in {s['url'] for s in src['sources']},'Citation')
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Packet link');pl.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==11,'Packet count')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':2042,'handover40_links_checked':len(links),'both_TPB_and_four_Census_receipts_reproduced':prior==read(P/'verification.json'),'new_official_captures':3,'fresh_extractions_reproduced':3,'PDF_page_anchors':6,'HTML_ranges':2,'reference_only_locators':5,'PDF_visual_pages':4,'factor_matches':8,'accepted_bounded_findings':5,'failed_captures':4,'new_access_denials':0,'stopped_source_requests':0,'excluded_RSL_artifact_accessed':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(pl),'limits':['Scoped inventory, not whole workspace/live database audit.','CGC recommendation numbers are manual reader transcription; original CGC source bytes unavailable offline.','Original scanned terms pages1–3 unreviewed; four CGC capture timeouts stopped.','Commencement field conflict retained; no complete enabling-law or consultation-compliance audit.','No actual payment, full methodology adoption or service outcome established.','Temporary captures not governed archives; assistant delegated acceptance, not individual user/independent review.'],'packet_files':outputs}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
