# coding: utf-8
from pathlib import Path
import json,hashlib,re,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'robodebt-pwc-order-invoices.2026-11-03';H=R/'power-map/handover-overnight-v21.2026-11-03'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(ok,msg):
  if not ok:errors.append(msg)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==1557,'Inventory')
 for x in base:verify(x)
 prior=json.loads(subprocess.check_output(['python3',str(P/'validate_packet.py')]));need(prior['ok'] and prior==read(P/'verification.json'),'Predecessor receipt')
 hv=read(H/'verification.json');need(hv['ok'] and hv['local_links_checked']==185,'Handover receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link '+p)
 ss=read(D/'sources.json');sources=ss['sources'];ids={s['id'] for s in sources};need(ids=={'order-transmittal','order-response','invoice-email'} and len(sources)==3,'Sources');verify(ss['predecessor_source_ref'])
 need([s['exhibit'] for s in sources]==['4-6761','4-6763','4-6665'] and [s['PDF_pages_reported_by_reader'] for s in sources]==[1,2,1],'Exhibit/page identities')
 need([s['email_date'] for s in sources]==['2017-02-14','2017-02-14','2017-06-07'] and [s['landing_publication_date'] for s in sources]==['2023-03-06','2023-03-06','2023-03-03'],'Source date layers')
 for s in sources:need(s['url'].startswith('https://robodebt.royalcommission.gov.au/system/files/exhibit/') and s['landing_url'].startswith('https://robodebt.royalcommission.gov.au/publications/') and s['evidence_status']=='reference_only_official_web_reader' and not s['source_bytes_saved'] and s['source_sha256'] is None and not s['governed_archive'],'Source limits')
 aa=read(D/'anchors.json');anchors={a['id'] for a in aa['manual_rows']};pages={(a['source_id'],p) for a in aa['manual_rows'] for p in a['pdf_pages']};need(len(anchors)==len(aa['manual_rows'])==6 and len(pages)==4 and aa['visual_review']==[],'Anchor scope');counts={s['id']:s['PDF_pages_reported_by_reader'] for s in sources}
 for a in aa['manual_rows']:need(a['source_id'] in ids and not a['source_hash_bound'] and a['locator'] and a['analyst_observation'] and all(1<=p<=counts[a['source_id']] for p in a['pdf_pages']),'Manual locator')
 inherited_anchors={a['id'] for a in read(P/'anchors.json')['manual_rows']}
 fs=read(D/'findings.json');fids=[f['id'] for f in fs['rows']];need(fids==['RBPWCC-F'+str(i) for i in range(1,5)],'Findings')
 for f in fs['rows']:need(set(f['anchor_ids'])<=anchors and set(f['predecessor_anchor_ids'])<=inherited_anchors and f['qualification'],'Finding references')
 positives=['reported_execution_process_strengthened','invoice_email_document_association_supported'];need(all(fs[k] for k in positives) and all(v is False for k,v in fs.items() if k not in positives+['rows']),'Finding limits')
 dec=read(D/'decisions.json');verify(dec['authority_ref']);old=read(P/'decisions.json');need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority/holds');need([r['finding_id'] for r in dec['rows']]==fids and all(r['status']=='accepted_bounded_research' and 'Reference-only' in r['scope'] for r in dec['rows']),'Acceptance scope')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(g['status']=='not_satisfied_by_this_draft' for g in gates),'Gates');need(len(dec['retained_holds'])==11 and not dec['holds_released'],'Holds')
 co=read(D/'comparison.json');me=read(P/'mechanism.json')
 for k in ['predecessor_anchors_ref','predecessor_findings_ref','predecessor_mechanism_ref']:verify(co[k])
 for new,old in [('inherited_invoices','invoices'),('inherited_derived_gross_sum_AUD','derived_gross_sum_AUD'),('inherited_order_extraction_discrepancy','order_extraction_discrepancy')]:need(co[new]==me[old],'Inherited data '+new)
 need(co['reference_crosswalk']['order']=='D281020851' and co['reference_crosswalk']['invoice_reference']=='8200022536' and co['reference_crosswalk']['status']=='unresolved','Crosswalk')
 need(len(co['stages'])==7 and co['stages'][3]['status']==co['stages'][5]['status']==co['stages'][6]['status']=='unverified' and not co['new_fee_or_payment_evidence'] and co['research_only'] and co['canonical_edges_proposed']==[],'Stage limits')
 need(co['phase_labels']['email']=='BPI - Phase 1 work' and co['phase_labels']['invoice']=='Final invoice (50%) for Phase 4 deliverables' and co['corporate_labels']['email_signature']=='PricewaterhouseCoopers Consulting (Australia) Pty Limited' and co['corporate_labels']['invoice_and_order']=='PricewaterhouseCoopers ABN 52 780 433 757','Unresolved source labels')
 sl=read(D/'search-log.json');verify(sl['inherited_access_limits_ref']);need(sl['web_reads']=={'indexes':2,'landing_pages':3,'PDFs':3} and sl['local_download_attempts']==sl['screenshot_attempts']==0 and sl['new_access_denials']==[],'Access counts')
 need(not any(sl[k] for k in ['failed_downloads_retried','denied_sources_retried','bypass_attempted','outreach_upload_publication','pending_or_uncertain_actions']),'Access boundaries')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not any(nxt[k] for k in ['application_authorized','research_register_changes','user_decision_required_now']),'Next scope')
 links=[];urls={s['url'] for s in sources}|{s['landing_url'] for s in sources}
 for link in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in link:need(link in urls,'Citation '+link)
  else:
   p=(D/link).resolve();need(p.is_file() or p==D/'verification.json','Local link '+link);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Packet inventory')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Receipt hashes')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'predecessor_receipt_reproduced':True,'revision21_links_checked':185,'reference_only_new_PDF_sources':3,'manual_reference_locators':6,'distinct_PDF_source_pages_located':4,'raw_source_hashes_or_fresh_extractions':0,'visual_pages_reviewed':0,'local_capture_or_screenshot_attempts':0,'new_access_denials':0,'accepted_bounded_findings':4,'inherited_invoice_and_GST_discrepancy_data_unchanged':True,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'local_links_checked':len(links),'local_link_targets':links,'limits':['Scoped inventory, not full workspace/live database audit.','Three reference-only new PDFs; no raw bytes/fresh extraction or visual verification.','Supplier signature report/internal routing, not original signed attachment or Commonwealth countersignature.','No actual delegation, legal formation, exact purchase-order mapping, deliverable acceptance or payment verification.','GST, phase labels and corporate labels unresolved; no substantive Commission report conclusion claimed.','Assistant delegated acceptance, no individual user or independent review.'],'packet_files':outputs}
if __name__=='__main__':
 r=check();print(json.dumps(r,indent=2));sys.exit(0 if r['ok'] else 1)
