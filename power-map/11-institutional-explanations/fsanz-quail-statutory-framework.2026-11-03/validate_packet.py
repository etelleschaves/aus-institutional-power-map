from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime
import json,hashlib,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'fsanz-quail-standard-making.2026-11-03';H=R/'power-map/handover-overnight-v30.2026-11-03'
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
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1771,'Inventory')
 for x in base:verify(x)
 z=subprocess.run([sys.executable,str(P/'validate_packet.py')],capture_output=True,text=True);need(z.returncode==0 and z.stderr=='','Predecessor check');prior=json.loads(z.stdout);need(prior==read(P/'verification.json'),'Predecessor receipt reproduced')
 hv=read(H/'verification.json');need(hv['ok'] and hv['local_links_checked']==230,'Handover receipt')
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link')
 ss=read(D/'sources.json');logs=[]
 for x in ss['retrieval_logs']:verify(x);logs+=read(R/x['path'])
 verify(ss['inherited_sources']);verify(ss['inherited_anchors']);need(len(logs)==len(ss['sources'])==4,'Source count');texts={};raws={};urls={}
 for s,l in zip(ss['sources'],logs):
  need(s['id']==l['id'] and s['retrieval']==l and s['url']==l['url']==l['final_url'] and l['status']==200 and s['format']=='html' and not s['governed_archive'],'Provenance')
  for k in ['source','extracted_text']:verify(s[k])
  p=R/s['source']['path'];need(sha(p)==l['sha256'] and p.stat().st_size==l['bytes'],'Raw bytes')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and a.date().isoformat()=='2026-11-03','Capture time')
  raw=p.read_text();e=Extract();e.feed(raw);fresh=re.sub(r'\s+',' ',' '.join(e.parts)).strip();need(fresh==(R/s['extracted_text']['path']).read_text(),'Fresh extraction');texts[s['id']]=fresh;raws[s['id']]=raw;urls[s['id']]=s['url']
 for sid in ['act-march-meta','act-june-meta']:need(urls['act-text'] in raws[sid] and 'C2024C00524 C29 14 October 2024' in texts[sid],'Observed historical edition')
 need('14 Oct 2024 C29 C2024C00524' in texts['act-versions'] and '19 Jun 2018 - 13 Oct 2024 C28' in texts['act-versions'],'Version history')
 aa=read(D/'anchors.json');need(len(aa['ranges'])==13 and aa['new_visual_pages_reviewed']==0,'Scope');verify(aa['inherited_anchor_file']);anchors={}
 for a in aa['ranges']:
  tx=texts[a['source_id']];i=tx.rfind(a['start_marker']) if a['last_start_occurrence'] else tx.index(a['start_marker']);j=tx.index(a['end_marker'],i+len(a['start_marker']));q=tx[i:j];need(i==a['start'] and j==a['end_exclusive'] and hashlib.sha256(q.encode()).hexdigest()==a['sha256'],'Range '+a['id']);anchors[a['id']]=q
 paa=read(P/'anchors.json');priorids={a['id'] for a in paa['ranges']+paa['PDF_pages']};need(len(aa['inherited_anchor_ids'])==11 and set(aa['inherited_anchor_ids'])<=priorids,'Inherited references')
 terms={'FL-A1':['Compilation No. 29','14 October 2024'],'FL-A2':['prohibition of the sale of food','labelling'],'FL-A3':['descending priority order','public health and safety'],'FL-A4':['within 10 business days','The draft does not take effect except in accordance with a notice under section 92'],'FL-A5':['after assessing the application under section 29','all submissions made during the submission period'],'FL-A6':['within 60 days after the notification','informs the Authority under paragraph 84(1)(b)','within 3 months after the request','withdraw its approval'],'FL-A7':['day specified in the notice','in the New Zealand Gazette','is a legislative instrument'],'FL-A8':['with the authority of the Board'],'FL-A9':['not authorised to act','paragraph 33(1)(a)','subsection 87(2)'],'FL-A10':['by resolution','other than its powers','paragraph 33(1)(a)','subsection 87(2)','prima facie evidence','APS Executive Level 2']}
 for id,vs in terms.items():
  for v in vs:need(v in anchors[id],'Substantive anchor '+id+' '+v)
 f=read(D/'framework.json');he=f['historical_edition'];need(he['compilation_id']=='C2024C00524' and he['compilation_date']=='2024-10-14' and he['date_queries']==['2025-03-26','2025-06-18'],'Edition scope');need(len(f['stages'])==5 and f['canonical_edges_proposed']==[] and not f['actual_sales_compliance_outcomes_verified'],'Framework scope')
 ca=f['commencement_assessment'];need(ca['supported_Australian_notice_date']=='2025-06-18' and ca['metadata_conflict_unresolved'] and ca['NZ_effect_not_established'],'Qualified date')
 for x,y in zip(ca['records'],read(P/'mechanism.json')['Register_records']):need(x['id']==y['id'] and x['registered']==y['registered_display'] and x['effective_metadata']==y['effective_display'] and x['notice_commencement']==y['text_notice_gazettal'],'Retained metadata')
 need(not f['other_discrepancy']['resolved'],'Consultation conflict')
 fs=read(D/'findings.json');fids=[x['id'] for x in fs['rows']];need(fids==['FL-F'+str(i) for i in range(1,8)] and fs['research_only'],'Finding scope');need(all(v is False for k,v in fs.items() if k not in ['rows','research_only']),'No inferred exercise')
 for x in fs['rows']:need(bool(x['qualification']) and set(x['anchor_ids'])<=set(anchors)|set(aa['inherited_anchor_ids']),'Qualified anchors')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Delegated authority and holds');need([x['finding_id'] for x in dec['rows']]==fids and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Research decisions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(g['status']=='not_satisfied_by_this_draft' for g in gates),'Gates')
 sl=read(D/'search-log.json');need(sl['download_attempts']==logs and sl['successful_new_captures']==4 and sl['new_access_denials']==2 and len(sl['stopped_targets'])==2,'Coverage')
 for x in sl['stopped_targets']:need(x['result']=='403 Forbidden' and 'Stopped after single web open' in x['action'],'Stopped targets')
 need(not any(sl[k] for k in ['stopped_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Restrictions')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'],'Next scope')
 allowed=set(urls.values())|{s['url'] for s in read(P/'sources.json')['sources']}|{s['url'] for s in sl['stopped_targets']};links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in allowed,'Citation')
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Local link');links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet count')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen receipt')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'revision30_links_checked':230,'predecessor_receipt_reproduced':True,'new_official_HTML_captures':4,'fresh_new_extractions_reproduced':4,'exact_new_HTML_ranges':13,'inherited_anchor_references':11,'new_visual_pages_reviewed':0,'accepted_bounded_findings':7,'new_source_denials':2,'stopped_source_retries':0,'supported_Australian_notice_commencement':'2025-06-18','metadata_and_consultation_conflicts_preserved':True,'original_delegation_ministerial_disposition_or_performance_verified':False,'NZ_publication_adoption_verified':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Scoped hashes and links, not full workspace/live database audit.','Temporary current captures, not governed archives or original historical retrieval snapshots.','Predecessor Gazette visual review inherited, no new PDF/visual review.','Qualified statutory/notice interpretation, no certification of every validity requirement or full jurisdictional enforcement.','Two NZ Gazette403stops; no original delegation, ministerial disposition, sales or compliance verification.','Assistant delegated research acceptance, not individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
