from pathlib import Path
from urllib.parse import unquote,urlparse
import json,hashlib,importlib.util,re,sys
R=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent;P=D.parent/'igt-garnishee-2019-review-response-boundaries.2026-11-05'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return dict(path=str(p.relative_to(R)),sha256=sha(p))
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==4514,'4514 protected')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_IGTO_response_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor reproduced')
 hv=read(R/'power-map/handover-overnight-v194.2026-11-05/verification.json');need(hv['ok'] and hv['protected_files_checked']==4511 and hv['local_links_checked']==1443,'Frozen H194')
 for x in hv['output_files']+[hv['safe_predecessor_packet_ref']]:verify(x)
 for x in hv['local_link_targets']:need((R/x).is_file(),'H194 link '+x)
 ids=['IM'+str(i) for i in range(1,6)];dec=read(D/'decisions.json');od=read(P/'decisions.json');verify(dec['authority_ref'])
 for k in ['approval_actor','authority_ref','individual_user_review','independent_review','retained_holds','holds_released','canonical_ids_allocated','canonical_catalogue_schema_queue_changes','policy_adopted']:need(dec[k]==od[k],'Authority '+k)
 need(dec['recorded_on']=='2026-11-05' and len(dec['retained_holds'])==11 and [x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Five assistant dispositions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven NSW gates')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};need(len(ss)==len(urls)==3 and [x['readable_primary_content'] for x in ss]==[False,True,True] and [x['substantive_content_read'] for x in ss]==[False,True,True] and all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Two separate readablepublications/onefailedATOpage/noarchive')
 need({urlparse(u).hostname for u in urls}=={'www.transparency.gov.au','www.anao.gov.au','taxombudsman.gov.au'},'Three official source hosts');verify(read(D/'sources.json')['inherited_case_sources_ref'])
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==8 and aa['visual_review']==[] and all(x['source_id'] in {s['id'] for s in ss} and x['locator'] and x['text_only'] and not x['source_hash_bound'] for x in aa['manual_rows']),'Eight text locators/no visual authentication')
 f=read(D/'findings.json');need(f['research_only'] and [x['id'] for x in f['rows']]==ids and all(x['qualification'] and set(x['anchor_ids'])<=aids for x in f['rows']),'Five qualified findings')
 for k in ['agenda_ref','checkpoint_ref','predecessor_findings_ref','predecessor_sources_ref']:verify(f[k])
 need(all(x is False for x in f['stage_boundaries'].values()),'No stage upgrades');t=f['case_fields']
 for k,v in dict(target_review='IGTO March2019garnisheemanagementreport',target_recommendation='2.2',target_parts=['candidate-selectionmodelimprovement','improvedstafffeedbacktostaffplanning/schedulingwork'],inherited_timing_qualification='Subject to when technology changes can be scheduled',query_count=12,query_calls=4,implementation_status='unverified_within_bounded_coverage',current_index_visible_reviews=8,ANAO_report_number='45/2025–26',ANAO_publication_date='2026-06-30',ANAO_scope=['2020-06','2025-06'],ANAO_1_26_quote_matches_original_recommendation='2.3 (assistant text comparison)',candidate_selection_cessation_reported='2022-07',ECP_retirement_decision_reported='2025-05').items():need(t[k]==v,'Case evidence '+k)
 for k in ['independent_ATO_implementation_record_matched','nonimplementation_established','current_index_visible_2019_garnishee_entry','actual_display_retirement_verified','explicit_link_to_2019_recommendation_2_2_verified','actual_feedback_loop_verified','actual_benefits_or_individual_outcomes_verified','process_status_command_retried']:need(t[k] is False,'Limit '+k)
 original=read(P/'findings.json')['case_fields'];need(original['recommendation_2_2_timing_qualification']==t['inherited_timing_qualification'] and original['selected_recommendation_ids']==['2.1','2.2','2.3','2.4'] and not original['actual_recommendation_implementation_verified'] and original['planned_activity_denominator_proxy'] and original['week42_EI_notices_assumed'],'H194scope/qualificationpreserved')
 pr=read(D/'process.json')
 for k,v in pr.items():need(v is (False if k in ['source_bytes_saved','visual_review_completed','process_status_command_retried','private_records_accessed','private_portal_opened','reporting_form_opened_or_submitted','external_action','canonical_application'] else True),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==12 and sl['query_calls']==4 and sl['unique_network_tool_calls']==6 and sl['source_operations_count']==6 and sl['unique_original_targets']==3 and sl['readable_primary_publications']==2 and sl['readable_source_views']==2 and sl['substantive_primary_documents']==2,'Network accounting')
 need(len(sl['failed_source_requests'])==1 and sl['new_access_denials']==0 and sl['new_technical_failures']==1 and sl['requests_after_confirmed_failure']==3 and sl['independent_source_operations_after_failure']==3 and sl['failed_target_retries_after_failure']==0 and sl['failed_content_recovery_operations']==0 and not sl['pending_current_task_actions'] and not sl['excluded_RSL_artifact_accessed'] and not sl['private_records_accessed'] and not sl['process_status_command_retried'] and not sl['external_action'] and sl['source_bytes_saved']==0,'One technicalfailure/no retry/pending/private/external/OSdenialretry')
 failure=sl['failed_source_requests'][0];need(failure['url']==ss[0]['url'] and failure['tool_ref']=='turn1754view0' and failure['category']=='technical_inaccessibility' and failure['origin_HTTP_status'] is None and not failure['body_received'] and not failure['retried'] and failure['stop'],'Technicalfailurestatus')
 n=read(D/'next-step.json');on=read(P/'next-step.json');pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==142 and pf['aliases_checked']==5 and pf['additional_restrictions_checked']==7 and pf['domain_copy_restrictions_checked'] and pf['query_preflight'],'Inherited preflight')
 forbidden={unquote(x) for x in on['do_not_blindly_retry']+[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']]+[x['url'] for x in on['additional_current_task_restrictions']]+[on['related_unrequested_policy_copy_route']['url']]};ops=sl['source_operations'];need(len(ops)==6 and len({x['url'] for x in ops})==3 and {x['url'] for x in ops}==urls,'Six operations/three targets')
 for x in ops:
  host=urlparse(x['url']).hostname;need(unquote(x['url']) not in forbidden and not any(host==h or host.endswith('.'+h) for h in on['do_not_access_domains']) and x['preflight_passed'] and x['stops_checked']==142 and x['aliases_checked']==5 and x['additional_restrictions_checked']==7 and x['domain_copy_restrictions_checked'] and not x['outcome_pending'] and x['outcome'] and x['resolved_url_postcheck_passed'] and x['tool_ref'] and x['at_utc'],'Preflight/resolved outcome')
 need(ops[2]['link_id']==20 and ops[2]['known_link_identity'] and ops[2]['resolved_url_postcheck_required'],'Observed implementationindexlink20')
 need(all(x['current_task_failures_checked']==0 for x in ops[:3]) and all(x['current_task_failures_checked']==1 and x['url']!=failure['url'] for x in ops[3:]),'Independentpostfailurepreflight/no failedcontentrecovery')
 need(sl['visual_operations']==sl['new_unavailable_visual_requests']==[] and sl['visual_pages_requested']==sl['visual_pages_inspected']==0,'No visual request/retry')
 for k in ['stopped_url_aliases','additional_current_task_restrictions','do_not_access_domains','related_unrequested_policy_copy_route','certificate_download_outcome_uncertain','unavailable_visual_requests']:need(n[k]==on[k],'Inherited '+k)
 need(n['do_not_blindly_retry']==on['do_not_blindly_retry']+[ss[0]['url']] and len(n['do_not_blindly_retry'])==143 and n['new_stopped_sources']==[ss[0]['url']] and len(n['new_stop_details'])==1 and n['new_stopped_aliases']==n['newly_recorded_legacy_source_restrictions']==n['new_domain_stops']==n['new_unavailable_visual_requests']==[] and len(n['unavailable_visual_requests'])==13,'One newprimarytechnicalstop/otherrestrictionsunchanged')
 nd=n['new_stop_details'][0];need(nd['url']==failure['url'] and not nd['origin_HTTP_response_authenticated'] and not nd['body_read'] and nd['retry_count']==0 and nd['ref']==failure['tool_ref'],'Newstopdetail')
 for k,v in n.items():
  if k.startswith('preserved_') and k.endswith('_ref') or k.startswith('legacy_') and k.endswith('_ref') or k=='Redcliffe_prior_gap_ref':verify(v)
 need(n['bounded_check_complete'] and n['holds_unchanged'] and not n['application_authorized'] and not n['historical_verification_complete'] and not n['selected_historical_Act_framework_verified'] and not n['major_roadblock'] and not n['crucial_user_decision_required_now'],'Bounded completion and authority gaps')
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Packet link '+u);links.append(str(p.relative_to(R)))
 need(len(links)==8,'Eight packet links');out=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(out)==10,'Eleven packet files')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==out,'Frozen outputs')
 for x in base:verify(x)
 return dict(ok=not errors,errors=errors,recorded_on='2026-11-05',protected_files_checked=len(base),safe_predecessor_receipt_reproduced=prior==read(P/'verification.json'),handover_links_rechecked=1443,local_links_checked=8,accepted_bounded_findings=5,source_identities=3,source_operations_preflight_checked=6,new_access_denials=0,new_technical_failures=1,requests_after_confirmed_failure=3,failed_target_retries_after_failure=0,new_stopped_primary_targets=1,total_stopped_primary_targets=143,equivalent_aliases=5,additional_source_restrictions=7,total_unavailable_visual_records=13,visual_pages_requested=0,visual_pages_inspected=0,manual_locators=8,recommendation_2_2_implementation_verified=False,nonimplementation_established=False,independent_tabling_adoption_or_outcomes_verified=False,retained_holds=dec['retained_holds'],unsatisfied_NSW_gates=7,canonical_catalogue_schema_queue_hold_changes=False,excluded_RSL_artifact_accessed=False,pending_current_task_actions=False,limits=['Scoped files/links and safe predecessor reproduction,not whole workspace/liveDB or independent legal review.','12queryboundedsearch,nocompleteATO/IGTOarchive;onefailedATOpage,twoindependentpublications,notfailedcontentrecovery.','RelatedANAOPRMactivity/currentindexnotexplicit2019IGTO2.2completion;bothpartsandoriginaltiming/scope/denominatorlimitsretained;nomatchisnotnonimplementation.','Five assistant mode2 decisions,not individual user or independent review;all143stops,5aliases,7extras,13visual limits,11holds and7NSWgates retained.'],packet_files=out)
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
