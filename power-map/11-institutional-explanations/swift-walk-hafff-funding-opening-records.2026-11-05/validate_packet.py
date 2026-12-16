from pathlib import Path
from urllib.parse import unquote,urlparse
import json,hashlib,importlib.util,re,sys
R=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent;P=D.parent/'housing-australia-haff-round1-commitment-stages.2026-11-05'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return dict(path=str(p.relative_to(R)),sha256=sha(p))
def check():
 errors=[]
 def need(v,s):
  if not v:errors.append(s)
 def verify(x):need((R/x['path']).is_file() and sha(R/x['path'])==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==4542,'4542 scopedfiles')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_Housing_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor reproduced')
 hv=read(R/'power-map/handover-overnight-v196.2026-11-05/verification.json');need(hv['ok'] and hv['protected_files_checked']==4539 and hv['local_links_checked']==1459,'Frozen H196')
 for x in hv['output_files']+[hv['safe_predecessor_packet_ref']]:verify(x)
 for x in hv['local_link_targets']:need((R/x).is_file(),'Priorlink '+x)
 dec=read(D/'decisions.json');od=read(P/'decisions.json');verify(dec['authority_ref']);ids=['SW'+str(i) for i in range(1,7)]
 for k in ['approval_actor','authority_ref','individual_user_review','independent_review','retained_holds','holds_released','canonical_ids_allocated','canonical_catalogue_schema_queue_changes','policy_adopted']:need(dec[k]==od[k],'Authority '+k)
 need(len(dec['retained_holds'])==11 and [x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['reason'] and x['scope'] for x in dec['rows']),'Six assistantdispositions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven NSWgates')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};need(len(ss)==len(urls)==4 and [x['readable_primary_content'] for x in ss]==[True,True,True,False] and all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Three primaryaccounts/onefailedpointer/noarchive');verify(read(D/'sources.json')['inherited_case_sources_ref'])
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==10 and aa['visual_review']==[] and all(x['source_id'] in sids and x['locator'] and x['text_only'] and not x['source_hash_bound'] for x in aa['manual_rows']),'Ten textlocators')
 f=read(D/'findings.json');need(f['research_only'] and [x['id'] for x in f['rows']]==ids and all(x['qualification'] and set(x['anchor_ids'])<=aids for x in f['rows']) and all(v is False for v in f['stage_boundaries'].values()),'Six qualifiedfindings/no upgrades')
 for k in ['agenda_ref','checkpoint_ref','predecessor_findings_ref','predecessor_sources_ref']:verify(f[k])
 t=f['case_fields'];expected=dict(project_name='Swift Walk',project_location='Kensington,Victoria',opening_release_date='2025-11-21',homes_total_reported=362,social_affordable_homes_included=272,buildings_reported=5,HAFFF_award_month_as_reported='2024-09',funding_provider_reported='Housing Australia',capital_partner_reported='HESTA',debt_financiers_reported=['ANZ Bank','Treasury Corporation of Victoria'],management_partners_reported=['Assemble','Housing Choices Australia'],collaborating_provider_reported='Aboriginal Housing Victoria',Treasury_brief_id='SB25-000090',Treasury_brief_updated='2025-02-11 12:22',first_tranche_announcement_date_as_reported='2025-01-31',unnamed_first_tranche_projects=12,opening_completion_move_in_reported=True)
 for k,v in expected.items():need(t[k]==v,'Evidence '+k)
 need(t['social_affordable_homes_included']<t['homes_total_reported'],'Subsetnottotal')
 for k in ['formal_RoundOne_project_cohort_match_verified','social_affordable_category_split_verified','actual_funding_instrument_or_contract_inspected','exact_funding_amount_or_cash_settlement_verified','all_unit_completion_occupancy_or_individual_outcomes_verified','independent_causal_increment_or_returns_verified','formal_legal_actor_identity_or_control_verified','process_status_command_retried']:need(t[k] is False,'Limit '+k)
 original=read(P/'findings.json')['case_fields'];need(not original['cohorts_identity_matched'] and not original['count_difference_reconciled'] and not original['actual_contracts_inspected'],'H196cohortlimits')
 for k,v in read(D/'process.json').items():need(v is (False if k in ['source_bytes_saved','visual_review_completed','process_status_command_retried','private_records_accessed','private_portal_opened','reporting_form_opened_or_submitted','external_action','canonical_application'] else True),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==13 and sl['query_calls']==5 and sl['unique_network_tool_calls']==7 and sl['source_calls']==3 and sl['mixed_query_and_source_calls']==1 and sl['source_operations_count']==6 and sl['unique_original_targets']==4 and sl['readable_primary_publications']==3,'Networkaccounting')
 need(sl['new_access_denials']==0 and sl['new_technical_failures']==1 and sl['requests_after_confirmed_failure']==sl['failed_target_retries_after_failure']==sl['failed_content_recovery_operations']==0 and all(not sl[k] for k in ['pending_current_task_actions','excluded_RSL_artifact_accessed','private_records_accessed','process_status_command_retried','external_action']) and sl['source_bytes_saved']==0,'No retries/private/external/pending')
 n=read(D/'next-step.json');on=read(P/'next-step.json');pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==145 and pf['aliases_checked']==5 and pf['additional_restrictions_checked']==7 and pf['domain_copy_restrictions_checked'] and pf['query_preflight'],'Preflightinventory')
 failures=sl['failed_source_requests'];need(len(failures)==1,'Onefailure');failure=failures[0];u='https://lnkd.in/gJepys44';need(failure['url']==u and failure['tool_ref']=='turn1769view0' and failure['origin_HTTP_status'] is None and all(not failure[k] for k in ['resolved_target_known','body_received','retried']) and failure['stop'],'Unresolvedpointerstatus')
 forbidden={unquote(x) for x in on['do_not_blindly_retry']+[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']]+[x['url'] for x in on['additional_current_task_restrictions']]+[on['related_unrequested_policy_copy_route']['url']]};ops=sl['source_operations'];need(len(ops)==6 and {x['url'] for x in ops}==urls,'Operations/identities')
 for i,x in enumerate(ops):
  host=urlparse(x['url']).hostname;need(unquote(x['url']) not in forbidden and not any(host==h or host.endswith('.'+h) for h in on['do_not_access_domains']) and x['preflight_passed'] and x['stops_checked']==145 and x['aliases_checked']==5 and x['additional_restrictions_checked']==7 and x['domain_copy_restrictions_checked'] and x['current_task_failures_checked']==0 and not x['outcome_pending'] and x['outcome'] and x['tool_ref'] and x['at_utc'],'Sourceoperation '+str(i))
 need(all(x['resolved_url_postcheck_passed'] for x in ops[:5]) and not ops[5]['resolved_url_postcheck_passed'] and ops[5]['requested_url_stop_postcheck_passed'] and ops[5]['unresolved_target'] and ops[5]['url']==u,'No inventedresolvedtarget')
 for k in ['stopped_url_aliases','additional_current_task_restrictions','do_not_access_domains','related_unrequested_policy_copy_route','certificate_download_outcome_uncertain','unavailable_visual_requests']:need(n[k]==on[k],'Inherited '+k)
 need(n['do_not_blindly_retry']==on['do_not_blindly_retry']+[u] and len(n['do_not_blindly_retry'])==146 and n['new_stopped_sources']==[u] and len(n['new_stop_details'])==1,'Newpointerstop')
 nd=n['new_stop_details'][0];need(nd['url']==u and not nd['resolved_target_known'] and not nd['origin_HTTP_response_authenticated'] and not nd['body_read'] and nd['retry_count']==0,'Stopdetail')
 need(n['new_stopped_aliases']==n['newly_recorded_legacy_source_restrictions']==n['new_domain_stops']==n['new_unavailable_visual_requests']==sl['visual_operations']==sl['new_unavailable_visual_requests']==[] and sl['visual_pages_requested']==sl['visual_pages_inspected']==0 and len(n['unavailable_visual_requests'])==13,'No alias/visual/domainchanges')
 for k,v in n.items():
  if k.startswith('preserved_') and k.endswith('_ref') or k.startswith('legacy_') and k.endswith('_ref') or k=='Redcliffe_prior_gap_ref':verify(v)
 need(n['bounded_check_complete'] and n['holds_unchanged'] and not any(n[k] for k in ['application_authorized','historical_verification_complete','selected_historical_Act_framework_verified','major_roadblock','crucial_user_decision_required_now']),'Qualifiedcompletion')
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Sourcecitation')
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Packetlink');links.append(str(p.relative_to(R)))
 need(len(links)==8,'Eightpacketlinks');out=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(out)==10,'Elevenpacketfiles')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==out,'Frozenoutputs')
 for x in base:verify(x)
 return dict(ok=not errors,errors=errors,recorded_on='2026-11-05',protected_files_checked=len(base),safe_predecessor_receipt_reproduced=prior==read(P/'verification.json'),handover_links_rechecked=1459,local_links_checked=8,accepted_bounded_findings=6,source_identities=4,source_operations_preflight_checked=6,new_access_denials=0,new_technical_failures=1,requests_after_confirmed_failure=0,new_stopped_primary_targets=1,total_stopped_primary_targets=146,equivalent_aliases=5,additional_source_restrictions=7,total_unavailable_visual_records=13,visual_pages_requested=0,visual_pages_inspected=0,manual_locators=10,named_funding_opening_accounts_verified=True,original_contract_or_formal_cohort_match_verified=False,actual_cash_or_all_unit_occupancy_verified=False,retained_holds=dec['retained_holds'],unsatisfied_NSW_gates=7,canonical_catalogue_schema_queue_hold_changes=False,excluded_RSL_artifact_accessed=False,pending_current_task_actions=False,limits=['Scopedfiles/linksandsafepredecessorreproduction,notwholeworkspace/liveDBorindependentreview.','Namedprimaryfunding/openingaccounts,notoriginalcontract,cashorformalRoundOneprojectIDmatch.','272subsetof362;reportedroles/milestonesnotall-unitoccupancyorcausalimpact;H196cohortlimitsretained.','Sixassistantmode2decisions;146stops,5aliases,7extras,13visuallimits,11holdsand7NSWgatesretained.'],packet_files=out)
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
