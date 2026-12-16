"""Read-only integrity checks for the bounded EISS lineage study."""
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime
from openpyxl import load_workbook
import json,hashlib,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[3]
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
def extract(p):
 if p.suffix=='.pdf':return subprocess.check_output(['pdftotext','-layout',str(p),'-']).decode()
 x=Text();x.feed(p.read_text());return re.sub(r'\s+',' ',' '.join(x.parts)).strip()
def check():
 errors=[]
 def need(ok,msg):
  if not ok:errors.append(msg)
 def verify(x):need((R/x['path']).is_file() and sha(R/x['path'])==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1341,'Inventory')
 for x in base:verify(x)
 hr=read(R/'power-map/handover-overnight-v14.2026-11-03/verification.json');need(hr['ok'] and hr['local_links_checked']==134,'Handover receipt')
 for x in hr['output_files']:verify(x)
 for x in hr['local_link_targets']:need((R/x).is_file(),'Handover link '+x)
 target=read(D/'target.json');verify(target['register_ref']);verify(target['identity_policy_ref']);reg=read(R/target['register_ref']['path']);item=next(x for x in reg['items'] if x['product_unique_identifier']=='22277243559311');need(item==target['existing_item'] and reg['counts']==target['register_counts_preserved']=={'candidates':39,'evidence_backed':0,'pending':39} and item['research_status']=='pending','Original register')
 need(target['product_lineage_events_proposed']==[] and target['research_status_in_original_register']=='pending','No proposed product event')
 ss=read(D/'sources.json');sources=ss['sources'];ids={s['id'] for s in sources};need(ids=={'register2021','merger','statement','trust-deed'} and len(sources)==4,'Source inventory');texts={}
 for s in sources:
  p=Path(s['path']);need(sha(p)==s['sha256'] and p.stat().st_size==s['bytes'],'Raw '+s['id'])
  if s['format']=='xlsx':continue
  t=Path(s['text_path']);fresh=extract(p);need(fresh==t.read_text() and sha(t)==s['text_sha256'],'Fresh extraction '+s['id']);texts[s['id']]=fresh
  a=datetime.fromisoformat(s['response_started_at']);b=datetime.fromisoformat(s['response_completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and not s['governed_archive'],'Capture provenance')
  if s['pdf_pages'] is not None:need(len(fresh.split('\f'))==s['pdf_pages']+1 and not fresh.split('\f')[-1].strip(),'Page count')
 wsrc=next(x for x in sources if x['id']=='register2021');ws=load_workbook(wsrc['path'],read_only=True,data_only=True)['MySuper Products'];row=list(next(ws.iter_rows(min_row=34,max_row=34,values_only=True)));need(row==target['historical_register_row']['values'],'Exact workbook row')
 need(row[0]=='Energy Industries Superannuation Scheme Pty Ltd' and row[1]=='72077947285' and row[3]=='22277243559' and row[4]=='R1004861' and row[7]=='22277243559311','APRA identity')
 lr=ss['retrieval_log'];need(sha(Path(lr['path']))==lr['sha256'],'Retrieval log');logs=read(Path(lr['path']));need(len(logs)==3,'Download count')
 for s,l in zip(sources[1:],logs):need(l['status']==200 and l['url']==s['url']==l['final_url'] and l['sha256']==s['sha256'] and l['completed_at']==s['response_completed_at'],'Source timing binding')
 aa=read(D/'anchors.json');need(len(aa['html_rows'])==1 and len(aa['pdf_rows'])==5 and len(aa['visual_review'])==4,'Anchor inventory');blocks={'register-row34':' '.join(str(v) for v in row)}
 for a in aa['html_rows']:
  t=texts[a['source_id']];i=t.rfind(a['start_marker']);j=t.find(a['end_marker'],i);need(i==a['start_character'] and j==a['end_character'] and i>=0 and j>i and hashlib.sha256(t[i:j].encode()).hexdigest()==a['text_sha256'],'HTML anchor');blocks[a['id']]=t[i:j]
 for a in aa['pdf_rows']:
  t=texts[a['source_id']].split('\f')[a['pdf_page']-1];need(hashlib.sha256(t.encode()).hexdigest()==a['page_text_sha256'],'PDF page anchor');blocks[a['id']]=re.sub(r'\s+',' ',t)
 for a in aa['visual_review']:need(sha(Path(a['image_path']))==a['image_sha256'],'Visual input hash')
 for aid,phrase in [('merger-report','All EISS Super member accounts were closed and automatically transferred'),('merger-report','28 April 2023'),('statement-p2','24th October 2023'),('statement-p3','Successor Fund Transfer on 12th May 2023'),('statement-p3','or ceased at that date'),('trust-deed-p54','11 May 2023'),('trust-deed-p54','12 May 2023'),('trust-deed-p54','20 November 2025'),('trust-deed-p55','Defined Benefits Section Rules as at 1 December 2025.'),('trust-deed-p56','ABN 64 322 090 181 RSE R1004878')]:need(phrase in blocks[aid],'Key evidence '+aid+': '+phrase)
 fs=read(D/'findings.json');need([f['id'] for f in fs['rows']]==['EI-F'+str(i) for i in range(1,6)] and all(v is False for k,v in fs.items() if k!='rows'),'Findings limits')
 for f in fs['rows']:need(set(f['source_ids'])<=ids and set(f['anchor_ids'])<=set(blocks) and bool(f['qualification']),'Finding references')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);need(dec['authority_ref']['path']=='power-map/00-governance/auto-approval-mode2.2026-11-03/authority.json' and dec['approval_actor']=='assistant_acting_under_delegated_authority' and not dec['individual_user_review'] and not dec['independent_review'],'Attribution');need([x['finding_id'] for x in dec['rows']]==[f['id'] for f in fs['rows']] and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decisions')
 holds=['C3','R10','R11','gpo-0648','gpo-0650','gpo-0651','gpo-0652','JI1','JI2','JI3','JI4'];need(dec['retained_holds']==holds and dec['holds_released']==[] and dec['canonical_ids_allocated']==[] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'Protected actions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Gates')
 sl=read(D/'search-log.json');need(len(sl['queries'])==15 and sl['download_attempts']==logs and sl['successful_downloads']==3 and sl['failed_downloads']==0 and sl['new_access_denials']==[],'Search coverage');need(not any(sl[k] for k in ['denied_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Access limits')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['research_register_changes'] and nxt['product_lineage_events_proposed']==[] and not nxt['user_decision_required_now'],'Next scope')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in {s.get('url') for s in sources},'Citation')
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Broken link '+link);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet inventory')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt drift')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'handover_links_checked':134,'existing_APRA_workbook_hash_and_row_checked':True,'new_raw_inputs_and_fresh_extractions':3,'html_anchor_groups':1,'pdf_text_pages':5,'visually_reviewed_pages':4,'accepted_bounded_findings':5,'local_links_checked':len(links),'retained_holds':holds,'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'product_successor_or_cancellation_verified':False,'limits':['Trustee-reported fund/account transfer, not product-specific mapping or independent member transactions.','Current deed includes 2025 rules; selected Pool B clauses are not the Pool A target.','Temporary working captures, not new governed archives; selected page review only.','Scoped hashes and links, not live database, independent legal review or full transfer-compliance audit.'],'packet_files':outputs,'local_link_targets':links}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
