"""Scoped CPA historical-framework/notice checks; no network calls or excluded-artifact access."""
from pathlib import Path
import hashlib,json,re,sys,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'cpa-professional-standards-scheme-conditional-liability.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3800,'Scoped inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_apco_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};u='https://legislation.nsw.gov.au/view/whole/html/2025-08-21/act-1994-081';need(len(urls)==len(ss)==10,'Ten exact source identities')
 need(sum(x['readable_primary_content'] for x in ss)==9 and sum(x['substantive_content_read'] for x in ss)==5 and sum(x['read_scope']=='metadata_only' for x in ss)==4,'Selected text, metadata and unread body distinct')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'No archive claim')
 need([x['url'] for x in ss if x['read_scope']=='unavailable']==[u],'Only NSW body unavailable')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==12 and aa['visual_review']==[],'Twelve selected text/metadata/failure locators, no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and not x['source_hash_bound'],'Locator integrity')
 fs=read(D/'findings.json');ids=['CH'+str(i) for i in range(1,10)];need(fs['research_only'] and fs['original_agenda_section']=='13' and [x['id'] for x in fs['rows']]==ids,'Finding scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 for k in ['agenda_ref','predecessor_preservation_ref']:verify(fs[k])
 need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No individual exercise/implementation or policy upgrade')
 t=fs['source_fields'];expected={'SA_notice_dated':'2025-05-27','SA_notice_published':'2025-06-12','SA_printed_page':1556,'SA_specified_commencement':'2025-08-21','SA_selected_authorised_Act_version':'2020-10-01','ACT_original_notice':'DI2025-215','ACT_original_dated':'2025-07-21','ACT_original_notified':'2025-07-24','ACT_original_remainder_commencement':'2025-08-21','ACT_replacement_notice':'DI2025-311','ACT_replacement_dated':'2025-12-05','ACT_replacement_notified':'2025-12-11','ACT_replacement_remainder_commencement':'2025-12-12','ACT_replacement_revokes_original':True,'ACT_ES_reports_name_discrepancy':True,'ACT_original_page_status_discrepancy_preserved':True,'ACT_August_historical_version_metadata':'R74:2024-09-18/2025-11-12','ACT_December_notification_version_metadata':'R76:2025-12-06/2026-05-15','ACT_historical_statutory_bodies_read':False,'NSW_requested_Act_body_read':False,'NSW_failure_HTTP_status':None};need(t==expected,'Exact chronological observations and legal/metadata limits')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_restrictions_and_BEEC_uncertainty_preserved','original_notice_replacement_and_source_status_distinguished','SA_selected_framework_and_ACT_metadata_limits_preserved','notification_commencement_coverage_and_outcomes_separated','failed_NSW_body_stopped_without_recovery'];negative=['complete_historical_framework_or_all_procedural_compliance_verified','individual_coverage_claim_payment_compliance_or_outcomes_verified','private_member_claim_or_portal_record_accessed','source_bytes_saved','visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==15 and sl['query_calls']==6 and sl['unique_primary_targets']==10 and sl['readable_primary_publications']==9 and sl['selected_substantive_text_publications']==5 and sl['metadata_only_publications']==4 and sl['guarded_source_operations']==17,'Bounded coverage')
 for k in ['new_access_denials','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages_requested','visual_pages_inspected']:need(sl[k]==0,'Attempts '+k)
 failures=sl['failed_source_requests'];need(sl['technical_failed_request_attempts']==1 and len(failures)==1,'One original-body failure');failure=failures[0];need(failure['url']==u and failure['observed_HTTP_status'] is None and failure['attempts']==1 and not failure['substantive_content_read'] and not failure['retry_or_alternate_route_used'],'Exact body failure, no recovery')
 for k in ['pending_current_task_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 need(sl['inherited_BEEC_download_outcome_uncertain'],'Prior transfer uncertainty retained')
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry']+[u] and len(nxt['do_not_blindly_retry'])==106 and nxt['new_stopped_sources']==[u] and nxt['new_stop_details']==[failure] and nxt['source_specific_blocker']==failure,'105 inherited stops plus failed NSW target')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==4 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[] and nxt['certificate_download_outcome_uncertain'],'Aliases/domain/transfer preserved')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==105 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==[failure],'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==17 and {x['url'] for x in ops}==urls and sum(x['url']==u for x in ops)==1,'Ten sources,17guardedoperations,once-only failure')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])|{x['url'] for x in pf['additional_current_task_restrictions']}|{pf['related_copy_restriction']['url']}
 for i,x in enumerate(ops):
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['inherited_stops_at_preflight']==105 and x['stops_at_preflight']==(105 if i<7 else 106) and x['new_failed_targets_checked']==([] if i<7 else [u]) and x['aliases_at_preflight']==4 and x['additional_restrictions_checked']==2 and x['outcome'],'Guarded source operation')
  if i>=7:need(x['url']!=u,'New failure not requested again')
 need(pf['additional_current_task_restrictions']==on['additional_current_task_restrictions']==nxt['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route']==nxt['related_unrequested_policy_copy_route'],'Extra/copy restriction')
 need(pf['unavailable_visual_requests_preserved']==on['unavailable_visual_requests']==nxt['unavailable_visual_requests'],'Prior unavailable renders preserved, none repeated')
 hv=read(R/'power-map/handover-overnight-v143.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3797 and hv['local_links_checked']==1034 and hv['inherited_BEEC_download_outcome_uncertain'],'H143 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H143 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'source_identities':10,'readable_primary_publications':9,'selected_substantive_text_publications':5,'metadata_only_publications':4,'source_operations_preflight_checked':17,'manual_locators':12,'queries':15,'query_calls':6,'new_access_denials':0,'technical_failed_request_attempts':1,'observed_new_failure_HTTP_status':None,'visual_pages_requested':0,'visual_pages_inspected':0,'failed_requests_repeated':0,'new_stopped_primary_targets':1,'retained_total_stopped_primary_targets':106,'retained_total_equivalent_aliases':4,'accepted_bounded_findings':9,'handover_links_rechecked':1034,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'related_copy_recovery_exclusion_preserved':True,'inherited_unavailable_visual_requests_preserved':True,'ACT_SA_original_notice_dates_supported':True,'ACT_replacement_not_original_start_and_status_discrepancy_preserved':True,'selected_SA_statutory_framework_read':True,'ACT_historical_bodies_and_NSW_requested_body_verified':False,'complete_framework_all_procedures_current_status_or_individual_coverage_verified':False,'actual_compliance_payment_or_outcomes_verified':False,'private_member_claim_or_portal_record_accessed':False,'inherited_BEEC_download_outcome_uncertain':True,'pending_current_task_actions':False,'limits':['Original ACT/SA notice dates supported. ACT December replacement/revocation and official name-discrepancy explanation distinct from original August start; stale served DI215 metadata retained, not used to certify current status or an operational gap.','Selected authorised SA Act text and history/index read; not complete historical/current framework or parliamentary/court/compliance audit. ACT R74/R76 metadata identified, bodies unread; ES not statutory substitute. NSW body failed once without HTTP status/body, no recovery.','Five selected-text publications, four metadata pages, one unavailable target. No entire Gazette/Act visual audit, source bytes/archive, private records, individual coverage/claim/payment/compliance/outcomes or external action. Prior unavailable screenshots not repeated.','Scoped inventory/links, not whole-workspace/live-database or independent legal assurance. Assistant mode2 research acceptance, not user/independent review, policy adoption, canonical application or hold release. All inherited restrictions/gaps and BEEC uncertainty remain.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
