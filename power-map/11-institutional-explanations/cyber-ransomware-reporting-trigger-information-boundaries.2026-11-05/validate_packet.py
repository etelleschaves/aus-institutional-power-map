from pathlib import Path
from urllib.parse import unquote,urlparse
import json,hashlib,importlib.util,re,sys
R=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent;P=D.parent/'corporations-1707da-original-opt-in-commencement.2026-11-05'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==4304,'4304 protected')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_1707da_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor reproduced')
 hv=read(R/'power-map/handover-overnight-v179.2026-11-05/verification.json');need(hv['ok'] and hv['protected_files_checked']==4301 and hv['local_links_checked']==1323,'Frozen H179')
 for x in hv['output_files']+[hv['safe_predecessor_packet_ref']]:verify(x)
 for x in hv['local_link_targets']:need((R/x).is_file(),'H179 link '+x)
 ids=['CY'+str(i) for i in range(1,7)];dec=read(D/'decisions.json');od=read(P/'decisions.json');verify(dec['authority_ref'])
 for k in ['approval_actor','authority_ref','individual_user_review','independent_review','retained_holds','holds_released','canonical_ids_allocated','canonical_catalogue_schema_queue_changes','policy_adopted']:need(dec[k]==od[k],'Authority '+k)
 need(dec['recorded_on']=='2026-11-05' and len(dec['retained_holds'])==11 and [x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Six delegated dispositions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven NSW gates')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};need(len(ss)==len(urls)==6 and all(x['readable_primary_content'] and not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss) and [x['substantive_content_read'] for x in ss]==[True,False,True,False,False,True],'Six views/three publications/no archive')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==10 and aa['visual_review']==[] and all(x['source_id'] in {s['id'] for s in ss} and x['locator'] and x['text_only'] and not x['source_hash_bound'] and not x['access_only'] for x in aa['manual_rows']),'Ten textual locators')
 f=read(D/'findings.json');need(f['research_only'] and [x['id'] for x in f['rows']]==ids and all(x['qualification'] and set(x['anchor_ids'])<=aids for x in f['rows']),'Six qualified findings')
 for k in ['agenda_ref','checkpoint_ref','predecessor_findings_ref']:verify(f[k])
 need(all(x is False for x in f['stage_boundaries'].values()),'No stage upgrades');t=f['case_fields']
 need(t['Act_ID']=='C2024A00098' and t['Act_assent']=='2024-11-29' and t['Rules_ID']=='F2025L00278' and t['Rules_made']=='2025-02-27' and t['Rules_registered']==t['Rules_generic_metadata_effective']=='2025-03-03','Original identities/dates')
 need(t['Act_Part3_commencement_rule']=='Proclamation or day after end of six-month period beginning on assent' and t['Act_table_column3_Part3_date']=='2025-05-29' and t['guidance_active_date']=='2025-05-30' and not t['exact_commencement_resolved'],'Commencement discrepancy not collapsed')
 need(t['full_year_threshold_AUD']==3000000 and t['turnover_comparator']=='exceeds' and t['part_year_formula']=='3000000 * days_business_carried_on_in_part / days_in_previous_financial_year' and t['ordinary_limb_excludes_responsible_entities'] and t['critical_infrastructure_limb_requires_Part2B_applicability'],'Eligibility/threshold conditions')
 need(t['deadline_hours']==72 and t['clock']=='making payment or becoming aware payment made, whichever applicable' and t['penalty_units_for_section27_failure']==60 and t['good_faith_protection_not_blanket_immunity'],'Clock/qualified protection')
 need(t['guidance_threshold_timing_inconsistencies_preserved'] and t['guidance_phase1_dates']==['2025-05-30','2025-12-31'] and t['guidance_phase1_label']=='6 months' and t['guidance_phase2_from']=='2026-01-01','Guidance discrepancies/policy phases')
 need(not t['guidance_edition_date_verified'] and not t['current_specifying_rules_or_delegation_verified'] and not t['actual_report_payment_enforcement_or_outcome_verified'],'Edition/instrument/actuals not inferred')
 pr=read(D/'process.json')
 for k,v in pr.items():need(v is (False if k in ['source_bytes_saved','visual_review_completed','private_records_accessed','reporting_form_opened_or_submitted','external_action','canonical_application'] else True),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==4 and sl['query_calls']==2 and sl['unique_network_tool_calls']==6 and sl['source_operations_count']==10 and sl['unique_original_targets']==6 and sl['readable_primary_publications']==3,'Network accounting')
 need(sl['failed_source_requests']==[] and sl['new_access_denials']==sl['new_technical_failures']==sl['requests_after_confirmed_failure']==0,'No new failure/retry')
 need(not sl['pending_current_task_actions'] and not sl['excluded_RSL_artifact_accessed'] and not sl['private_records_accessed'] and not sl['external_action'] and sl['source_bytes_saved']==0,'No pending/private/external')
 n=read(D/'next-step.json');on=read(P/'next-step.json');pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==136 and pf['aliases_checked']==5 and pf['additional_restrictions_checked']==7 and pf['domain_copy_restrictions_checked'],'Inherited preflight')
 forbidden={unquote(x) for x in on['do_not_blindly_retry']+[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']]+[x['url'] for x in on['additional_current_task_restrictions']]+[on['related_unrequested_policy_copy_route']['url']]};ops=sl['source_operations'];need(len(ops)==10 and len({x['url'] for x in ops})==6 and {x['url'] for x in ops}==urls,'Ten operations/six targets')
 for x in ops:
  host=urlparse(x['url']).hostname;need(unquote(x['url']) not in forbidden and not any(host==h or host.endswith('.'+h) for h in on['do_not_access_domains']) and x['preflight_passed'] and x['stops_checked']==136 and x['aliases_checked']==5 and x['additional_restrictions_checked']==7 and x['domain_copy_restrictions_checked'] and not x['outcome_pending'] and x['outcome'] and x['resolved_url_postcheck_passed'],'Preflight/outcome')
 need([ops[i]['action'] for i in [6,7]]==['open_selected_lines','open_selected_lines'] and [ops[i]['lineno'] for i in [6,7]]==[865,1090],'Selected-line scope retained')
 need([ops[i]['pattern'] for i in [8,9]]==['reporting business entity is','Limitations on secondary use'] and all(ops[i]['readable_source_already_checked'] and ops[i]['url']==ops[5]['url'] for i in [6,7,8,9]),'Same readable Act scoped operations, no failed-target recovery')
 need(sl['commencement_search_outcome'] and sl['additional_query_preflight']['passed'],'Incomplete search/provenance retained')
 qp=pf['query_preflight'];need(qp['queries_do_not_target_stopped_sources'] and qp['domains_checked']==on['do_not_access_domains'],'Query preflight')
 need(sl['visual_operations']==sl['new_unavailable_visual_requests']==[] and sl['visual_pages_requested']==sl['visual_pages_inspected']==0,'No visual requests')
 for k in ['do_not_blindly_retry','stopped_url_aliases','additional_current_task_restrictions','do_not_access_domains','related_unrequested_policy_copy_route','certificate_download_outcome_uncertain','unavailable_visual_requests']:need(n[k]==on[k],'Inherited '+k)
 need(n['new_stopped_sources']==n['new_stop_details']==n['new_stopped_aliases']==n['newly_recorded_legacy_source_restrictions']==n['new_domain_stops']==n['new_unavailable_visual_requests']==[] and len(n['do_not_blindly_retry'])==136 and len(n['unavailable_visual_requests'])==12,'No new stops/limitations')
 for k,v in n.items():
  if k.startswith('preserved_') and k.endswith('_ref') or k.startswith('legacy_') and k.endswith('_ref') or k=='Redcliffe_prior_gap_ref':verify(v)
 need(n['bounded_check_complete'] and n['holds_unchanged'] and not n['application_authorized'] and not n['historical_verification_complete'] and not n['major_roadblock'],'Bounded completion with gaps')
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Packet link '+u);links.append(str(p.relative_to(R)))
 need(len(links)==8,'Eight packet links');out=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(out)==10,'Eleven packet files')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==out,'Frozen outputs')
 for x in base:verify(x)
 return {'ok':not errors,'errors':errors,'recorded_on':'2026-11-05','protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'handover_links_rechecked':1323,'local_links_checked':8,'accepted_bounded_findings':6,'source_identities':6,'source_operations_preflight_checked':10,'new_access_denials':0,'new_technical_failures':0,'requests_after_confirmed_failure':0,'new_stopped_primary_targets':0,'total_stopped_primary_targets':136,'equivalent_aliases':5,'additional_source_restrictions':7,'total_unavailable_visual_records':12,'visual_pages_requested':0,'visual_pages_inspected':0,'manual_locators':10,'original_cyber_reporting_predicates_compared_with_guidance':True,'exact_commencement_or_actual_reporting_outcomes_verified':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'pending_current_task_actions':False,'limits':['Scoped files/links and safe predecessor reproduction, not whole workspace/liveDB or independent legal review.','Original Act/Rules and undated current guidance; six URL identities, three publications. Not full current-law/commencement/delegation survey.','Threshold/clock wording and29/30Maycommencement discrepancies retained; policy phases not suspension. Actual reporting, enforcement and security outcomes unverified.','Six assistant mode2 decisions, not individual user/independent review;136stops,5aliases,7extras,12visual limitations,11holds and7NSWgates retained.'],'packet_files':out}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
