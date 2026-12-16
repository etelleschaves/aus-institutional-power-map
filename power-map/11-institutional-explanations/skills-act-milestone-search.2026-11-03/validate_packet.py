# coding: utf-8
from pathlib import Path
from datetime import datetime
from html.parser import HTMLParser
import json,hashlib,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'skills-act-completions-plan.2026-11-03';H=R/'power-map/handover-overnight-v26.2026-11-03'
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
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1671,'Inventory')
 for x in base:verify(x)
 prior=json.loads(subprocess.check_output(['python3',str(P/'validate_packet.py')]));need(prior==read(P/'verification.json') and prior['ok'],'Predecessor receipt')
 hv=read(H/'verification.json');need(hv['ok'] and hv['local_links_checked']==210,'v26')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link')
 ss=read(D/'sources.json');verify(ss['retrieval_log']);logs=read(R/ss['retrieval_log']['path']);need(len(logs)==len(ss['sources'])==4,'Attempt count')
 for s,l in zip(ss['sources'],logs):
  need(s['id']==l['id'] and s['url']==l['url'] and s['capture_result']==l and not s['governed_archive'],'Source provenance')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and a.date().isoformat()=='2026-11-03','Capture chronology')
 reg=ss['sources'][0];need(reg['id']=='register' and logs[0]['status']==200,'Register capture')
 for k in ['source','normalized_text']:verify(reg[k])
 raw=(R/reg['source']['path']).read_text();need(sha(R/reg['source']['path'])==logs[0]['sha256'] and (R/reg['source']['path']).stat().st_size==logs[0]['bytes'],'Raw capture')
 ex=Extract();ex.feed(raw);fresh=re.sub(r'\s+',' ',' '.join(ex.parts)).strip();tx=(R/reg['normalized_text']['path']).read_text();need(fresh==tx,'Fresh extraction')
 need(logs[1]['error']=='The read operation timed out' and all('403' in x['error'] for x in logs[2:]),'Failure classification')
 for s in ss['sources'][1:]:need('source' not in s and 'reference-only' in s['evidence_status'],'No invented bytes')
 need(ss['visual_review']==[],'No visual claim')
 aa=read(D/'anchors.json');need(len(aa['local_ranges'])==1 and len(aa['reference_only_observations'])==5,'Anchors')
 x=aa['local_ranges'][0];q=tx[x['start']:x['end_exclusive']];need(hashlib.sha256(q.encode()).hexdigest()==x['range_sha256'] and 'ACT - Improved Completions' in q,'Range')
 observed=[]
 for h,t in re.findall(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>',raw,re.S):
  label=re.sub('<[^>]+>','',t).strip()
  if label.startswith('ACT - Improved Completions'):observed.append({'href':h,'label':label})
 need(observed==aa['ACT_attachment_links'] and len(observed)==2,'Attachment links');oldsrc=read(P/'sources.json')['sources'][1]['url'];need('https://federalfinancialrelations.gov.au'+observed[0]['href']==oldsrc,'Exact predecessor plan link')
 ids={x['id'] for x in aa['local_ranges']+aa['reference_only_observations']};fs=read(D/'findings.json');fids=[f['id'] for f in fs['rows']];need(fids==['NSAS-F'+str(i) for i in range(1,5)] and fs['research_only'],'Findings')
 need(all(v is False for k,v in fs.items() if k not in ['rows','research_only']),'No exercise claim')
 for f in fs['rows']:need(set(f['anchor_ids'])<=ids and bool(f['qualification']),'Finding references')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);old=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority and holds');need([x['finding_id'] for x in dec['rows']]==fids and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decision scope')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 sl=read(D/'search-log.json');need(len(sl['queries'])==15 and len({x['query'] for x in sl['queries']})==15 and sl['download_attempts']==logs,'Search coverage');need(sl['new_access_denials']==logs[2:] and sl['technical_failures']==[logs[1]],'Failure record');need(not any(sl[k] for k in ['NT403_retried','denied_targets_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Action limits')
 em=read(D/'evidence-matrix.json');need(len(em['targets'])==3 and all(x['status']=='not_located_in_bounded_search' for x in em['targets']) and em['canonical_edges_proposed']==[],'Target statuses')
 nx=read(D/'next-step.json');need(nx['bounded_check_complete'] and nx['stop_now'] and nx['holds_unchanged'] and not nx['application_authorized'],'Stop')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in [x['url'] for x in ss['sources']],'Citation')
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Local link');links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet files')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt files')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'predecessor_receipt_reproduced':True,'revision26_links_checked':210,'queries_recorded':15,'successful_HTML_captures':1,'fresh_extractions_reproduced':1,'local_range_anchors':1,'reference_only_observations':5,'visual_pages_reviewed':0,'ACT_attachment_links_checked':2,'exact_requested_records_located':0,'new_direct_capture_403s':2,'direct_capture_timeouts':1,'accepted_bounded_findings':4,'payment_acceptance_delivery_verified':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Bounded search, not evidence of absence or nonperformance.','One current temporary local HTML capture; no governed archive.','Three relevant sources reference-only after direct failures; no local PDF or visual verification.','No complete annual-report, disclosure-log or internal-record coverage.','Scoped integrity check, not full workspace/live database audit.','Assistant delegated research acceptance, no individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
