from pathlib import Path
from urllib.parse import unquote,urlparse
import json,hashlib,importlib.util,re,sys
R=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent;P=D.parent/'ntcrs-historical-2021-transition-commencement-boundaries.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==4066,'4066 protected files')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_ntcrs_transition_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt reproduced')
 hv=read(R/'power-map/handover-overnight-v162.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==4063 and hv['local_links_checked']==1187 and hv['total_stopped_primary_targets']==120,'Frozen H162 receipt')
 for x in hv['output_files']+[hv['safe_predecessor_packet_ref']]:verify(x)
 for x in hv['local_link_targets']:need((R/x).is_file(),'H162 link '+x)
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};need(len(ss)==len(urls)==3 and [x['id'] for x in ss]==['ANZRP-landing','ANZRP-annual2024','Candidate-financial-unread'],'Three exact source identities')
 need([x['readable_primary_content'] for x in ss]==[True,True,False] and [x['substantive_content_read'] for x in ss]==[False,True,False] and all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Landingmetadata/operatorannualtext/unreadcandidate,notarchive')
 pp=read(D/'sources.json')['publisher_provenance'];need(pp['link_id']==2 and pp['publisher_identity_preflight_before_click'] and pp['exact_resolved_URL_postcheck_passed'] and not pp['hosting_is_auditor_or_department_endorsement'],'Publisher identity/provenance,notendorsement')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==10 and aa['visual_review']==[],'Ten text/accesslocators')
 for x in aa['manual_rows']:need(x['source_id'] in {z['id'] for z in ss} and x['locator'] and not x['source_hash_bound'],'Reference-only locator')
 f=read(D/'findings.json');ids=['NA'+str(i) for i in range(1,9)];need(f['research_only'] and [x['id'] for x in f['rows']]==ids and all(x['qualification'] and set(x['anchor_ids'])<=aids for x in f['rows']),'Eight qualified findings')
 for k in ['agenda_ref','predecessor_findings_ref']:verify(f[k])
 need(all(v is False for v in f['stage_boundaries'].values()),'No actualopinion,current/nationalcompliance/outcomeorcanonicalupgrade')
 t=f['report_fields'];need(t['period_start']=='2023-07-01' and t['period_end']=='2024-06-30' and t['publication_date_as_stated']=='2024-10-30' and t['physical_pages']==38,'Reportperiod/publication,notcurrentstatus')
 need(not t['signed_independent_annual_opinion_established'] and all(t[k] is None for k in ['assurance_level_verified','audit_criteria_verified','opinion_date_verified','opinion_qualification_verified','annual_statutory_auditor_verified','failed_candidate_entity_verified']) and t['operator_named_recycler_auditor']=='ERM' and not t['ERM_signed_annual_opinion_verified'],'Honestassurancegap/unknowncandidate;ERMnotannualopinion')
 need(t['reported_collection_HSE_audits']==86 and t['reported_approx_retail_sample_percent']==10 and t['reported_full_recycler_audit_cadence_years']==3,'Reportedactivity,notsignedfindings')
 need(t['reported_recycled_tonnes']==19574 and t['reported_prior_credit_tonnes']==3241 and t['reported_target_tonnes']==t['derived_credit_sum']==t['reported_recycled_tonnes']+t['reported_prior_credit_tonnes']==22815 and not t['raw_data_credit_eligibility_verified'],'Currentphysicalflowandpriorcreditarithmetic,separatefromeligibility')
 need(t['reported_material_recovered_tonnes']==16387 and t['reported_recovery_percent']==83.72 and t['derived_rounded_recovery_percent']==round(t['reported_material_recovered_tonnes']/t['reported_recycled_tonnes']*100,2)==83.72 and t['reported_comparison_target_percent']==90 and t['derived_gap_percentage_points']==round(90-83.72,2)==6.28 and not t['legal_breach_or_compliance_verified'],'Roundedratio/gapchecknotlegaljudgment')
 need(t['reported_permanent_sites']==275 and t['reported_events']==7 and t['reported_total_sites_events']==t['reported_permanent_sites']+t['reported_events']==282 and t['reported_services_events_target']==235 and not t['national_population_coverage_measured'] and not t['original_LCA_or_national_causal_impact_verified'],'Sites/eventsnotpopulationcoverageorLCAproof')
 dec=read(D/'decisions.json');od=read(P/'decisions.json');verify(dec['authority_ref'])
 for k in ['approval_actor','authority_ref','individual_user_review','independent_review','retained_holds','holds_released','canonical_ids_allocated','canonical_catalogue_schema_queue_changes','policy_adopted']:need(dec[k]==od[k],'Authority/hold '+k)
 need(len(dec['retained_holds'])==11 and [x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded assistant dispositions,11holds')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven unsatisfied NSWgates')
 pr=read(D/'process.json')
 for k,v in pr.items():
  if k not in ['reconnection_reconciliation','second_write_interruption']:need(v is (False if k in ['source_bytes_saved','visual_review_completed','private_portal_or_workpapers_accessed','external_action','canonical_application'] else True),'Process '+k)
 rec=pr['reconnection_reconciliation'];need(rec=={'ledger_ops_before_resume':5,'pending_ops_before_resume':0,'last_candidate_preflight_append_persisted':False,'packet_directory_existed':False,'handover163_outputs_existed':False,'candidate_was_not_requested_before_disconnect':True,'candidate_preflight_then_requested_once_after_reconciliation':True},'Actualledger/absence reconciliation')
 need(pr['second_write_interruption']=={'builder_and_packet_absence_checked_before_smaller_replay':True,'source_ledger_complete_before_write':True},'Secondinterruptedwriteabsencechecked')
 sl=read(D/'search-log.json');need(len(sl['queries'])==7 and sl['query_calls']==3 and sl['unique_network_tool_calls']==8 and sl['guarded_source_operations']==7 and sl['source_open_or_click_operations']==4 and sl['source_find_operations']==3 and sl['unique_original_targets']==3 and sl['readable_primary_publications']==2 and sl['selected_substantive_text_publications']==sl['metadata_only_publications']==1 and sl['unread_failed_targets']==1,'Finiteboundedsearch/operationaccounting')
 need(sl['new_access_denials']==0 and sl['new_technical_failures']==1 and sl['new_unavailable_visual_requests']==[] and all(sl[k]==0 for k in ['failed_requests_repeated','inherited_stopped_targets_requested','visual_pages_requested','visual_pages_inspected','source_bytes_saved']),'Oneinaccessiblecandidate,no retry/denial/visual')
 for k in ['excluded_RSL_artifact_accessed','private_portal_or_workpapers_accessed','external_action','pending_current_task_actions']:need(sl[k] is False,'No prohibited action '+k)
 need(sl['inherited_BEEC_download_outcome_uncertain'] and sl['reconnection_reconciliation']==rec,'Inheriteduncertainty/reconciliation')
 n=read(D/'next-step.json');on=read(P/'next-step.json');pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==120 and pf['aliases_checked']==on['stopped_url_aliases'] and pf['domains_checked']==on['do_not_access_domains'] and pf['extra_restrictions_checked']==on['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route'],'Inherited120stop preflight')
 forbidden={unquote(x) for x in on['do_not_blindly_retry']+[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']]+[x['url'] for x in on['additional_current_task_restrictions']]+[on['related_unrequested_policy_copy_route']['url']]};ops=pf['source_operations'];need(len(ops)==7 and {x['url'] for x in ops}==urls,'Sevenoperations accountedfor')
 for x in ops:
  host=urlparse(x['url']).hostname;need(unquote(x['url']) not in forbidden and not any(host==z or host.endswith('.'+z) for z in pf['domains_checked']) and x['preflight_passed'] and x['stops_checked']==120 and x['aliases_checked']==4 and x['additional_restrictions_checked']==2 and x['domain_copy_restrictions_checked'] and not x['outcome_pending'] and x['outcome'],'Guard/outcome each operation')
 need(ops[1]['preflight_type']=='publisher_identity_before_click_exact_resolved_URL_checked_after' and ops[1]['resolved_URL_postcheck_passed'] and ops[6]['current_task_failed_targets_checked']==1 and ops[6]['url']==ss[1]['url'],'Publisherpostcheck/newfailurecheckedforsuccessfulfollowup')
 fail=sl['failed_source_requests'];need(len(fail)==1 and fail[0]['url']==ss[2]['url'] and fail[0]['failure_type']=='tool_inaccessible_no_status' and not fail[0]['origin_HTTP_response_authenticated'] and not fail[0]['body_read'] and not fail[0]['entity_or_opinion_verified'] and fail[0]['retry_count']==0,'Unknowncandidateinaccessible,nobody/entity/status/retry')
 need(n['do_not_blindly_retry']==on['do_not_blindly_retry']+[ss[2]['url']] and len(n['do_not_blindly_retry'])==121 and n['new_stopped_sources']==[ss[2]['url']] and n['new_stop_details']==fail,'Newexactcandidatestop121')
 for k in ['stopped_url_aliases','do_not_access_domains','additional_current_task_restrictions','related_unrequested_policy_copy_route','unavailable_visual_requests','certificate_download_outcome_uncertain']:need(n[k]==on[k],'Inherited restriction '+k)
 need(len(n['stopped_url_aliases'])==4 and len(n['unavailable_visual_requests'])==6 and n['new_stopped_aliases']==n['new_domain_stops']==n['new_unavailable_visual_requests']==[],'No restrictionloss')
 for k,v in n.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 need(n['bounded_check_complete'] and n['holds_unchanged'] and not n['application_authorized'] and not n['major_roadblock'] and not n['crucial_user_decision_required_now'] and n['water_legal_verification_roadblock_remains'],'Boundedcompletionwithassurancegap,holdsretained')
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Packet link '+u);links.append(str(p.relative_to(R)))
 need(len(links)==8,'Eight packet links');out=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(out)==10,'Eleven-filepacket')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==out,'Frozenoutputs')
 for x in base:verify(x)
 return {'ok':not errors,'errors':errors,'recorded_on':'2026-11-04','protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'handover_links_rechecked':1187,'local_links_checked':len(links),'source_identities':3,'readable_primary_publications':2,'selected_original_text_resources':1,'metadata_resources':1,'unread_failed_targets':1,'source_operations_preflight_checked':7,'publisher_identity_resolved_URL_postchecks':1,'queries':7,'query_calls':3,'unique_network_tool_calls':8,'new_access_denials':0,'new_technical_failures':1,'failed_requests_repeated':0,'new_stopped_primary_targets':1,'total_stopped_primary_targets':121,'equivalent_aliases':4,'total_unavailable_visual_records':6,'visual_pages_requested':0,'visual_pages_inspected':0,'manual_locators':10,'accepted_bounded_findings':8,'independent_signed_audit_opinion_established':False,'management_report_and_assurance_scope_distinguished':True,'reported_credit_ratio_site_arithmetic_checked':True,'actual_credit_legal_compliance_national_outcomes_verified':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'inherited_BEEC_download_outcome_uncertain':True,'water_specific_roadblock_remains':True,'reconnection_and_write_absence_checked':True,'pending_current_task_actions':False,'limits':['Scopedfiles/links/safepredecessorreproduction,notwholeworkspace/liveDBorindependentlegal/financial/outcomeassurance.','No accessibleindependentsignedannualNTCRSopinionestablished;managementauditactivitynotauditorfindings.Sevenquerysearchnotabsenceproof.Unidentifiedcandidatefailedonceandstopped.','Reportperiod2023-24/publication30Oct2024notcurrentcompliance.Currentphysicalflow/priorcredit,83.72vs90,sites/events/auditcountsandLCAaccountsqualified;arithmeticnotrawdata/legal/causalassurance.','Noarchive/visual/privateaccess;allholds/gates/inheritedgapsretained,newtechnicalcandidatestop121,noretry.','Reconnectionfound5persistedops/nocandidateappend/request/nopacket;secondwritefailedbeforebuilder/packet,absencecheckedbeforesmallerreplay.Eightassistantmode2findings,notindividualuser/independentreview.'],'packet_files':out}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
