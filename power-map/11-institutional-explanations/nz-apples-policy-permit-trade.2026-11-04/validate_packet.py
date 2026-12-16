"""Scoped integrity and evidence-boundary checks, not a live-source or legal audit."""
from pathlib import Path
import hashlib,json,sys,re,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'building-ministers-ncc-adoption-boundary.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==2890,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_nz_apple_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];sids={x['id'] for x in ss};need(len(ss)==len(sids)==5 and sum(x['substantive_content_read'] for x in ss)==4,'Source coverage')
 for x in ss:need(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'],'Reference evidence')
 need(next(x for x in ss if x['id']=='2007-memorandum')['PDF_pages_reported_by_reader']==1 and next(x for x in ss if x['id']=='2011-candidate-PDF')['evidence_status']=='PDF_metadata_only_no_readable_lines','PDF boundaries')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aa['manual_rows'])==len(aids)==10 and aa['visual_review']==[],'Anchors')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and x['analyst_observation'] and not x['source_hash_bound'] and x['pdf_pages']==([1] if x['id']=='2007-memo' else []),'Reference locator')
 fs=read(D/'findings.json');ids=['NZ'+str(i) for i in range(1,9)];need(fs['research_only'] and fs['original_agenda_section']=='3' and fs['cross_reference_agenda_sections']==['22'] and [x['id'] for x in fs['rows']]==ids,'Findings')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualification/anchor')
 verify(fs['agenda_ref']);verify(fs['predecessor_preservation_ref']);need(fs['rows'][7]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'Analyst and exercise boundaries')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['reason'] and x['scope'] for x in dec['rows']),'Disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'],'Attribution')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Gates')
 need(dec['recorded_on']=='2026-11-04','Decision record date')
 pr=read(D/'process.json');positive=['research_only', 'analysis_policy_work_plan_permit_trade_separated', 'WTO_and_statutory_account_explicitly_attributed', 'historical_and_current_condition_scopes_distinct', 'lot_and_consignment_sampling_units_preserved', 'consultation_access_not_causal_influence', 'date_labels_preserved_without_silent_reconciliation', 'plant_biosecurity_not_food_safety_assurance', 'metadata_only_candidate_stopped', 'inherited_URL_and_ABCB_domain_stops_preserved'];negative=['original_2011_Director_instrument_verified', 'current_BICON_or_historical_law_verified', 'actual_permits_inspections_trade_or_outcomes_verified', 'scientific_or_food_safety_validation_completed', 'source_visual_review_completed', 'canonical_application'];need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process boundary '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==5 and sl['opened_primary_sources']==5 and sl['substantive_primary_sources_read']==4 and sl['reader_technical_errors']==[] and len(sl['failed_source_requests'])==1 and sl['metadata_only_uninspectable_sources']==1,'Coverage')
 for k in ['new_access_denials','technical_failed_request_attempts','capture_attempts','successful_captures','failed_captures','screenshot_attempts','visual_pages','source_bytes_saved','accidental_duplicate_technical_requests','denied_source_retries','previously_stopped_direct_requests','previously_stopped_domains_requested']:need(sl[k]==0,'Attempt count '+k)
 for k in ['excluded_RSL_artifact_accessed','outreach_upload_publication','bypass_attempted','pending_or_uncertain_actions','applicant_only_documents_accessed']:need(sl[k] is False,'Restriction '+k)
 ts=fs['temporal_scope'];need(ts['observed_on']=='2026-11-04' and ts['current_page_policy_date_label']=='2007-03-27' and ts['summary_Director_determination_label']=='2007-03-26' and ts['government_review_announcement_label']=='2010-11-30' and ts['department_commencement_announcement_label']=='2010-12-07' and ts['original_2011_determination_date'] is None and not ts['date_differences_reconciled'] and not ts['full_historical_or_latest_rule_chain_verified'],'Temporal limits')
 need(fs['historical_design_observations']=={'NZ_sample_fruit_per_lot':600,'Australia_sample_fruit_per_consignment':600,'reported_2011_submissions':65,'actual_inspection_verified':False,'universal_1200_per_consignment_inferred':False},'Historical sampling units and access counts')
 nxt=read(D/'next-step.json');oldnext=read(P/'next-step.json');newurls=[x['url'] for x in sl['failed_source_requests']]
 need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'],'Next boundary')
 need(len(nxt['do_not_blindly_retry'])==52 and nxt['do_not_blindly_retry']==oldnext['do_not_blindly_retry']+newurls and nxt['new_stopped_sources']==sl['failed_source_requests'] and nxt['inherited_stops_preserved'],'Exact inherited/new URL stops')
 need(nxt['do_not_access_domains']==oldnext['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Domain stop preserved')
 need(not set(oldnext['do_not_blindly_retry']).intersection({x['url'] for x in ss}) and not any('abcb.gov.au' in x['url'] for x in ss),'Inherited/domain targets untouched')
 for k in ['preserved_PLMSP_inspection_gap_ref','preserved_CPTPP_gaps_ref','preserved_ADB_gaps_ref','preserved_NAJP_gaps_ref','preserved_RQ_gaps_ref','preserved_Foreign_Arrangements_gaps_ref','preserved_ARC_gaps_ref','preserved_TEQSA_gaps_ref','preserved_BMM_gaps_ref']:verify(nxt[k])
 need('NZ-apple policy study' in nxt['restricted_surface'] and 'Public HTML/PDF' in nxt['applicant_only_access_boundary'],'Scope')
 hv=read(R/'power-map/handover-overnight-v78.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==2887 and hv['local_links_checked']==514,'Handover receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'Handover link '+p)
 links=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in {u for s in ss for u in [s['url'],s.get('resolved_url')] if u},'Citation '+t)
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Link '+t);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'prior_safe_receipt_reproduced':prior==read(P/'verification.json'),'opened_primary_targets':5,'substantive_primary_sources_read':4,'manual_locators':10,'selected_PDF_text_pages':1,'queries':5,'captures_attempted':0,'captured_primary_sources':0,'failed_captures':0,'source_hashes':0,'fresh_extractions':0,'screenshot_attempts':0,'visual_PDF_pages':0,'technical_failed_request_attempts':0,'metadata_only_uninspectable_sources':1,'new_access_denials':0,'denied_source_retries':0,'accepted_bounded_findings':8,'handover_links_rechecked':514,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'limits':['Scoped inventory, not whole workspace/live database.','DAFF historical account and original2007memo text, not original Director instruments, statutory/WTO verification, scientific validation or current BICON advice.','Policy/possible permits/inspection design not actual work-plan approval, permits, inspections, shipments or outcomes. Date differences unresolved; consultation not causal influence.','Candidate2011PDF metadata-only, no readable contents or reviewed pages; stopped, no denial/retry. Reference-only, no source bytes/hash/archive or visual review.','Mode2 assistant acceptance, not individual user/independent review;51inheritedURLstops and ABCB domain preserved plus one new metadata-only inspection stop.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
