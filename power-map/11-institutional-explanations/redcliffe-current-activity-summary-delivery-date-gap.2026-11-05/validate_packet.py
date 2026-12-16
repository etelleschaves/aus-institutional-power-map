from pathlib import Path
from urllib.parse import unquote,urlparse
import json,hashlib,importlib.util,re,sys
R=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent;P=D.parent/'regional-hospital-parking-reported-implementation-c1267-boundaries.2026-11-05'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==4220,'4220 protected')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_parking_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor reproduced')
 hv=read(R/'power-map/handover-overnight-v173.2026-11-05/verification.json');need(hv['ok'] and hv['protected_files_checked']==4217 and hv['local_links_checked']==1275,'Frozen H173')
 for x in hv['output_files']+[hv['safe_predecessor_packet_ref']]:verify(x)
 for x in hv['local_link_targets']:need((R/x).is_file(),'H173 link '+x)
 ids=['RD'+str(i) for i in range(1,7)];dec=read(D/'decisions.json');od=read(P/'decisions.json');verify(dec['authority_ref'])
 for k in ['approval_actor','authority_ref','individual_user_review','independent_review','retained_holds','holds_released','canonical_ids_allocated','canonical_catalogue_schema_queue_changes','policy_adopted']:need(dec[k]==od[k],'Authority '+k)
 need(len(dec['retained_holds'])==11 and [x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Six qualified dispositions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven NSW gates')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};need(len(ss)==len(urls)==3 and [x['readable_primary_content'] for x in ss]==[False,False,True],'Three identities/one readable');need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Reference only')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==7 and aa['visual_review']==[],'Seven locators/no visual');need(all(x['source_id'] in {s['id'] for s in ss} and x['locator'] and x['text_only'] and not x['source_hash_bound'] for x in aa['manual_rows']),'Text provenance')
 f=read(D/'findings.json');need(f['research_only'] and [x['id'] for x in f['rows']]==ids and all(x['qualification'] and set(x['anchor_ids'])<=aids for x in f['rows']),'Six qualified findings')
 for k in ['agenda_ref','checkpoint_ref','predecessor_findings_ref','Redcliffe_prior_findings_ref','Redcliffe_gap_ref']:verify(f[k])
 need(all(x is False for x in f['stage_boundaries'].values()),'No stage upgrade');t=f['case_fields'];need(t['activity_id']=='NAB-H2H-3200' and t['programme_header']=='2025/26–2028/29' and t['selected_activity_status']=='Submitted' and t['document_publication_date'] is None and not t['filename_approval_verified'],'Identity/version/approval limits')
 need(t['activity_start']=='2024-06-30' and t['activity_end']=='2026-06-29' and t['prior_activity_start']=='2024-12-15' and t['service_delivery_start_field'] is t['service_delivery_end_field'] is None,'Activity/service date distinction')
 need(t['reported_small_to_full_transition'] and all(t[k] is False for k in ['transition_completion_verified','exact_first_service_verified','centre_specific_activity_or_outcomes_verified']),'Transition not completion/first service/outcomes')
 pr=read(D/'process.json')
 for k,v in pr.items():need(v is (False if k in ['source_bytes_saved','visual_review_completed','private_records_accessed','external_action','canonical_application'] else True),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==6 and sl['query_calls']==3 and sl['unique_network_tool_calls']==4 and sl['source_operations_count']==3 and sl['unique_original_targets']==3 and sl['readable_primary_publications']==1,'Network accounting');fail=sl['failed_source_requests'];need(len(fail)==2 and {x['url'] for x in fail}=={ss[0]['url'],ss[1]['url']} and all(x['failure_type']=='tool_timeout_fetching' and x['tool_reported_status']==400 and not x['origin_HTTP_response_authenticated'] and not x['body_read'] and x['retry_count']==0 for x in fail) and sl['new_access_denials']==0 and sl['new_technical_failures']==2 and sl['requests_after_confirmed_failure']==0,'Two tool timeouts, no authenticated denial/retry')
 need(not sl['pending_current_task_actions'] and not sl['excluded_RSL_artifact_accessed'] and not sl['private_records_accessed'] and not sl['external_action'] and sl['source_bytes_saved']==0,'No pending/private/external action')
 n=read(D/'next-step.json');on=read(P/'next-step.json');pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==129 and pf['aliases_checked']==5 and pf['additional_restrictions_checked']==6 and pf['domain_copy_restrictions_checked'],'Preflight scope')
 legacy=pf['legacy_restrictions'];need(len(legacy)==1 and legacy[0]['url'].startswith('https://portal.tenderlink.com/brisbanenorthphn/login?') and legacy[0]['reason'],'Legacy portal held');forbidden={unquote(x) for x in on['do_not_blindly_retry']+[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']]+[x['url'] for x in on['additional_current_task_restrictions']]+[on['related_unrequested_policy_copy_route']['url']]+[x['url'] for x in legacy]}
 ops=sl['source_operations'];need(len(ops)==3 and {x['url'] for x in ops}==urls,'Three source operations')
 for x in ops+sl['visual_operations']:
  host=urlparse(x['url']).hostname;need(unquote(x['url']) not in forbidden and not any(host==h or host.endswith('.'+h) for h in on['do_not_access_domains']) and x['preflight_passed'] and x['stops_checked']==129 and x['aliases_checked']==5 and x['additional_restrictions_checked']==6 and not x['outcome_pending'] and x['outcome'],'Preflight/outcome')
 need(ops[2]['resolved_url_postcheck_passed'],'Postchecked URLs');vf=sl['new_unavailable_visual_requests'];need(sl['visual_operations']==vf==[] and sl['visual_pages_requested']==sl['visual_pages_inspected']==0,'No current visual requests');qp=pf['query_preflight'];need(qp['queries_do_not_target_stopped_sources'] and qp['stops_checked']==129 and qp['aliases_checked']==5 and qp['additional_restrictions_checked']==6 and qp['domains_checked']==on['do_not_access_domains'],'Query preflight')
 for k in ['stopped_url_aliases','do_not_access_domains','related_unrequested_policy_copy_route','certificate_download_outcome_uncertain','unavailable_visual_requests']:need(n[k]==on[k],'Inherited '+k)
 need(n['new_stopped_sources']==[x['url'] for x in fail] and n['new_stop_details']==fail and n['do_not_blindly_retry']==on['do_not_blindly_retry']+n['new_stopped_sources'] and len(n['do_not_blindly_retry'])==131,'129plus2stops')
 need(n['newly_recorded_legacy_source_restrictions']==legacy and n['additional_current_task_restrictions']==on['additional_current_task_restrictions']+legacy and len(n['additional_current_task_restrictions'])==7,'Legacy portal added as extra, not failed request')
 need(n['new_stopped_aliases']==n['new_domain_stops']==n['new_unavailable_visual_requests']==[] and len(n['unavailable_visual_requests'])==10,'No alias/domain/visual changes')
 verify(n['Redcliffe_prior_gap_ref']);need(len(pf['later_query_preflights'])==2 and all(x['legacy_portal_held'] and x['stops_checked']==129 for x in pf['later_query_preflights']),'Later query preflights')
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
 return {'ok':not errors,'errors':errors,'recorded_on':'2026-11-05','protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'handover_links_rechecked':1275,'local_links_checked':8,'accepted_bounded_findings':6,'source_identities':3,'source_operations_preflight_checked':3,'new_access_denials':0,'new_technical_failures':2,'requests_after_confirmed_failure':0,'new_stopped_primary_targets':2,'total_stopped_primary_targets':131,'equivalent_aliases':5,'additional_source_restrictions':7,'total_unavailable_visual_records':10,'visual_pages_requested':0,'visual_pages_inspected':0,'manual_locators':7,'reported_Redcliffe_transition':True,'exact_first_service_or_outcomes_verified':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'pending_current_task_actions':False,'limits':['Scoped files/links and safe predecessor reproduction, not whole workspace/live database or independent fiscal/legal assurance.','One selected regional summary readable; two provider fetch timeouts stopped. No current visual request, byte archive, portal/login or private data.','Regional activity dates, ongoing transition and filename not precise first service, completed expansion, approval or provider term. Planned regional expenditure/process counts not centre-specific payment, measured outcomes or influence.','Six assistant mode2 decisions, not individual user/independent review;131stops,5aliases,7extras,10visual limitations,11holds and7NSWgates retained.'],'packet_files':out}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
