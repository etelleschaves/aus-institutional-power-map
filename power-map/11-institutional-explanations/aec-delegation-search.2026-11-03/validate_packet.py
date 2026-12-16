# coding: utf-8
from pathlib import Path
from datetime import datetime
from html.parser import HTMLParser
import json,hashlib,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'aec-election-funding-statutory-framework.2026-11-03';H=R/'power-map/handover-overnight-v24.2026-11-03'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
class Extract(HTMLParser):
 def __init__(self):super().__init__();self.parts=[];self.skip=0
 def handle_starttag(self,t,a):
  if t in ('script','style'):self.skip+=1
 def handle_endtag(self,t):
  if t in ('script','style'):self.skip-=1
 def handle_data(self,s):
  if not self.skip:self.parts.append(s)
class Links(HTMLParser):
 def __init__(self):super().__init__();self.items=[];self.href=None;self.parts=[]
 def handle_starttag(self,t,a):
  if t=='a':self.href=dict(a).get('href');self.parts=[]
 def handle_data(self,s):
  if self.href is not None:self.parts.append(s)
 def handle_endtag(self,t):
  if t=='a':
   if self.href and re.search(r'\.(pdf|zip)$',self.href,re.I):self.items.append({'href':self.href,'text':re.sub(r'\s+',' ',' '.join(self.parts)).strip()})
   self.href=None;self.parts=[]
