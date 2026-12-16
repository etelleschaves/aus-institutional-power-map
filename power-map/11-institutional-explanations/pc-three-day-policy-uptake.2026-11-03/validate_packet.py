# coding: utf-8
"""Read-only integrity validation; reference-only assertions are not source-byte verified."""
from pathlib import Path
from datetime import datetime
import json,hashlib,re,subprocess,sys,importlib.util
D=Path(__file__).resolve().parent;R=D.parents[2];H=R/'power-map/handover-overnight-v15.2026-11-03'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(ok,msg):
  if not ok:errors.append(msg)
 def verify(x):need((R/x['path']).is_file() and sha(R/x['path'])==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1366,'Protected inventory')
 for x in base:verify(x)
 hr=read(H/'verification.json');need(hr['ok'] and hr['local_links_checked']==140 and hr['dated_case_packets_indexed']==57,'Handover metrics')
 for x in hr['output_files']:verify(x)
 for x in hr['local_link_targets']:need((R/x).is_file(),'Handover link '+x)
 sys.dont_write_bytecode=True;spec=importlib.util.spec_from_file_location('extractor',R/'power-map/05-phase2/reform/eiss-lineage.2026-11-03/validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 ss=read(D/'sources.json');sources=ss['sources'];ids={s['id'] for s in sources};need(ids=={'volume1','release','speech','pc-appraisal','act','guidance'} and len(sources)==6,'Sources');texts={};raw=[];refs=[]
 for s in sources:
  if s['evidence_status']=='reference_only_web_reader':
   refs.append(s['id']);need(not s['raw_bytes_saved'] and s['source_sha256'] is None and not s['visual_review'] and not s['governed_archive'],'Reference limits');continue
  raw.append(s['id']);p=Path(s['path']);t=Path(s['text_path']);need(p.is_file() and sha(p)==s['sha256'] and p.stat().st_size==s['bytes'],'Raw '+s['id']);fresh=m.extract(p);need(fresh==t.read_text() and sha(t)==s['text_sha256'],'Fresh '+s['id']);texts[s['id']]=fresh
  a=datetime.fromisoformat(s['response_started_at']);b=datetime.fromisoformat(s['response_completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b and not s['governed_archive'],'Times')
  if s['pdf_pages'] is not None:need(len(fresh.split('\f'))==s['pdf_pages']+1,'PDF pages')
 need(set(raw)=={'volume1','pc-appraisal','act'} and set(refs)=={'release','speech','guidance'},'Capture status')
 old=read(R/'power-map/11-institutional-explanations/pc-childhood-inquiry-process.2026-11-03/sources.json')['sources'][0];need(all(sources[0][k]==v for k,v in old.items()),'Inherited source')
 lr=ss['retrieval_log'];need(sha(Path(lr['path']))==lr['sha256'],'Log hash');logs=read(Path(lr['path']));need(len(logs)==5 and sum(x.get('status')==200 for x in logs)==2,'Download status')
 for sid,l in zip(['release','speech','pc-appraisal','act','guidance'],logs):
  s=next(s for s in sources if s['id']==sid);need(s['url']==l['url'],'Log URL')
  if l.get('status')==200:need(l['final_url']==l['url'] and l['sha256']==s['sha256'] and l['started_at']==s['response_started_at'] and l['completed_at']==s['response_completed_at'],'Capture binding')
  else:need('nodename nor servname' in l['error'] and 'path' not in l and 'status' not in l,'DNS failure status')
 aa=read(D/'anchors.json');need(len(aa['html_rows'])==6 and len(aa['pdf_rows'])==1 and len(aa['visual_review'])==1 and len(aa['manual_reference_locators'])==3,'Anchor inventory');blocks={}
 for a in aa['html_rows']:
  t=texts[a['source_id']];i=t.rfind(a['start_marker']);j=t.find(a['end_marker'],i);need(i==a['start_character'] and j==a['end_character'] and i>=0 and j>i and hashlib.sha256(t[i:j].encode()).hexdigest()==a['text_sha256'],'HTML anchor '+a['id']);blocks[a['id']]=t[i:j]
 for a in aa['pdf_rows']:
  t=texts[a['source_id']].split('\f')[a['pdf_page']-1];need(hashlib.sha256(t.encode()).hexdigest()==a['page_text_sha256'],'PDF anchor');blocks[a['id']]=re.sub(r'\s+',' ',t)
 for a in aa['visual_review']:need(sha(Path(a['image_path']))==a['image_sha256'],'Visual input')
 for a in aa['manual_reference_locators']:need(a['source_id'] in refs and not a['raw_hash_bound'] and bool(a['locator']),'Manual locator')
 anchor_ids=set(blocks)|{a['id'] for a in aa['manual_reference_locators']}
 for aid,phrase in [('report-rec6.1','Recommendation 6.1'),('report-rec6.1','remove the activity test'),('report-rec6.1','$80,000'),('report-rec6.1','$140,000'),('appraisal-body','Further consideration can be given in time to removing the activity test in full'),('act-commencement','1 January 2026'),('act-hours','in relation to any child, is 72'),('act-hours','more than 48 hours'),('act-first-nations','substitute “100”'),('act-application','CCS fortnight that starts on or after'),('act-speech-note','House of Representatives on 5 February 2025 Senate on 13 February 2025')]:need(phrase in blocks[aid],'Key evidence '+aid+': '+phrase)
 fs=read(D/'findings.json');need([f['id'] for f in fs['rows']]==['PCU-F'+str(i) for i in range(1,7)] and all(v is False for k,v in fs.items() if k!='rows'),'Finding scope')
 for f in fs['rows']:need(set(f['source_ids'])<=ids and set(f['anchor_ids'])<=anchor_ids and bool(f['qualification']),'Finding references')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);prior=read(R/'power-map/05-phase2/reform/eiss-product-transfer-search.2026-11-03/decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in prior.items() if k!='rows'},'Attribution and preserved holds');need([x['finding_id'] for x in dec['rows']]==[f['id'] for f in fs['rows']] and all(x['status']=='accepted_bounded_research' for x in dec['rows']),'Decisions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Gates')
 sl=read(D/'search-log.json');need(len(sl['queries'])==4 and sl['download_attempts']==logs and sl['successful_downloads']==2 and sl['failed_downloads']==3 and sl['new_access_denials']==[],'Search coverage');need(not any(sl[k] for k in ['denied_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Access limits')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['research_register_changes'] and not nxt['user_decision_required_now'],'Next task scope')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in {s['url'] for s in sources},'Citation')
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Local link '+link);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==9,'Packet inventory')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt drift')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'handover_links_checked':140,'source_hashes_and_fresh_extractions':3,'inherited_PDF_inputs':1,'new_HTML_captures':2,'reference_only_sources':3,'download_failures_DNS_no_HTTP_status':3,'new_search_queries':4,'html_anchor_groups':6,'PDF_text_and_visually_reviewed_pages':1,'manual_reference_locators_not_hash_verified':3,'accepted_bounded_findings':6,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'full_adoption_or_actual_outcomes_verified':False,'limits':['Scoped preservation, not full workspace/live database or independent legal review.','Three public web-reader references lack raw byte integrity; failed captures not retried.','One selected PDF visual page; HTML text-only, no full-document visual audit.','Temporary captures are not governed archives.','Selected as-made provisions, not complete historical/current framework; actual payment, attendance and causal outcomes unverified.'],'packet_files':outputs,'local_link_targets':links}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
