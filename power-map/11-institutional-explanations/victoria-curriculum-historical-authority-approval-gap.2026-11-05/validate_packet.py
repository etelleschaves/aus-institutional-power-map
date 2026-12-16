from pathlib import Path
from urllib.parse import unquote,urlparse
import json,hashlib,importlib.util,re,sys
R=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent;P=D.parent/'victoria-curriculum-government-policy-sector-timelines.2026-11-05'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==4346,'4346 protected')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_vic_implementation_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor reproduced')
 hv=read(R/'power-map/handover-overnight-v182.2026-11-05/verification.json');need(hv['ok'] and hv['protected_files_checked']==4343 and hv['local_links_checked']==1347,'Frozen H182')
 for x in hv['output_files']+[hv['safe_predecessor_packet_ref']]:verify(x)
 for x in hv['local_link_targets']:need((R/x).is_file(),'H182 link '+x)
 ids=['HA'+str(i) for i in range(1,7)];dec=read(D/'decisions.json');od=read(P/'decisions.json');verify(dec['authority_ref'])
 for k in ['approval_actor','authority_ref','individual_user_review','independent_review','retained_holds','holds_released','canonical_ids_allocated','canonical_catalogue_schema_queue_changes','policy_adopted']:need(dec[k]==od[k],'Authority '+k)
 need(dec['recorded_on']=='2026-11-05' and len(dec['retained_holds'])==11 and [x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Six delegated dispositions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven NSW gates')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};need(len(ss)==len(urls)==6 and all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss) and [x['readable_primary_content'] for x in ss]==[True,True,True,False,True,True] and [x['substantive_content_read'] for x in ss]==[False,False,True,False,False,True],'Five readable views/one unread report/no archive')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==10 and aa['visual_review']==[] and all(x['source_id'] in {s['id'] for s in ss} and x['locator'] and x['text_only'] and not x['source_hash_bound'] and x['access_only']==(x['source_id']=='unread-report') for x in aa['manual_rows']),'Ten textual locators')
 f=read(D/'findings.json');need(f['research_only'] and [x['id'] for x in f['rows']]==ids and all(x['qualification'] and set(x['anchor_ids'])<=aids for x in f['rows']),'Six qualified findings')
 for k in ['agenda_ref','checkpoint_ref','predecessor_findings_ref']:verify(f[k])
 need(all(x is False for x in f['stage_boundaries'].values()),'No stage upgrades');t=f['case_fields']
 need(t['jurisdiction']=='Victoria' and t['Act']=='Education and Training Reform Act2006' and t['Act_number']=='24/2006' and t['authorised_version']==101 and t['as_at']=='2024-03-06' and t['next_version_effective']=='2024-06-30' and t['reference_announcement']=='2024-06-21' and t['selected_version_window_contains_announcement'] and t['unknown_approval_date_not_bracketed_by_assumption'],'Historical version/announcement window')
 need(t['selected_statutory_sections']==['2.5.1','2.5.2','2.5.3','2.5.5','2.5.9'] and t['course_approval_function']=='2.5.3(2)(b),including(ii)other school years','Selected authority scope')
 need(t['delegation_instrument_form']=='instrument under common seal' and t['delegation_excludes_power_of_delegation'] and t['delegate_classes']==['members of committee established under2.5.7','member of Authority','chief executive officer','other person employed in Department in administration or execution of Act'],'Delegation conditions/classes')
 need(t['public_information_privacy_constraint']=='2.5.3(5) for public information under2.5.3(2)(p)' and t['release_reports_English_Mathematics_year']==2023 and t['release_planned_sector_implementation']=='Term1,2026' and t['historical_release_not_equated_to_current_complete_timetable'],'Information constraint/release scope')
 need(all(t[k] is False for k in ['original_signed_approval_or_actual_delegation_verified','universal_Ministerial_approval_requirement_established','current_or_2023_framework_complete','classroom_delivery_or_actual_spending_verified','annual_report_body_read']),'No approval/currentlaw/actuals upgrade')
 pr=read(D/'process.json')
 for k,v in pr.items():need(v is (False if k in ['source_bytes_saved','visual_review_completed','private_records_accessed','reporting_form_opened_or_submitted','external_action','canonical_application'] else True),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==6 and sl['query_calls']==2 and sl['unique_network_tool_calls']==7 and sl['source_operations_count']==9 and sl['unique_original_targets']==6 and sl['readable_primary_publications']==3 and sl['readable_source_views']==5 and sl['substantive_primary_documents']==2,'Network accounting')
 fail=sl['failed_source_requests'];need(len(fail)==1 and fail[0]['url']==ss[3]['url'] and fail[0]['failure_type']=='empty_tool_body_no_status' and not fail[0]['origin_HTTP_response_authenticated'] and not fail[0]['body_read'] and fail[0]['retry_count']==0 and sl['new_access_denials']==0 and sl['new_technical_failures']==1 and sl['requests_after_confirmed_failure']==0,'One empty report stop/no recovery')
 need(not sl['pending_current_task_actions'] and not sl['excluded_RSL_artifact_accessed'] and not sl['private_records_accessed'] and not sl['external_action'] and sl['source_bytes_saved']==0,'No pending/private/external')
 n=read(D/'next-step.json');on=read(P/'next-step.json');pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==136 and pf['aliases_checked']==5 and pf['additional_restrictions_checked']==7 and pf['domain_copy_restrictions_checked'],'Inherited preflight')
 forbidden={unquote(x) for x in on['do_not_blindly_retry']+[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']]+[x['url'] for x in on['additional_current_task_restrictions']]+[on['related_unrequested_policy_copy_route']['url']]};ops=sl['source_operations'];need(len(ops)==9 and len({x['url'] for x in ops})==6 and {x['url'] for x in ops}==urls,'Nine operations/six targets')
 for x in ops:
  host=urlparse(x['url']).hostname;need(unquote(x['url']) not in forbidden and not any(host==h or host.endswith('.'+h) for h in on['do_not_access_domains']) and x['preflight_passed'] and x['stops_checked']==136 and x['aliases_checked']==5 and x['additional_restrictions_checked']==7 and x['domain_copy_restrictions_checked'] and not x['outcome_pending'] and x['outcome'] and x['resolved_url_postcheck_passed'],'Preflight/outcome')
 need([ops[i]['link_id'] for i in [3,4,5]]==[8,10,0] and all(ops[i]['resolved_url_postcheck_required'] and ops[i]['public_identity'] for i in [3,4,5]),'Report/version/PDF public-link identities')
 need([ops[i]['action'] for i in [6,7,8]]==['find','open_selected_lines','find'] and ops[6]['pattern']=='2.5.3' and ops[7]['lineno']==9156 and ops[8]['pattern']=='learning standards' and ops[8]['matches_found'] is False and sl['no_match_finds']==1,'Selected text operations/no-match distinction')
 need(all(ops[i]['url']==ss[5]['url'] and ops[i]['current_failures_checked']==1 for i in [5,6,7,8]) and sum(x['url']==fail[0]['url'] for x in ops)==1,'Readable Act independent continuation/no failed report recovery')
 need(sl['query_outcomes'] and sl['additional_query_preflight']['passed'],'Empty query/broader discovery provenance')
 qp=pf['query_preflight'];need(qp['queries_do_not_target_stopped_sources'] and qp['domains_checked']==on['do_not_access_domains'],'Query preflight')
 need(sl['visual_operations']==sl['new_unavailable_visual_requests']==[] and sl['visual_pages_requested']==sl['visual_pages_inspected']==0,'No visual requests')
 for k in ['stopped_url_aliases','additional_current_task_restrictions','do_not_access_domains','related_unrequested_policy_copy_route','certificate_download_outcome_uncertain','unavailable_visual_requests']:need(n[k]==on[k],'Inherited '+k)
 need(n['new_stopped_sources']==[fail[0]['url']] and n['new_stop_details']==fail and n['do_not_blindly_retry']==on['do_not_blindly_retry']+n['new_stopped_sources'] and len(n['do_not_blindly_retry'])==137,'136 plus one empty report stop')
 need(n['new_stopped_aliases']==n['newly_recorded_legacy_source_restrictions']==n['new_domain_stops']==n['new_unavailable_visual_requests']==[] and len(n['unavailable_visual_requests'])==12,'No new alias/extra/domain/visual changes')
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
 return {'ok':not errors,'errors':errors,'recorded_on':'2026-11-05','protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'handover_links_rechecked':1347,'local_links_checked':8,'accepted_bounded_findings':6,'source_identities':6,'source_operations_preflight_checked':9,'new_access_denials':0,'new_technical_failures':1,'requests_after_confirmed_failure':0,'new_stopped_primary_targets':1,'total_stopped_primary_targets':137,'equivalent_aliases':5,'additional_source_restrictions':7,'total_unavailable_visual_records':12,'visual_pages_requested':0,'visual_pages_inspected':0,'manual_locators':10,'selected_historical_VCAA_framework_verified':True,'original_signed_approval_delegation_or_classroom_outcomes_verified':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'pending_current_task_actions':False,'limits':['Scoped files/links and safe predecessor reproduction, not whole workspace/liveDB or independent legal review.','Selected authorised version101 Part2.5 for21June2024release window; not unknown approvaldate, wholeAct, current/2023law, original approval or delegation instrument.','Ministerial publication/2026plans distinct from approval/delivery/current timetable. One unread annualreport stopped; no actual spending, stakeholder causation or student outcome inferred.','Six assistant mode2 decisions, not individual user/independent review;137stops,5aliases,7extras,12visual limitations,11holds and7NSWgates retained.'],'packet_files':out}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
