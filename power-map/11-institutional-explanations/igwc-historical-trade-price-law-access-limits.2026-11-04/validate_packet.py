"""Scoped ASIC2026 matched-followthrough comparison checks; no network calls or excluded-artifact access."""
from pathlib import Path
import hashlib,json,re,sys,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'igwc-macquarie-trade-price-investigation-boundaries.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3926,'Scoped inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_apco_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};need(len(urls)==len(ss)==5 and all(not x['readable_primary_content'] and not x['substantive_content_read'] for x in ss),'Five failed original-source identities,zero readable bodies')
 need(sum(x['read_scope']=='tool_timeout_400' for x in ss)==3 and sum(x['read_scope']=='tool_not_accessible' for x in ss)==2,'Three tool400timeouts and two inaccessible resources')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'No archive claim')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==5 and aa['visual_review']==[],'Five failure locators,not provision/visual verification')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and not x['source_hash_bound'],'Locator integrity')
 fs=read(D/'findings.json');ids=['WL'+str(i) for i in range(1,5)];need(fs['research_only'] and fs['original_agenda_section']=='61' and [x['id'] for x in fs['rows']]==ids,'Four qualified process/source-limit findings only')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified boundary')
 for k in ['agenda_ref','predecessor_preservation_ref']:verify(fs[k])
 need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No historical/commencement/legal/population/application upgrade')
 t=fs['source_fields'];need(t=={'intended_water_year':'2021-22','historical_compilation_candidates_search_only':['C2021C00539','F2021C01067'],'amending_Act_candidate_search_only':'C2023A00111','original_source_requests':5,'original_bodies_read':0,'tool_timeouts_reporting_400':3,'tool_not_accessible_responses':2,'independently_verified_origin_HTTP_statuses':0,'historical_provision_verification_complete':False,'amendment_commencement_verification_complete':False,'search_discovery_not_original_legal_verification':True,'major_roadblock':True,'network_verification_stopped':True},'Unverified law/scope/commencement and exact failure categories')
 oldf=read(P/'findings.json')['source_fields'];need(oldf['investigated_trades_reported_in_snapshot']==59 and oldf['reported_sample_compliance_percent']==100 and not oldf['historical_legal_editions_independently_verified'] and not oldf['representative_population_compliance_rate_established'],'Prior sample/legal limits preserved,not independently reassessed')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 pr=read(D/'process.json');need(all(pr[k] for k in ['research_only','all_source_requests_preflighted_against_stops','all_five_failed_targets_stopped_no_recovery','tool_status_not_origin_HTTP_status_inferred','search_discovery_not_legal_body_or_commencement_verification','major_roadblock_reported_and_network_verification_stopped','prior_investigation_sample_and_outcome_limits_preserved']),'Process boundaries')
 for k in ['substantive_historical_or_commencement_verification_completed','canonical_application','external_action','private_water_account_accessed','source_bytes_saved','visual_review_completed']:need(pr[k] is False,'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==9 and sl['query_calls']==4 and sl['unique_primary_targets']==5 and sl['readable_primary_publications']==sl['selected_substantive_text_publications']==sl['metadata_only_publications']==0 and sl['guarded_source_operations']==5,'Bounded discovery followed by five failed original requests')
 for k in ['new_access_denials','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages_requested','visual_pages_inspected']:need(sl[k]==0,'Attempts '+k)
 need(sl['technical_failed_request_attempts']==5 and sl['exact_destination_preflighted_operations']==5 and sl['publisher_identity_link_preflighted_operations']==0 and sl['new_unavailable_visual_requests']==[] and sl['major_roadblock'] and sl['network_verification_stopped'],'Five technical failures and stop,not origin denial or substantive verification')
 for k in ['pending_current_task_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 need(sl['inherited_BEEC_download_outcome_uncertain'],'Prior transfer uncertainty')
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');fails=sl['failed_source_requests'];fu=[x['url'] for x in fails]
 need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'] and nxt['major_roadblock'] and nxt['network_verification_stopped'],'Bounded attempt complete,legal verification blocked')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry']+fu and len(nxt['do_not_blindly_retry'])==116 and nxt['new_stopped_sources']==fu and nxt['new_stop_details']==fails and nxt['source_specific_blocker']['failed_source_requests']==fails and nxt['source_specific_blocker']['severity']=='major_roadblock','111 inherited plus five new stops and major blocker')
 need(len(fails)==5 and sum(x['status']=='tool_timeout_400' for x in fails)==3 and sum(x['status']=='tool_not_accessible' for x in fails)==2,'Exact failure categories')
 for x,y in zip(fails,ss):need(x==y['failed_request'] and x['observed_origin_HTTP_status'] is None and x['attempts']==1 and not x['substantive_content_read'] and not x['edition_or_commencement_metadata_independently_verified'] and not x['retry_or_alternate_route_used'] and x['tool_reported_status_code']==(400 if x['status']=='tool_timeout_400' else None),'Failure provenance,no invented originHTTP/body or retry')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==4 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[] and nxt['certificate_download_outcome_uncertain'],'Aliases/domain/transfer preserved')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==111 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==fails,'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==5 and {x['url'] for x in ops}==urls==set(fu),'Five unique sources,five failed operations,no follow-up requests')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])|{x['url'] for x in pf['additional_current_task_restrictions']}|{pf['related_copy_restriction']['url']}
 for x in ops:
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==111 and x['aliases_at_preflight']==4 and x['additional_restrictions_checked']==2 and x['outcome'],'All requests guarded before failed batch')
 need(pf['additional_current_task_restrictions']==on['additional_current_task_restrictions']==nxt['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route']==nxt['related_unrequested_policy_copy_route'],'Extra/copy restriction')
 need(pf['unavailable_visual_requests_preserved']==on['unavailable_visual_requests']==nxt['unavailable_visual_requests'] and len(nxt['unavailable_visual_requests'])==3 and nxt['new_unavailable_visual_requests']==[],'Three unavailable-visual records preserved,no repeat or new render')
 hv=read(R/'power-map/handover-overnight-v152.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3923 and hv['local_links_checked']==1106 and hv['inherited_BEEC_download_outcome_uncertain'],'H152 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H152 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'source_identities':5,'readable_primary_publications':0,'selected_substantive_text_publications':0,'metadata_only_publications':0,'source_operations_preflight_checked':5,'exact_destination_preflighted_operations':5,'publisher_identity_link_preflighted_operations':0,'manual_failure_locators':5,'queries':9,'query_calls':4,'new_access_denials':0,'technical_failed_request_attempts':5,'tool_timeouts_reporting_400':3,'tool_not_accessible_responses':2,'independently_verified_origin_HTTP_statuses':0,'visual_pages_requested':0,'visual_pages_inspected':0,'failed_requests_repeated':0,'new_stopped_primary_targets':5,'retained_total_stopped_primary_targets':116,'retained_total_equivalent_aliases':4,'accepted_bounded_findings':4,'substantive_legal_findings_accepted':0,'handover_links_rechecked':1106,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'related_copy_recovery_exclusion_preserved':True,'inherited_unavailable_visual_requests_preserved':True,'new_unavailable_visual_request_records':0,'total_unavailable_visual_request_records':3,'major_roadblock':True,'network_verification_stopped':True,'applicable_historical_provisions_verified':False,'amendment_commencement_verified':False,'search_discovery_not_legal_verification':True,'prior_sample_not_reassessed_as_population_or_implementation':True,'private_water_account_accessed':False,'inherited_BEEC_download_outcome_uncertain':True,'pending_current_task_actions':False,'limits':['All five original-source requests failed;three tool400timeouts and two tool-inaccessible responses. Zero original bodies,authenticated edition intervals or commencement read;no authenticated originHTTPstatus. Five failures/process limits,not five legal findings.','Search discovery,Bill/EM,current/later compilations or publication dates not substituted for original applicable law or commencement. Historical legal/complete2021-22coverage and enactment/commencement remain unverified. No alternate date,case,format,volume,host,cache/archive/mirror/copy recovery;network work stopped at major roadblock.','Four assistantmode2bounded source/process dispositions only,no substantive legal acceptance or user/independent review. Prior59-trade sample,marketdata and implementation limits unchanged. No private record,sourcebytes/visualaudit,externalaction,policy adoption,canonical application orholdrelease. Scoped hashes/links,not wholeworkspace/live database or independent legal assurance;all inherited restrictions/gaps and3unavailablevisualrecords retained.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
