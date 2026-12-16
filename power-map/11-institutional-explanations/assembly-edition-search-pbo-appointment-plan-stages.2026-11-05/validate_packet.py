from pathlib import Path
from urllib.parse import unquote,urlparse
import json,hashlib,importlib.util,re,sys
R=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent;P=D.parent/'nhmrc-c16-approval-consultation-delegation-framework.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==4164,'4164 protected files')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_nhmrc_C16_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt reproduced')
 hv=read(R/'power-map/handover-overnight-v169.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==4161 and hv['local_links_checked']==1243 and hv['total_stopped_primary_targets']==126,'Frozen H169 receipt')
 for x in hv['output_files']+[hv['safe_predecessor_packet_ref']]:verify(x)
 for x in hv['local_link_targets']:need((R/x).is_file(),'H169 link '+x)
 ids=['AB'+str(i) for i in range(1,7)]
 dec=read(D/'decisions.json');od=read(P/'decisions.json');verify(dec['authority_ref'])
 for k in ['approval_actor','authority_ref','individual_user_review','independent_review','retained_holds','holds_released','canonical_ids_allocated','canonical_catalogue_schema_queue_changes','policy_adopted']:need(dec[k]==od[k],'Authority/hold '+k)
 need(len(dec['retained_holds'])==11 and [x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded assistant dispositions,11holds')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven unsatisfied NSWgates')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};need(len(ss)==len(urls)==5 and [x['readable_primary_content'] for x in ss]==[True,False,True,True,True] and [x['substantive_content_read'] for x in ss]==[False,False,True,True,True],'Five sources,unreadredirect distinguished')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Referenceonly')
 src=read(D/'sources.json');need(src['source_observation_date']=='2026-11-04' and src['recovery_date']=='2026-11-05','Truthfulobservation/save dates')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==7 and aa['visual_review']==[],'Sevenselectedlocators')
 for x in aa['manual_rows']:need(x['source_id'] in {s['id'] for s in ss} and x['locator'] and not x['source_hash_bound'] and x['access_only']==(x['source_id']=='redirect'),'Text/access distinction')
 f=read(D/'findings.json');need(f['research_only'] and [x['id'] for x in f['rows']]==ids and all(x['qualification'] and set(x['anchor_ids'])<=aids for x in f['rows']),'Sixqualifiedfindings')
 for k in ['agenda_ref','checkpoint_ref','PE1_acceptance_ref','PE1_tabling_ref']:verify(f[k])
 need(all(x is False for x in f['stage_boundaries'].values()),'Nostageupgrade')
 t=f['case_fields'];need([t[k] for k in ['announcement_date','reported_start','plan_date','plan_reported_end','page_end_precision']]==['2026-08-04','2026-08-18','2026-09-14','2027-06-11','June2027'] and all(t[k] is False for k in ['corrected_Assembly_body_verified','original_appointment_or_legal_timing_verified','plan_approval_both_House_tabling_verified','actual_costings_or_outcomes_verified']),'Dates/scopelimits')
 pr=read(D/'process.json')
 for k,v in pr.items():need(v is (False if k in ['source_bytes_saved','visual_review_completed','private_records_allegations_orholders_accessed','external_action','canonical_application'] else True),'Process '+k)
 sl=read(D/'search-log.json');need(sl['recorded_on']=='2026-11-05' and sl['source_reads_on']=='2026-11-04' and len(sl['queries'])==3 and sl['query_calls']==2 and sl['unique_network_tool_calls']==5 and sl['guarded_source_operations']==5 and sl['unique_original_targets']==5 and sl['readable_primary_publications']==4 and sl['selected_substantive_text_publications']==3,'Network/sourcecounts')
 fail=sl['failed_source_requests'];need(len(fail)==1 and fail[0]['url']==ss[1]['url'] and fail[0]['failure_type']=='tool_reported_403' and not fail[0]['origin_HTTP_response_authenticated'] and not fail[0]['body_read'] and fail[0]['retry_count']==0 and sl['new_access_denials']==1 and sl['origin_HTTP_denials_authenticated']==0,'403notoriginbody/status')
 for k in ['new_technical_failures','failed_requests_repeated','inherited_stopped_targets_requested','visual_pages_requested','visual_pages_inspected','source_bytes_saved']:need(sl[k]==0,'Zero '+k)
 for k in ['pending_current_task_actions','excluded_RSL_artifact_accessed','private_records_accessed','external_action']:need(sl[k] is False,'No '+k)
 need(sl['latest_continuation_supersedes_previous_pause'] and sl['inherited_BEEC_download_outcome_uncertain'],'Continuationandprioruncertainty')
 n=read(D/'next-step.json');on=read(P/'next-step.json');pf=sl['preflight'];verify(pf['inherited_next_step_ref']);legacy=pf['legacy_case_restrictions'];need(len(legacy)==4 and pf['stops_checked']==126 and pf['aliases_checked']==on['stopped_url_aliases'] and pf['domains_checked']==on['do_not_access_domains'] and pf['extra_restrictions_checked']==on['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route'],'Preflightinherited/legacy')
 forbidden={unquote(x) for x in on['do_not_blindly_retry']+[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']]+[x['url'] for x in on['additional_current_task_restrictions']]+[on['related_unrequested_policy_copy_route']['url']]+[x['url'] for x in legacy]};ops=sl['source_operations'];need(len(ops)==5 and {x['url'] for x in ops}==urls,'Allsourceops')
 for x in ops:
  host=urlparse(x['url']).hostname;need(unquote(x['url']) not in forbidden and not any(host==z or host.endswith('.'+z) for z in pf['domains_checked']) and x['preflight_passed'] and x['stops_checked']==126 and x['aliases_checked']==4 and x['additional_restrictions_checked']==2 and x['domain_copy_restrictions_checked'] and not x['outcome_pending'] and x['outcome'],'Guard/outcome')
 need(ops[1]['resolved_URL_postcheck_passed'] and sum(x['url']==fail[0]['url'] for x in ops)==1,'Redirectonce/postcheck')
 aliases=n['new_stopped_aliases'];need(len(aliases)==1 and aliases[0]['requested_url']==fail[0]['url'] and aliases[0]['equivalent_resolved_url']==src['provenance']['decoded_redirect_target_not_requested'] and all(x['url']!=aliases[0]['equivalent_resolved_url'] for x in ops),'Decodedaliasnotrequested')
 need(n['stopped_url_aliases']==on['stopped_url_aliases']+aliases and len(n['stopped_url_aliases'])==5 and n['newly_recorded_legacy_source_restrictions']==legacy and n['additional_current_task_restrictions']==on['additional_current_task_restrictions']+legacy and len(n['additional_current_task_restrictions'])==6,'Monotonicnewalias/legacyrestrictions')
 need(n['new_stopped_sources']==[fail[0]['url']] and n['new_stop_details']==fail and n['do_not_blindly_retry']==on['do_not_blindly_retry']+n['new_stopped_sources'] and len(n['do_not_blindly_retry'])==127,'126plusoneglobalstop')
 for k in ['do_not_access_domains','related_unrequested_policy_copy_route','unavailable_visual_requests','certificate_download_outcome_uncertain']:need(n[k]==on[k],'Inherited '+k)
 need(len(n['unavailable_visual_requests'])==7 and n['new_domain_stops']==n['new_unavailable_visual_requests']==[],'No visual/domainchanges')
 for k,v in n.items():
  if k.startswith('preserved_') and k.endswith('_ref') or k.startswith('legacy_') and k.endswith('_ref'):verify(v)
 need(n['bounded_check_complete'] and n['holds_unchanged'] and not n['application_authorized'] and not n['major_roadblock'] and not n['historical_verification_complete'] and not n['execution_paused_after_search'] and n['previous_pause_requested'] and n['latest_user_continuation_authorizes_next_bounded_task'],'Completedrecovery/latestcontinuation')
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Sourcecitation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Packetlink '+u);links.append(str(p.relative_to(R)))
 need(len(links)==8,'Eightlinks');out=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(out)==10,'Eleven-filepacket')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==out,'Frozenoutputs')
 for x in base:verify(x)
 return {'ok':not errors,'errors':errors,'recorded_on':'2026-11-05','protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'handover_links_rechecked':1243,'local_links_checked':8,'accepted_bounded_findings':6,'source_identities':5,'source_operations_preflight_checked':5,'source_reads_repeated_on_recovery':0,'new_access_denials':1,'origin_HTTP_denials_authenticated':0,'new_technical_failures':0,'failed_requests_repeated':0,'new_stopped_primary_targets':1,'total_stopped_primary_targets':127,'equivalent_aliases':5,'additional_source_restrictions':6,'newly_recorded_legacy_restrictions':4,'total_unavailable_visual_records':7,'visual_pages_requested':0,'visual_pages_inspected':0,'manual_locators':7,'original_appointment_Act_approval_tabling_or_delivery_verified':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'pending_current_task_actions':False,'latest_continuation_supersedes_previous_pause':True,'limits':['Scopedfiles/links/safepredecessorreproduction,notwholeworkspace/liveDB or independentlegal/financialassurance.','SourceobservationsNov4,recoveryNov5,norefetchedsuccesses.PBOdigest/page/plan notoriginalinstrument/Act/approval/twoHousetabling/costingdelivery/outcomes.','Assemblyredirect403/decodedProofaliasheld;nofinaleditionabsencefinding. Fourlegacyrestrictionsretainedasextras,notnewfailedrequests.127stops,5aliases,6extras,7visualrecords,11holds/7gates.','Sixassistantmode2findings,noindividualuser/independentreview.Latestcontinuationreopensworkafterpriorpause;nootherprotectedrecordmodified.'],'packet_files':out}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
