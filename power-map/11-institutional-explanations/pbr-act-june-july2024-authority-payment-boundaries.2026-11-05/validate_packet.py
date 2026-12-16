from pathlib import Path
from urllib.parse import unquote,urlparse
import json,hashlib,importlib.util,re,sys
R=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent;P=D.parent/'remuneration-tribunal-2024-review-determination-payment-stages.2026-11-05'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return dict(path=str(p.relative_to(R)),sha256=sha(p))
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==4458,'4458 protected')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_remtribunal_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor reproduced')
 hv=read(R/'power-map/handover-overnight-v190.2026-11-05/verification.json');need(hv['ok'] and hv['protected_files_checked']==4455 and hv['local_links_checked']==1411,'Frozen H190')
 for x in hv['output_files']+[hv['safe_predecessor_packet_ref']]:verify(x)
 for x in hv['local_link_targets']:need((R/x).is_file(),'H190 link '+x)
 ids=['PB'+str(i) for i in range(1,8)];dec=read(D/'decisions.json');od=read(P/'decisions.json');verify(dec['authority_ref'])
 for k in ['approval_actor','authority_ref','individual_user_review','independent_review','retained_holds','holds_released','canonical_ids_allocated','canonical_catalogue_schema_queue_changes','policy_adopted']:need(dec[k]==od[k],'Authority '+k)
 need(dec['recorded_on']=='2026-11-05' and len(dec['retained_holds'])==11 and [x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Seven assistant dispositions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven NSW gates')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};need(len(ss)==len(urls)==6 and all(x['readable_primary_content'] and not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss) and [x['substantive_content_read'] for x in ss]==[False,False,False,False,True,True],'One Act/six views/two historical bodies/no archive')
 verify(read(D/'sources.json')['inherited_case_sources_ref']);aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==11 and aa['visual_review']==[] and len(aa['uninspected_embedded_images'])==1 and all(x['source_id'] in {s['id'] for s in ss} and x['locator'] and x['text_only'] and not x['source_hash_bound'] for x in aa['manual_rows']),'Eleven text locators/uninspected unused formula')
 f=read(D/'findings.json');need(f['research_only'] and [x['id'] for x in f['rows']]==ids and all(x['qualification'] and set(x['anchor_ids'])<=aids for x in f['rows']),'Seven qualified findings')
 for k in ['agenda_ref','checkpoint_ref','predecessor_findings_ref','predecessor_sources_ref']:verify(f[k])
 need(all(x is False for x in f['stage_boundaries'].values()),'No stage upgrades');t=f['case_fields']
 need(t['Act_series']=='C2017A00037' and t['Act_number_year']=='37/2017' and t['June_Act_ID']=='C2024C00205' and t['June_compilation']==2 and t['June_compilation_date']=='2024-05-31' and t['June_registered']=='2024-06-12' and t['June_metadata_effective_window']==['2024-05-31','2024-06-30'],'June version/time provenance')
 need(t['July_Act_ID']=='C2024C00269' and t['July_compilation']==3 and t['July_compilation_date']=='2024-07-01' and t['July_registered']=='2024-07-11' and t['July_metadata_effective_window']==['2024-07-01','2024-10-13'] and t['current_index_latest_as_returned']=='C06 / 2026-07-01' and t['history_latest_as_returned']=='C05 / 2026-03-14' and not t['current_history_label_difference_reconciled'] and t['selected_June_July_framework_verified'],'July version and incomplete-current-history limit')
 need(t['selected_sections']==['14','30','31','34','35','44','45','46','46A','47','52A (July)','59 (July)'] and t['Ministerial_salary_determination_excluded_from_45_1'] and t['Ministerial_salary_report_section']=='44' and t['Ministerial_report_tabling_sitting_days']==15,'Determination versus Ministerial reporting scope')
 need(t['section46A_annual_inquiry_mandatory'] and t['section46A_subsequent_determination_discretionary'] and t['section47_determination_form']=='in writing' and t['section47_commencement']=='specified day or event' and t['section47_7_excludes']=='Legislation Act 2003 s42 disallowance' and t['section35_Regulations_must_accord_subject_35_5'],'Estate discretion/operation/disallowance/Regulations distinctions')
 need(t['July_fortnightly_in_arrears_components']==['base salary','electorate allowance','office holder salary if any','vehicle allowance if any'] and t['section59_appropriation_subject_exceptions'] and all(not t[k] for k in ['prescribed_fortnightly_method_verified','annual_rate_divided_by_26_used','actual_inquiries_reasons_notification_or_delegation_compliance_verified','actual_payroll_claims_payments_or_receipt_verified','individual_current_entitlement_or_political_outcomes_verified','H190_metadata_date_and_heading_anomalies_reconciled']),'No method/actualpayment/compliance/anomaly upgrades')
 pr=read(D/'process.json')
 for k,v in pr.items():need(v is (False if k in ['source_bytes_saved','visual_review_completed','private_records_accessed','private_portal_opened','reporting_form_opened_or_submitted','external_action','canonical_application'] else True),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==2 and sl['query_calls']==1 and sl['unique_network_tool_calls']==9 and sl['source_operations_count']==15 and sl['unique_original_targets']==6 and sl['readable_primary_publications']==1 and sl['readable_source_views']==6 and sl['substantive_primary_documents']==2,'Network accounting')
 need(sl['failed_source_requests']==[] and sl['new_access_denials']==sl['new_technical_failures']==sl['requests_after_confirmed_failure']==0 and not sl['pending_current_task_actions'] and not sl['excluded_RSL_artifact_accessed'] and not sl['private_records_accessed'] and not sl['external_action'] and sl['source_bytes_saved']==0,'No failure/retry/pending/private/external')
 n=read(D/'next-step.json');on=read(P/'next-step.json');pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==141 and pf['aliases_checked']==5 and pf['additional_restrictions_checked']==7 and pf['domain_copy_restrictions_checked'],'Inherited preflight')
 forbidden={unquote(x) for x in on['do_not_blindly_retry']+[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']]+[x['url'] for x in on['additional_current_task_restrictions']]+[on['related_unrequested_policy_copy_route']['url']]};ops=sl['source_operations'];need(len(ops)==15 and len({x['url'] for x in ops})==6 and {x['url'] for x in ops}==urls,'Fifteen operations/six targets')
 for x in ops:
  host=urlparse(x['url']).hostname;need(unquote(x['url']) not in forbidden and not any(host==h or host.endswith('.'+h) for h in on['do_not_access_domains']) and x['preflight_passed'] and x['stops_checked']==141 and x['aliases_checked']==5 and x['additional_restrictions_checked']==7 and x['domain_copy_restrictions_checked'] and not x['outcome_pending'] and x['outcome'] and x['resolved_url_postcheck_passed'],'Preflight/resolved outcome')
 need([ops[i]['link_id'] for i in [0,2,3,4,5]]==[1,27,24,92,94] and all(ops[i]['known_link_identity'] and ops[i]['resolved_url_postcheck_required'] for i in [0,2,3,4,5]) and [ops[i]['lineno'] for i in range(6,15)]==[0,1040,1040,1200,1200,875,885,590,1390],'Observed authorising/history/Document links and scoped context requests')
 need(all(ops[i]['url']==ss[4]['url'] for i in [4,7,9,11]) and all(ops[i]['url']==ss[5]['url'] for i in [5,6,8,10,12,13,14]),'Separate June/July body provenance')
 qp=pf['query_preflight'];need(qp['queries_do_not_target_stopped_sources'] and qp['domains_checked']==on['do_not_access_domains'],'Query preflight')
 need(sl['visual_operations']==sl['new_unavailable_visual_requests']==[] and sl['visual_pages_requested']==sl['visual_pages_inspected']==0,'No visual request/retry')
 for k in ['do_not_blindly_retry','stopped_url_aliases','additional_current_task_restrictions','do_not_access_domains','related_unrequested_policy_copy_route','certificate_download_outcome_uncertain','unavailable_visual_requests']:need(n[k]==on[k],'Inherited '+k)
 need(len(n['do_not_blindly_retry'])==141 and n['new_stopped_sources']==n['new_stop_details']==n['new_stopped_aliases']==n['newly_recorded_legacy_source_restrictions']==n['new_domain_stops']==n['new_unavailable_visual_requests']==[] and len(n['unavailable_visual_requests'])==13,'No source/alias/extra/domain/visual changes')
 for k,v in n.items():
  if k.startswith('preserved_') and k.endswith('_ref') or k.startswith('legacy_') and k.endswith('_ref') or k=='Redcliffe_prior_gap_ref':verify(v)
 need(n['bounded_check_complete'] and n['holds_unchanged'] and n['selected_historical_Act_framework_verified'] and not n['application_authorized'] and not n['historical_verification_complete'] and not n['major_roadblock'],'Bounded completion with Regulations/actual-performance limits')
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Packet link '+u);links.append(str(p.relative_to(R)))
 need(len(links)==8,'Eight packet links');out=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(out)==10,'Eleven packet files')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==out,'Frozen outputs')
 for x in base:verify(x)
 return dict(ok=not errors,errors=errors,recorded_on='2026-11-05',protected_files_checked=len(base),safe_predecessor_receipt_reproduced=prior==read(P/'verification.json'),handover_links_rechecked=1411,local_links_checked=8,accepted_bounded_findings=7,source_identities=6,source_operations_preflight_checked=15,new_access_denials=0,new_technical_failures=0,requests_after_confirmed_failure=0,new_stopped_primary_targets=0,total_stopped_primary_targets=141,equivalent_aliases=5,additional_source_restrictions=7,total_unavailable_visual_records=13,visual_pages_requested=0,visual_pages_inspected=0,manual_locators=11,selected_historical_PBR_June_July_framework_verified=True,actual_inquiry_notification_payroll_claim_or_payment_verified=False,retained_holds=dec['retained_holds'],unsatisfied_NSW_gates=7,canonical_catalogue_schema_queue_hold_changes=False,excluded_RSL_artifact_accessed=False,pending_current_task_actions=False,limits=['Scoped files/links and safe predecessor reproduction,not whole workspace/liveDB or independent legal review.','SelectedC02/C03text with distinct version/registration dates;not wholeActs/currenthistory/Regulations/transition audit. Currentindex/historylatest-labeldifference retained.','Mandatoryestateinquiry versus discretionarydetermination,Ministerialreport versus remuneration determination,Regulationsconstraints,fortnightlymethod and appropriation distinguished from actual performance.','Seven assistant mode2 dispositions,not individual user/independent review;141stops,5aliases,7extras,13visual limitations,11holds and7NSWgates retained.'],packet_files=out)
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
