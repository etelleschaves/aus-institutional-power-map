from pathlib import Path
from urllib.parse import unquote,urlparse
import json,hashlib,importlib.util,re,sys
R=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent;P=D.parent/'ip-australia-dabus-inventor-application-review-stages.2026-11-05'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return dict(path=str(p.relative_to(R)),sha256=sha(p))
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==4430,'4430 protected')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_dabus_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor reproduced')
 hv=read(R/'power-map/handover-overnight-v188.2026-11-05/verification.json');need(hv['ok'] and hv['protected_files_checked']==4427 and hv['local_links_checked']==1395,'Frozen H188')
 for x in hv['output_files']+[hv['safe_predecessor_packet_ref']]:verify(x)
 for x in hv['local_link_targets']:need((R/x).is_file(),'H188 link '+x)
 ids=['PL'+str(i) for i in range(1,7)];dec=read(D/'decisions.json');od=read(P/'decisions.json');verify(dec['authority_ref'])
 for k in ['approval_actor','authority_ref','individual_user_review','independent_review','retained_holds','holds_released','canonical_ids_allocated','canonical_catalogue_schema_queue_changes','policy_adopted']:need(dec[k]==od[k],'Authority '+k)
 need(dec['recorded_on']=='2026-11-05' and len(dec['retained_holds'])==11 and [x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Six assistant dispositions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven NSW gates')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};need(len(ss)==len(urls)==4 and [x['readable_primary_content'] for x in ss]==[False,True,True,True] and [x['substantive_content_read'] for x in ss]==[False,False,False,True] and all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Act readable/Regulations history unavailable/no archive')
 verify(read(D/'sources.json')['inherited_case_sources_ref']);aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==9 and aa['visual_review']==[] and all(x['source_id'] in {s['id'] for s in ss} and x['locator'] and x['text_only'] and not x['source_hash_bound'] and x['access_only']==(x['source_id']=='unavailable-Regulations-history') for x in aa['manual_rows']),'Nine text/access locators')
 f=read(D/'findings.json');need(f['research_only'] and [x['id'] for x in f['rows']]==ids and all(x['qualification'] and set(x['anchor_ids'])<=aids for x in f['rows']),'Six qualified findings')
 for k in ['agenda_ref','checkpoint_ref','predecessor_findings_ref','predecessor_sources_ref']:verify(f[k])
 need(all(x is False for x in f['stage_boundaries'].values()),'No stage upgrades');t=f['case_fields']
 need(t['Act_series']=='C2004A04014' and t['Act_ID']=='C2021C00369' and t['Act_number_year']=='83/1990' and t['Act_compilation']==49 and t['Act_compilation_date']=='2021-08-26' and t['Act_registered']=='2021-09-23' and t['Act_metadata_effective_window']==['2021-08-26','2023-10-17'] and t['Full_Court_reference_date']=='2022-04-13' and t['selected_historical_Act_framework_verified'] and not t['Act49_applied_automatically_to_2020_or_July2021'],'Act identity/temporal scope')
 need(t['Regulations_compilation_as_agreed_in_court']==72 and t['Regulations_date_as_agreed_in_court']=='2021-08-26' and not t['Regulations72_independently_verified'] and t['selected_sections']==['13','14','15','18(1)','29','29A','57','61','142(2)(f)','207','208','209'],'Regulations gap/selected Act scope')
 need(t['Deputy_statutory_capacity_section']=='208' and t['Deputy_capacity_subject_to_Commissioner_directions'] and t['Deputy_excluded_power']=='209 delegation' and t['employee_delegation_section']=='209' and t['employee_delegation_form']=='instrument signed by Commissioner','Direct Deputy capacity distinct from employee delegation')
 need(t['publication_not_grant_but_conditional_pregrant_effects_preserved'] and all(not t[k] for k in ['prescribed_employee_classes_verified','Regulation3_2C_formalities_or_case_deadline_verified','original_signed_decision_appointment_direction_delegation_service_verified','current_Register_grant_or_rights_exercise_verified','actual_cost_payment_commercial_or_causal_outcomes_verified']),'No actual instrument/procedure/grant/outcome upgrade')
 pr=read(D/'process.json')
 for k,v in pr.items():need(v is (False if k in ['source_bytes_saved','visual_review_completed','private_records_accessed','private_portal_opened','reporting_form_opened_or_submitted','external_action','canonical_application'] else True),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==5 and sl['query_calls']==3 and sl['unique_network_tool_calls']==9 and sl['source_operations_count']==12 and sl['unique_original_targets']==4 and sl['readable_primary_publications']==1 and sl['readable_source_views']==3 and sl['substantive_primary_documents']==1,'Network accounting')
 fail=sl['failed_source_requests'];need(len(fail)==1 and fail[0]['url']==ss[0]['url'] and fail[0]['failure_type']=='tool_inaccessible_no_status' and not fail[0]['origin_HTTP_response_authenticated'] and not fail[0]['body_read'] and fail[0]['retry_count']==0 and sl['new_access_denials']==0 and sl['new_technical_failures']==1 and sl['requests_after_confirmed_failure']==0,'One technical history stop/no origin denial or recovery')
 need(sl['orchestration_parse_failures_before_execution']==1 and not sl['failed_cell_executed_network_or_writes'] and not sl['pending_current_task_actions'] and not sl['excluded_RSL_artifact_accessed'] and not sl['private_records_accessed'] and not sl['external_action'] and sl['source_bytes_saved']==0,'No replay of uncertain action/private/external')
 n=read(D/'next-step.json');on=read(P/'next-step.json');pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==139 and pf['aliases_checked']==5 and pf['additional_restrictions_checked']==7 and pf['domain_copy_restrictions_checked'],'Inherited preflight')
 forbidden={unquote(x) for x in on['do_not_blindly_retry']+[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']]+[x['url'] for x in on['additional_current_task_restrictions']]+[on['related_unrequested_policy_copy_route']['url']]};ops=sl['source_operations'];need(len(ops)==12 and len({x['url'] for x in ops})==4 and {x['url'] for x in ops}==urls,'Twelve operations/four targets')
 for x in ops:
  host=urlparse(x['url']).hostname;need(unquote(x['url']) not in forbidden and not any(host==h or host.endswith('.'+h) for h in on['do_not_access_domains']) and x['preflight_passed'] and x['stops_checked']==139 and x['aliases_checked']==5 and x['additional_restrictions_checked']==7 and x['domain_copy_restrictions_checked'] and not x['outcome_pending'] and x['outcome'] and x['resolved_url_postcheck_passed'],'Preflight/resolved outcome')
 need([ops[i]['link_id'] for i in [2,3]]==[13,362] and all(ops[i]['known_link_identity'] and ops[i]['resolved_url_postcheck_required'] for i in [2,3]) and all(x['url']==ss[3]['url'] for x in ops[3:]) and [ops[i]['pattern'] for i in [4,5,6]]==['is an inventor','delegate','142  Lapsing'] and [ops[i]['lineno'] for i in [7,8,9,10,11]]==[1100,4660,3560,1300,1900],'Official links/selected context scope')
 need(all(x['current_failures_checked']==1 for x in ops[1:]) and sum(x['url']==fail[0]['url'] for x in ops)==1 and sl['additional_query_preflight']['passed'] and sl['further_query_preflight']['passed'],'Independent Act after failed Regulations history/no retry')
 qp=pf['query_preflight'];need(qp['queries_do_not_target_stopped_sources'] and qp['domains_checked']==on['do_not_access_domains'],'Query preflight')
 need(sl['visual_operations']==sl['new_unavailable_visual_requests']==[] and sl['visual_pages_requested']==sl['visual_pages_inspected']==0,'No visual request/retry')
 for k in ['stopped_url_aliases','additional_current_task_restrictions','do_not_access_domains','related_unrequested_policy_copy_route','certificate_download_outcome_uncertain','unavailable_visual_requests']:need(n[k]==on[k],'Inherited '+k)
 need(n['new_stopped_sources']==[fail[0]['url']] and n['new_stop_details']==fail and n['do_not_blindly_retry']==on['do_not_blindly_retry']+n['new_stopped_sources'] and len(n['do_not_blindly_retry'])==140,'139 plus one Regulations-history stop')
 need(n['new_stopped_aliases']==n['newly_recorded_legacy_source_restrictions']==n['new_domain_stops']==n['new_unavailable_visual_requests']==[] and len(n['unavailable_visual_requests'])==13,'No alias/extra/domain/visual changes')
 for k,v in n.items():
  if k.startswith('preserved_') and k.endswith('_ref') or k.startswith('legacy_') and k.endswith('_ref') or k=='Redcliffe_prior_gap_ref':verify(v)
 need(n['bounded_check_complete'] and n['holds_unchanged'] and n['selected_historical_Act_framework_verified'] and not n['application_authorized'] and not n['historical_verification_complete'] and not n['major_roadblock'],'Bounded completion with Regulations gap')
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Packet link '+u);links.append(str(p.relative_to(R)))
 need(len(links)==8,'Eight packet links');out=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(out)==10,'Eleven packet files')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==out,'Frozen outputs')
 for x in base:verify(x)
 return dict(ok=not errors,errors=errors,recorded_on='2026-11-05',protected_files_checked=len(base),safe_predecessor_receipt_reproduced=prior==read(P/'verification.json'),handover_links_rechecked=1395,local_links_checked=8,accepted_bounded_findings=6,source_identities=4,source_operations_preflight_checked=12,new_access_denials=0,new_technical_failures=1,requests_after_confirmed_failure=0,new_stopped_primary_targets=1,total_stopped_primary_targets=140,equivalent_aliases=5,additional_source_restrictions=7,total_unavailable_visual_records=13,visual_pages_requested=0,visual_pages_inspected=0,manual_locators=9,selected_historical_Patents_Act49_verified=True,Regulations72_or_actual_authorisation_grant_verified=False,retained_holds=dec['retained_holds'],unsatisfied_NSW_gates=7,canonical_catalogue_schema_queue_hold_changes=False,excluded_RSL_artifact_accessed=False,pending_current_task_actions=False,limits=['Scoped files/links and safe predecessor reproduction, not whole workspace/liveDB or independent legal review.','Selected Act49covers2022courtwindow,not automatically2020/July2021. Regulations72/formality/lapse/prescribedclasses unverified after technical historyfailure; no alternatecopy recovery.','Deputy208capacity differs from209delegation; no appointment/directions/instrument/service/actualgrant/outcomes verified. Publication/grant/pregrant effects qualified.','Six assistant mode2 dispositions,not individual user/independent review;140stops,5aliases,7extras,13visual limitations,11holds and7NSWgates retained.'],packet_files=out)
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
