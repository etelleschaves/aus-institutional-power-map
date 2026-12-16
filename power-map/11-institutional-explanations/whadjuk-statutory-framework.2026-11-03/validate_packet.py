# coding: utf-8
"""Offline scoped verification; not a case-specific legal validity determination."""
from pathlib import Path
from datetime import datetime,date
from html.parser import HTMLParser
import json,hashlib,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'whadjuk-register-search.2026-11-03'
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
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1412,'Inventory')
 for x in base:verify(x)
 prior=json.loads(subprocess.check_output(['python3',str(P/'validate_packet.py')]));need(prior['ok'] and prior==read(P/'verification.json'),'Predecessor receipt reproduction')
 ss=read(D/'sources.json');sources=ss['sources'];ids={s['id'] for s in sources};need(len(sources)==len(ids)==7,'Sources');lr=ss['retrieval_log'];need(sha(Path(lr['path']))==lr['sha256'],'Retrieval log hash');logs=read(Path(lr['path']));need(len(logs)==5,'Downloads');texts={}
 for s,l in zip(sources[:5],logs):
  p=Path(s['path']);tp=Path(s['text_path']);need(sha(p)==s['sha256']==l['sha256'] and p.stat().st_size==s['bytes']==l['bytes'] and sha(tp)==s['text_sha256'],'Raw/text hashes '+s['id']);need(l['status']==200 and l['url']==l['final_url']==s['url'] and l['path']==s['path'] and not s['governed_archive'],'Provenance')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and s['response_started_at']==l['started_at'] and s['response_completed_at']==l['completed_at'],'Actual capture times')
  if s['format']=='pdf':
   t=subprocess.check_output(['pdftotext','-layout',str(p),'-']).decode();need(t.count('\f')==s['pdf_pages']==({'act43':608,'act47':630}[s['id']]),'PDF page count')
  else:
   x=Text();x.feed(p.read_text());t=re.sub(r'\s+',' ',' '.join(x.parts)).strip()
  need(t==tp.read_text(),'Fresh extraction '+s['id']);texts[s['id']]=t
 for s in sources[5:]:need(s['evidence_status']=='reference_only_browser_metadata' and not s['raw_bytes_saved'] and s['source_sha256'] is None and not s['governed_archive'],'Metadata limit')
 aa=read(D/'anchors.json');need(len(aa['pdf_rows'])==18 and len(aa['html_rows'])==5 and len(aa['visual_review'])==3 and len(aa['manual_reference_locators'])==2,'Anchor scope');anchors=set()
 for x in aa['pdf_rows']:
  anchors.add(x['id']);need(digest(texts[x['source_id']].split('\f')[x['pdf_page']-1])==x['page_text_sha256'] and x['printed_page']==(None if x['pdf_page']==1 else x['pdf_page']-28),'PDF anchor '+x['id'])
 for x in aa['html_rows']:
  anchors.add(x['id']);t=texts[x['source_id']]
  if not x.get('whole_text'):
   i=t.rfind(x['start_marker']);j=t.find(x['end_marker'],i);need(i==x['start_character'] and j==x['end_character'] and i>=0 and j>i,'HTML locator');t=t[i:j]
  need(digest(t)==x['text_sha256'],'HTML anchor '+x['id'])
 for x in aa['manual_reference_locators']:anchors.add(x['id']);need(x['source_id'] in ids and not x['raw_hash_bound'],'Metadata locator')
 for x in aa['visual_review']:need(sha(Path(x['image_path']))==x['image_sha256'],'Visual image hash')
 need([(x['source_id'],x['pdf_page']) for x in aa['visual_review']]==[('act43',78),('act47',97),('act47',98)],'Visual scope')
 for sid,n,phrase in [('act43',78,'Registrar must, after the end of the notice period'),('act43',79,'none of the persons making them has satisfied the Registrar'),('act43',90,'in addition to any effect'),('act47',97,'notified to the Registrar in writing by the parties'),('act47',98,'assigned or otherwise transferred'),('act47',98,'as if it did not include any amendments'),('act47',410,'Registrar must update')]:need(phrase in re.sub(r'\s+',' ',texts[sid].split('\f')[n-1]),'Provision '+sid+':'+str(n))
 for sid,phrase in [('amend2017','the Whadjuk People ILUA'),('amend2017','From the commencement of this Act'),('amend2021','25 March 2021'),('amend2021','after the commencement of this item'),('proclamation','fix 25 March 2021')]:need(phrase in texts[sid],'Temporal phrase '+sid)
 fw=read(D/'framework.json');need(len(fw['version_rows'])==2 and len(fw['temporal_rules'])==2,'Version inventory')
 for v in fw['version_rows']:
  need(v['source_id'] in ids and v['metadata_source'] in ids,'Version refs');need(all(date.fromisoformat(v['effective_from'])<=date.fromisoformat(t)<=date.fromisoformat(v['effective_to']) for t in v['target_dates']),'Temporal containment');need(v['identifier'] in texts[v['source_id']].split('\f')[0],'Compilation identifier')
 need(fw['version_rows'][0]['target_dates']==['2018-10-16','2018-10-17'] and fw['version_rows'][1]['target_dates']==['2022-12-06','2022-12-09','2022-12-13'],'Target dates');need(fw['no_case_compliance_determination'] and fw['date_discrepancy']=={'live_register_display':'2018-10-16','WA_account':'2018-10-17','resolved':False},'Preserved conflict')
 fs=read(D/'findings.json');need([f['id'] for f in fs['rows']]==['WL-F'+str(i) for i in range(1,7)] and all(v is False for k,v in fs.items() if k!='rows'),'Finding limits')
 for f in fs['rows']:need(set(f['source_ids'])<=ids and set(f['anchor_ids'])<=anchors and f['qualification'],'Finding refs')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);old=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Mode2 and holds');need([x['finding_id'] for x in dec['rows']]==[f['id'] for f in fs['rows']] and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decisions')
 sl=read(D/'search-log.json');need(len(sl['queries'])==6 and sl['download_attempts']==logs and sl['successful_downloads']==5 and sl['failed_downloads']==0 and sl['new_access_denials']==[],'Search coverage');need(not any(sl[k] for k in ['denied_NNTT_extract_accessed_or_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'No forbidden actions')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not any(nxt[k] for k in ['application_authorized','research_register_changes','user_decision_required_now']),'Next scope')
 links=[];md=(D/'README.md').read_text()
 for token in ['1,412','16 and 17 October 2018','25 March 2021','C2017C00178','C2021C00450']:need(token in md,'Narrative '+token)
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',md):
  if '://' in link:need(link in {s['url'] for s in sources},'Citation '+link)
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Local link '+link);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Output inventory')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Output receipt hashes')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'predecessor_receipt_reproduced':True,'handover_links_checked_via_predecessor':147,'raw_source_hashes_and_fresh_extractions':5,'reference_only_version_metadata_sources':2,'selected_PDF_page_anchors':18,'HTML_range_or_full_text_anchors':5,'selected_visual_page_hashes':3,'target_dates_checked_for_temporal_containment':5,'accepted_bounded_findings':6,'search_queries':6,'successful_downloads':5,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'limits':['Scoped integrity, not full workspace or live database audit.','Effective-range metadata remains reference-only; PDF front matter and exact statutory text are hash-bound.','Three pages visually inspected; no whole-Act visual or legal audit. Temporary copies are not governed archives.','No executed Whadjuk deed, register history, notification or performance proof; displayed-date conflict retained.','Regulations,2017 item14 rules,s24ED(3) instruments and case law not exhaustively reviewed. No independent human review.'],'packet_files':outputs,'local_link_targets':links}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
