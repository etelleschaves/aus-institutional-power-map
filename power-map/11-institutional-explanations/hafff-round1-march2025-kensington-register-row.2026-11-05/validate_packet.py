from pathlib import Path
from urllib.parse import unquote, urlparse
import json, hashlib, importlib.util, re, sys
R = Path(__file__).resolve().parents[3]
D = Path(__file__).resolve().parent
P = D.parent / 'swift-walk-hafff-funding-opening-records.2026-11-05'
def read(p): return json.loads(p.read_text())
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p): return dict(path=str(p.relative_to(R)), sha256=sha(p))
def check():
 errors = []
 def need(v, s):
  if not v: errors.append(s)
 def verify(x): need((R/x['path']).is_file() and sha(R/x['path']) == x['sha256'], 'Drift '+x['path'])
 base = read(D/'preservation-baseline.json')['files']
 need(len(base) == len({x['path'] for x in base}) == 4556, '4556 scoped files')
 for x in base: verify(x)
 spec = importlib.util.spec_from_file_location('safe_Swift_prior', P/'validate_packet.py')
 m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
 prior = m.check()
 need(prior['ok'] and prior == read(P/'verification.json'), 'Safe predecessor reproduced')
 hv = read(R/'power-map/handover-overnight-v197.2026-11-05/verification.json')
 need(hv['ok'] and hv['protected_files_checked'] == 4553 and hv['local_links_checked'] == 1467, 'Frozen H197')
 for x in hv['output_files'] + [hv['safe_predecessor_packet_ref']]: verify(x)
 for x in hv['local_link_targets']: need((R/x).is_file(), 'Prior link '+x)
 dec = read(D/'decisions.json'); od = read(P/'decisions.json'); verify(dec['authority_ref'])
 ids = ['RG'+str(i) for i in range(1,7)]
 for k in ['approval_actor','authority_ref','individual_user_review','independent_review','retained_holds','holds_released','canonical_ids_allocated','canonical_catalogue_schema_queue_changes','policy_adopted']:
  need(dec[k] == od[k], 'Authority '+k)
 need(len(dec['retained_holds']) == 11 and [x['finding_id'] for x in dec['rows']] == ids and all(x['status'] == 'accepted_bounded_research' and x['reason'] and x['scope'] for x in dec['rows']), 'Six assistant dispositions')
 gates = read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates']
 need(len(gates) == 7 and all(x['status'] == 'not_satisfied_by_this_draft' for x in gates), 'Seven NSW gates')
 src = read(D/'sources.json'); ss = src['sources']; urls = {x['url'] for x in ss}; sids = {x['id'] for x in ss}
 need(len(ss) == len(urls) == 3 and all(x['readable_primary_content'] for x in ss) and [x['substantive_content_read'] for x in ss] == [False,True,True] and all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss), 'Navigation and two official publications; no archive')
 verify(src['inherited_case_sources_ref'])
 aa = read(D/'anchors.json'); aids = {x['id'] for x in aa['manual_rows']}
 need(aids == {'R'+str(i) for i in range(1,11)} and aa['visual_review'] == [] and all(x['source_id'] in sids and x['locator'] and x['text_only'] and not x['source_hash_bound'] for x in aa['manual_rows']), 'Ten text locators')
 verify(aa['H197_match_evidence_ref'])
 f = read(D/'findings.json')
 need(f['research_only'] and [x['id'] for x in f['rows']] == ids and all(x['qualification'] and set(x['anchor_ids']) <= aids for x in f['rows']) and all(v is False for v in f['stage_boundaries'].values()), 'Qualified findings and stage boundaries')
 for k in ['agenda_ref','checkpoint_ref','predecessor_findings_ref','predecessor_sources_ref']: verify(f[k])
 t = f['case_fields']
 expected = dict(update_as_of='2025-03-03',release_date='2025-03-04',register_attachment='A',register_heading='Round One Recipient – Signed Funding Agreement',recipient_display_name='SHP X HCA HA Ltd (Assemble)',listed_homes=272,listed_state='VIC',listed_suburb='Kensington',same_recipient_Ivanhoe_homes=307,signed_projects=29,signed_homes=2107,pending_projects=154,pending_homes_up_to=11566,total_projects=183,total_homes=13673,initial_projects=185,after_split_projects=187,one_project_split_into_stages=3,Applicant_withdrawals_reported=4,official_signed_agreement_row_verified=True,candidate_Swift_match_supported=True,source_level_March_count_explanation_verified=True)
 for k,v in expected.items(): need(t[k] == v, 'Evidence '+k)
 for k in ['formal_Swift_name_address_or_projectID_match_verified','actual_agreement_terms_or_execution_date_verified','recipient_legal_identity_or_control_verified','actual_financialclose_payment_or_Swift_occupancy_verified','later_177_contract_cohort_reconciled','visual_row_review_completed','process_status_command_retried']: need(t[k] is False, 'Limit '+k)
 need(t['signed_projects']+t['pending_projects'] == t['total_projects'] and t['signed_homes']+t['pending_homes_up_to'] == t['total_homes'] and t['initial_projects']+t['one_project_split_into_stages']-1 == t['after_split_projects'] and t['after_split_projects']-t['Applicant_withdrawals_reported'] == t['total_projects'], 'March snapshot arithmetic')
 old = read(P/'findings.json')['case_fields']
 need(not old['formal_RoundOne_project_cohort_match_verified'] and not old['actual_funding_instrument_or_contract_inspected'] and old['social_affordable_homes_included'] == 272 and old['homes_total_reported'] == 362, 'Candidate association respects H197 limits')
 for k,v in read(D/'process.json').items():
  need(v is (False if k in ['source_bytes_saved','visual_review_completed','process_status_command_retried','private_records_accessed','private_portal_opened','reporting_form_opened_or_submitted','external_action','canonical_application'] else True), 'Process '+k)
 sl = read(D/'search-log.json'); n = read(D/'next-step.json'); on = read(P/'next-step.json'); pf = sl['preflight']
 verify(pf['inherited_next_step_ref'])
 need(len(sl['queries']) == 3 and sl['query_calls'] == 1 and sl['unique_network_tool_calls'] == 5 and sl['source_calls'] == 4 and sl['source_operations_count'] == 4 and sl['textual_source_operations'] == 3 and sl['visual_source_operations'] == 1 and sl['unique_original_targets'] == 3 and sl['readable_primary_publications'] == sl['readable_source_views'] == 3 and sl['substantive_primary_documents'] == 2, 'Network accounting')
 need(sl['failed_source_requests'] == [] and sl['new_access_denials'] == sl['new_technical_failures'] == sl['requests_after_confirmed_failure'] == 0 and sl['source_bytes_saved'] == 0 and all(not sl[k] for k in ['pending_current_task_actions','excluded_RSL_artifact_accessed','private_records_accessed','process_status_command_retried','external_action']), 'No failures, retries, pending or external action')
 need(pf['stops_checked'] == 146 and pf['aliases_checked'] == 5 and pf['additional_restrictions_checked'] == 7 and pf['domain_copy_restrictions_checked'] and pf['query_preflight'], 'Preflight inventory')
 forbidden = {unquote(x) for x in on['do_not_blindly_retry']+[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']]+[x['url'] for x in on['additional_current_task_restrictions']]+[on['related_unrequested_policy_copy_route']['url']]}
 ops = sl['source_operations']
 need(len(ops) == 4 and {x['url'] for x in ops} == urls, 'Source identities and operation count')
 for i,x in enumerate(ops):
  host = urlparse(x['url']).hostname
  need(unquote(x['url']) not in forbidden and not any(host == h or host.endswith('.'+h) for h in on['do_not_access_domains']) and x['preflight_passed'] and x['stops_checked'] == 146 and x['aliases_checked'] == 5 and x['additional_restrictions_checked'] == 7 and x['domain_copy_restrictions_checked'] and x['current_task_failures_checked'] == 0 and not x['outcome_pending'] and x['resolved_url_postcheck_passed'] and x['outcome'] and x['tool_ref'] and x['at_utc'], 'Source operation '+str(i))
 need([x['tool_ref'] for x in ops] == ['turn1771view0','turn1772view0','turn1773view0','turn1774view0'], 'Original source references')
 need(ops[1]['link_id'] == 4 and ops[2]['link_id'] == 19 and all(x['known_link_identity'] and x['preflight_identity'] and x['resolved_url_postcheck_required'] for x in ops[1:3]), 'Observed link provenance')
 visual = aa['unavailable_visual_requests']
 need(len(visual) == 1 and visual == sl['new_unavailable_visual_requests'] == n['new_unavailable_visual_requests'] and sl['visual_operations'] == [ops[3]] and ops[3]['operation_kind'] == 'screenshot' and ops[3]['pageno'] == 2 and ops[3]['inspectable_image_returned'] is False and sl['visual_pages_requested'] == 1 and sl['visual_pages_inspected'] == 0 and visual[0]['url'] == ss[2]['url'] and visual[0]['zero_based_page'] == 2 and visual[0]['source_ref'] == 'turn1773view0' and visual[0]['result_ref'] == 'turn1774view0' and visual[0]['visually_inspected'] is False, 'Unavailable visual honestly recorded')
 for k in ['do_not_blindly_retry','stopped_url_aliases','additional_current_task_restrictions','do_not_access_domains','related_unrequested_policy_copy_route','certificate_download_outcome_uncertain']: need(n[k] == on[k], 'Inherited '+k)
 need(len(n['do_not_blindly_retry']) == 146 and len(n['stopped_url_aliases']) == 5 and len(n['additional_current_task_restrictions']) == 7 and len(on['unavailable_visual_requests']) == 13 and n['unavailable_visual_requests'] == on['unavailable_visual_requests']+visual and len(n['unavailable_visual_requests']) == 14, 'Stops unchanged; 14 visual limitations')
 need(n['new_stopped_sources'] == n['new_stop_details'] == n['new_stopped_aliases'] == n['newly_recorded_legacy_source_restrictions'] == n['new_domain_stops'] == [], 'No new primary stop')
 for k,v in n.items():
  if k.startswith('preserved_') and k.endswith('_ref') or k.startswith('legacy_') and k.endswith('_ref') or k == 'Redcliffe_prior_gap_ref': verify(v)
 need(n['bounded_check_complete'] and n['holds_unchanged'] and n['network_verification_stopped'] and not any(n[k] for k in ['application_authorized','historical_verification_complete','selected_historical_Act_framework_verified','major_roadblock','crucial_user_decision_required_now']), 'Qualified completion')
 links = []
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)', (D/'README.md').read_text()):
  if '://' in u: need(u in urls, 'Source citation')
  else:
   p = (D/u).resolve(); need(p.is_file() or p == D/'verification.json', 'Packet link'); links.append(str(p.relative_to(R)))
 need(len(links) == 8, 'Eight packet links')
 out = [pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name != 'verification.json']
 need(len(out) == 10, 'Eleven packet files')
 if (D/'verification.json').exists(): need(read(D/'verification.json')['packet_files'] == out, 'Frozen outputs')
 for x in base: verify(x)
 return dict(ok=not errors,errors=errors,recorded_on='2026-11-05',protected_files_checked=len(base),safe_predecessor_receipt_reproduced=prior == read(P/'verification.json'),handover_links_rechecked=1467,local_links_checked=8,accepted_bounded_findings=6,source_identities=3,source_operations_preflight_checked=4,new_access_denials=0,new_technical_failures=0,requests_after_confirmed_failure=0,new_stopped_primary_targets=0,total_stopped_primary_targets=146,equivalent_aliases=5,additional_source_restrictions=7,total_unavailable_visual_records=14,visual_pages_requested=1,visual_pages_inspected=0,manual_locators=10,official_signed_agreement_row_verified=True,formal_Swift_project_identity_verified=False,original_contract_or_cash_or_Swift_occupancy_verified=False,retained_holds=dec['retained_holds'],unsatisfied_NSW_gates=7,canonical_catalogue_schema_queue_hold_changes=False,excluded_RSL_artifact_accessed=False,pending_current_task_actions=False,limits=['Scoped files, links and safe predecessor reproduction; not whole workspace/live database or independent review.','Official signed-agreement row, candidate Swift association only; original agreement, formal identity, financial close, payments and occupancy remain open.','March snapshot explanation does not reconcile later 177 contracts; data are applicant-provided and changeable.','One unavailable visual; no inspectable image or origin HTTP denial established. No retry, pointer recovery, archive, private or external action.','Six assistant mode2 decisions; 146 stops, 5 aliases, 7 extras, 14 visual limits, 11 holds and 7 NSW gates.'],packet_files=out)
if __name__ == '__main__':
 v = check(); print(json.dumps(v,indent=2)); sys.exit(0 if v['ok'] else 1)
