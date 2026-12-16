"""Read-only offline evidence, temporal, inheritance and integrity checks."""
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime,date
import hashlib,json,re,subprocess,importlib.util,sys
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'tpb-pwc-conflict-order.2026-11-03';T=Path('/tmp/maw-tpb-statute-20261103')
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
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==2028,'Inventory')
 for x in base:
  assert (R/x['path']).is_relative_to(R);verify(x)
 spec=importlib.util.spec_from_file_location('prev',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);pr=m.check();need(pr==read(P/'verification.json') and pr['ok'],'Previous receipt reproduced')
 src=read(D/'sources.json');assert src['retrieval_log']['path']==str(T/'retrieval-log.json');verify(src['retrieval_log']);logs=read(T/'retrieval-log.json');need(len(logs)==len(src['sources'])==2,'Sources');texts={}
 for s,l in zip(src['sources'],logs):
  need(s['retrieval']==l and l['status']==200 and s['url']==l['url']==l['final_url'] and s['url'].startswith('https://www.legislation.gov.au/') and not s['governed_archive'],'Official source')
  for k in ['source','normalized_text']:
   assert Path(s[k]['path']).parent==T;verify(s[k])
  p=Path(s['source']['path']);need(sha(p)==l['sha256'] and p.stat().st_size==l['bytes'],'Source bytes')
  if s['id']=='tasa':q=subprocess.check_output(['pdftotext','-layout',str(p),'-']).decode()
  else:
   e=Extract();e.feed(p.read_text());q=re.sub(r'\s+',' ',' '.join(e.parts)).strip()
  need(q==Path(s['normalized_text']['path']).read_text(),'Fresh extraction '+s['id']);texts[s['id']]=q
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo and b.tzinfo and a<=b and a.date().isoformat()=='2026-11-03','Capture times')
 ed=src['edition'];need(ed['identifier']=='C2022C00054' and ed['compilation_number']==18,'Edition identity')
 for dt in ed['case_dates']:need(date.fromisoformat(ed['register_effective_start'])<=date.fromisoformat(dt)<=date.fromisoformat(ed['register_effective_end']),'Temporal applicability')
 need('01 January 2022 - 14 September 2023' in texts['edition'],'Register period')
 ps=texts['tasa'].split('\f');need(len(ps)==94 and not ps[-1].strip(),'93 pages');aa=read(D/'anchors.json');need(len(aa['pages'])==27 and len(aa['visual_review'])==3,'Anchor scope')
 for a in aa['pages']:
  n=a['physical_page_1based'];need(hashlib.sha256(ps[n-1].encode()).hexdigest()==a['sha256'] and a['id']==f'tasa-p{n}','PDF anchor')
 a=aa['metadata_range'];s=texts['edition'];i=s.find(a['start_marker']);j=s.find(a['end_marker'],i+len(a['start_marker']));need(i==a['start'] and j==a['end_exclusive'] and hashlib.sha256(s[i:j].encode()).hexdigest()==a['sha256'],'Metadata anchor')
 for v in aa['visual_review']:
  assert Path(v['image']['path']).parent==T;verify(v['image'])
 terms={1:['Compilation No. 18','1 January 2022','7 February 2022'],25:['30-10','conflicts of interest'],26:['(14)','Subdivision 60-E'],27:['30-20','not limited to','notify you in writing'],58:['within 2 weeks','date of the notice','at least 14 days'],61:['within 6 months'],62:['not later than 2 weeks','no further action','within 30 days'],63:['reasons for the determination'],67:['Administrative Appeals','(f)','30-20'],69:['by writing','3 members or more','all members','directions of the Board'],76:['time the Board posts it']}
 for n,vs in terms.items():
  q=re.sub(r'\s+',' ',ps[n-1])
  for v in vs:need(v in q,'Substantive anchor '+str(n)+' '+v)
 fs=read(D/'findings.json');ids=[f['id'] for f in fs['rows']];need(fs['research_only'] and ids==['TASA'+str(i) for i in range(1,6)],'Findings');aids={a['id'] for a in aa['pages']}|{aa['metadata_range']['id']}
 for f in fs['rows']:need(f['qualification'] and set(f['anchor_ids'])<=aids,'Finding references')
 fr=read(D/'framework.json');need(len(fr['provisions'])==8 and not any(fr[k] for k in ['actual_delegation_verified','procedural_compliance_verified','compliance_or_impact_verified','case_validity_adjudicated']),'Non-inference limits')
 for row in fr['provisions']:need(set(row['anchors'])<=aids,'Framework references')
 case=fr['inherited_case'];oldprocess=read(P/'process.json');need(case['decision_date']=='2022-11-16' and case['order_date']=='2022-11-25','Case dates retained');need(case['training_date_discrepancy']==['3 November 2023 (TPB update)','30 November 2023 (PwC report)'] and case['registration_number_discrepancy']==['1622600 (report summary)','16226000 (register/reproduced order)'],'Inherited discrepancies')
 need(not oldprocess['compliance_established'] and not oldprocess['impact_established'],'Prior limits')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority/holds');need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Research decisions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 sl=read(D/'search-log.json');need(len(sl['queries'])==6 and len(sl['technical_reader_failures'])==4 and sl['capture_attempts']==logs and sl['successful_captures']==2 and sl['failed_local_captures']==sl['new_access_denials']==sl['stopped_TPB_requests']==0,'Search scope');need(not any(sl[k] for k in ['excluded_RSL_report_accessed','outreach_upload_publication','bypass_attempted','pending_or_uncertain_actions']),'Restrictions')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'],'Next boundary')
 links=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in {s['url'] for s in src['sources']},'Citation URL')
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Local link');links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet size')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':2028,'predecessor_receipt_reproduced':pr==read(P/'verification.json'),'handover39_links_checked':pr['handover39_links_checked'],'new_official_captures':2,'fresh_extractions_reproduced':2,'PDF_page_anchors':27,'metadata_ranges':1,'PDF_visual_pages':3,'accepted_bounded_findings':5,'failed_local_captures':0,'technical_reader_failures_recorded':4,'new_access_denials':0,'stopped_TPB_requests':0,'excluded_RSL_artifact_accessed':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'limits':['Scoped inventory, not whole workspace/live database audit.','Selected historical provisions only; no exhaustive transitional, regulation or case-validity audit.','No actual delegation, procedural compliance or outcomes verified.','Inherited TPB reference-only sources and discrepancies remain.','Current temporary captures are not governed archives; three selected visual pages only.','Assistant delegated acceptance, not individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
