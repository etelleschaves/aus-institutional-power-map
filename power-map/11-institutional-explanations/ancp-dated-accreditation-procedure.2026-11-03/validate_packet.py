"""Validate scoped preservation, review attribution and evidence limits; no live source audit."""
from pathlib import Path
import hashlib,json,sys,re,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'ancp-accreditation-allocation.2026-11-03'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==2708,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_ancp_procedure_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];sids={s['id'] for s in ss};need(len(ss)==len(sids)==4,'Sources')
 for s in ss:need(s['evidence_status']=='reference_only_primary_web_reader' and not s['source_bytes_saved'] and s['source_sha256'] is None and not s['governed_archive'],'Reference evidence')
 aa=read(D/'anchors.json');need(len(aa['manual_rows'])==20 and aa['visual_review']==[],'Anchors');aids={a['id'] for a in aa['manual_rows']};pagekeys=set()
 for a in aa['manual_rows']:
  need(a['source_id'] in sids and a['locator'] and a['analyst_observation'] and not a['source_hash_bound'],'Anchor attribution')
  for p in a['pdf_pages']:
   need(1<=p<=next(s['PDF_pages_reported_by_reader'] for s in ss if s['id']==a['source_id']),'Page range');pagekeys.add((a['source_id'],p))
 fs=read(D/'findings.json');ids=['ACPD'+str(i) for i in range(1,11)];need(fs['research_only'] and fs['original_agenda_section']=='54' and fs['bounded_question'] and [f['id'] for f in fs['rows']]==ids,'Findings')
 for f in fs['rows']:need(f['qualification'] and set(f['anchor_ids'])<=aids,'Finding qualification/reference')
 verify(fs['agenda_ref']);verify(fs['predecessor_preservation_ref']);need(fs['rows'][9]['claim_type']=='analyst_recommendation','Recommendation attribution')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k!='rows'}=={k:v for k,v in old.items() if k!='rows'},'Authority/holds')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['reason'] and x['scope'] for x in dec['rows']),'Disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'],'Attribution')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Gates')
 pr=read(D/'process.json');positive=['research_only', 'criteria_and_process_transition_separated', 'old_role_labels_not_current_identity', 'review_recommendation_decision_separated', 'agreement_certification_and_plan_approval_separated', 'cash_match_not_rde_inkind', 'initial_invoice_vs_final_approval_preserved', 'predecessor_qualifications_explicit', 'email_and_portal_boundary_preserved', 'inherited_stops_preserved']
 need(set(pr)==set(positive+['complete_2025_manual_retrieved','actual_individual_award_verified','actual_match_payment_verified','source_visual_review_completed','canonical_application']),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process boundary '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==2 and sl['opened_primary_sources']==4 and sl['substantive_primary_sources_read']==4 and sl['reader_technical_errors']==[] and sl['failed_source_requests']==[],'Coverage')
 need(sum(x['substantive_content_read'] for x in ss)==4,'Readable sources')
 for k in ['new_access_denials','technical_failed_request_attempts','capture_attempts','successful_captures','failed_captures','screenshot_attempts','visual_pages','source_bytes_saved','accidental_duplicate_technical_requests','denied_source_retries','previously_stopped_direct_requests']:need(sl[k]==0,'No attempt '+k)
 for k in ['excluded_RSL_artifact_accessed','outreach_upload_publication','bypass_attempted','pending_or_uncertain_actions','applicant_only_documents_accessed']:need(sl[k] is False,'Restriction '+k)
 ts=fs['temporal_scope'];need(ts['old_guidance_label']=='June 2018' and ts['programme_manual_label']=='2026-27' and ts['calendar_2026_criteria']==['2018','2025'] and ts['calendar_2026_process']=='2025 guidance' and not ts['complete_2025_guidance_retrieved'] and not ts['exact_issue_commencement_and_historical_bytes_verified'],'Temporal limits')
 need(len(fs['predecessor_qualifications'])==3 and any('ANCP5' in x['finding_ids'] for x in fs['predecessor_qualifications']),'Predecessor qualification')
 need(all(v is False for v in fs['stage_boundaries'].values()),'Unverified stages')
 nxt=read(D/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'],'Next boundary')
 need(len(nxt['do_not_blindly_retry'])==44 and nxt['inherited_stops_preserved'] and set(read(P/'next-step.json')['do_not_blindly_retry'])<=set(nxt['do_not_blindly_retry']),'Stops preserved')
 need(nxt['new_stopped_sources']==[] and set(nxt['do_not_blindly_retry'])==set(read(P/'next-step.json')['do_not_blindly_retry']),'Inherited stops exact; no new stop')
 need(not set(read(P/'next-step.json')['do_not_blindly_retry']).intersection({s['url'] for s in ss}),'Inherited targets untouched')
 hd=R/'power-map/handover-overnight-v66.2026-11-03';hv=read(hd/'verification.json');need(hv['ok'] and hv['protected_files_checked']==2694 and hv['local_links_checked']==426,'Handover receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link '+p)
 links=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in {s['url'] for s in ss},'Citation '+t)
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Link '+t);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-03','errors':errors,'protected_files_checked':len(base),'prior_safe_receipts_reproduced':prior==read(P/'verification.json'),'opened_primary_targets':4,'substantive_primary_sources_read':4,'manual_locators':20,'selected_PDF_text_pages':len(pagekeys),'queries':2,'captures_attempted':0,'captured_primary_sources':0,'source_hashes':0,'fresh_extractions':0,'screenshot_attempts':0,'visual_PDF_pages':0,'technical_failed_request_attempts':0,'new_access_denials':0,'denied_source_retries':0,'accepted_bounded_findings':10,'handover_links_rechecked':426,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'limits':['Scoped inventory, not whole workspace/live database.','Dated text labels and current transition, not full 2025 guidance, historical source bytes, complete amendment hierarchy or visual verification.','Predecessor entry/matching/payment scopes explicitly qualified; no individual authority, award, approved contribution, signed contract, invoice, payment or outcome verified.','Mode 2 assistant acceptance, not individual user or independent review.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