def check():
 errors=[]
 def need(ok,msg):
  if not ok:errors.append(msg)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1621,'Inventory')
 for x in base:verify(x)
 prior=json.loads(subprocess.check_output(['python3',str(P/'validate_packet.py')]));need(prior['ok'] and prior==read(P/'verification.json'),'Predecessor receipt')
 hv=read(H/'verification.json');need(hv['ok'] and hv['protected_files_checked']==1618 and hv['local_links_checked']==202 and hv['dated_case_packets_indexed']==78,'Handover receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link '+p)
 ss=read(D/'sources.json');sources=ss['sources'];ids=['annual-report','ips','foi-index','foi-2021','foi-2022','foi-2023','publications','file-list'];need([s['id'] for s in sources]==ids,'Source IDs');logs=[];texts={};raws={};warnings=[]
 for x in ss['retrieval_logs']:verify(x);logs+=read(Path(x['path']))
 need(len(logs)==8,'Capture count')
 for s,l in zip(sources,logs):
  need(s['url']==l['url'] and s['url'].startswith('https://www.aec.gov.au/') and s['retrieval']==l and l['status']==200 and not s['governed_archive'],'Source/capture status')
  verify(s['source']);verify(s['extracted_text']);p=Path(s['source']['path']);need(l['path']==str(p) and l['sha256']==sha(p) and l['bytes']==p.stat().st_size,'Capture metadata')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and a.date().isoformat()=='2026-11-03','Capture chronology')
  if p.suffix=='.pdf':
   z=subprocess.run(['pdftotext','-layout',str(p),'-'],capture_output=True);need(z.returncode==0,'PDF extraction');fresh=z.stdout.decode();warnings=z.stderr.decode().splitlines()
  else:
   raw=p.read_text();ex=Extract();ex.feed(raw);fresh=re.sub(r'\s+',' ',' '.join(ex.parts)).strip();raws[s['id']]=raw
  tx=Path(s['extracted_text']['path']).read_text();need(fresh==tx,'Fresh extraction '+s['id']);texts[s['id']]=tx
 need(len(ss['reference_only_sources'])==3 and all(not s['source_bytes_saved'] for s in ss['reference_only_sources']),'Reference-only scope')
 aa=read(D/'anchors.json');need(len(aa['HTML_rows'])==3 and len(aa['PDF_rows'])==4 and len(aa['visual_review'])==2,'Anchor count');anchorids=set()
 for a in aa['HTML_rows']:
  tx=texts[a['source_id']];start=tx.index(a['start_marker']);end=tx.index(a['end_marker'],start+len(a['start_marker']));q=tx[start:end].strip();need(start==a['start_character'] and start+len(q)==a['end_character_exclusive'] and q==a['excerpt'] and hashlib.sha256(q.encode()).hexdigest()==a['excerpt_sha256'],'HTML anchor '+a['id']);anchorids.add(a['id'])
 pages=texts['annual-report'].split('\f');need(len(pages)==169 and not pages[-1].strip(),'PDF page count')
 need([a['pdf_page_one_based'] for a in aa['PDF_rows']]==[28,68,118,129],'PDF anchor pages')
 for a in aa['PDF_rows']:need(hashlib.sha256(pages[a['pdf_page_one_based']-1].encode()).hexdigest()==a['extracted_page_sha256'],'PDF page hash');anchorids.add(a['id'])
 need([a['pdf_page_one_based'] for a in aa['visual_review']]==[28,118],'Visual scope')
 for a in aa['visual_review']:verify(a['render']);need(a['reviewer']=='assistant' and a['reviewed_on']=='2026-11-03','Visual attribution')
 la=aa['inherited_legal_anchors'];verify(la['source']);verify(aa['inherited_case_report']);oldanchors={a['id']:a['excerpt'] for a in read(R/la['source']['path'])['rows']};need(set(la['anchor_ids'])<=set(oldanchors),'Legal anchor references')
 need('by resolution delegate' in oldanchors['commission-delegation'] and 'may not delegate its power under subsection (1)' in oldanchors['refusal-reconsideration'],'Delegation distinction')
 cov=read(D/'coverage.json');terms=['delegat','298C','resolution','Commission meetings','Centre Alliance'];scans=[]
 for sid in ids:
  hits={q:[] for q in terms};parts=texts[sid].split('\f') if sid=='annual-report' else [texts[sid]]
  for n,p in enumerate(parts,1):
   for term in terms:
    for m in re.finditer(re.escape(term),p,re.I):hits[term].append({'page_one_based':n if sid=='annual-report' else None,'offset_in_page':m.start(),'context':re.sub(r'\s+',' ',p[max(0,m.start()-70):m.end()+180])})
  scans.append({'source_id':sid,'terms':hits,'counts':{q:len(v) for q,v in hits.items()}})
 need(scans==cov['local_text_scans'],'Reproduced source scans');need(list(scans[0]['counts'].values())==[8,0,0,0,1] and all(not any(s['counts'].values()) for s in scans[1:]),'Scan totals')
 inventory={}
 for y in ['2021','2022','2023']:
  ex=Links();ex.feed(raws['foi-'+y]);inventory[y]=ex.items;need(len(ex.items)==len({x['href'] for x in ex.items}),'Unique linked files '+y)
 verify(ss['linked_files_inventory']);need(inventory==read(Path(ss['linked_files_inventory']['path']))==cov['foi_inventory'],'Fresh FOI link inventory');need({y:len(v) for y,v in inventory.items()}==cov['foi_link_counts']=={'2021':10,'2022':66,'2023':44},'FOI counts')
 need(cov['query_count']==11 and cov['raw_source_count']==8 and cov['foi_linked_files_opened']==0 and cov['search_stopped_pending_new_primary_lead'] and not cov['original_resolution_located'] and not cov['delegation_absence_or_invalidity_established'],'Coverage boundaries')
 pg28=re.sub(r'\s+',' ',pages[27]);need('14 compliance reviews of election' in pg28 and 'funding claims related to the 2022' in pg28 and 'federal election were conducted.' in pg28 and 'five decisions made by the delegate' in pg28,'Annual report review qualification');need('Centre Alliance' not in pages[27] and 'Centre Alliance' in pages[128] and 'Accountable authority' in pages[117] and 'Tom Rogers' in pages[117],'Attribution boundaries')
 fs=read(D/'findings.json');fids=[f['id'] for f in fs['rows']];need(fids==['AECD-F'+str(i) for i in range(1,5)] and fs['reported_aggregate_review_count']==14 and all(v is False for k,v in fs.items() if k not in ['rows','reported_aggregate_review_count']),'Findings scope')
 for f in fs['rows']:need(set(f['anchor_refs'])<=anchorids|{'coverage.json','anchors.json#inherited_legal_anchors'} and bool(f['qualification']),'Finding references')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);old=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority/holds');need([r['finding_id'] for r in dec['rows']]==fids and all(r['status']=='accepted_bounded_research' for r in dec['rows']),'Decision scope')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(g['status']=='not_satisfied_by_this_draft' for g in gates),'Gates');need(len(dec['retained_holds'])==11 and not dec['holds_released'],'Holds')
 sl=read(D/'search-log.json');need(sl['download_attempts']==logs and sl['successful_captures']==8 and sl['new_access_denials']==0 and sl['inherited_stops_preserved'],'Source boundaries');need(len(sl['queries'])==len({q['q'] for q in sl['queries']})==11,'Queries');need(not any(sl[k] for k in ['denied_targets_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Action scope')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['status']=='stopped_missing_original_delegation' and nxt['holds_unchanged'] and not any(nxt[k] for k in ['application_authorized','user_decision_required_now','outreach_required_or_approved']),'Stop scope')
 links=[];urls={s['url'] for s in sources}
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in urls,'Citation '+link)
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Local link '+link);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet inventory')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt hashes')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'predecessor_receipt_reproduced':True,'revision24_links_checked':202,'official_captures_verified':8,'fresh_extractions_reproduced':8,'exact_HTML_anchors_verified':3,'PDF_page_hashes_verified':4,'visual_pages_reviewed':2,'PDF_extraction_font_warnings_present':bool(warnings),'local_scan_sources':8,'scan_terms':terms,'FOI_landing_file_links_verified':120,'FOI_linked_files_opened':0,'search_queries':11,'accepted_bounded_findings':4,'original_delegation_verified':False,'absence_or_invalidity_inferred':False,'reported_aggregate_funding_reviews':14,'Centre_Alliance_review_verified':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Scoped inventory, not full workspace/live database audit.','Temporary current captures, not governed archives or historical snapshots.','Selected landing pages only; 120 linked files unopened; no exhaustive disclosure/minutes/Gazette crawl.','PDF text extraction warnings and selected visual review; no OCR or full visual census.','Original delegation and case expenditure, settlement and review remain unverified.','Fourteen aggregate reviews do not identify Centre Alliance; chronology against prior report unresolved.','Assistant delegated acceptance, no individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
