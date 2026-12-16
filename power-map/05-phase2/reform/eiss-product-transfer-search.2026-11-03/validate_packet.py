"""Read-only, scoped checks; no canonical application or network access."""
from pathlib import Path
import json,hashlib,re,subprocess,sys,importlib.util
from datetime import datetime
D=Path(__file__).resolve().parent;R=D.parents[3];P=D.parent/'eiss-lineage.2026-11-03'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(ok,msg):
  if not ok:errors.append(msg)
 def verify(x):need((R/x['path']).is_file() and sha(R/x['path'])==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1352,'Protected inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('prior_validator',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);sys.dont_write_bytecode=True;spec.loader.exec_module(m)
 prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Predecessor receipt reproduction')
 target=read(D/'target.json');verify(target.pop('predecessor_receipt'));need(target==read(P/'target.json'),'Target unchanged')
 ss=read(D/'sources.json');sources=ss['sources'];ids={s['id'] for s in sources};need(ids=={'register2021','statement','fund-2023','trustee-2023','apra-2022'} and len(sources)==5,'Source inventory');texts={}
 for s in sources:
  p=Path(s['path']);need(sha(p)==s['sha256'] and p.stat().st_size==s['bytes'],'Raw '+s['id'])
  if s['format']=='xlsx':continue
  t=Path(s['text_path']);fresh=m.extract(p);need(fresh==t.read_text() and sha(t)==s['text_sha256'],'Fresh extraction '+s['id']);texts[s['id']]=fresh
  a=datetime.fromisoformat(s['response_started_at']);b=datetime.fromisoformat(s['response_completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and not s['governed_archive'],'Provenance '+s['id'])
  if s['pdf_pages'] is not None:need(len(fresh.split('\f'))==s['pdf_pages']+1,'Page count '+s['id'])
 lr=ss['retrieval_log'];need(sha(Path(lr['path']))==lr['sha256'],'Retrieval log');logs=read(Path(lr['path']));need(len(logs)==3,'Capture count')
 for s,l in zip(sources[2:],logs):need(l['status']==200 and l['url']==s['url']==l['final_url'] and l['sha256']==s['sha256'] and l['started_at']==s['response_started_at'] and l['completed_at']==s['response_completed_at'],'Capture binding')
 aa=read(D/'anchors.json');need(len(aa['html_rows'])==1 and len(aa['pdf_rows'])==3 and len(aa['visual_review'])==2,'Anchor inventory');blocks={'register-row34':' '.join(str(v) for v in target['historical_register_row']['values'])}
 for a in aa['html_rows']:
  t=texts[a['source_id']];i=t.rfind(a['start_marker']);j=t.find(a['end_marker'],i);need(i==a['start_character'] and j==a['end_character'] and i>=0 and j>i and hashlib.sha256(t[i:j].encode()).hexdigest()==a['text_sha256'],'HTML anchor');blocks[a['id']]=t[i:j]
 for a in aa['pdf_rows']:
  t=texts[a['source_id']].split('\f')[a['pdf_page']-1];need(hashlib.sha256(t.encode()).hexdigest()==a['page_text_sha256'],'PDF anchor');blocks[a['id']]=re.sub(r'\s+',' ',t)
 for a in aa['visual_review']:need(sha(Path(a['image_path']))==a['image_sha256'],'Visual input')
 for aid,phrase in [('fund-2023-p9','On 11 May 2023'),('fund-2023-p9','A: Registration No. R1004861'),('fund-2023-p9','3,349,545'),('fund-2023-p9','3,340,210'),('fund-2023-p9','(3,320,925)'),('fund-2023-p9',"$'000"),('trustee-2023-p3','On 11 May 2023'),('trustee-2023-p3','Pool A: Registration No. R1004861'),('statement-p3','Successor Fund Transfer on 12th May 2023'),('apra-results','now closed to new members'),('apra-results','Energy Industries Superannuation Scheme-Pool A Balanced (MySuper)')]:need(phrase in blocks[aid],'Key passage '+aid+': '+phrase)
 fs=read(D/'findings.json');need([f['id'] for f in fs['rows']]==['EIP-F'+str(i) for i in range(1,6)] and all(v is False for k,v in fs.items() if k!='rows'),'Finding scope')
 for f in fs['rows']:need(set(f['source_ids'])<=ids and set(f['anchor_ids'])<=set(blocks) and bool(f['qualification']),'Finding refs')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);previous=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in previous.items() if k!='rows'},'Authority and holds');need([x['finding_id'] for x in dec['rows']]==[x['id'] for x in fs['rows']] and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Acceptance scope')
 sl=read(D/'search-log.json');need(len(sl['queries'])==6 and sl['download_attempts']==logs and sl['successful_downloads']==3 and sl['failed_downloads']==0 and sl['new_access_denials']==[],'Search scope');need(not any(sl[k] for k in ['denied_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Access limits')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['stop_unchanged_search'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['research_register_changes'] and nxt['product_lineage_events_proposed']==[] and not nxt['user_decision_required_now'],'Stop and no application')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in {s.get('url') for s in sources},'Citation')
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Local link '+link);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet inventory')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt outputs')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'predecessor_receipt_reproduced':True,'handover_links_checked_via_predecessor':134,'existing_APRA_row_rechecked_via_predecessor':True,'new_primary_captures':3,'inherited_raw_inputs':2,'fresh_non_workbook_extractions':4,'new_search_queries':6,'pdf_text_pages':3,'html_anchor_groups':1,'new_visually_reviewed_pages':2,'accepted_bounded_findings':5,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'receiving_product_or_cancellation_verified':False,'transfer_date_conflict_resolved':False,'limits':['Scoped hashes, links and selected sources; no full workspace or live database audit.','Two selected new visual pages; HTML text-only.','Temporary working captures are not governed archives.','Same-group reports do not independently verify member transfers; product mapping and 11/12 May conflict remain unresolved.'],'packet_files':outputs,'local_link_targets':links}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
