from pathlib import Path
from urllib.parse import unquote,urlparse
import json,hashlib,importlib.util,re,sys
R=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent;P=D.parent/'nhmrc-fasd-guideline-approval-publication-scope.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==4122,'4122 protected files')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_nhmrc_approval_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt reproduced')
 hv=read(R/'power-map/handover-overnight-v166.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==4119 and hv['local_links_checked']==1219 and hv['total_stopped_primary_targets']==123,'Frozen H166 receipt')
 for x in hv['output_files']+[hv['safe_predecessor_packet_ref']]:verify(x)
 for x in hv['local_link_targets']:need((R/x).is_file(),'H166 link '+x)
 ids=['NE'+str(i) for i in range(1,7)]
 dec=read(D/'decisions.json');od=read(P/'decisions.json');verify(dec['authority_ref'])
 for k in ['approval_actor','authority_ref','individual_user_review','independent_review','retained_holds','holds_released','canonical_ids_allocated','canonical_catalogue_schema_queue_changes','policy_adopted']:need(dec[k]==od[k],'Authority/hold '+k)
 need(len(dec['retained_holds'])==11 and [x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded assistant dispositions,11holds')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven unsatisfied NSWgates')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};need(len(ss)==len(urls)==1 and ss[0]['id']=='implementation-report' and ss[0]['url']=='https://child-health-research.centre.uq.edu.au/files/11775/Dissemination-implementation-and-evaluation-report.pdf','One distinct original report,not failed full volume')
 need(ss[0]['readable_primary_content'] and ss[0]['substantive_content_read'] and not ss[0]['source_bytes_saved'] and ss[0]['source_sha256'] is None and not ss[0]['governed_archive'] and not ss[0]['publication_date_independently_verified'] and not ss[0]['survey_collection_dates_independently_verified'],'Selected reference-only report and date limits')
 pp=read(D/'sources.json')['publisher_provenance'];verify(pp['prior_developer_source_ref']);need(pp['link_id']==38 and pp['prior_source_id']=='developer-page' and pp['resolved_source_id']=='implementation-report' and pp['not_a_copy_of_stopped_full_volume'],'Separately linked report provenance')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==9 and aa['visual_review']==[],'Nine text locators,no visual review')
 for x in aa['manual_rows']:need(x['source_id']=='implementation-report' and x['locator'] and not x['source_hash_bound'],'Reference-only locator')
 f=read(D/'findings.json');need(f['research_only'] and [x['id'] for x in f['rows']]==ids and all(x['qualification'] and set(x['anchor_ids'])<=aids for x in f['rows']),'Six qualified source-grounded findings')
 for k in ['agenda_ref','original_checkpoint_ref','predecessor_findings_ref']:verify(f[k])
 need(f['original_agenda_sections']==['3','15'] and all(v is False for v in f['stage_boundaries'].values()),'Original agenda,no implementation/causal/application upgrades')
 t=f['report_fields'];need(t['physical_pages']==29 and t['text_lines']==1282 and t['report_publication_date'] is None and t['survey_collection_dates'] is None and t['baseline_target']=='use of existing Guide during revised-guideline development','Report identity and temporal limits')
 need([t[k] for k in ['initiated_survey_sessions','reported_consents','reported_completed','reported_further_partial','reported_Likert_respondents','reported_enabler_valid_responses','reported_barrier_valid_responses']]==[333,232,136,11,143,124,101] and t['derived_completed_plus_partial']==t['reported_completed']+t['reported_further_partial']==147,'Different reported sessions/sample/question denominators;bounded arithmetic')
 need(t['qualitative_multiple_coding_allowed'] and t['reported_existing_Guide_regular_users']==81 and t['reported_existing_Guide_regular_use_percent']==55 and t['followup_planned_months_after_dissemination']==24 and t['registry_recommendation_age_scope']=='children up to16years' and t['REDCap_recommendation_scope']=='all assessment attendees,all ages and diagnostic outcomes','Reported existingGuideuse,future followup and different monitoring scopes')
 need(t['procedures_background_citation_year']==2022 and t['procedures_bibliography_citation_year']==2020 and t['provisional_editing_language_present'] and all(t[k] is False for k in ['independent_conference_group_procedure_verification','completed_post_dissemination_assessment_read','representative_national_uptake_verified','clinical_outcome_or_causal_effect_verified']),'Version/editing/independence/outcome limits')
 pr=read(D/'process.json');falsekeys=['source_bytes_saved','visual_review_completed','clinical_advice_or_patient_records','external_action','canonical_application']
 for k,v in pr.items():need(v is (False if k in falsekeys else True),'Process '+k)
 sl=read(D/'search-log.json');need(sl['queries']==[] and sl['query_calls']==0 and sl['unique_network_tool_calls']==3 and sl['guarded_source_operations']==3 and sl['source_open_or_click_operations']==3 and sl['source_click_operations']==1 and sl['source_open_operations']==2 and sl['source_find_operations']==0 and sl['unique_original_targets']==sl['readable_primary_publications']==sl['selected_substantive_text_publications']==1,'Three sourceoperations/calls,one report,no query')
 need(sl['failed_source_requests']==sl['new_unavailable_visual_requests']==[] and all(sl[k]==0 for k in ['new_access_denials','new_technical_failures','failed_requests_repeated','inherited_stopped_targets_requested','visual_pages_requested','visual_pages_inspected','source_bytes_saved']),'No newfailure/retry/visual/archive')
 for k in ['excluded_RSL_artifact_accessed','private_portal_or_workpapers_accessed','clinical_advice_or_patient_data','external_action','pending_current_task_actions']:need(sl[k] is False,'No prohibited action '+k)
 need(sl['inherited_BEEC_download_outcome_uncertain'],'Inherited transfer uncertainty')
 n=read(D/'next-step.json');on=read(P/'next-step.json');pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==123 and pf['aliases_checked']==on['stopped_url_aliases'] and pf['domains_checked']==on['do_not_access_domains'] and pf['extra_restrictions_checked']==on['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route'],'Inherited source-stop preflight')
 forbidden={unquote(x) for x in on['do_not_blindly_retry']+[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']]+[x['url'] for x in on['additional_current_task_restrictions']]+[on['related_unrequested_policy_copy_route']['url']]};ops=pf['source_operations'];need(len(ops)==3 and {x['url'] for x in ops}==urls and pf['separate_pre_request_entries']==3 and pf['reused_target_entries_reconciled_after']==0,'Each operation separately preflighted')
 for x in ops:
  host=urlparse(x['url']).hostname;need(unquote(x['url']) not in forbidden and not any(host==z or host.endswith('.'+z) for z in pf['domains_checked']) and x['preflight_passed'] and x['stops_checked']==123 and x['aliases_checked']==4 and x['additional_restrictions_checked']==2 and x['domain_copy_restrictions_checked'] and not x['outcome_pending'] and x['outcome'],'Guard/outcome each operation')
 need(ops[0]['preflight_type']=='publisher_identity_before_click_exact_resolved_URL_checked_after' and ops[0]['resolved_URL_postcheck_passed'],'Publisher identity and exact resolved URL postcheck')
 for k in ['do_not_blindly_retry','stopped_url_aliases','do_not_access_domains','additional_current_task_restrictions','related_unrequested_policy_copy_route','unavailable_visual_requests','certificate_download_outcome_uncertain']:need(n[k]==on[k],'Inherited restriction '+k)
 need(len(n['do_not_blindly_retry'])==123 and len(n['stopped_url_aliases'])==4 and len(n['unavailable_visual_requests'])==7 and n['new_stopped_sources']==n['new_stop_details']==n['new_stopped_aliases']==n['new_domain_stops']==n['new_unavailable_visual_requests']==[],'No added/removed source/visual/domain restriction')
 for k,v in n.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 need(n['bounded_check_complete'] and n['holds_unchanged'] and not n['application_authorized'] and not n['historical_verification_complete'] and not n['major_roadblock'] and not n['crucial_user_decision_required_now'] and n['water_legal_verification_roadblock_remains'],'Bounded completion,implementation/approval/prior gaps retained')
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Packet link '+u);links.append(str(p.relative_to(R)))
 need(len(links)==8,'Eight packet links');out=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(out)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==out,'Frozen outputs')
 for x in base:verify(x)
 return {'ok':not errors,'errors':errors,'recorded_on':'2026-11-04','protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'handover_links_rechecked':1219,'local_links_checked':len(links),'source_identities':1,'readable_primary_publications':1,'selected_substantive_text_resources':1,'source_operations_preflight_checked':3,'separate_pre_request_ledger_entries':3,'publisher_identity_resolved_URL_postchecks':1,'queries':0,'query_calls':0,'unique_network_tool_calls':3,'new_access_denials':0,'new_technical_failures':0,'failed_requests_repeated':0,'new_stopped_primary_targets':0,'total_stopped_primary_targets':123,'equivalent_aliases':4,'total_unavailable_visual_records':7,'visual_pages_requested':0,'visual_pages_inspected':0,'manual_locators':9,'accepted_bounded_findings':6,'plans_reported_work_and_baseline_distinguished':True,'baseline_counts_arithmetic_checked':True,'new2025national_implementation_or_clinical_causation_verified':False,'completed_post_dissemination_followup_verified':False,'H166_approval_scope_and_source_gaps_retained':True,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'inherited_BEEC_download_outcome_uncertain':True,'water_specific_roadblock_remains':True,'pending_current_task_actions':False,'limits':['Scoped files/links and safe predecessor reproduction,not whole workspace/liveDB or independent legal,survey,financial or clinical assurance.','One original report,selected text.No rawdata,visual/figure audit,sourcearchive,private records or clinical advice.','Prospective/fundingconditional plans and attributed workbegun/established are separate from independently verified rollout/outcomes.Baseline sampledexistingGuideuse notnew2025nationaluptake.','333sessions/232consent/136complete/11partial,143Likert and124/101coding denominators distinct;136+11=147bounded arithmetic,notuniversalcohort.Dates,provisional wording and2022/2020citation difference unresolved.','Planned24monthfollowup andbeliefquestions notactualpatientoutcomes/causality.Sixassistantmode2findings,no individualuser/independentreview;123stops,sevenvisualrecords,11holds,sevenNSWgates andallpriorgaps unchanged.'],'packet_files':out}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
