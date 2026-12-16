# coding: utf-8
from pathlib import Path
from datetime import datetime
from html.parser import HTMLParser
import json,hashlib,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'aer-sapn-statutory-framework.2026-11-03';H=R/'power-map/handover-overnight-v19.2026-11-03'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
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
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1498,'Inventory')
 for x in base:verify(x)
 prior=json.loads(subprocess.check_output(['python3',str(P/'validate_packet.py')]));need(prior['ok'] and prior==read(P/'verification.json'),'SAPN receipt')
 hv=read(H/'verification.json');need(hv['ok'] and hv['protected_files_checked']==1495 and hv['local_links_checked']==173,'Handover receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link '+p)
 ss=read(D/'sources.json');need(len(ss['sources'])==1 and ss['raw_PDF_captures']==0 and ss['visual_review']==[],'Source scope');s=ss['sources'][0];verify(s['html']);verify(s['text']);verify(ss['retrieval_log']);need(not s['governed_archive'],'Archive boundary')
 raw=Path(s['html']['path']).read_text();x=Text();x.feed(raw);text=re.sub(r'\s+',' ',' '.join(x.parts)).strip();need(text==Path(s['text']['path']).read_text(),'Fresh HTML extraction')
 for field,val in [('article:published_time','2024-09-10'),('article:modified_time','2025-05-14')]:need('property="'+field+'" content="'+val+'"' in raw,'Metadata '+field)
 aa=read(D/'anchors.json');need(len(aa['rows'])==4 and aa['visual_review']==[],'Anchor scope');ids={a['id'] for a in aa['rows']}
 for a in aa['rows']:need(a['source_id']=='treasury' and 0<=a['text_start']<a['text_end']<=len(text) and hashlib.sha256(text[a['text_start']:a['text_end']].encode()).hexdigest()==a['text_sha256'],'Anchor hash '+a['id'])
 need(ids=={'interest','proceeds','roles','guarantee'},'Anchor ids')
 fs=read(D/'findings.json');need([f['id'] for f in fs['rows']]==['AUSGRID-F'+str(i) for i in range(1,5)] and all(v is False for k,v in fs.items() if k!='rows'),'Finding limits')
 for f in fs['rows']:need(f['source_ids']==['treasury'] and set(f['anchor_ids'])<=ids and f['qualification'],'Finding references')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);old=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority/holds');need([r['finding_id'] for r in dec['rows']]==[f['id'] for f in fs['rows']] and all(r['status']=='accepted_bounded_research' for r in dec['rows']),'Delegated decisions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(g['status']=='not_satisfied_by_this_draft' for g in gates),'Gates');need(len(dec['retained_holds'])==11 and not dec['holds_released'],'Holds')
 me=read(D/'mechanism.json')
 for r in me['selection_refs']:verify(r)
 need(me['interest_percentages']=={'consortium_reported':50.4,'government_retained_reported':49.6} and sum(me['interest_percentages'].values())==100,'Interests')
 need([r['value'] for r in me['measures']]==[16.189,20] and all(r['unit']=='AUD billion' and not r['actual_project_expenditure_verified'] for r in me['measures']),'Units and measure scope');need(me['canonical_edges_proposed']==[] and me['research_only'],'Research scope')
 logs=read(Path(ss['retrieval_log']['path']));need(len(logs)==3 and logs[0]==s['capture'] and logs[0]['status']==200 and logs[0]['sha256']==s['html']['sha256'],'Capture accounting')
 for l in logs:
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b,'Capture chronology')
 for l in logs[1:]:need(l['error']=='HTTP Error 403: Forbidden' and not any(k in l for k in ['path','bytes','sha256']),'Denied capture')
 need(not list(Path(logs[0]['path']).parent.glob('*.pdf')),'No PDF bytes')
 sl=read(D/'search-log.json');need(sl['download_attempts']==logs and sl['successful_downloads']==1 and sl['failed_downloads']==2 and len(sl['stopped_targets'])==3 and len(sl['queries'])==5,'Search accounting');need(not any(sl[k] for k in ['denied_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Access boundaries')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not any(nxt[k] for k in ['application_authorized','research_register_changes','user_decision_required_now']),'Next scope')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' not in link:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Local link '+link);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet inventory')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt hashes')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'SAPN_predecessor_receipt_reproduced':True,'revision19_links_checked':len(hv['local_link_targets']),'HTML_hashes_and_fresh_extractions_checked':1,'hash_bound_text_ranges':4,'metadata_dates_checked':2,'raw_PDF_or_visual_pages_verified':0,'accepted_bounded_findings':4,'new_denied_PDF_targets_stopped':2,'new_method_failure_target_stopped':1,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['One retrospective Treasury account; source-date metadata is not original transaction timing.','No original agreements, independent statutory or transaction verification, actual spending or performance evidence.','Discovery-only reports were denied; no snippet figures or99-year term accepted.','Temporary working capture, not governed archive; scoped preservation is not full workspace/live DB audit.','Assistant delegated acceptance, not individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
