# coding: utf-8
from pathlib import Path
from datetime import datetime,date
from html.parser import HTMLParser
import json,hashlib,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'cqc-environmental-assessment.2026-11-03';H=R/'power-map/handover-overnight-v27.2026-11-03'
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
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1696,'Inventory')
 for x in base:verify(x)
 prior=json.loads(subprocess.check_output(['python3',str(P/'validate_packet.py')]));need(prior==read(P/'verification.json') and prior['ok'],'Predecessor receipt')
 hv=read(H/'verification.json');need(hv['ok'] and hv['local_links_checked']==216,'v27')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link')
 ss=read(D/'sources.json');logs=[]
 for p in ss['retrieval_logs']:verify(p);logs+=read(R/p['path'])
 need(len(logs)==len(ss['sources'])==11,'Sources');texts={};raws={};urls={}
 for s,l in zip(ss['sources'],logs):
  need(s['id']==l['id'] and s['retrieval']==l and s['url']==l['url']==l['final_url'] and l['status']==200 and not s['governed_archive'],'Capture provenance')
  for k in ['source','extracted_text']:verify(s[k])
  p=R/s['source']['path'];need(sha(p)==l['sha256'] and p.stat().st_size==l['bytes'],'Raw capture');a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and a.date().isoformat()=='2026-11-03','Time')
  tx=(R/s['extracted_text']['path']).read_text()
  if s['format']=='html':
   raw=p.read_text();ex=Extract();ex.feed(raw);fresh=re.sub(r'\s+',' ',' '.join(ex.parts)).strip();raws[s['id']]=raw
  else:
   result=subprocess.run(['pdftotext','-layout',str(p),'-'],capture_output=True,check=True);fresh=result.stdout.decode();need(result.stderr.decode()==l['extraction_stderr']=='','PDF extraction warnings')
  need(fresh==tx,'Fresh extraction '+s['id']);texts[s['id']]=tx;urls[s['id']]=s['url']
 need(sum(s['format']=='html' for s in ss['sources'])==10,'Formats')
 fw=read(D/'framework.json');eds=fw['editions'];need(len(eds)==4 and eds[0]['current_as_at']=='2021-04-23' and eds[0]['requested_date']=='2021-04-28','Edition scope')
 need('/view/whole/pdf/2021-04-28/act-1994-062' in raws['qld-2021'] and 'Current as at 23 April 2021' in re.sub(r'\s+',' ',texts['qld-2021-pdf']),'QLD linkage and edition')
 for e in eds[1:]:
  mt=texts[e['id']+'-meta'];need(e['compilation']+' C'+str(e['number'])+' '+e['metadata_display'] in mt,'Federal metadata '+e['id']);need(e['from']<=e['scope_date']<=e['through'],'Temporal coverage')
  for v in [1,2]:
   id=e['id']+'-v'+str(v);need(urls[id] in raws[e['id']+'-meta'],'Observed volume link');need('Compilation No. '+str(e['number']) in texts[id],'Volume edition');dt=date.fromisoformat(e['from']);need('Compilation date: '+str(dt.day)+' '+dt.strftime('%B %Y') in texts[id],'Compilation date')
 aa=read(D/'anchors.json');need(len(aa['ranges'])==32,'Range count');ranges={}
 for x in aa['ranges']:
  tx=texts[x['source_id']];i=tx.rindex(x['start_marker']);j=tx.index(x['end_marker'],i+len(x['start_marker']));q=tx[i:j];need(i==x['start'] and j==x['end_exclusive'] and hashlib.sha256(q.encode()).hexdigest()==x['sha256'],'Range '+x['id']);ranges[x['id']]=q
 pages=texts['qld-2021-pdf'].split('\f');need(len(pages)-1==790,'PDF count');need([p['page_1_based'] for p in aa['PDF_pages']]==[1,84,85,524] and len(aa['visual_review'])==4,'Visual scope')
 for p in aa['PDF_pages']:need(hashlib.sha256(pages[p['page_1_based']-1].encode()).hexdigest()==p['page_text_sha256'],'PDF anchor')
 for p in aa['visual_review']:verify(p['render'])
 for p in aa['original_case_refs']:verify(p)
 cs=fw['range_comparisons'];need(len(cs)==15 and all(c['equal'] for c in cs),'Comparison count')
 for c in cs:need((ranges[c['before']]==ranges[c['after']])==c['equal'],'Comparison '+c['before'])
 required={'qld-eis':['chief executive','make recommendations about the suitability','when the proponent is given'],'qld-information':['environmental risks','information stage does not apply'],'qld-ea-decision':['be approved subject to conditions','be refused'],'qld-delegation':['appropriately qualified','516 Delegation by chief executive'],'epbc-2023-bilateral':['must still be approved under Part 9','enough information'],'epbc-2023-assessment-exception':['in operation in relation to the action'],'epbc-2023-timing':['first business day after the Minister receives','longer period as the Minister specifies in writing','Time does not run while'],'epbc-2023-other-ministers':['must','10 business days'],'epbc-2023-proponent':['must','10 business days (measured in Canberra)','exhaustive statement'],'epbc-2023-public-comment':['may publish on the internet'],'epbc-2023-advice':['Minister believes','must obtain the advice'],'epbc-2023-considerations':['economic and social matters','any relevant advice','must not consider any matters'],'epbc-2023-decision':['must give the person notice of the refusal','Administrative Decisions (Judicial Review) Act 1977'],'epbc-2023-precaution':['lack of full scientific certainty'],'epbc-2017-committee':['declared State or Territory','within 2 months'],'epbc-2023-delegation':['by signed instrument','subject to the directions']}
 for id,terms in required.items():
  for term in terms:need(term in ranges[id],'Substantive anchor '+id+' '+term)
 for term in ['recommendations about the suitability','the proponent is given an EIS assessment report','appropriately qualified']:
  need(term in re.sub(r'\s+',' ',texts['qld-2021-pdf']),'PDF corroboration '+term)
 need(fw['inherited_case']==read(P/'mechanism.json') and fw['inherited_case_not_rewritten'] and fw['canonical_edges_proposed']==[],'Case conflict preserved')
 fs=read(D/'findings.json');fids=[x['id'] for x in fs['rows']];need(fids==['CQCL-F'+str(i) for i in range(1,10)] and fs['selected_historical_framework_verified'],'Finding scope');need(all(v is False for k,v in fs.items() if k not in ['rows','selected_historical_framework_verified']),'No case verification')
 for f in fs['rows']:need(set(f['anchor_ids'])<=set(ranges) and bool(f['qualification']),'Finding anchors')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);old=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority/holds');need([x['finding_id'] for x in dec['rows']]==fids and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Acceptance scope')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Gates')
 sl=read(D/'search-log.json');need(sl['download_attempts']==logs and sl['successful_captures']==11 and len(sl['queries'])==4 and sl['new_access_denials']==0,'Search coverage');need(not any(sl[k] for k in ['denied_or_timed_out_project_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Source boundaries')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'],'Next scope')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in urls.values(),'Citation')
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Local link');links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet files')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt hashes')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'predecessor_receipt_reproduced':True,'revision27_links_checked':216,'official_captures':11,'HTML_captures':10,'PDF_captures':1,'fresh_extractions_reproduced':11,'historical_editions_checked':4,'exact_text_ranges':32,'PDF_page_anchors':4,'visual_pages_reviewed':4,'equal_selected_range_pairs':15,'accepted_bounded_findings':9,'case_compliance_or_original_instruments_verified':False,'conflicting_EPBC_references_preserved':True,'new_source_denials':0,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':fw['scope_limits']+['Scoped preservation, not full workspace/live database audit.','Current temporary captures, not governed archives. Four selected QLD PDF visual checks; no full PDF or federal visual review.','Assistant delegated research acceptance, no individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
