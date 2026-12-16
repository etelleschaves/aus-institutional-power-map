from pathlib import Path
from urllib.parse import unquote,urlparse
import json,hashlib,importlib.util,re,sys
R=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent;P=D.parent/'assembly-edition-search-pbo-appointment-plan-stages.2026-11-05'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==4178,'4178 protected')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_pbo_stage_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor reproduced')
 hv=read(R/'power-map/handover-overnight-v170.2026-11-05/verification.json');need(hv['ok'] and hv['protected_files_checked']==4175 and hv['local_links_checked']==1251,'Frozen H170')
 for x in hv['output_files']+[hv['safe_predecessor_packet_ref']]:verify(x)
 for x in hv['local_link_targets']:need((R/x).is_file(),'H170 link '+x)
 ids=['PL'+str(i) for i in range(1,7)];dec=read(D/'decisions.json');od=read(P/'decisions.json');verify(dec['authority_ref'])
 for k in ['approval_actor','authority_ref','individual_user_review','independent_review','retained_holds','holds_released','canonical_ids_allocated','canonical_catalogue_schema_queue_changes','policy_adopted']:need(dec[k]==od[k],'Authority '+k)
 need(len(dec['retained_holds'])==11 and [x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Six bounded dispositions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven NSW gates')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};need(len(ss)==len(urls)==4 and [x['readable_primary_content'] for x in ss]==[False,False,True,True],'Four sources/two readable')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Reference only')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==6 and aa['visual_review']==[],'Six locators no visual')
 for x in aa['manual_rows']:need(x['source_id'] in {s['id'] for s in ss} and x['locator'] and not x['source_hash_bound'] and x['access_only']==(x['source_id'] in ['history','amending-Act']),'Text/access distinction')
 f=read(D/'findings.json');need(f['research_only'] and [x['id'] for x in f['rows']]==ids and all(x['qualification'] and set(x['anchor_ids'])<=aids for x in f['rows']),'Six qualified findings')
 for k in ['agenda_ref','checkpoint_ref','predecessor_findings_ref']:verify(f[k])
 need(all(x is False for x in f['stage_boundaries'].values()),'No stage upgrade')
 t=f['case_fields'];need(t['statement_date']=='2023-03-20' and t['fiscal_scope']==['2022-23','2023-24','2024-25','2025-26'] and t['readable_published_analytical_output'] and all(t[k] is False for k in ['historical_PBO_law_verified','August_start_rule_verified','approval_both_House_tabling_verified','actual_policy_outcomes_verified']),'Dates and limits')
 pr=read(D/'process.json');need(pr['original_open_uncertainty_preserved'] and pr['no_request_after_confirmed_failure'] and pr['same_target_find_checks']==2 and not pr['alternate_route_recovery'] and not pr['canonical_application'] and not pr['external_action'] and not pr['private_records_accessed'],'Process boundaries')
 sl=read(D/'search-log.json');need(len(sl['queries'])==1 and sl['query_calls']==1 and sl['unique_network_tool_calls']==6 and sl['source_operations_count']==6 and sl['guarded_identity_groups']==5 and sl['same_target_find_checks']==2 and sl['unique_original_targets']==4 and sl['readable_primary_publications']==2,'Network accounting')
 fail=sl['failed_source_requests'];need(len(fail)==2 and {x['url'] for x in fail}=={ss[0]['url'],ss[1]['url']} and all(x['failure_type']=='tool_inaccessible_no_status' and not x['origin_HTTP_response_authenticated'] and not x['body_read'] for x in fail),'Technical failures not denials')
 need(sl['new_access_denials']==0 and sl['new_technical_failures']==2 and sl['requests_after_confirmed_failure']==0 and sl['original_open_result_uninspectable'] and not sl['pending_current_task_actions'] and not sl['excluded_RSL_artifact_accessed'] and not sl['private_records_accessed'],'Access uncertainty and stop discipline')
 n=read(D/'next-step.json');on=read(P/'next-step.json');pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==127 and pf['aliases_checked']==5 and pf['additional_restrictions_checked']==6 and pf['domain_copy_restrictions_checked'],'Inherited preflight')
 forbidden={unquote(x) for x in on['do_not_blindly_retry']+[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']]+[x['url'] for x in on['additional_current_task_restrictions']]+[on['related_unrequested_policy_copy_route']['url']]};ops=sl['source_operations'];need(len(ops)==5 and {x['url'] for x in ops}==urls,'Five identity groups/four targets')
 for x in ops:
  host=urlparse(x['url']).hostname;need(unquote(x['url']) not in forbidden and not any(host==h or host.endswith('.'+h) for h in on['do_not_access_domains']) and x['preflight_passed'] and not x['outcome_pending'] and x['outcome'],'Preflight/outcome')
 need(ops[-1]['resolved_url_postcheck_passed'] and ops[2]['source_operations']==2 and fail[1]['uncertain_original_result'] and fail[1]['same_target_find_checks']==2,'Resolved URL and honest same-target checks')
 need(n['new_stopped_sources']==[x['url'] for x in fail] and n['new_stop_details']==fail and n['do_not_blindly_retry']==on['do_not_blindly_retry']+n['new_stopped_sources'] and len(n['do_not_blindly_retry'])==129,'129 stops')
 for k in ['stopped_url_aliases','additional_current_task_restrictions','do_not_access_domains','related_unrequested_policy_copy_route','unavailable_visual_requests','certificate_download_outcome_uncertain']:need(n[k]==on[k],'Inherited '+k)
 need(n['new_stopped_aliases']==n['newly_recorded_legacy_source_restrictions']==n['new_domain_stops']==n['new_unavailable_visual_requests']==[],'No extra stop changes')
 for k,v in n.items():
  if k.startswith('preserved_') and k.endswith('_ref') or k.startswith('legacy_') and k.endswith('_ref'):verify(v)
 need(n['bounded_check_complete'] and n['holds_unchanged'] and not n['application_authorized'] and not n['historical_verification_complete'] and not n['major_roadblock'],'Completion scope')
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Packet link '+u);links.append(str(p.relative_to(R)))
 need(len(links)==8,'Eight packet links');out=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(out)==10,'Eleven packet files')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==out,'Frozen outputs')
 for x in base:verify(x)
 return {'ok':not errors,'errors':errors,'recorded_on':'2026-11-05','protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'handover_links_rechecked':1251,'local_links_checked':8,'accepted_bounded_findings':6,'source_identities':4,'source_operations_preflight_checked':6,'same_target_inspection_checks':2,'original_open_result_uninspectable':True,'requests_after_confirmed_failure':0,'new_access_denials':0,'origin_HTTP_denials_authenticated':0,'new_technical_failures':2,'new_stopped_primary_targets':2,'total_stopped_primary_targets':129,'equivalent_aliases':5,'additional_source_restrictions':6,'total_unavailable_visual_records':7,'visual_pages_requested':0,'visual_pages_inspected':0,'manual_locators':6,'readable_published_2023_output_verified':True,'historical_law_or_actual_policy_outcomes_verified':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'pending_current_task_actions':False,'limits':['Scoped files, links and safe predecessor reproduction; not whole workspace/live database or independent legal/fiscal assurance.','Original amendment open response uninspectable after context truncation; two same-target inspection checks inaccessible. No success/denial inferred for original result, no later recovery.','Selected2023statement text, not visual/full numerical audit, original advice, precise publication/compliance, complete costing population or actual outcomes.','Six assistant mode2 findings, not individual user or independent review; all129stops,5aliases,6extras,7visual records,11holds and7NSWgates retained.'],'packet_files':out}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
