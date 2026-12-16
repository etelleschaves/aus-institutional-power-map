"""Scoped integrity and evidence-boundary checks, not a live-source or legal audit."""
from pathlib import Path
import hashlib,json,sys,re,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'arc-discovery-selection-funding.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==2862,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_teqsa_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];sids={x['id'] for x in ss};need(len(ss)==len(sids)==5 and all(x['substantive_content_read'] for x in ss),'Source coverage')
 for x in ss:need(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'],'Reference evidence')
 need(next(x for x in ss if x['id']=='renewal-report-duplicate')['evidence_status']=='primary_public_report_duplicate_selected_body','Duplicate scope')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aa['manual_rows'])==len(aids)==10 and aa['visual_review']==[],'Anchors')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and x['analyst_observation'] and not x['source_hash_bound'] and x['pdf_pages']==[],'Reference locator')
 fs=read(D/'findings.json');ids=['TQ'+str(i) for i in range(1,9)];need(fs['research_only'] and fs['original_agenda_section']=='13' and fs['cross_reference_agenda_section']=='15' and [x['id'] for x in fs['rows']]==ids,'Findings')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualification/anchor')
 verify(fs['agenda_ref']);verify(fs['predecessor_preservation_ref']);need(fs['rows'][7]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'Analyst and exercise boundaries')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['reason'] and x['scope'] for x in dec['rows']),'Disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'],'Attribution')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Gates')
 need(dec['recorded_on']=='2026-11-04','Decision record date')
 pr=read(D/'process.json');positive=['research_only', 'identifiers_observed_not_canonical_admission', 'renewal_revocation_SAA_CRICOS_separated', 'duplicate_URLs_not_independent_events', 'partial_SAA_label_and_revoked_condition_both_preserved', 'statutory_bases_explicitly_attributed_to_reports', 'regulatory_satisfaction_not_independent_compliance_audit', 'self_accredited_course_exclusion_preserved', 'inherited_stops_and_gaps_preserved'];negative=['historical_Act_text_verified', 'original_signed_decisions_and_delegate_verified', 'unrestricted_SAA_verified', 'actual_awards_delivery_or_impact_verified', 'source_visual_review_completed', 'canonical_application'];need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process boundary '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==2 and sl['opened_primary_sources']==5 and sl['substantive_primary_sources_read']==5 and sl['duplicate_selected_report_pairs']==1 and sl['reader_technical_errors']==[] and sl['failed_source_requests']==[],'Coverage')
 for k in ['new_access_denials','technical_failed_request_attempts','capture_attempts','successful_captures','failed_captures','screenshot_attempts','visual_pages','source_bytes_saved','accidental_duplicate_technical_requests','denied_source_retries','previously_stopped_direct_requests']:need(sl[k]==0,'Attempt count '+k)
 for k in ['excluded_RSL_artifact_accessed','outreach_upload_publication','bypass_attempted','pending_or_uncertain_actions','applicant_only_documents_accessed']:need(sl[k] is False,'Restriction '+k)
 ts=fs['temporal_scope'];need(ts['observed_on']=='2026-11-04' and ts['reported_renewal_and_revocation_date']=='2024-06-05' and ts['reported_until']=='2031-06-05' and ts['current_SAA_label']=='Yes (partial)' and ts['original_notice_effect_and_publication_times'] is None and not ts['historical_Act_text_read'] and not ts['full_historical_or_latest_rule_chain_verified'],'Temporal/scope limits')
 fields=fs['selected_report_fields'];need(fields['renewal-report']==fields['renewal-report-duplicate'] and fields['renewal-report']['revoked_SAA_broad_field']=='09 Society and Culture','Selected duplicate-body transcription')
 need(fs['source_identifier_observations']=={'ABN_normalised':'95290912141','provider_ID':'PRV12135','CRICOS_code':'01037A','canonical_ID':None},'Identifier observation only')
 nxt=read(D/'next-step.json');oldnext=read(P/'next-step.json')
 need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'],'Next boundary')
 need(len(nxt['do_not_blindly_retry'])==49 and nxt['do_not_blindly_retry']==oldnext['do_not_blindly_retry'] and nxt['new_stopped_sources']==[] and nxt['inherited_stops_preserved'],'Exact inherited stops')
 need(not set(oldnext['do_not_blindly_retry']).intersection({x['url'] for x in ss}),'Inherited stopped targets untouched')
 for k in ['preserved_PLMSP_inspection_gap_ref','preserved_CPTPP_gaps_ref','preserved_ADB_gaps_ref','preserved_NAJP_gaps_ref','preserved_RQ_gaps_ref','preserved_Foreign_Arrangements_gaps_ref','preserved_ARC_gaps_ref']:verify(nxt[k])
 need('TEQSA registration study' in nxt['restricted_surface'] and 'Public HTML/text' in nxt['applicant_only_access_boundary'],'Scope')
 hv=read(R/'power-map/handover-overnight-v76.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==2859 and hv['local_links_checked']==498,'Handover receipt')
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
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'prior_safe_receipt_reproduced':prior==read(P/'verification.json'),'opened_primary_targets':5,'substantive_primary_sources_read':5,'duplicate_selected_report_pairs':1,'manual_locators':10,'selected_PDF_text_pages':0,'queries':2,'captures_attempted':0,'captured_primary_sources':0,'failed_captures':0,'source_hashes':0,'fresh_extractions':0,'screenshot_attempts':0,'visual_PDF_pages':0,'technical_failed_request_attempts':0,'new_access_denials':0,'denied_source_retries':0,'accepted_bounded_findings':8,'handover_links_rechecked':498,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'limits':['Scoped inventory, not whole workspace/live database.','Current register and attributed public decision reports, not original signed instruments/delegate, historical law or independent compliance/outcomes.','Matching selected report bodies not independent decisions/corroboration; revoked condition plus partial SAA label do not establish unrestricted authority.','Course register scope excludes self-accredited courses; absence of applicable decisions is not no courses, no review or no historic conditions. Reference-only HTML, no bytes/hash/archive or visual review.','Mode 2 assistant acceptance, not individual user or independent review; all 49 inherited stops and gaps preserved, no new failure/stop.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
