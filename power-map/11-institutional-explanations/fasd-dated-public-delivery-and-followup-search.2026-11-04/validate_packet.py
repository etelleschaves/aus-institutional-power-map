from pathlib import Path
from urllib.parse import unquote,urlparse
import json,hashlib,importlib.util,re,sys
R=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent;P=D.parent/'nhmrc-fasd-implementation-evaluation-baseline-boundaries.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==4136,'4136 protected files')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_nhmrc_evaluation_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt reproduced')
 hv=read(R/'power-map/handover-overnight-v167.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==4133 and hv['local_links_checked']==1227 and hv['total_stopped_primary_targets']==123,'Frozen H167 receipt')
 for x in hv['output_files']+[hv['safe_predecessor_packet_ref']]:verify(x)
 for x in hv['local_link_targets']:need((R/x).is_file(),'H167 link '+x)
 ids=['FD'+str(i) for i in range(1,5)]
 dec=read(D/'decisions.json');od=read(P/'decisions.json');verify(dec['authority_ref'])
 for k in ['approval_actor','authority_ref','individual_user_review','independent_review','retained_holds','holds_released','canonical_ids_allocated','canonical_catalogue_schema_queue_changes','policy_adopted']:need(dec[k]==od[k],'Authority/hold '+k)
 need(len(dec['retained_holds'])==11 and [x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded assistant dispositions,11holds')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven unsatisfied NSWgates')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};need(len(ss)==len(urls)==3 and [x['id'] for x in ss]==['developer-delivery-record','candidate-paper-unread','release-unread'] and [x['readable_primary_content'] for x in ss]==[True,False,False] and [x['substantive_content_read'] for x in ss]==[True,False,False],'One readable primary account and two unread bodies')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] and x['read_scope'] for x in ss),'Reference-only observations')
 pp=read(D/'sources.json')['publisher_provenance'];verify(pp['developer_previous_context_ref']);need(pp['release_link_id']==50 and pp['recording_links_observed_not_requested']==[63,64,65,66] and pp['introductory_webinar_link_observed_not_requested']==72,'Original developer links,index only')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==6 and aa['visual_review']==[],'Six text/access locators')
 for x in aa['manual_rows']:need(x['source_id'] in {z['id'] for z in ss} and x['locator'] and not x['source_hash_bound'] and x['observation_kind']==('readable_primary_page' if x['source_id']=='developer-delivery-record' else 'access_only_not_publication_content'),'Content/access locator distinction')
 f=read(D/'findings.json');need(f['research_only'] and [x['id'] for x in f['rows']]==ids and all(x['qualification'] and set(x['anchor_ids'])<=aids for x in f['rows']),'Four qualified findings')
 for k in ['agenda_ref','original_checkpoint_ref','predecessor_findings_ref']:verify(f[k])
 need(f['original_agenda_sections']==['3','15'] and all(v is False for v in f['stage_boundaries'].values()),'Original agenda,no clinical/application upgrades')
 t=f['delivery_fields'];need(t['workshop_reported_date']=='2025-07-28' and t['workshop_reported_location']=='Brisbane' and t['reported_recorded_presentations']==4 and t['linked_recordings_inspected_or_played']==0 and t['introductory_webinar_reported_month']=='2025-06' and t['introductory_webinar_exact_day'] is None and t['news_pointer_label_date']=='2025-05-13','Day/month/index precision')
 need(all(t[k] is False for k in ['independent_attendance_upload_or_training_completion_verified','completed_followup_study_verified','candidate_paper_body_read','news_release_body_read','first_dissemination_date_or_followup_due_date_verified','national_uptake_or_clinical_benefit_verified']),'Unverified attendance,followup,firstdate and outcomes')
 pr=read(D/'process.json');falsekeys=['fallback_to_distinct_topic_needed','source_bytes_saved','visual_review_completed','clinical_advice_or_patient_records','external_action','canonical_application']
 for k,v in pr.items():need(v is (False if k in falsekeys else True),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==4 and sl['query_calls']==2 and sl['unique_network_tool_calls']==4 and sl['guarded_source_operations']==4 and sl['source_open_or_click_operations']==3 and sl['source_click_operations']==1 and sl['source_open_operations']==2 and sl['source_find_operations']==1 and sl['unique_original_targets']==3 and sl['readable_primary_publications']==sl['selected_substantive_text_publications']==1,'Bounded query/source coverage')
 fails=sl['failed_source_requests'];need(len(fails)==2 and sl['new_access_denials']==1 and sl['new_access_challenges']==1 and sl['new_source_access_restrictions']==2 and sl['origin_HTTP_denials_authenticated']==0 and [x['failure_type'] for x in fails]==['browser_access_challenge','tool_reported_403'],'Challenge versus tool403,not authenticated origin denials')
 need([x['url'] for x in fails]==[x['url'] for x in ss[1:]] and all(not x['body_read'] and not x['origin_HTTP_response_authenticated'] and x['retry_count']==0 for x in fails),'Two unread sources,no retry')
 need(sl['new_unavailable_visual_requests']==[] and all(sl[k]==0 for k in ['new_technical_failures','failed_requests_repeated','inherited_stopped_targets_requested','visual_pages_requested','visual_pages_inspected','source_bytes_saved']),'No technical retry/visual/archive')
 for k in ['stopped_source_search_result_opened','excluded_RSL_artifact_accessed','private_portal_or_workpapers_accessed','clinical_advice_or_patient_data','external_action','pending_current_task_actions','fallback_to_distinct_topic_triggered']:need(sl[k] is False,'No prohibited/unnecessary action '+k)
 need(sl['fallback_reason'] and sl['inherited_BEEC_download_outcome_uncertain'],'Fallback not triggered,inherited uncertainty')
 n=read(D/'next-step.json');on=read(P/'next-step.json');pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==123 and pf['aliases_checked']==on['stopped_url_aliases'] and pf['domains_checked']==on['do_not_access_domains'] and pf['extra_restrictions_checked']==on['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route'],'Inherited preflight')
 forbidden={unquote(x) for x in on['do_not_blindly_retry']+[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']]+[x['url'] for x in on['additional_current_task_restrictions']]+[on['related_unrequested_policy_copy_route']['url']]};ops=pf['source_operations'];need(len(ops)==4 and {x['url'] for x in ops}==urls and pf['separate_pre_request_entries']==4 and pf['reused_target_entries_reconciled_after']==0,'Each operation separately preflighted')
 for x in ops:
  host=urlparse(x['url']).hostname;need(unquote(x['url']) not in forbidden and not any(host==z or host.endswith('.'+z) for z in pf['domains_checked']) and x['preflight_passed'] and x['stops_checked']==123 and x['aliases_checked']==4 and x['additional_restrictions_checked']==2 and x['domain_copy_restrictions_checked'] and not x['outcome_pending'] and x['outcome'],'Guard/outcome each operation')
 for failure in fails:need(sum(x['url']==failure['url'] for x in ops)==1,'Failed source requested once')
 need(ops[3]['preflight_type']=='publisher_identity_before_click_exact_resolved_URL_checked_after' and ops[3]['resolved_URL_postcheck_passed'],'Publisher identity/resolved URL postcheck')
 for k in ['stopped_url_aliases','do_not_access_domains','additional_current_task_restrictions','related_unrequested_policy_copy_route','unavailable_visual_requests','certificate_download_outcome_uncertain']:need(n[k]==on[k],'Inherited restriction '+k)
 need(n['new_stopped_sources']==[x['url'] for x in fails] and n['new_stop_details']==fails and n['do_not_blindly_retry']==on['do_not_blindly_retry']+n['new_stopped_sources'] and len(n['do_not_blindly_retry'])==125 and len(n['stopped_url_aliases'])==4 and len(n['unavailable_visual_requests'])==7,'123inherited plus2stops,visual/alias limits')
 need(n['new_stopped_aliases']==n['new_domain_stops']==n['new_unavailable_visual_requests']==[],'No extra/visual/domain stop')
 for k,v in n.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 need(n['bounded_check_complete'] and n['holds_unchanged'] and not n['application_authorized'] and not n['historical_verification_complete'] and not n['major_roadblock'] and not n['crucial_user_decision_required_now'] and n['water_legal_verification_roadblock_remains'],'Bounded completion,prior gaps retained')
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Packet link '+u);links.append(str(p.relative_to(R)))
 need(len(links)==8,'Eight packet links');out=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(out)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==out,'Frozen outputs')
 for x in base:verify(x)
 return {'ok':not errors,'errors':errors,'recorded_on':'2026-11-04','protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'handover_links_rechecked':1227,'local_links_checked':len(links),'source_identities':3,'readable_primary_publications':1,'selected_substantive_text_resources':1,'source_operations_preflight_checked':4,'separate_pre_request_ledger_entries':4,'publisher_identity_resolved_URL_postchecks':1,'queries':4,'query_calls':2,'unique_network_tool_calls':4,'new_access_denials':1,'new_access_challenges':1,'origin_HTTP_denials_authenticated':0,'new_technical_failures':0,'failed_requests_repeated':0,'new_stopped_primary_targets':2,'total_stopped_primary_targets':125,'equivalent_aliases':4,'total_unavailable_visual_records':7,'visual_pages_requested':0,'visual_pages_inspected':0,'manual_locators':6,'accepted_bounded_findings':4,'dated_public_delivery_record_found':True,'reported_workshop_date':'2025-07-28','reported_introductory_webinar_month':'2025-06','independent_attendance_video_or_clinicaleffect_verified':False,'completed_followup_study_verified':False,'H166_H167_approval_scope_and_evaluation_gaps_retained':True,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'inherited_BEEC_download_outcome_uncertain':True,'water_specific_roadblock_remains':True,'pending_current_task_actions':False,'limits':['Scoped files/links and safe predecessor reproduction,not whole workspace/liveDB or independent legal,training,survey,financial or clinical assurance.','Readable developer account records28July2025Brisbaneworkshop/fourrecordinglinks andJune2025introductorywebinar;videos,uploaddates,attendance,learning,nationaluptake andclinicalbenefit unverified.','Fourqueries/incompletecoverage,no accessible completedfollowup established.PMCbrowserchallenge andUQNewstool403stopped,no retry/equivalentrecovery;article/release bodies unread.Searchpreviews/URLpathnotbodydate/results evidence.','Fourassistantmode2findings,no individualuser/independentreview;11holds,sevenNSWgates,125stops,sevenvisualrecords andpriorgaps retained.No distincttopic needed because dateddeliveryrecordfound.'],'packet_files':out}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
