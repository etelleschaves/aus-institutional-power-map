from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime
import json,hashlib,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'acma-abc-release-check.2026-11-03';H=R/'power-map/handover-overnight-v30.2026-11-03'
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
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1760,'Inventory')
 for x in base:verify(x)
 hv=read(H/'verification.json');need(hv['ok'] and hv['protected_files_checked']==1757 and hv['local_links_checked']==230 and hv['all_four_ACMA_receipts_reproduced'],'v30 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link')
 ss=read(D/'sources.json');logs=[]
 for p in ss['retrieval_logs']:verify(p);logs+=read(R/p['path'])
 need(len(logs)==len(ss['sources'])==11,'Sources');texts={};raws={};urls={}
 for s,l in zip(ss['sources'],logs):
  need(s['id']==l['id'] and s['retrieval']==l and s['url']==l['url']==l['final_url'] and l['status']==200 and not s['governed_archive'],'Provenance')
  for k in ['source','extracted_text']:verify(s[k])
  p=R/s['source']['path'];need(sha(p)==l['sha256'] and p.stat().st_size==l['bytes'],'Raw bytes');a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and a.date().isoformat()=='2026-11-03','Capture time')
  if s['format']=='pdf':
   z=subprocess.run(['pdftotext','-layout',str(p),'-'],capture_output=True,check=True);fresh=z.stdout.decode();need(z.stderr.decode()==l['extraction_stderr']=='','PDF warnings')
  else:
   raw=p.read_text();ex=Extract();ex.feed(raw);fresh=re.sub(r'\s+',' ',' '.join(ex.parts)).strip();raws[s['id']]=raw
  need(fresh==(R/s['extracted_text']['path']).read_text(),'Fresh extraction '+s['id']);texts[s['id']]=fresh;urls[s['id']]=s['url']
 need(sum(s['format']=='html' for s in ss['sources'])==9,'Formats')
 for kind in ['standard','schedule']:
  need(urls[kind+'-text'] in raws[kind+'-meta'],'Observed as-made link');need('/'+('F2025L00686' if kind=='standard' else 'F2025L00687')+'/latest/details' in raws[kind+'-meta'],'Observed details link')
 need('/sites/default/files/2025-06/Amendment%20No.%20239.pdf' in raws['gazette-index'],'Observed gazette link')
 aa=read(D/'anchors.json');need(len(aa['ranges'])==9,'Range count');anchors={}
 for a in aa['ranges']:
  tx=texts[a['source_id']];i=tx.index(a['start_marker']);j=tx.index(a['end_marker'],i+len(a['start_marker'])) if a['end_marker'] else len(tx);q=tx[i:j];need(i==a['start'] and j==a['end_exclusive'] and hashlib.sha256(q.encode()).hexdigest()==a['sha256'],'Range '+a['id']);anchors[a['id']]=q
 need(aa['PDF_page_counts']=={'approval':136,'gazette':15} and len(aa['PDF_pages'])==14,'PDF scope')
 for sid,n in aa['PDF_page_counts'].items():need(len(texts[sid].split('\f'))-1==n,'PDF page count '+sid)
 for a in aa['PDF_pages']:
  q=texts[a['source_id']].split('\f')[a['page_1_based']-1];need(hashlib.sha256(q.encode()).hexdigest()==a['page_text_sha256'],'Page anchor');anchors[a['id']]=q
 need([(a['source_id'],a['page_1_based']) for a in aa['visual_review']]==[('approval',1),('approval',3),('gazette',1),('gazette',2),('gazette',6),('gazette',13)],'Visual scope')
 for a in aa['visual_review']:verify(a['render'])
 def normalized(id):return re.sub(r'\s+',' ',anchors[id])
 terms={'FSQ-approval-P1':['26 March 2025','7 April 2025','12 November 2024 and 12 January 2025','40 submissions','22 submissions'],'FSQ-approval-P3':['issued in December 2024'],'FSQ-A2':['60 days','If food ministers do not request a review'],'FSQ-gazette-P1':['FSC 179 18 June 2025','separate instruments','non-commercial use or use within your organisation'],'FSQ-A4':['Dated 10 June 2025','Delegate of the Board','18 June 2025','commences on the date of gazettal'],'FSQ-A5':['listed in Schedule 25A','conditions','Part 2.9','cell-cultured','cell-cultivated'],'FSQ-A6':['221523 ‑ Fib-Quail','must not be a food for retail sale','may have cell-cultured quail as an ingredient','poultry meat'],'FSQ-gazette-P6':['221523-Fib-Quail'],'FSQ-gazette-P13':['This Standard applies in Australia only'],'FSQ-gazette-P14':['Traceability','food safety program'],'FSQ-gazette-P15':['must only use an assessed cell line','Traceability'],'FSQ-gazette-P11':['Salmonella','Listeria monocytogenes','not detected in 25 g'],'FSQ-A7':['Registered 17 June 2025 Effective 17 June 2025'],'FSQ-A8':['Registered 16 June 2025 Effective 16 June 2025']}
 for id,vs in terms.items():
  q=normalized(id)
  for v in vs:need(v in q,'Substantive anchor '+id+' '+v)
 m=read(D/'mechanism.json');need([s['date'] for s in m['stages']]==['2025-03-26','2025-04-07','2025-06-10','2025-06-18'],'Stage dates');need(len(m['separate_instruments'])==4 and m['canonical_edges_proposed']==[],'Mechanism scope');need(len(m['date_discrepancies'])==2 and all(not d['resolved'] for d in m['date_discrepancies']),'Unresolved discrepancies')
 for x in m['Register_records']:
  kind='standard' if x['id']=='F2025L00686' else 'schedule';need(x['id'] in texts[kind+'-details'] and x['registered_display']==x['effective_display'] and x['text_notice_gazettal']=='2025-06-18','Metadata scope')
 fs=read(D/'findings.json');fids=[f['id'] for f in fs['rows']];need(fids==['FSQ-F'+str(i) for i in range(1,8)] and fs['research_only'] and fs['published_approval_and_gazette_verified'],'Finding scope');need(all(v is False for k,v in fs.items() if k not in ['rows','research_only','published_approval_and_gazette_verified']),'No excessive verification claims')
 for f in fs['rows']:need(set(f['anchor_ids'])<=set(anchors) and bool(f['qualification']),'Qualified references')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);old=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority/holds');need([d['finding_id'] for d in dec['rows']]==fids and all(d['status']=='accepted_bounded_research' for d in dec['rows']),'Acceptance scope')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(g['status']=='not_satisfied_by_this_draft' for g in gates),'Gates')
 sl=read(D/'search-log.json');need(sl['download_attempts']==logs and len(sl['queries'])==3 and sl['successful_captures']==11 and sl['new_access_denials']==0,'Coverage');need(not any(sl[k] for k in ['stopped_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Source restrictions')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'],'Next scope')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in urls.values(),'Citation')
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Local link');links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet count')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'revision30_links_checked':230,'prior_ACMA_receipts':'Pinned v30 receipt confirms prior reproduction; no redundant rerun in this distinct case','official_captures':11,'HTML_captures':9,'PDF_captures':2,'fresh_extractions_reproduced':11,'exact_HTML_ranges':9,'PDF_page_anchors':14,'visual_pages_reviewed':6,'PDF_page_counts':aa['PDF_page_counts'],'accepted_bounded_findings':7,'unresolved_date_discrepancies':2,'original_delegation_ministerial_disposition_or_performance_verified':False,'new_source_denials':0,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Scoped hashes/links, not full workspace/live database audit.','Current temporary captures, not original historical retrieval snapshots or governed archives.','Selected PDF text and six visual pages; not full risk assessment or appendix audit.','No original delegation/ministerial disposition, full statutory framework, state/NZ incorporation or actual compliance/sales/outcomes verification.','Consultation and Effective/commencement discrepancies preserved.','Assistant delegated research acceptance, not individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
