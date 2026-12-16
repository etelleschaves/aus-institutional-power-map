from pathlib import Path
from urllib.parse import unquote,urlparse
import json,hashlib,importlib.util,re,sys
R=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent;P=D.parent/'igt-garnishee-2-2-implementation-search.2026-11-05'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return dict(path=str(p.relative_to(R)),sha256=sha(p))
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==4528,'4528protected')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_IGTO_search_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor reproduced')
 hv=read(R/'power-map/handover-overnight-v195.2026-11-05/verification.json');need(hv['ok'] and hv['protected_files_checked']==4525 and hv['local_links_checked']==1451,'Frozen H195')
 for x in hv['output_files']+[hv['safe_predecessor_packet_ref']]:verify(x)
 for x in hv['local_link_targets']:need((R/x).is_file(),'H195 link '+x)
 ids=['HS'+str(i) for i in range(1,7)];dec=read(D/'decisions.json');od=read(P/'decisions.json');verify(dec['authority_ref'])
 for k in ['approval_actor','authority_ref','individual_user_review','independent_review','retained_holds','holds_released','canonical_ids_allocated','canonical_catalogue_schema_queue_changes','policy_adopted']:need(dec[k]==od[k],'Authority '+k)
 need(dec['recorded_on']=='2026-11-05' and len(dec['retained_holds'])==11 and [x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Six assistant dispositions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven NSW gates')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};need(len(ss)==len(urls)==6 and [x['readable_primary_content'] for x in ss]==[True,True,False,True,False,True] and [x['substantive_content_read'] for x in ss]==[False,False,False,True,False,True] and all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'InitialIGTnavigation/failure andHousingfallback/noarchive')
 need({urlparse(u).hostname for u in urls}=={'taxombudsman.gov.au','www.legislation.gov.au','ministers.treasury.gov.au','www.housingaustralia.gov.au'},'Officialsourcehosts');verify(read(D/'sources.json')['inherited_case_sources_ref'])
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==10 and aa['visual_review']==[] and all(x['source_id'] in {s['id'] for s in ss} and x['locator'] and x['text_only'] and not x['source_hash_bound'] for x in aa['manual_rows']),'Ten text locators');verify(aa['initial_IGT_case_ref'])
 f=read(D/'findings.json');need(f['research_only'] and [x['id'] for x in f['rows']]==ids and all(x['qualification'] and set(x['anchor_ids'])<=aids for x in f['rows']),'Six qualified findings')
 for k in ['agenda_ref','checkpoint_ref','predecessor_findings_ref','predecessor_sources_ref']:verify(f[k])
 need(all(x is False for x in f['stage_boundaries'].values()),'No stage upgrades');t=f['case_fields']
 expected=dict(initial_IGT_current_compilation='C2025C00678 / C08 / 2025-12-05',initial_IGT_historical_target='2019-03-13',fallback_topic='HousingAustraliaHAFFF/NHAFRoundOne',original_release_date='2024-09-16',negotiation_projects=185,proposed_social_dwellings=4220,proposed_affordable_dwellings=9522,proposed_total_dwellings=13742,included_cohort_dwellings=1267,jurisdiction_totals=[4135,3266,2787,1315,893,757,479,110],total_subject_to_contract_negotiations=True,construction_share_forecast='almost40%',forecast_financial_year='2024-25',forecast_cross_sector_investment_AUD_billion=9.2,later_release_date='2025-12-01',later_highlights_period='2024-25',RoundOne_contracts_signed_reported=177,RoundOne_homes_supported_reported='13600+',combined_rounds_programmes_committed_homes_reported=18650,RoundTwo_contracts_reported=102,RoundTwo_social_homes_reported='5000+')
 for k,v in expected.items():need(t[k]==v,'Case evidence '+k)
 need(sum(t['jurisdiction_totals'])==t['proposed_social_dwellings']+t['proposed_affordable_dwellings']==t['proposed_total_dwellings'] and t['included_cohort_dwellings']<=t['proposed_total_dwellings'],'Dwellingsums andincludedcohort')
 for k in ['initial_IGT_historical_framework_verified','cohorts_identity_matched','count_difference_reconciled','actual_contracts_inspected','actual_payment_financialclose_completion_or_tenancy_verified','historical_Housing_authority_or_conditions_verified','formal_institution_rename_verified','process_status_command_retried']:need(t[k] is False,'Limit '+k)
 original=read(P/'findings.json')['case_fields'];need(not original['independent_ATO_implementation_record_matched'] and not original['nonimplementation_established'],'H195unresolvedmatchpreserved')
 pr=read(D/'process.json')
 for k,v in pr.items():need(v is (False if k in ['source_bytes_saved','visual_review_completed','process_status_command_retried','private_records_accessed','private_portal_opened','reporting_form_opened_or_submitted','external_action','canonical_application'] else True),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==5 and len(sl['initial_queries'])==3 and len(sl['fallback_queries'])==2 and sl['query_calls']==3 and sl['unique_network_tool_calls']==7 and sl['source_operations_count']==6 and sl['unique_original_targets']==6 and sl['readable_primary_publications']==4 and sl['readable_source_views']==4 and sl['substantive_primary_documents']==2,'Networkaccounting')
 need(len(sl['failed_source_requests'])==2 and sl['new_access_denials']==0 and sl['new_technical_failures']==2 and sl['requests_after_confirmed_failure']==3 and sl['failed_target_retries_after_failure']==sl['failed_content_recovery_operations']==0 and not sl['pending_current_task_actions'] and not sl['excluded_RSL_artifact_accessed'] and not sl['private_records_accessed'] and not sl['process_status_command_retried'] and not sl['external_action'] and sl['source_bytes_saved']==0,'Two technicalfailures/no retry/pending/private/external')
 failures=sl['failed_source_requests'];failedurls=[x['url'] for x in failures];need(failedurls==[ss[2]['url'],ss[4]['url']] and [x['tool_ref'] for x in failures]==['turn1760view0','turn1762view1'] and failures[0]['origin_HTTP_status'] is None and failures[1]['reported_HTTP_status']==500 and not failures[1]['origin_HTTP_status_authenticated'] and all(not x['body_received'] and not x['retried'] and x['stop'] for x in failures),'Technicalstatus distinction')
 n=read(D/'next-step.json');on=read(P/'next-step.json');pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==143 and pf['aliases_checked']==5 and pf['additional_restrictions_checked']==7 and pf['domain_copy_restrictions_checked'] and pf['query_preflight'] and pf['fallback_query_preflight'],'Sourcepreflights')
 forbidden={unquote(x) for x in on['do_not_blindly_retry']+[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']]+[x['url'] for x in on['additional_current_task_restrictions']]+[on['related_unrequested_policy_copy_route']['url']]};ops=sl['source_operations'];need(len(ops)==6 and len({x['url'] for x in ops})==6 and {x['url'] for x in ops}==urls,'Six operations/sixtargets')
 for x in ops:
  host=urlparse(x['url']).hostname;need(unquote(x['url']) not in forbidden and not any(host==h or host.endswith('.'+h) for h in on['do_not_access_domains']) and x['preflight_passed'] and x['stops_checked']==143 and x['aliases_checked']==5 and x['additional_restrictions_checked']==7 and x['domain_copy_restrictions_checked'] and not x['outcome_pending'] and x['outcome'] and x['resolved_url_postcheck_passed'] and x['tool_ref'] and x['at_utc'],'Preflight/resolvedoutcome')
 need([ops[i]['link_id'] for i in [0,1]]==[7,25] and all(ops[i]['known_link_identity'] and ops[i]['resolved_url_postcheck_required'] for i in [0,1]),'Observednavigationlinks')
 need(all(x['current_task_failures_checked']==0 for x in ops[:3]) and all(x['current_task_failures_checked']==1 and x['url']!=failedurls[0] for x in ops[3:]),'Independentfallback/no failedcontentrecovery')
 need(ops[5]['redirect_observed'] and ops[5]['original_url']=='https://nhfic.gov.au/media/released-housing-australia-annual-report-2024-2025' and unquote(ops[5]['original_url']) not in forbidden and ops[5]['url']==ss[5]['url'],'Successfulredirectprovenance')
 need(sl['visual_operations']==sl['new_unavailable_visual_requests']==[] and sl['visual_pages_requested']==sl['visual_pages_inspected']==0,'No visual retry')
 for k in ['stopped_url_aliases','additional_current_task_restrictions','do_not_access_domains','related_unrequested_policy_copy_route','certificate_download_outcome_uncertain','unavailable_visual_requests']:need(n[k]==on[k],'Inherited '+k)
 need(n['do_not_blindly_retry']==on['do_not_blindly_retry']+failedurls and len(n['do_not_blindly_retry'])==145 and n['new_stopped_sources']==failedurls and len(n['new_stop_details'])==2 and n['new_stopped_aliases']==n['newly_recorded_legacy_source_restrictions']==n['new_domain_stops']==n['new_unavailable_visual_requests']==[] and len(n['unavailable_visual_requests'])==13,'Two newprimarytechnicalstops')
 for nd,failure in zip(n['new_stop_details'],failures):need(nd['url']==failure['url'] and not nd['origin_HTTP_response_authenticated'] and not nd['body_read'] and nd['retry_count']==0 and nd['ref']==failure['tool_ref'],'Newstopdetail')
 for k,v in n.items():
  if k.startswith('preserved_') and k.endswith('_ref') or k.startswith('legacy_') and k.endswith('_ref') or k=='Redcliffe_prior_gap_ref':verify(v)
 need(n['bounded_check_complete'] and n['holds_unchanged'] and not n['application_authorized'] and not n['historical_verification_complete'] and not n['selected_historical_Act_framework_verified'] and not n['major_roadblock'] and not n['crucial_user_decision_required_now'],'Qualifiedcompletion')
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Sourcecitation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Packetlink '+u);links.append(str(p.relative_to(R)))
 need(len(links)==8,'Eight packetlinks');out=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(out)==10,'Eleven packetfiles')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==out,'Frozenoutputs')
 for x in base:verify(x)
 return dict(ok=not errors,errors=errors,recorded_on='2026-11-05',protected_files_checked=len(base),safe_predecessor_receipt_reproduced=prior==read(P/'verification.json'),handover_links_rechecked=1451,local_links_checked=8,accepted_bounded_findings=6,source_identities=6,source_operations_preflight_checked=6,new_access_denials=0,new_technical_failures=2,requests_after_confirmed_failure=3,failed_target_retries_after_failure=0,new_stopped_primary_targets=2,total_stopped_primary_targets=145,equivalent_aliases=5,additional_source_restrictions=7,total_unavailable_visual_records=13,visual_pages_requested=0,visual_pages_inspected=0,manual_locators=10,initial_IGT_historical_framework_verified=False,independent_Housing_fallback_complete=True,actual_Housing_payment_completion_or_tenancy_verified=False,retained_holds=dec['retained_holds'],unsatisfied_NSW_gates=7,canonical_catalogue_schema_queue_hold_changes=False,excluded_RSL_artifact_accessed=False,pending_current_task_actions=False,limits=['Scoped files/links and safe predecessor reproduction,not whole workspace/liveDB or independent legal review.','IGThistoricaltextunavailable,current2025indexnotbackdated;authorisedindependentHousingfallbackcompletedwithtwoHousingreleases.','Housingnegotiation,reportedsignedcontractsandcommitmentdistinguishedfromactualinstruments,payment,construction,occupancyandoutcomes;countsnotidentitymatched.','Sixassistantmode2decisions,notindividualuserorindependentreview;145stops,5aliases,7extras,13visuallimits,11holdsand7NSWgatesretained.'],packet_files=out)
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
