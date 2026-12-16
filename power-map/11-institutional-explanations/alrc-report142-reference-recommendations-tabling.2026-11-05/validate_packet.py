from pathlib import Path
from urllib.parse import unquote,urlparse
import json,hashlib,importlib.util,re,sys
R=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent;P=D.parent/'pbr-act-june-july2024-authority-payment-boundaries.2026-11-05'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return dict(path=str(p.relative_to(R)),sha256=sha(p))
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==4472,'4472 protected')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_pbr_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor reproduced')
 hv=read(R/'power-map/handover-overnight-v191.2026-11-05/verification.json');need(hv['ok'] and hv['protected_files_checked']==4469 and hv['local_links_checked']==1419,'Frozen H191')
 for x in hv['output_files']+[hv['safe_predecessor_packet_ref']]:verify(x)
 for x in hv['local_link_targets']:need((R/x).is_file(),'H191 link '+x)
 ids=['AR'+str(i) for i in range(1,7)];dec=read(D/'decisions.json');od=read(P/'decisions.json');verify(dec['authority_ref'])
 for k in ['approval_actor','authority_ref','individual_user_review','independent_review','retained_holds','holds_released','canonical_ids_allocated','canonical_catalogue_schema_queue_changes','policy_adopted']:need(dec[k]==od[k],'Authority '+k)
 need(dec['recorded_on']=='2026-11-05' and len(dec['retained_holds'])==11 and [x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Six assistant dispositions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven NSW gates')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};need(len(ss)==len(urls)==5 and all(x['readable_primary_content'] and not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Five ALRC views/no archive')
 need(all(urlparse(u).hostname=='www.alrc.gov.au' for u in urls),'One issuer,not independent corroboration');verify(read(D/'sources.json')['inherited_case_sources_ref'])
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==8 and aa['visual_review']==[] and all(x['source_id'] in {s['id'] for s in ss} and x['locator'] and x['text_only'] and not x['source_hash_bound'] for x in aa['manual_rows']),'Eight text locators/no visual authentication')
 f=read(D/'findings.json');need(f['research_only'] and [x['id'] for x in f['rows']]==ids and all(x['qualification'] and set(x['anchor_ids'])<=aids for x in f['rows']),'Six qualified findings')
 for k in ['agenda_ref','checkpoint_ref','predecessor_findings_ref','predecessor_sources_ref']:verify(f[k])
 need(all(x is False for x in f['stage_boundaries'].values()),'No stage upgrades');t=f['case_fields']
 for k,v in dict(report_number=142,report_month='2023-12',law_cutoff='2023-11-01',presentation_letter_date='2023-12-15',reference_date='2022-11-04',original_deadline='2023-04-21',amendment_date_reported='2023-04-19',confirmation_date_inquiry_page='2023-04-20',amended_deadline='2023-12-31',tabling_date_issuer_reported='2024-03-21',reference_statutory_basis_as_published='ALRC Act1996 s20(1)',recommendation_count=11,selected_recommendations=[1,7],consultees_reported=131,submissions_reported=428,individual_submissions_reported=301,organisation_submissions_reported=127,survey_responses_reported=41057).items():need(t[k]==v,'Case evidence '+k)
 need(t['individual_submissions_reported']+t['organisation_submissions_reported']==t['submissions_reported'],'Submission denominator')
 for k in ['survey_representative','independent_parliamentary_record_verified','actual_transmission_receipt_timeliness_verified','historical_ALRC_Act_verified','government_disposition_or_enactment_verified','school_compliance_or_causal_outcomes_verified']:need(t[k] is False,'Limit '+k)
 pr=read(D/'process.json')
 for k,v in pr.items():need(v is (False if k in ['source_bytes_saved','visual_review_completed','private_records_accessed','private_portal_opened','reporting_form_opened_or_submitted','external_action','canonical_application'] else True),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==1 and sl['query_calls']==1 and sl['unique_network_tool_calls']==5 and sl['source_operations_count']==11 and sl['unique_original_targets']==5 and sl['readable_primary_publications']==3 and sl['readable_source_views']==5 and sl['substantive_primary_documents']==2,'Network accounting')
 need(sl['failed_source_requests']==[] and sl['new_access_denials']==sl['new_technical_failures']==sl['requests_after_confirmed_failure']==0 and not sl['pending_current_task_actions'] and not sl['excluded_RSL_artifact_accessed'] and not sl['private_records_accessed'] and not sl['external_action'] and sl['source_bytes_saved']==0,'No failure/retry/pending/private/external')
 n=read(D/'next-step.json');on=read(P/'next-step.json');pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==141 and pf['aliases_checked']==5 and pf['additional_restrictions_checked']==7 and pf['domain_copy_restrictions_checked'] and pf['query_preflight'],'Inherited preflight')
 forbidden={unquote(x) for x in on['do_not_blindly_retry']+[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']]+[x['url'] for x in on['additional_current_task_restrictions']]+[on['related_unrequested_policy_copy_route']['url']]};ops=sl['source_operations'];need(len(ops)==11 and len({x['url'] for x in ops})==5 and {x['url'] for x in ops}==urls,'Eleven operations/five targets')
 for x in ops:
  host=urlparse(x['url']).hostname;need(unquote(x['url']) not in forbidden and not any(host==h or host.endswith('.'+h) for h in on['do_not_access_domains']) and x['preflight_passed'] and x['stops_checked']==141 and x['aliases_checked']==5 and x['additional_restrictions_checked']==7 and x['domain_copy_restrictions_checked'] and not x['outcome_pending'] and x['outcome'] and x['resolved_url_postcheck_passed'] and x['tool_ref'] and x['at_utc'],'Preflight/resolved outcome')
 need([ops[i]['link_id'] for i in [3,4]]==[45,46] and all(ops[i]['known_link_identity'] and ops[i]['resolved_url_postcheck_required'] for i in [3,4]),'Observed publication links')
 need(sl['visual_operations']==sl['new_unavailable_visual_requests']==[] and sl['visual_pages_requested']==sl['visual_pages_inspected']==0,'No visual request/retry')
 for k in ['do_not_blindly_retry','stopped_url_aliases','additional_current_task_restrictions','do_not_access_domains','related_unrequested_policy_copy_route','certificate_download_outcome_uncertain','unavailable_visual_requests']:need(n[k]==on[k],'Inherited '+k)
 need(len(n['do_not_blindly_retry'])==141 and n['new_stopped_sources']==n['new_stop_details']==n['new_stopped_aliases']==n['newly_recorded_legacy_source_restrictions']==n['new_domain_stops']==n['new_unavailable_visual_requests']==[] and len(n['unavailable_visual_requests'])==13,'No source/alias/extra/domain/visual changes')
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
 return dict(ok=not errors,errors=errors,recorded_on='2026-11-05',protected_files_checked=len(base),safe_predecessor_receipt_reproduced=prior==read(P/'verification.json'),handover_links_rechecked=1419,local_links_checked=8,accepted_bounded_findings=6,source_identities=5,source_operations_preflight_checked=11,new_access_denials=0,new_technical_failures=0,requests_after_confirmed_failure=0,new_stopped_primary_targets=0,total_stopped_primary_targets=141,equivalent_aliases=5,additional_source_restrictions=7,total_unavailable_visual_records=13,visual_pages_requested=0,visual_pages_inspected=0,manual_locators=8,historical_ALRC_Act_independently_verified=False,independent_tabling_adoption_or_outcomes_verified=False,retained_holds=dec['retained_holds'],unsatisfied_NSW_gates=7,canonical_catalogue_schema_queue_hold_changes=False,excluded_RSL_artifact_accessed=False,pending_current_task_actions=False,limits=['Scoped files/links and safe predecessor reproduction,not whole workspace/liveDB or independent legal review.','Selected ALRC single-issuer text only,not full476page audit,visual authentication,original signed reference or historical Act verification.','Published mandate,selected recommendations,attributed participation and tabling kept separate from actual receipt,enactment,implementation and outcomes.','Six assistant mode2 decisions,not individual user or independent review;all141stops,5aliases,7extras,13visual limits,11holds and7NSWgates retained.'],packet_files=out)
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
