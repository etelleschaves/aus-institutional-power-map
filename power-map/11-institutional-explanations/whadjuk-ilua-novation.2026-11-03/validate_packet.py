# coding: utf-8
"""Scoped, offline source and preservation verification; not legal or execution proof."""
from pathlib import Path
from datetime import datetime
from html.parser import HTMLParser
import json, hashlib, re, subprocess, sys
D=Path(__file__).resolve().parent;R=D.parents[2];M=R/'power-map'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
class Text(HTMLParser):
 def __init__(self):super().__init__();self.parts=[];self.skip=0
 def handle_starttag(self,t,a):
  if t in ('script','style'):self.skip+=1
 def handle_endtag(self,t):
  if t in ('script','style'):self.skip-=1
 def handle_data(self,d):
  if not self.skip:self.parts.append(d)
def check():
 errors=[]
 def need(ok,msg):
  if not ok:errors.append(msg)
 def verify(x):need((R/x['path']).is_file() and sha(R/x['path'])==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1390,'Inventory')
 for x in base:verify(x)
 hr=read(M/'handover-overnight-v16.2026-11-03/verification.json');need(hr['ok'] and hr['dated_case_packets_indexed']==59 and hr['local_links_checked']==147,'Handover receipt')
 for x in hr['output_files']:verify(x)
 for p in hr['local_link_targets']:need((R/p).is_file(),'Handover link '+p)
 ss=read(D/'sources.json');sources=ss['sources'];ids={s['id'] for s in sources};need(len(ids)==len(sources)==5,'Sources')
 lr=ss['retrieval_log'];need(sha(Path(lr['path']))==lr['sha256'],'Retrieval log hash');logs=read(Path(lr['path']));need(len(logs)==4,'Four downloads');texts={}
 for s,l in zip(sources[:4],logs):
  p=Path(s['path']);tp=Path(s['text_path']);need(sha(p)==s['sha256']==l['sha256'] and p.stat().st_size==s['bytes']==l['bytes'],'Raw capture '+s['id']);need(sha(tp)==s['text_sha256'],'Text hash')
  need(l['status']==200 and l['url']==l['final_url']==s['url'] and l['path']==s['path'] and not s['governed_archive'],'Capture provenance')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and s['response_started_at']==l['started_at'] and s['response_completed_at']==l['completed_at'],'Actual UTC times')
  if s['format']=='pdf':
   fresh=subprocess.check_output(['pdftotext','-layout',str(p),'-']).decode();need(fresh.count('\f')==s['pdf_pages']==866,'PDF pages')
  else:
   x=Text();x.feed(p.read_text());fresh=re.sub(r'\s+',' ',' '.join(x.parts)).strip()
  need(fresh==tp.read_text(),'Fresh extraction '+s['id']);texts[s['id']]=fresh
 ref=sources[4];need(ref['id']=='nntt-landing' and not ref['raw_bytes_saved'] and ref['source_sha256'] is None and ref['evidence_status']=='reference_only_navigation','NNTT scope')
 aa=read(D/'anchors.json');need(len(aa['html_rows'])==4 and len(aa['pdf_rows'])==10 and len(aa['visual_review'])==5,'Anchors scope');anchors=set()
 for a in aa['html_rows']:
  anchors.add(a['id']);t=texts[a['source_id']];i=t.rfind(a['start_marker']);j=t.find(a['end_marker'],i);need(i==a['start_character'] and j==a['end_character'] and i>=0 and j>i and digest(t[i:j])==a['text_sha256'],'HTML anchor '+a['id'])
 pages=texts['agreement'].split('\f')
 for a in aa['pdf_rows']:
  anchors.add(a['id']);need(a['source_id']=='agreement' and a['printed_page']==a['pdf_page']-1 and digest(pages[a['pdf_page']-1])==a['page_text_sha256'],'PDF anchor '+a['id'])
 need([x['pdf_page'] for x in aa['pdf_rows']]==[7,19,20,29,30,31,41,107,108,109],'Selected text pages')
 need([x['pdf_page'] for x in aa['visual_review']]==[7,19,30,107,109],'Selected visual pages')
 for a in aa['visual_review']:need(sha(Path(a['image_path']))==a['image_sha256'],'Visual file hash')
 for n,phrases in {19:['This Agreement commences on the Execution Date'],20:['Settlement Effective Date Notice'],30:['within 10 Business Days','Original RC Deed of Novation'],31:['the State will then execute'],41:['No fettering of statutory powers'],107:['[Insert Date]','Effective Date means [insert].'],108:['Subject to clause 2.2'],109:['will not assume any obligation or liability']}.items():
  t=re.sub(r'\s+',' ',pages[n-1])
  for phrase in phrases:need(phrase in t,'Clause phrase '+str(n)+' '+phrase)
 for sid,phrases in {'ilua-overview':['17 October 2018'],'settlement':['25 February 2021','Whadjuk Aboriginal Corporation'],'news':['13 December 2022','9 December 2022','no change to pre-existing']}.items():
  for phrase in phrases:need(phrase in texts[sid],'HTML phrase '+phrase)
 fs=read(D/'findings.json');need([f['id'] for f in fs['rows']]==['WH-F'+str(i) for i in range(1,7)] and all(v is False for k,v in fs.items() if k!='rows'),'Findings limits')
 for f in fs['rows']:need(set(f['source_ids'])<=ids and set(f['anchor_ids'])<=anchors and f['qualification'],'Finding references')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);old=read(D.parent/'ccs-three-day-reporting-assessment.2026-11-03/decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Mode2 authority and holds');need([x['finding_id'] for x in dec['rows']]==[f['id'] for f in fs['rows']] and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decisions')
 gates=read(M/'13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(g['status']=='not_satisfied_by_this_draft' for g in gates),'NSW gates');need(len(dec['retained_holds'])==11 and not dec['holds_released'],'Holds')
 mm=read(D/'mechanism.json');need(len(mm['institutional_layers'])==6 and len(mm['event_rows'])==5 and mm['canonical_edges_proposed']==[] and not mm['schema_or_predicate_changes'] and mm['research_only'],'Mechanism scope');need([x['date'] for x in mm['event_rows']]==['2018-10-17','2021-02-25',None,'2022-12-09','2022-12-13'] and all(x['anchor_id'] in anchors for x in mm['event_rows']),'Attributed dates')
 sl=read(D/'search-log.json');need(len(sl['queries'])==6 and sl['download_attempts']==logs and sl['successful_downloads']==4 and sl['failed_downloads']==0 and sl['new_access_denials']==[],'Search metrics');need(not any(sl[k] for k in ['denied_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Action limits')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not any(nxt[k] for k in ['application_authorized','research_register_changes','user_decision_required_now']),'Next scope')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in {s['url'] for s in sources},'Citation '+link)
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Local link '+link);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet inventory')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt output hashes')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'handover_output_hashes_checked':2,'handover_links_checked':147,'raw_source_hashes_and_fresh_extractions':4,'PDF_pages_in_source':866,'selected_PDF_text_anchors':10,'selected_visual_pages_hash_checked':5,'HTML_range_anchors':4,'reference_only_navigation_sources':1,'accepted_bounded_findings':6,'search_queries':6,'successful_downloads':4,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'limits':['Scoped hashes/links, not full workspace or live database audit.','Visual content review was manual for five pages; validator checks image hashes, not interpretation. No full 866-page review.','Temporary captures are not governed archives. Early garbled PDF definitions were not reconstructed.','No executed novation, original register extract, conditions audit, complete variation history or independently reviewed legal conclusions.','WA chronology is attributed reporting; not proof of individual transaction compliance or outcomes.'],'packet_files':outputs,'local_link_targets':links}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
