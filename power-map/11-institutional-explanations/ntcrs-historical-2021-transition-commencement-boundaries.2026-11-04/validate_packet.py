from pathlib import Path
from urllib.parse import unquote,urlparse
import json,hashlib,importlib.util,re,sys
R=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent;P=D.parent/'ntcrs-administrator-approval-contract-outcome-boundaries.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==4052,'4052 protected files')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_ntcrs_roles_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt reproduced')
 hv=read(R/'power-map/handover-overnight-v161.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==4049 and hv['local_links_checked']==1179 and hv['total_stopped_primary_targets']==119,'Frozen H161 receipt')
 for x in hv['output_files']+[hv['safe_predecessor_packet_ref']]:verify(x)
 for x in hv['local_link_targets']:need((R/x).is_file(),'H161 link '+x)
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};need(len(ss)==len(urls)==7 and [x['id'] for x in ss]==['Act119-index','Rules-versions','Transition-latest','Rules-asmade','Transition-asmade','Rules-body','Transition-body'],'Seven exact resources')
 need(sum(x['readable_primary_content'] for x in ss)==6 and sum(x['substantive_content_read'] for x in ss)==2 and sum(x['read_type']=='metadata' for x in ss)==4 and all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Two originaltexts,fourmetadata,oneunreadtarget;reference-only')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==11 and aa['visual_review']==[],'Eleven text/access locators')
 for x in aa['manual_rows']:need(x['source_id'] in {z['id'] for z in ss} and x['locator'] and not x['source_hash_bound'],'Reference-only locator')
 f=read(D/'findings.json');ids=['NL'+str(i) for i in range(1,9)];need(f['research_only'] and f['original_agenda_sections']==['64'] and [x['id'] for x in f['rows']]==ids and all(x['qualification'] and set(x['anchor_ids'])<=aids for x in f['rows']),'Eight qualified findings')
 for k in ['agenda_ref','predecessor_findings_ref']:verify(f[k])
 need(all(v is False for v in f['stage_boundaries'].values()),'No fullground/procedure,actualexercise,payment or canonical upgrade')
 t=f['legal_fields'];need(t['transitional_Act_id']=='C2020A00120' and t['transitional_Act_asmade_version_interval']==['2020-12-15','2021-09-20'] and t['later_latest_compilation_not_used_as_April_text']=='2021-09-21','April2021as-madeversionselection')
 need(t['Schedules1_3_commencement_trigger']=='same time as Chapter3 of Recycling and Waste Reduction Act2020' and t['Schedules1_3_column3_date_as_recorded']=='2020-12-16' and not t['column3_part_of_Act'] and not t['Chapter3_original_commencement_text_verified'],'Trigger/Column3/assentdistinctions')
 need(t['old_approval_continuity_item']==6 and t['old_approval_immediately_before_repeal_required'] and t['old_regulations_saved_financial_year_end']=='2021-06-30' and t['old_regulations_omissions_as_stated']==['reg1.05','reg2.04','Part6'] and t['modified_penalty_wording_regs_as_stated']==['5.01','5.02','5.08','5.13','5.15'] and not t['all_penalty_liability_abolished_inferred'],'Conditionalapproval/modifiedregulations')
 need(t['2020_21_annual_report_due']=='2021-10-30' and t['saved_regulations_repeal_start']=='2021-10-31','Yearend/reportdeadline/repealseparate')
 need(t['Rules_id']=='F2021L00624' and t['Rules_made_date']=='2021-05-24' and t['Rules_metadata_version_start']=='2021-05-25' and t['Rules_original_section2_commencement']==t['Rules_outcome_year_first_start']=='2021-07-01' and not t['metadata_start_used_as_legal_commencement'],'Legal1Julycommencement,notmetadata25May')
 need(t['old_record_retention_years_from_creation']==5 and not t['retention_restarts_at_commencement'] and not t['full_April_approval_cancellation_ground_procedure_verified'] and not t['actual_MRI_EPSA_decision_or_service_review_verified'],'Recorddurationandpartialframeworklimits')
 need(f['commentary_correction']['initial_shorthand'] and '1July2021' in f['commentary_correction']['corrected_after_original_body'],'Explicit earliercommentarycorrection')
 dec=read(D/'decisions.json');od=read(P/'decisions.json');verify(dec['authority_ref'])
 for k in ['approval_actor','authority_ref','individual_user_review','independent_review','retained_holds','holds_released','canonical_ids_allocated','canonical_catalogue_schema_queue_changes','policy_adopted']:need(dec[k]==od[k],'Authority/hold '+k)
 need(len(dec['retained_holds'])==11 and [x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded assistant dispositions,11holds')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven unsatisfied NSWgates')
 pr=read(D/'process.json')
 for k,v in pr.items():need(v is (False if k in ['source_bytes_saved','visual_review_completed','private_portal_or_workpapers_accessed','external_action','canonical_application'] else True),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==5 and sl['query_calls']==2 and sl['unique_network_tool_calls']==6 and sl['guarded_source_operations']==8 and sl['source_open_or_click_operations']==7 and sl['source_find_operations']==1 and sl['unique_original_targets']==7 and sl['readable_primary_publications']==6 and sl['selected_substantive_text_publications']==2 and sl['metadata_only_publications']==4 and sl['unread_failed_targets']==1,'Finite search/resourceoperationaccounting')
 need(sl['new_access_denials']==0 and sl['new_technical_failures']==1 and sl['new_unavailable_visual_requests']==[] and all(sl[k]==0 for k in ['failed_requests_repeated','inherited_stopped_targets_requested','visual_pages_requested','visual_pages_inspected','source_bytes_saved']),'One technicalstop,no denial/retry/visual')
 for k in ['excluded_RSL_artifact_accessed','private_portal_or_workpapers_accessed','external_action','pending_current_task_actions']:need(sl[k] is False,'No prohibited action '+k)
 need(sl['inherited_BEEC_download_outcome_uncertain'],'Prior transfer uncertainty')
 n=read(D/'next-step.json');on=read(P/'next-step.json');pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==119 and pf['aliases_checked']==on['stopped_url_aliases'] and pf['domains_checked']==on['do_not_access_domains'] and pf['extra_restrictions_checked']==on['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route'],'Inherited119stoppreflight')
 forbidden={unquote(x) for x in on['do_not_blindly_retry']+[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']]+[x['url'] for x in on['additional_current_task_restrictions']]+[on['related_unrequested_policy_copy_route']['url']]};ops=pf['source_operations'];need(len(ops)==8 and {x['url'] for x in ops}==urls,'Eight guardedoperations accountedfor')
 for x in ops:
  host=urlparse(x['url']).hostname;need(unquote(x['url']) not in forbidden and not any(host==z or host.endswith('.'+z) for z in pf['domains_checked']) and x['preflight_passed'] and x['stops_checked']==119 and x['aliases_checked']==4 and x['additional_restrictions_checked']==2 and x['domain_copy_restrictions_checked'] and not x['outcome_pending'] and x['outcome'],'Guard/outcome each operation')
 need(all(x['preflight_type']=='publisher_identity_before_click_exact_resolved_URL_checked_after' and x['resolved_URL_postcheck_passed'] for x in ops[2:7]),'Five publisher identity/exact resolvedpostchecks')
 need(all(x['current_task_failed_targets_checked']==1 and x['url']!=ops[0]['url'] for x in ops[2:]),'New failure checked,noindexrecovery')
 fail=sl['failed_source_requests'];need(len(fail)==1 and fail[0]['url']==ss[0]['url'] and fail[0]['failure_type']=='tool_inaccessible_no_status' and not fail[0]['origin_HTTP_response_authenticated'] and not fail[0]['body_read'] and fail[0]['retry_count']==0,'Inaccessibleindex,nooriginstatus/retry')
 need(n['do_not_blindly_retry']==on['do_not_blindly_retry']+[ss[0]['url']] and len(n['do_not_blindly_retry'])==120 and n['new_stopped_sources']==[ss[0]['url']] and n['new_stop_details']==fail,'Exactnewindexstop120')
 for k in ['stopped_url_aliases','do_not_access_domains','additional_current_task_restrictions','related_unrequested_policy_copy_route','unavailable_visual_requests','certificate_download_outcome_uncertain']:need(n[k]==on[k],'Inherited restriction '+k)
 need(len(n['stopped_url_aliases'])==4 and len(n['unavailable_visual_requests'])==6 and n['new_stopped_aliases']==n['new_domain_stops']==n['new_unavailable_visual_requests']==[],'No removedrestrictions')
 for k,v in n.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 need(n['bounded_check_complete'] and n['holds_unchanged'] and not n['application_authorized'] and not n['major_roadblock'] and not n['crucial_user_decision_required_now'] and n['water_legal_verification_roadblock_remains'],'Boundedpartialcompletion,heldchainsretained')
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Packet link '+u);links.append(str(p.relative_to(R)))
 need(len(links)==8,'Eight packet links');out=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(out)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==out,'Frozen outputs')
 for x in base:verify(x)
 return {'ok':not errors,'errors':errors,'recorded_on':'2026-11-04','protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'handover_links_rechecked':1179,'local_links_checked':len(links),'source_identities':7,'readable_primary_publications':6,'selected_original_text_resources':2,'metadata_resources':4,'unread_failed_targets':1,'source_operations_preflight_checked':8,'publisher_identity_resolved_URL_postchecks':5,'queries':5,'query_calls':2,'unique_network_tool_calls':6,'new_access_denials':0,'new_technical_failures':1,'failed_requests_repeated':0,'new_stopped_primary_targets':1,'total_stopped_primary_targets':120,'equivalent_aliases':4,'total_unavailable_visual_records':6,'visual_pages_requested':0,'visual_pages_inspected':0,'manual_locators':11,'accepted_bounded_findings':8,'partial_transition_framework_verified':True,'full_April_approval_cancellation_framework_verified':False,'original_Rules_commencement':'2021-07-01','metadata_legal_date_distinction_and_commentary_correction_preserved':True,'actual_decision_contract_payment_compliance_outcomes_verified':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'inherited_BEEC_download_outcome_uncertain':True,'water_specific_roadblock_remains':True,'pending_current_task_actions':False,'limits':['Scoped files/links and safe predecessor reproduction,not wholeworkspace/live database or independent legal/financial/outcome assurance.','Two originallegislativetexts,fourmetadataresources,oneunreadinaccessibleindex;no fullAct119Aprilapproval/cancellationgrounds/procedure or actualMRI/EPSAdecisionverified.','OriginalRulessection2says1July2021;metadata25Mayversionstartnotlegalcommencement.Earliercommentaryshorthandcorrected.NoApril/oldoutcomeretroactivity.','Conditionaltransition,saved2020-21reporting,oldreview/recordcontinuityarenotactualapproval,notice,audit,replacement,review,compliance,payment oroutcome. Chapter3originalcommencementnotread;Column3datequalificationpreserved.','Eightassistantmode2findings;allholds/gates/inheritedgaps preserved;one newexacttechnicalindexstop120,noretry/recovery/archive/visual/privateaccess.'],'packet_files':out}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
