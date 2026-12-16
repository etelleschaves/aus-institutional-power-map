"""Scoped audit oversight/ASIC2025 surveillance checks; no network calls or excluded-artifact access."""
from pathlib import Path
import hashlib,json,re,sys,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'cpa-historical-framework-act-sa-notifications.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3814,'Scoped inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_apco_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};need(len(urls)==len(ss)==6,'Six exact source identities')
 need(all(x['readable_primary_content'] for x in ss) and sum(x['substantive_content_read'] for x in ss)==5 and sum(x['read_scope']=='metadata_only' for x in ss)==1,'Five selected-text publications and one metadata record')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'No archive claim')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==12 and aa['visual_review']==[],'Twelve selected text/metadata/failure locators, no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and not x['source_hash_bound'],'Locator integrity')
 fs=read(D/'findings.json');ids=['AO'+str(i) for i in range(1,10)];need(fs['research_only'] and fs['original_agenda_section']=='26.1;13' and [x['id'] for x in fs['rows']]==ids,'Finding scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 for k in ['agenda_ref','predecessor_preservation_ref']:verify(fs[k])
 need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No individual exercise/implementation or policy upgrade')
 t=fs['source_fields'];expected={'report':'REP819','report_released':'2025-10-31','surveillance_start':'2024-07-01','surveillance_end':'2025-06-30','AUASB_submission_dated':'2023-10-05','FRC_body_mixed_age_not_current_certification':True,'company_financial_reports_reviewed':254,'company_financial_reporting_surveillances':22,'company_audit_files':10,'company_audit_firms':8,'wider_company_RSE_files':15,'wider_company_RSE_firms':9,'RSE_files_separately_reported':5,'company_findings_counts':{'none':1,'audit_only':1,'audit_and_other':6,'other_only':2},'entities_made_or_agreed_changes':18,'areas_of_concern':19,'random_population_sample':False,'finding_proves_actual_material_misstatement':False,'all_changes_completed':False,'property_proprietary_wording_variation_preserved':True,'panel_small_sample_not_independent_packet_review':True};need(t==expected,'Exact dated cohorts,category/status counts and source/method limits')
 need(sum(t['company_findings_counts'].values())==t['company_audit_files'] and t['company_audit_files']+t['RSE_files_separately_reported']==t['wider_company_RSE_files'],'Compatible cohort/category units')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_restrictions_and_BEEC_uncertainty_preserved','oversight_standard_setting_and_surveillance_separated','role_source_age_and_wording_variation_preserved','cohorts_periods_risk_selection_and_finding_types_distinguished','made_agreed_and_remediation_effectiveness_not_conflated'];negative=['original_Acts_standards_or_current_legal_framework_verified','population_failure_rate_or_individual_misstatement_established','completed_remediation_causal_benefit_or_payment_verified','private_audit_client_or_portal_record_accessed','source_bytes_saved','visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==5 and sl['query_calls']==2 and sl['unique_primary_targets']==6 and sl['readable_primary_publications']==6 and sl['selected_substantive_text_publications']==5 and sl['metadata_only_publications']==1 and sl['guarded_source_operations']==12,'Bounded coverage')
 for k in ['new_access_denials','technical_failed_request_attempts','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages_requested','visual_pages_inspected']:need(sl[k]==0,'Attempts '+k)
 need(sl['failed_source_requests']==[],'No failed body')
 for k in ['pending_current_task_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 need(sl['inherited_BEEC_download_outcome_uncertain'],'Prior transfer uncertainty retained')
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry'] and len(nxt['do_not_blindly_retry'])==106 and nxt['new_stopped_sources']==[] and nxt['new_stop_details']==[] and nxt['source_specific_blocker'] is None,'All106stops, no new body failure')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==4 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[] and nxt['certificate_download_outcome_uncertain'],'Aliases/domain/transfer preserved')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==106 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==[],'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==12 and {x['url'] for x in ops}==urls,'Six sources,12guardedoperations')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])|{x['url'] for x in pf['additional_current_task_restrictions']}|{pf['related_copy_restriction']['url']}
 for x in ops:
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==106 and x['aliases_at_preflight']==4 and x['additional_restrictions_checked']==2 and x['outcome'],'Guarded source operation')
 need(pf['additional_current_task_restrictions']==on['additional_current_task_restrictions']==nxt['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route']==nxt['related_unrequested_policy_copy_route'],'Extra/copy restriction')
 need(pf['unavailable_visual_requests_preserved']==on['unavailable_visual_requests']==nxt['unavailable_visual_requests'],'Prior unavailable renders preserved, none repeated')
 hv=read(R/'power-map/handover-overnight-v144.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3811 and hv['local_links_checked']==1042 and hv['inherited_BEEC_download_outcome_uncertain'],'H144 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H144 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'source_identities':6,'readable_primary_publications':6,'selected_substantive_text_publications':5,'metadata_only_publications':1,'source_operations_preflight_checked':12,'manual_locators':12,'queries':5,'query_calls':2,'new_access_denials':0,'technical_failed_request_attempts':0,'visual_pages_requested':0,'visual_pages_inspected':0,'failed_requests_repeated':0,'new_stopped_primary_targets':0,'retained_total_stopped_primary_targets':106,'retained_total_equivalent_aliases':4,'accepted_bounded_findings':9,'handover_links_rechecked':1042,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'related_copy_recovery_exclusion_preserved':True,'inherited_unavailable_visual_requests_preserved':True,'oversight_standard_setting_surveillance_and_outcomes_distinguished':True,'cohorts_risk_selection_finding_categories_and_made_agreed_status_preserved':True,'role_source_age_and_wording_variation_preserved':True,'original_Acts_standards_current_legal_framework_or_FRC_causal_influence_verified':False,'population_failure_rate_individual_misstatement_or_effective_remediation_verified':False,'actual_payment_consumer_investor_benefit_or_causal_outcome_verified':False,'private_audit_client_or_portal_record_accessed':False,'inherited_BEEC_download_outcome_uncertain':True,'pending_current_task_actions':False,'limits':['Six public publications, five selected-text and one metadata. ASIC publications share data/publisher; not independent corroboration. Two PDFs read at selected passages, no visual/byte archive/full-document audit.','FRC mixed-age page and dated2023AUASBsubmission are attributed roles, not original-law/current2025or2026framework or current-holder certification. No actual FRCdirection/causal influence inferred. Internal property/proprietary variation preserved.','FY2024\u201325company10file/8firm and wider15file/9firm cohorts distinct. Risk-selected key-area findings not population failure rate, proved material misstatement or firm ranking. Mixed made/agreed and planned responses not all completed/effective remediation or causal benefit.','No private workpaper/commentform/client/portal,personal misconduct dossier,sourcebytes/archive/visualreview or externalaction. Scoped inventory/links,not wholeworkspace/livedatabase or independentlegal/auditassurance. Assistantmode2research acceptance,not user/independentreview,policyadoption,canonicalapplication orholdrelease. Allinheritedrestrictions/gaps andBEECuncertainty remain.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
