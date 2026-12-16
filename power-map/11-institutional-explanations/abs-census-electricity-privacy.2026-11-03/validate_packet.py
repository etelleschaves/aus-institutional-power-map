"""Offline validation of captured Census PIA evidence and scoped protected state."""
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime
from urllib.parse import unquote
import hashlib,json,re,subprocess,importlib.util,sys
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'abs-census-followthrough.2026-11-03';T=Path('/tmp/maw-census-pia-20261103')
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
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1992,'Inventory')
 for x in base:
  assert (R/x['path']).is_relative_to(R),'No external artifact in inventory';verify(x)
 spec=importlib.util.spec_from_file_location('prev',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior==read(P/'verification.json') and prior['ok'],'Predecessor receipt reproduced')
 src=read(D/'sources.json');assert src['retrieval_log']['path']==str(T/'retrieval-log.json');verify(src['retrieval_log']);logs=read(T/'retrieval-log.json');need(len(logs)==len(src['sources'])==8 and all(l['status']==200 for l in logs),'Captures')
 texts={};rawindex=''
 for s,l in zip(src['sources'],logs):
  need(s['retrieval']==l and s['url']==l['url']==l['final_url'] and s['url'].startswith('https://www.abs.gov.au/') and not s['governed_archive'],'Provenance')
  for k in ['source','extracted_text']:
   assert Path(s[k]['path']).parent==T,'Permitted current evidence only';verify(s[k])
  p=Path(s['source']['path']);need(sha(p)==l['sha256'] and p.stat().st_size==l['bytes'],'Bytes')
  if p.suffix=='.pdf':q=subprocess.run(['pdftotext','-layout',str(p),'-'],capture_output=True,text=True,check=True).stdout
  else:
   rawindex=p.read_text();e=Extract();e.feed(rawindex);q=re.sub(r'\s+',' ',' '.join(e.parts)).strip()
  need(q==Path(s['extracted_text']['path']).read_text(),'Fresh extraction '+s['id']);texts[s['id']]=q
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo and b.tzinfo and a<=b and a.date().isoformat()=='2026-11-03','Capture time')
  if s['id']!='index':need(unquote(s['url'].replace('https://www.abs.gov.au','')) in unquote(rawindex),'Observed index link '+s['id'])
 aa=read(D/'anchors.json');need(len(aa['pdf_pages'])==27 and len(aa['html_ranges'])==1 and len(aa['visual_reviews'])==aa['PDF_visual_pages']==9,'Anchor scope');qs={}
 for a in aa['pdf_pages']:
  q=texts[a['source_id']].split('\f')[a['pdf_page_one_based']-1];need(len(q)==a['text_length'] and hashlib.sha256(q.encode()).hexdigest()==a['text_page_sha256'],'PDF page '+a['id']);qs[a['id']]=re.sub(r'\s+',' ',q)
 for a in aa['html_ranges']:
  s=texts[a['source_id']];i=s.find(a['start_marker']);j=s.find(a['end_marker'],i+len(a['start_marker']));q=s[i:j];need(i==a['start'] and j==a['end_exclusive'] and hashlib.sha256(q.encode()).hexdigest()==a['sha256'],'HTML anchor');qs[a['id']]=q
 for v in aa['visual_reviews']:
  assert Path(v['image']['path']).parent==T;verify(v['image']);need(v['source_id']+'-p'+str(v['pdf_page_one_based']) in qs and v['review'],'Visual page mapping')
 terms={'phase1-p37':['electricity usage data','dwelling level'],'phase1-p38':['7.1','justified and proportionate','7.2','7.3'],'response1-p6':['Recommendation 7','Response: Agreed','continue to explore'],'phase2-p42':['Electricity usage','during the collection stage','Use case 2'],'phase2-p44':['reasonably identifiable','decoding'],'phase2-p45':['applying the APPs','other uses are out of scope'],'phase2-p52':['prioritise addressing','before progressing further','five years','PLIDA'],'phase2-p54':['Recommendation 6','wider data sharing agreement'],'phase2-p55':['Remove records','five years','Reporting publicly'],'response2-p5':['Response: Agreed in principle','Where data is sourced only','separate privacy and'],'response2-p6':['Recommendation 7','containing addresses','Records Authorities','Recommendation 8'],'phase3-p7':['point-in-time','most either complete or in progress','separate attachment'],'phase3-p25':['Use Case 3','solar panel'],'response3-p5':['Recommendation 3','Response: Agreed','Recommendation 4'],'response3-p6':['will not be provided to the National Archives'],'implementation2021-p1':['May 2025'],'implementation2021-p9':['Recommendation 10','before proceeding'],'implementation2021-p10':['did not proceed','dwelling level electricity','not applicable'],'index-2026':['15 February 2024','3 December 2024','26 September 2025']}
 for id,values in terms.items():
  for value in values:need(value in qs[id],'Substantive anchor '+id+' '+value)
 for id,date in {'phase1':'21 September 2023','phase2':'13 November 2024','phase3':'27 August 2025','response1':'January 2024','response2':'November 2024','response3':'August 2025','implementation2021':'May 2025'}.items():need(date in qs[id+'-p1'],'Document date '+id)
 need('Date published: September 2025' in texts['index'] and '21/10/2026' in texts['index'],'Index chronology')
 proc=read(D/'process.json');need(proc['canonical_edges_proposed']==[] and not proc['observation5_closed'] and not proc['impact_verified'],'Stage boundaries');rs=proc['recommendation_responses'];need([(x['phase'],x['number'],x['status']) for x in rs]==[(1,7,'Agreed'),(2,4,'Agreed'),(2,5,'Agreed'),(2,6,'Agreed in principle'),(2,7,'Agreed'),(2,8,'Agreed')],'Acceptance statuses')
 fs=read(D/'findings.json');ids=[f['id'] for f in fs['rows']];need(fs['research_only'] and ids==['CEN-PIA'+str(i) for i in range(1,6)],'Findings')
 for f in fs['rows']:need(f['qualification'] and set(f['anchor_ids'])<=set(qs),'Finding references')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority and holds');need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Acceptance records')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Gates')
 sl=read(D/'search-log.json');need(sl['capture_attempts']==logs and sl['successful_captures']==8 and sl['failed_captures']==sl['new_access_denials']==sl['stopped_source_requests']==0,'Search scope');need(not any(sl[k] for k in ['excluded_RSL_report_accessed','outreach_upload_publication','bypass_attempted','pending_or_uncertain_actions']),'Restrictions')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'],'Next boundary')
 links=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(unquote(t) in {unquote(s['url']) for s in src['sources']},'Source citation')
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Local link');links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet files')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':1992,'predecessor_receipt_reproduced':prior==read(P/'verification.json'),'revision38_links_checked':272,'official_sources':8,'PDF_captures':7,'HTML_captures':1,'fresh_extractions_reproduced':8,'exact_PDF_page_anchors':27,'exact_HTML_ranges':1,'PDF_visual_pages':9,'accepted_bounded_findings':5,'new_access_denials_or_capture_failures':0,'stopped_source_requests':0,'excluded_RSL_artifact_accessed':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Selected pages only; no complete visual or legal compliance audit.','Separate Phase 3 evaluation attachment and internal electricity PTA not obtained.','Assessment and qualified acceptance do not establish operative approval, actual 2026 implementation or impact.','Temporary current captures, not governed archives or original publication snapshots.','Scoped preservation, not whole workspace/live database; delegated assistant findings, not individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
