from pathlib import Path
from urllib.parse import unquote,urlparse
import json,hashlib,importlib.util,re,sys
R=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent;P=D.parent/'pbo-c1267-request-costing-assumptions-dates.2026-11-05'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==4206,'4206 protected')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_pbo_individual_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor reproduced')
 hv=read(R/'power-map/handover-overnight-v172.2026-11-05/verification.json');need(hv['ok'] and hv['protected_files_checked']==4203 and hv['local_links_checked']==1267,'Frozen H172')
 for x in hv['output_files']+[hv['safe_predecessor_packet_ref']]:verify(x)
 for x in hv['local_link_targets']:need((R/x).is_file(),'H172 link '+x)
 ids=['RI'+str(i) for i in range(1,7)];dec=read(D/'decisions.json');od=read(P/'decisions.json');verify(dec['authority_ref'])
 for k in ['approval_actor','authority_ref','individual_user_review','independent_review','retained_holds','holds_released','canonical_ids_allocated','canonical_catalogue_schema_queue_changes','policy_adopted']:need(dec[k]==od[k],'Authority '+k)
 need(len(dec['retained_holds'])==11 and [x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Six qualified dispositions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven NSW gates')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};need(len(ss)==len(urls)==3 and all(x['readable_primary_content'] and x['substantive_content_read'] for x in ss),'Three readable primary sources');need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Reference only')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==5 and aa['visual_review']==[],'Five locators/no visual');need(all(x['source_id'] in {s['id'] for s in ss} and x['locator'] and x['text_only'] and not x['source_hash_bound'] for x in aa['manual_rows']),'Text provenance')
 f=read(D/'findings.json');need(f['research_only'] and [x['id'] for x in f['rows']]==ids and all(x['qualification'] and set(x['anchor_ids'])<=aids for x in f['rows']),'Six qualified findings')
 for k in ['agenda_ref','checkpoint_ref','predecessor_findings_ref']:verify(f[k])
 need(all(x is False for x in f['stage_boundaries'].values()),'No stage upgrade');t=f['case_fields'];need(t['announcement_date']=='2023-07-26' and t['announced_start']==t['directive_reported_start']=='2023-08-01' and t['retrospective_directive_date']=='2025-06-17' and t['directive_number']=='PD2025_023' and t['Maitland_followup_date']=='2025-06-24','Publication/event dates')
 need(t['reported_overlapping_scheme_implementation'] and all(t[k] is False for k in ['exact_C1267_execution_verified','original_2023_direction_verified','independent_operator_or_audit_confirmation','actual_fiscal_outcomes_verified']),'Reported overlapping scheme not exact lineage/audit/outcomes')
 pr=read(D/'process.json')
 for k,v in pr.items():need(v is (False if k in ['source_bytes_saved','visual_review_completed','private_records_accessed','external_action','canonical_application'] else True),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==2 and sl['query_calls']==1 and sl['unique_network_tool_calls']==3 and sl['source_operations_count']==3 and sl['unique_original_targets']==3 and sl['readable_primary_publications']==3,'Network accounting');need(sl['failed_source_requests']==[] and sl['new_access_denials']==sl['new_technical_failures']==sl['requests_after_confirmed_failure']==0,'No failed source requests')
 need(not sl['pending_current_task_actions'] and not sl['excluded_RSL_artifact_accessed'] and not sl['private_records_accessed'] and not sl['external_action'] and sl['source_bytes_saved']==0,'No pending/private/external action')
 n=read(D/'next-step.json');on=read(P/'next-step.json');pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==129 and pf['aliases_checked']==5 and pf['additional_restrictions_checked']==6 and pf['domain_copy_restrictions_checked'],'Preflight scope')
 forbidden={unquote(x) for x in on['do_not_blindly_retry']+[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']]+[x['url'] for x in on['additional_current_task_restrictions']]+[on['related_unrequested_policy_copy_route']['url']]}
 ops=sl['source_operations'];need(len(ops)==3 and {x['url'] for x in ops}==urls,'Three source operations')
 for x in ops+sl['visual_operations']:
  host=urlparse(x['url']).hostname;need(unquote(x['url']) not in forbidden and not any(host==h or host.endswith('.'+h) for h in on['do_not_access_domains']) and x['preflight_passed'] and x['stops_checked']==129 and x['aliases_checked']==5 and x['additional_restrictions_checked']==6 and not x['outcome_pending'] and x['outcome'],'Preflight/outcome')
 need(all(x['resolved_url_postcheck_passed'] for x in ops),'Postchecked URLs');vf=sl['new_unavailable_visual_requests'];need(sl['visual_operations']==vf==[] and sl['visual_pages_requested']==sl['visual_pages_inspected']==0,'No current visual requests');qp=pf['query_preflight'];need(qp['queries_do_not_target_stopped_sources'] and qp['stops_checked']==129 and qp['aliases_checked']==5 and qp['additional_restrictions_checked']==6 and qp['domains_checked']==on['do_not_access_domains'],'Query preflight')
 for k in ['do_not_blindly_retry','stopped_url_aliases','additional_current_task_restrictions','do_not_access_domains','related_unrequested_policy_copy_route','certificate_download_outcome_uncertain']:need(n[k]==on[k],'Inherited '+k)
 need(n['new_stopped_sources']==n['new_stop_details']==n['new_stopped_aliases']==n['newly_recorded_legacy_source_restrictions']==n['new_domain_stops']==[] and n['new_unavailable_visual_requests']==vf and n['unavailable_visual_requests']==on['unavailable_visual_requests']+vf and len(n['unavailable_visual_requests'])==10,'Monotonic restrictions')
 for k,v in n.items():
  if k.startswith('preserved_') and k.endswith('_ref') or k.startswith('legacy_') and k.endswith('_ref'):verify(v)
 need(n['bounded_check_complete'] and n['holds_unchanged'] and not n['application_authorized'] and not n['historical_verification_complete'] and not n['major_roadblock'],'Bounded completion')
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Packet link '+u);links.append(str(p.relative_to(R)))
 need(len(links)==8,'Eight packet links');out=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(out)==10,'Eleven packet files')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==out,'Frozen outputs')
 for x in base:verify(x)
 return {'ok':not errors,'errors':errors,'recorded_on':'2026-11-05','protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'handover_links_rechecked':1267,'local_links_checked':8,'accepted_bounded_findings':6,'source_identities':3,'source_operations_preflight_checked':3,'new_access_denials':0,'new_technical_failures':0,'requests_after_confirmed_failure':0,'new_stopped_primary_targets':0,'total_stopped_primary_targets':129,'equivalent_aliases':5,'additional_source_restrictions':6,'total_unavailable_visual_records':10,'visual_pages_requested':0,'visual_pages_inspected':0,'manual_locators':5,'reported_overlapping_scheme_implementation':True,'exact_C1267_execution_or_fiscal_outcomes_verified':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'pending_current_task_actions':False,'limits':['Scoped files/links and safe predecessor reproduction, not whole workspace/live database or independent fiscal/legal assurance.','Three selected official texts readable; no current visual request or byte archive. Inherited request/date/numeric and visual gaps retained.','Reported implementation of overlapping scheme not exact C1267 execution or original2023direction. Same-publisher accounts not independent audit; planned capital and reported demand not payment, completion or causal outcomes.','Six assistant mode2 decisions, not individual user/independent review;129stops,5aliases,6extras,10visual limitations,11holds and7NSWgates retained.'],'packet_files':out}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
