from pathlib import Path
from urllib.parse import unquote,urlparse
import json,hashlib,importlib.util,re,sys
R=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent;P=D.parent/'naa-palace-letters-classification-access-publication.2026-11-05'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return dict(path=str(p.relative_to(R)),sha256=sha(p))
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==4402,'4402 protected')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_naa_case_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor reproduced')
 hv=read(R/'power-map/handover-overnight-v186.2026-11-05/verification.json');need(hv['ok'] and hv['protected_files_checked']==4399 and hv['local_links_checked']==1379,'Frozen H186')
 for x in hv['output_files']+[hv['safe_predecessor_packet_ref']]:verify(x)
 for x in hv['local_link_targets']:need((R/x).is_file(),'H186 link '+x)
 ids=['AL'+str(i) for i in range(1,9)];dec=read(D/'decisions.json');od=read(P/'decisions.json');verify(dec['authority_ref'])
 for k in ['approval_actor','authority_ref','individual_user_review','independent_review','retained_holds','holds_released','canonical_ids_allocated','canonical_catalogue_schema_queue_changes','policy_adopted']:need(dec[k]==od[k],'Authority '+k)
 need(dec['recorded_on']=='2026-11-05' and len(dec['retained_holds'])==11 and [x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Eight assistant dispositions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven NSW gates')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};need(len(ss)==len(urls)==3 and all(x['readable_primary_content'] and not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss) and [x['substantive_content_read'] for x in ss]==[False,False,True],'One Act/three views/no archive')
 verify(read(D/'sources.json')['inherited_case_sources_ref'])
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==12 and aa['visual_review']==[] and len(aa['uninspected_embedded_images'])==1 and all(x['source_id'] in {s['id'] for s in ss} and x['locator'] and x['text_only'] and not x['source_hash_bound'] for x in aa['manual_rows']),'Twelve text locators/uninspected formula')
 f=read(D/'findings.json');need(f['research_only'] and [x['id'] for x in f['rows']]==ids and all(x['qualification'] and set(x['anchor_ids'])<=aids for x in f['rows']),'Eight qualified findings')
 for k in ['agenda_ref','checkpoint_ref','predecessor_findings_ref','predecessor_sources_ref']:verify(f[k])
 need(all(x is False for x in f['stage_boundaries'].values()),'No stage upgrades');t=f['case_fields']
 need(t['Act_series']=='C2004A02796' and t['Act_ID']=='C2019C00179' and t['Act_number_year']=='79/1983' and t['Act_citation']=='Archives Act 1983' and t['Act_compilation']==42 and t['Act_compilation_date']=='2019-04-25' and t['Act_registered']=='2019-05-07' and t['Act_metadata_effective_window']==['2019-04-25','2021-05-16'] and t['reference_event_window']==['2020-05-29','2020-07-14'] and t['historical_selected_Act_framework_verified'],'Historical edition/time-window provenance')
 need(t['Commonwealth_institution_includes']=='official establishment of the Governor-General' and t['section3_exempt_material_not_section33_exempt_record'] and t['ordinary_pre1980_open_access']=='1 January in creation year plus 31' and t['special_record_type_exceptions']==['22A Cabinet notebooks','22B Census information'],'Classification/age/exemption distinctions')
 need(t['DG_delegation_form']=='writing under his or her hand' and t['DG_delegation_exclusion']=='power of delegation' and t['section31_reasonable_examination_withholding'] and t['section35_consultation_and_review_framework_verified'],'Capacity and examination framework')
 need(t['section40A_initial_business_days']==90 and t['section40A_shorter_prescribed_period_and_extensions_qualified'] and t['section42_notice_based_application_days']==28 and t['section42_decision_notification_business_days']==30,'Conditional procedural periods')
 need(all(not t[k] for k in ['original_2016_application_transition_verified','section40A_formula_image_visually_reviewed','relevant_Regulations_verified','court_mandamus_equated_to_section42','actual_case_deadline_or_compliance_verified','actual_delegation_consultation_exemption_or_signed_access_decision_verified','actual_notification_dispatch_receipt_verified','exact_publication_timestamp_verified','political_or_causal_outcomes_verified']),'No transition/deadline/actual performance upgrade')
 pr=read(D/'process.json')
 for k,v in pr.items():need(v is (False if k in ['source_bytes_saved','visual_review_completed','private_records_accessed','underlying_letters_or_RecordSearch_opened','reporting_form_opened_or_submitted','external_action','canonical_application'] else True),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==2 and sl['query_calls']==1 and sl['unique_network_tool_calls']==7 and sl['source_operations_count']==10 and sl['unique_original_targets']==3 and sl['readable_primary_publications']==1 and sl['readable_source_views']==3 and sl['substantive_primary_documents']==1,'Network accounting')
 need(sl['failed_source_requests']==[] and sl['new_access_denials']==sl['new_technical_failures']==sl['requests_after_confirmed_failure']==0 and not sl['pending_current_task_actions'] and not sl['excluded_RSL_artifact_accessed'] and not sl['private_records_accessed'] and not sl['external_action'] and sl['source_bytes_saved']==0,'No failure/retry/pending/private/external')
 n=read(D/'next-step.json');on=read(P/'next-step.json');pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==139 and pf['aliases_checked']==5 and pf['additional_restrictions_checked']==7 and pf['domain_copy_restrictions_checked'],'Inherited preflight')
 forbidden={unquote(x) for x in on['do_not_blindly_retry']+[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']]+[x['url'] for x in on['additional_current_task_restrictions']]+[on['related_unrequested_policy_copy_route']['url']]};ops=sl['source_operations'];need(len(ops)==10 and len({x['url'] for x in ops})==3 and {x['url'] for x in ops}==urls,'Ten operations/three targets')
 for x in ops:
  host=urlparse(x['url']).hostname;need(unquote(x['url']) not in forbidden and not any(host==h or host.endswith('.'+h) for h in on['do_not_access_domains']) and x['preflight_passed'] and x['stops_checked']==139 and x['aliases_checked']==5 and x['additional_restrictions_checked']==7 and x['domain_copy_restrictions_checked'] and not x['outcome_pending'] and x['outcome'] and x['resolved_url_postcheck_passed'],'Preflight/resolved outcome')
 need(ops[2]['link_id']==95 and ops[2]['known_link_identity'] and ops[2]['resolved_url_postcheck_required'] and all(x['url']==ss[2]['url'] for x in ops[2:]) and [x['lineno'] for x in ops[3:]]==[525,860,950,1160,1060,1300,1490],'Official document link and bounded context scope')
 qp=pf['query_preflight'];need(qp['queries_do_not_target_stopped_sources'] and qp['domains_checked']==on['do_not_access_domains'],'Query preflight')
 need(sl['visual_operations']==sl['new_unavailable_visual_requests']==[] and sl['visual_pages_requested']==sl['visual_pages_inspected']==0,'No formula/other visual request')
 for k in ['do_not_blindly_retry','stopped_url_aliases','additional_current_task_restrictions','do_not_access_domains','related_unrequested_policy_copy_route','certificate_download_outcome_uncertain','unavailable_visual_requests']:need(n[k]==on[k],'Inherited '+k)
 need(len(n['do_not_blindly_retry'])==139 and n['new_stopped_sources']==n['new_stop_details']==n['new_stopped_aliases']==n['newly_recorded_legacy_source_restrictions']==n['new_domain_stops']==n['new_unavailable_visual_requests']==[] and len(n['unavailable_visual_requests'])==12,'No source-stop/alias/extra/domain/visual change')
 for k,v in n.items():
  if k.startswith('preserved_') and k.endswith('_ref') or k.startswith('legacy_') and k.endswith('_ref') or k=='Redcliffe_prior_gap_ref':verify(v)
 need(n['bounded_check_complete'] and n['holds_unchanged'] and n['selected_historical_Act_framework_verified'] and not n['application_authorized'] and not n['historical_verification_complete'] and not n['major_roadblock'],'Bounded completion with procedural/actual gaps')
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Packet link '+u);links.append(str(p.relative_to(R)))
 need(len(links)==8,'Eight packet links');out=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(out)==10,'Eleven packet files')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==out,'Frozen outputs')
 for x in base:verify(x)
 return dict(ok=not errors,errors=errors,recorded_on='2026-11-05',protected_files_checked=len(base),safe_predecessor_receipt_reproduced=prior==read(P/'verification.json'),handover_links_rechecked=1379,local_links_checked=8,accepted_bounded_findings=8,source_identities=3,source_operations_preflight_checked=10,new_access_denials=0,new_technical_failures=0,requests_after_confirmed_failure=0,new_stopped_primary_targets=0,total_stopped_primary_targets=139,equivalent_aliases=5,additional_source_restrictions=7,total_unavailable_visual_records=12,visual_pages_requested=0,visual_pages_inspected=0,manual_locators=12,selected_historical_Archives_Act_framework_verified=True,original_2016_transition_or_actual_case_compliance_verified=False,retained_holds=dec['retained_holds'],unsatisfied_NSW_gates=7,canonical_catalogue_schema_queue_hold_changes=False,excluded_RSL_artifact_accessed=False,pending_current_task_actions=False,limits=['Scoped files/links and safe predecessor reproduction, not whole workspace/liveDB or independent legal review.','Selected Actcompilation42 covers2020 window; original2016 transition,Regulations,extension formula and case deadline/compliance not established.','Classification,exemptions,security status,internal reconsideration,court mandamus,notification and actual publication are distinct; no signed case instrument or causal/political outcome verified.','Eight assistant mode2 dispositions, not individual user/independent review;139stops,5aliases,7extras,12visual limitations,11holds and7NSWgates retained.'],packet_files=out)
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
