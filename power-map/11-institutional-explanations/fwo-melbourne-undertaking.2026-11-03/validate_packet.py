# coding: utf-8
from pathlib import Path
from datetime import datetime
import json,hashlib,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'ausgrid-statutory-framework-search.2026-11-03';H=R/'power-map/handover-overnight-v20.2026-11-03'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(ok,msg):
  if not ok:errors.append(msg)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1521,'Inventory')
 for x in base:verify(x)
 prior=json.loads(subprocess.check_output(['python3',str(P/'validate_packet.py')]));need(prior['ok'] and prior==read(P/'verification.json'),'Predecessor receipt')
 hv=read(H/'verification.json');need(hv['ok'] and hv['protected_files_checked']==1518 and hv['local_links_checked']==179,'Handover receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link '+p)
 ss=read(D/'sources.json');sources=ss['sources'];ids={s['id'] for s in sources};need(ids=={'release','undertaking'} and len(sources)==2,'Sources');verify(ss['retrieval_log']);logs=read(Path(ss['retrieval_log']['path']));need(len(logs)==2,'Capture attempts')
 for s,l in zip(sources,logs):
  need(s['url']==l['url'] and s['url'].startswith('https://www.fairwork.gov.au/') and not s['source_bytes_saved'] and s['source_sha256'] is None and not s['governed_archive'],'Source limits')
  need('nodename nor servname provided' in l['error'] and not any(k in l for k in ['path','bytes','sha256','status']),'DNS failure/no captured bytes')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b,'Capture chronology')
 need([s['PDF_pages_reported_by_reader'] for s in sources]==[None,31],'Reader page count')
 need(not any(p.suffix in ['.pdf','.html','.txt','.png'] for p in Path(ss['retrieval_log']['path']).parent.iterdir()),'No source or visual files')
 aa=read(D/'anchors.json');anchors={a['id'] for a in aa['manual_rows']};pages={p for a in aa['manual_rows'] for p in a['pdf_pages']};need(len(aa['manual_rows'])==len(anchors)==12 and len(pages)==13 and aa['visual_review']==[],'Manual anchor scope')
 for a in aa['manual_rows']:need(a['source_id'] in ids and not a['source_hash_bound'] and a['locator'] and a['analyst_observation'] and all(1<=p<=31 for p in a['pdf_pages']),'Manual reference')
 fs=read(D/'findings.json');need([f['id'] for f in fs['rows']]==['FWOUOM-F'+str(i) for i in range(1,7)] and all(v is False for k,v in fs.items() if k!='rows'),'Finding limits')
 for f in fs['rows']:need(set(f['source_ids'])<=ids and set(f['anchor_ids'])<=anchors and f['qualification'],'Finding references')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);old=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority/holds');need([r['finding_id'] for r in dec['rows']]==[f['id'] for f in fs['rows']] and all(r['status']=='accepted_bounded_research' and 'reference-only' in r['scope'] for r in dec['rows']),'Acceptance scope')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(g['status']=='not_satisfied_by_this_draft' for g in gates),'Gates');need(len(dec['retained_holds'])==11 and not dec['holds_released'],'Holds')
 me=read(D/'mechanism.json')
 for x in me['selection_refs']:verify(x)
 need([r['value'] for r in me['amounts']]==[72,3.6,600000,105] and [r['unit'] for r in me['amounts']]==['AUD million','AUD million','AUD','AUD million'] and all(not r['actual_payment_independently_verified'] for r in me['amounts']),'Amount scope')
 need([r['date'] for r in me['dates']]==['2024-11-21','2024-12-09','2025-05-31','2025-08-31'] and me['research_only'] and me['canonical_edges_proposed']==[],'Date/scope')
 sl=read(D/'search-log.json');need(sl['download_attempts']==logs and sl['successful_downloads']==0 and sl['failed_downloads']==2 and sl['new_access_denials']==[] and len(sl['queries'])==2 and len(sl['screenshot_attempts'])==2,'Access scope');need(not any(sl[k] for k in ['failed_downloads_retried','denied_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Access boundaries')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not any(nxt[k] for k in ['application_authorized','research_register_changes','user_decision_required_now']),'Next scope')
 links=[]
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' not in link:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Local link '+link);links.append(str(p.relative_to(R)))
  else:need(link in {s['url'] for s in sources},'Citation '+link)
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet inventory')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt hashes')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'predecessor_receipt_reproduced':True,'revision20_links_checked':179,'reference_only_primary_sources':2,'manual_reference_locators':12,'distinct_PDF_text_pages_located':13,'raw_source_hashes_or_fresh_extractions':0,'visual_pages_reviewed':0,'failed_DNS_capture_attempts':2,'unsupported_DOCX_reader_attempts':1,'screenshot_attempts_without_inspectable_images':2,'new_access_denials':0,'accepted_bounded_findings':6,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Scoped inventory, not full workspace/live database audit.','Two reference-only primary sources; no source bytes/fresh extraction or visual verification.','Reader text has gaps; redactions not reconstructed and exact commencement/signatures unverified.','No independent statutory, court-docket, payment, implementation or compliance validation.','Assistant delegated acceptance; no individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
