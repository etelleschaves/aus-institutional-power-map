# coding: utf-8
from pathlib import Path
from datetime import datetime
from decimal import Decimal
import json,hashlib,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'fwo-melbourne-statutory-framework.2026-11-03';H=R/'power-map/handover-overnight-v21.2026-11-03'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(ok,msg):
  if not ok:errors.append(msg)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1546,'Inventory')
 for x in base:verify(x)
 prior=json.loads(subprocess.check_output(['python3',str(P/'validate_packet.py')]));need(prior['ok'] and prior==read(P/'verification.json'),'Predecessor receipt')
 hv=read(H/'verification.json');need(hv['ok'] and hv['protected_files_checked']==1543 and hv['local_links_checked']==185 and hv['dated_case_packets_indexed']==72,'Handover receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link '+p)
 ss=read(D/'sources.json');sources=ss['sources'];ids={s['id'] for s in sources};need(ids=={'report-page','corrigendum','order','invoice-april','invoice-june','draft'} and len(sources)==6,'Sources');verify(ss['retrieval_log']);logs=read(Path(ss['retrieval_log']['path']));need(len(logs)==3,'Capture attempts')
 for s in sources:need(s['url'].startswith('https://robodebt.royalcommission.gov.au/') and s['evidence_status']=='reference_only_official_web_reader' and not s['source_bytes_saved'] and s['source_sha256'] is None and not s['governed_archive'],'Source limits')
 need([s['PDF_pages_reported_by_reader'] for s in sources]==[None,1,4,2,2,76],'Reader page counts')
 for l in logs:
  need(l['url'].startswith('https://robodebt.royalcommission.gov.au/') and l['error']=='The read operation timed out' and not any(k in l for k in ['path','bytes','sha256','status']),'Timeout/no bytes')
  a=datetime.fromisoformat(l['started_at']);b=datetime.fromisoformat(l['completed_at']);need(a.tzinfo is not None and b.tzinfo is not None and a<=b,'Capture chronology')
 need(not any(p.suffix in ['.pdf','.html','.txt','.png'] for p in Path(ss['retrieval_log']['path']).parent.iterdir()),'No source/visual files')
 aa=read(D/'anchors.json');anchors={a['id'] for a in aa['manual_rows']};pages={(a['source_id'],p) for a in aa['manual_rows'] for p in a['pdf_pages']};need(len(anchors)==len(aa['manual_rows'])==10 and len(pages)==12 and aa['visual_review']==[],'Anchor scope');counts={s['id']:s['PDF_pages_reported_by_reader'] for s in sources}
 for a in aa['manual_rows']:need(a['source_id'] in ids and not a['source_hash_bound'] and a['locator'] and a['analyst_observation'] and all(1<=p<=counts[a['source_id']] for p in a['pdf_pages']),'Manual locator')
 fs=read(D/'findings.json');fids=[f['id'] for f in fs['rows']];need(fids==['RBPWC-F'+str(i) for i in range(1,6)] and all(v is False for k,v in fs.items() if k!='rows'),'Finding scope')
 for f in fs['rows']:need(set(f['anchor_ids'])<=anchors and f['qualification'],'Finding references')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);old=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority/holds');need([r['finding_id'] for r in dec['rows']]==fids and all(r['status']=='accepted_bounded_research' and 'Reference-only' in r['scope'] for r in dec['rows']),'Acceptance scope')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(g['status']=='not_satisfied_by_this_draft' for g in gates),'Gates');need(len(dec['retained_holds'])==11 and not dec['holds_released'],'Holds')
 me=read(D/'mechanism.json')
 for x in me['selection_refs']:verify(x)
 need([r['number'] for r in me['invoices']]==['37033779','37047704'] and [r['date'] for r in me['invoices']]==['2017-04-28','2017-06-07'],'Invoice identities/dates')
 for v in me['invoices']:
  need(v['reference']=='8200022536' and Decimal(v['net_AUD'])+Decimal(v['GST_AUD'])==Decimal(v['gross_AUD'])==Decimal('469622.45'),'Invoice arithmetic')
  need(datetime.fromisoformat(v['date'])<datetime.fromisoformat(v['due']),'Invoice due chronology')
 need(sum(Decimal(v['gross_AUD']) for v in me['invoices'])==Decimal(me['derived_gross_sum_AUD'])==Decimal('939244.90') and not me['derived_sum_is_expenditure'],'Sum/not expenditure')
 dx=me['order_extraction_discrepancy'];need(Decimal(dx['per_milestone_net_display'])+Decimal(dx['per_milestone_GST_display'])==Decimal(dx['arithmetic_net_plus_GST']) and Decimal(dx['per_milestone_gross_display'])-Decimal(dx['arithmetic_net_plus_GST'])==Decimal(dx['difference_to_displayed_gross'])==Decimal('.01') and dx['invoice_net_and_GST_differ'],'Unresolved discrepancy arithmetic')
 need(me['research_only'] and me['canonical_edges_proposed']==[],'Mechanism scope')
 sl=read(D/'search-log.json');need(sl['download_attempts']==logs and sl['successful_downloads']==0 and sl['failed_downloads']==3 and sl['new_access_denials']==[] and len(sl['screenshot_attempts'])==4,'Access counts');need(not any(sl[k] for k in ['failed_downloads_retried','denied_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Access boundaries')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and len(nxt['new_public_leads'])==3 and not any(nxt[k] for k in ['application_authorized','research_register_changes','user_decision_required_now']),'Next scope')
 links=[];urls={s['url'] for s in sources}|{s['landing_url'] for s in sources if s['landing_url']}
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' not in link:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Local link '+link);links.append(str(p.relative_to(R)))
  else:need(link in urls,'Citation '+link)
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet inventory')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt hashes')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'Melbourne_predecessor_receipt_reproduced':True,'revision21_links_checked':185,'reference_only_material_sources':6,'manual_reference_locators':10,'distinct_PDF_source_pages_located':12,'raw_source_hashes_or_fresh_extractions':0,'visual_pages_reviewed':0,'failed_timeout_capture_attempts':3,'web_reader_size_limit_failures':1,'screenshot_attempts_without_inspectable_images':4,'new_access_denials':0,'accepted_bounded_findings':5,'decimal_invoice_and_discrepancy_arithmetic_checked':True,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Scoped inventory, not full workspace/live database audit.','Six reference-only material sources; no raw bytes/fresh extraction or visual verification.','Report volume2 body inaccessible; no substantive Commission finding claimed.','No execution/delegation, exact purchase-order mapping, customer acceptance, payment/refund or performance validation.','Order net/GST extraction discrepancy and draft date layers retained.','Assistant delegated acceptance, no individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
