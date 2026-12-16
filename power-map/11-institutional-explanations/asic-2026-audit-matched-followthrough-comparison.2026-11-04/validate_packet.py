"""Scoped ASIC2026 matched-followthrough comparison checks; no network calls or excluded-artifact access."""
from pathlib import Path
import hashlib,json,re,sys,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'audit-oversight-roles-asic-2025-surveillance-boundaries.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3828,'Scoped inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_apco_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};need(len(urls)==len(ss)==4,'Four exact source identities')
 need(all(x['readable_primary_content'] for x in ss) and sum(x['substantive_content_read'] for x in ss)==3 and sum(x['read_scope']=='metadata_only' for x in ss)==1,'Three selected-text publications and one metadata record')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'No archive claim')
 need(ss[2]['pdf_pages']==46 and ss[3]['pdf_pages']==37,'Original report page counts')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==12 and aa['visual_review']==[],'Twelve selected text/metadata/failure locators, no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and not x['source_hash_bound'],'Locator integrity')
 fs=read(D/'findings.json');ids=['AF'+str(i) for i in range(1,10)];need(fs['research_only'] and fs['original_agenda_section']=='26.1;13' and [x['id'] for x in fs['rows']]==ids,'Finding scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 for k in ['agenda_ref','predecessor_preservation_ref']:verify(fs[k])
 need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No individual exercise/implementation or policy upgrade')
 t=fs['source_fields'];expected={'prior_report':'REP819','new_report':'REP842','new_report_released':'2026-10-29','new_surveillance_start':'2025-07-01','new_surveillance_end':'2026-06-30','planned_2025_26_files':{'company':20,'RSE':5,'total':25},'reported_2025_26_files':{'company':19,'RSE':6,'total':25},'company_selection':{'report_concern':6,'independence_concern':3,'random':10},'company_finding_categories':{'none':4,'audit_only':3,'audit_and_other':9,'other_only':3},'company_comment_forms':15,'firms_receiving_company_comment_forms':11,'individual_findings':{'audit':17,'other':25,'total':42},'proposed_remedies_for_findings':{'audit':17,'other':23},'auditors_reported_already_took_action':7,'earlier_819_case_completion_established':False,'separate_817_link_explicit':True,'future_completion_evidence_reporting_period':'2026-27','exact_destination_known_before_initial_PDF_click':False,'publisher_link_identity_preflight_and_post_resolution_check_recorded':True};need(t==expected,'Exact dated units,proposed/reported status and preflight limitations')
 need(sum(t['company_selection'].values())==sum(t['company_finding_categories'].values())==19 and t['individual_findings']['audit']+t['individual_findings']['other']==42,'Count units internally consistent')
 cmp=fs['comparison'];need(len(cmp)==9 and [x['2024_25'] for x in cmp]==[254,22,10,15,5,8,18,19,9] and [x['2025_26'] for x in cmp]==[311,30,19,25,6,12,16,20,15] and all(x['unit'] and x['qualification'] for x in cmp),'Qualified separate-year metric pairs')
 matched=fs['matched_followthrough'];need(len(matched)==5 and all(not x['case_completion_established'] and x['prior_item'] and x['later_observation'] and x['classification'] for x in matched),'Five limited matching dispositions,not case closure')
 priorfields=read(P/'findings.json')['source_fields'];need(priorfields['report']=='REP819' and priorfields['company_audit_files']==10 and priorfields['wider_company_RSE_files']==15 and priorfields['entities_made_or_agreed_changes']==18 and priorfields['areas_of_concern']==19,'Frozen comparison baseline')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_source_requests_preflighted_against_stops','publisher_link_identity_and_exact_URL_preflight_distinguished','inherited_restrictions_and_BEEC_uncertainty_preserved','periods_company_RSE_files_firms_forms_findings_separated','changed_selection_and_mixed_action_status_preserved','REP817_link_not_prior_REP819_case_closure','reported_action_proposal_completion_and_effectiveness_separated','unmatched_search_not_non_remediation_inferred'];negative=['all_prior_819_cases_closed_or_effective_remediation_verified','population_failure_rate_or_controlled_quality_trend_established','private_audit_client_or_portal_record_accessed','future_automation_created','source_bytes_saved','visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==5 and sl['query_calls']==3 and sl['unique_primary_targets']==4 and sl['readable_primary_publications']==4 and sl['selected_substantive_text_publications']==3 and sl['metadata_only_publications']==1 and sl['guarded_source_operations']==10,'Bounded coverage')
 for k in ['new_access_denials','technical_failed_request_attempts','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages_requested','visual_pages_inspected']:need(sl[k]==0,'Attempts '+k)
 need(sl['failed_source_requests']==[] and sl['exact_destination_preflighted_operations']==9 and sl['publisher_identity_link_preflighted_operations']==1,'No failed body,truthful link preflight')
 need(sl['text_search']['report']=='REP842' and sl['text_search']['pattern']=='819' and sl['text_search']['extracted_text_lines']==1498 and sl['text_search']['result']=='No matching text found' and sl['text_search']['scope'],'Bounded unsuccessful matching search,not no remediation')
 for k in ['pending_current_task_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 need(sl['inherited_BEEC_download_outcome_uncertain'],'Prior transfer uncertainty retained')
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry'] and len(nxt['do_not_blindly_retry'])==106 and nxt['new_stopped_sources']==[] and nxt['new_stop_details']==[] and nxt['source_specific_blocker'] is None,'All106stops,no new body failure')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==4 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[] and nxt['certificate_download_outcome_uncertain'],'Aliases/domain/transfer preserved')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==106 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==[],'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==10 and {x['url'] for x in ops}==urls,'Four sources,ten guarded operations')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])|{x['url'] for x in pf['additional_current_task_restrictions']}|{pf['related_copy_restriction']['url']}
 for i,x in enumerate(ops):
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==106 and x['aliases_at_preflight']==4 and x['additional_restrictions_checked']==2 and x['outcome'],'Guarded source operation')
  if i==2:need(x['publisher_link_source_url']==ss[1]['url'] and x['publisher_link_id']==33 and x['exact_destination_exposed_before_request'] is False and x['preflight_method'] and x['resolved_destination_checked_against_stops_after_request'] is True and x['url']==ss[2]['url'],'Initial publisher-identity preflight not invented exact-URL preflight')
 need(pf['additional_current_task_restrictions']==on['additional_current_task_restrictions']==nxt['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route']==nxt['related_unrequested_policy_copy_route'],'Extra/copy restriction')
 need(pf['unavailable_visual_requests_preserved']==on['unavailable_visual_requests']==nxt['unavailable_visual_requests'],'Prior unavailable renders preserved,none repeated')
 hv=read(R/'power-map/handover-overnight-v145.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3825 and hv['local_links_checked']==1050 and hv['inherited_BEEC_download_outcome_uncertain'],'H145 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H145 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'source_identities':4,'readable_primary_publications':4,'selected_substantive_text_publications':3,'metadata_only_publications':1,'source_operations_preflight_checked':10,'exact_destination_preflighted_operations':9,'publisher_identity_link_preflighted_operations':1,'manual_locators':12,'queries':5,'query_calls':3,'new_access_denials':0,'technical_failed_request_attempts':0,'visual_pages_requested':0,'visual_pages_inspected':0,'failed_requests_repeated':0,'new_stopped_primary_targets':0,'retained_total_stopped_primary_targets':106,'retained_total_equivalent_aliases':4,'accepted_bounded_findings':9,'comparison_metric_pairs':9,'limited_matching_dispositions':5,'handover_links_rechecked':1050,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'related_copy_recovery_exclusion_preserved':True,'inherited_unavailable_visual_requests_preserved':True,'aggregate_method_followthrough_and_separate_REP817_link_reported':True,'prior_REP819_specific_case_closure_established':False,'changed_cohorts_methods_units_and_mixed_action_status_preserved':True,'reported_actions_not_all_completed_or_effective_remediation':True,'future_2026_27_monitoring_not_already_completed_or_scheduled':True,'population_quality_trend_payment_or_causal_benefit_verified':False,'private_audit_client_or_portal_record_accessed':False,'inherited_BEEC_download_outcome_uncertain':True,'pending_current_task_actions':False,'limits':['Four ASIC publications/records,three selected-text and one metadata;sharedpublisher/data,not independent corroboration. Selected46/37page report text,no complete visual/source-byte archive/private-file audit.','Program/method follow-through and REP817link reported;changed19/6vsplanned20/5split,new selection mix and mixed made/agreed counts are not matched prior819case closure or population quality trend. Bounded text search does not prove no remediation/other records.','Seven auditors reported action and proposed remedies/adequacy distinct from all-completed/sustained-effective remediation;2026\u201327evidence requests/reporting prospective,no automation. No originallegalinstrument,privatecase,payment or causalbenefit verified.','Initial PDFclick preflighted publisher report identity/link,not unexposed exactURL;resolved clean destination checked afterward. No failed/stopped source requested,retry/recovery or externalaction. Scoped inventory/links,not wholeworkspace/livedatabase or independentlegal/auditassurance. Assistantmode2acceptance,not user/independentreview,policyadoption,canonicalapplication orholdrelease. Inheritedrestrictions/gaps andBEECuncertainty retained.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
