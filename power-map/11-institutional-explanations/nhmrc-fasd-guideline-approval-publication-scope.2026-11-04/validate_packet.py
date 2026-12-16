from pathlib import Path
from urllib.parse import unquote,urlparse
import json,hashlib,importlib.util,re,sys
R=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent;P=D.parent/'nt-icac-2018-appointment-public-record-chain.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==4108,'4108 protected files')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_nt_icac_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt reproduced')
 hv=read(R/'power-map/handover-overnight-v165.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==4105 and hv['local_links_checked']==1211 and hv['total_stopped_primary_targets']==122,'Frozen H165 receipt')
 for x in hv['output_files']+[hv['safe_predecessor_packet_ref']]:verify(x)
 for x in hv['local_link_targets']:need((R/x).is_file(),'H165 link '+x)
 ids=['NG'+str(i) for i in range(1,7)]
 dec=read(D/'decisions.json');od=read(P/'decisions.json');verify(dec['authority_ref'])
 for k in ['approval_actor','authority_ref','individual_user_review','independent_review','retained_holds','holds_released','canonical_ids_allocated','canonical_catalogue_schema_queue_changes','policy_adopted']:need(dec[k]==od[k],'Authority/hold '+k)
 need(len(dec['retained_holds'])==11 and [x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded assistant dispositions,11holds')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven unsatisfied NSWgates')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};need(len(ss)==len(urls)==5 and [x['readable_primary_content'] for x in ss]==[True,True,True,True,False] and [x['substantive_content_read'] for x in ss]==[False,True,True,True,False],'Four selected readable resources and failed full volume separated')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] and x['read_scope'] for x in ss),'Reference-only selected sources')
 provenance=read(D/'sources.json')['publisher_provenance'];need([x['link_id'] for x in provenance]==[14,29,28] and [x['to'] for x in provenance]==['developer-page','brief-original','full-volume-unread'],'Approver/developer publication linkage')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==8 and aa['visual_review']==[] and len(aa['unavailable_visual_requests'])==1,'Eight text locators, uninspected visual recorded')
 for x in aa['manual_rows']:need(x['source_id'] in {z['id'] for z in ss[:-1]} and x['locator'] and not x['source_hash_bound'],'Readable source locator')
 f=read(D/'findings.json');need(f['research_only'] and [x['id'] for x in f['rows']]==ids and all(x['qualification'] and set(x['anchor_ids'])<=aids for x in f['rows']),'Six qualified institutional findings')
 for k in ['original_checkpoint_ref','agenda_ref','Waterloo_discovery_ref','Waterloo_source_dispositions_ref']:verify(f[k])
 need(f['original_agenda_sections']==['3','15'] and all(v is False for v in f['stage_boundaries'].values()),'Original agenda, no clinical/implementation/application upgrades')
 t=f['case_fields'];need(t['reported_approval_date']=='2025-03-24' and t['abridged_publication_date']=='2025-05-13' and t['reported_approval_years']==5 and t['reported_approver_role']=='NHMRC Chief Executive Officer' and t['NHMRC_list_developer']=='University of Queensland' and t['publication_author']=='Australian FASD Guidelines Development Group','Reported actors/dates/term distinct')
 need(t['reported_funding_AUD']==600000 and t['reported_consortium_organisations']==11 and t['reported_grant_reference']=='GO2647','Reported funding only')
 need(t['abridged_physical_pages']==16 and t['approval_statement_page_range']==[25,37] and not t['range_is_within_abridged_file'] and t['approval_statement_page_range'][0]>t['abridged_physical_pages'] and all(not t[k] for k in ['signed_approval_decision_read','full_volume_body_read','historical_legal_or_procedure_version_verified']),'Page inconsistency and legal/instrument gaps preserved')
 pr=read(D/'process.json');falsekeys=['every_operation_had_separate_pre_request_ledger_entry','source_bytes_saved','visual_review_completed','clinical_advice_or_patient_records','external_action','canonical_application']
 for k,v in pr.items():need(v is (False if k in falsekeys else True),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==4 and sl['query_calls']==2 and sl['unique_network_tool_calls']==7 and sl['guarded_source_operations']==8 and sl['source_open_or_click_operations']==5 and sl['source_find_operations']==2 and sl['source_screenshot_operations']==1 and sl['unique_original_targets']==5 and sl['readable_primary_publications']==4 and sl['selected_substantive_text_publications']==3,'Queries, operations and resources accounted')
 need(sl['queries'][2]=='site.nhmrc.gov.au notfound' and sl['preflight_recording_limitation'] and sl['Waterloo_prescreen']['source_documents_requested']==0 and not sl['Waterloo_prescreen']['source_dispositions_mutated'] and not sl['Waterloo_prescreen']['case_holds_released'],'Malformed query/no-evidence and Waterloo prescreen limits')
 w=read(R/f['Waterloo_source_dispositions_ref']['path']);need(w['counts']=={'archived_restricted':7,'pending_rights_review':34,'pending_access_method_review':5},'Waterloo disposition counts preserved')
 need(len(sl['failed_source_requests'])==1 and sl['new_technical_failures']==1 and sl['new_access_denials']==0 and sl['visual_pages_requested']==1 and sl['visual_pages_inspected']==0 and len(sl['new_unavailable_visual_requests'])==1 and all(sl[k]==0 for k in ['failed_requests_repeated','inherited_stopped_targets_requested','source_bytes_saved']),'One size failure and uninspectable visual, no retry/archive')
 fail=sl['failed_source_requests'][0];need(fail['url']==ss[-1]['url']=='https://child-health-research.centre.uq.edu.au/files/11771/Main-guidelines_full-version.pdf' and not fail['body_read'] and not fail['origin_HTTP_response_authenticated'] and fail['retry_count']==0 and fail['failure_type']=='tool_content_length_limit','Tool size limit not origin denial/read body')
 for k in ['excluded_RSL_artifact_accessed','private_portal_or_workpapers_accessed','clinical_advice_or_patient_data','external_action','pending_current_task_actions']:need(sl[k] is False,'No prohibited action '+k)
 need(sl['inherited_BEEC_download_outcome_uncertain'],'Inherited transfer uncertainty')
 n=read(D/'next-step.json');on=read(P/'next-step.json');pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==122 and pf['aliases_checked']==on['stopped_url_aliases'] and pf['domains_checked']==on['do_not_access_domains'] and pf['extra_restrictions_checked']==on['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route'],'Inherited restriction preflight')
 forbidden={unquote(x) for x in on['do_not_blindly_retry']+[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']]+[x['url'] for x in on['additional_current_task_restrictions']]+[on['related_unrequested_policy_copy_route']['url']]};ops=pf['source_operations'];need(len(ops)==8 and {x['url'] for x in ops}==urls and pf['separate_pre_request_entries']==6 and pf['reused_target_entries_reconciled_after']==2,'All operations including explicit preflight recording caveat')
 for i,x in enumerate(ops):
  host=urlparse(x['url']).hostname;need(unquote(x['url']) not in forbidden and not any(host==z or host.endswith('.'+z) for z in pf['domains_checked']) and x['preflight_passed'] and x['stops_checked']==122 and x['aliases_checked']==4 and x['additional_restrictions_checked']==2 and x['domain_copy_restrictions_checked'] and not x['outcome_pending'] and x['outcome'],'Prior identity/target check and outcome each operation')
  if i<7:need(x['url']!=fail['url'],'Failed volume not repeated')
 need(all(ops[i]['preflight_type']=='publisher_identity_before_click_exact_resolved_URL_checked_after' and ops[i]['resolved_URL_postcheck_passed'] for i in [2,5,7]),'Three publisher identity/resolved URL checks')
 need(all(ops[i]['preflight_type']=='earlier_exact_target_preflight_reused_no_separate_pre_request_entry' and ops[i]['record_reconciled_after_request'] and ops[i]['at_utc']==ops[1]['at_utc'] and ops[i]['url']==ops[1]['url'] for i in [3,4]),'Two reused checks not falsely contemporaneous operation records')
 for k in ['stopped_url_aliases','do_not_access_domains','additional_current_task_restrictions','related_unrequested_policy_copy_route','certificate_download_outcome_uncertain']:need(n[k]==on[k],'Inherited restriction '+k)
 need(n['new_stopped_sources']==[fail['url']] and n['new_stop_details']==sl['failed_source_requests'] and n['do_not_blindly_retry']==on['do_not_blindly_retry']+n['new_stopped_sources'] and len(n['do_not_blindly_retry'])==123,'122 inherited plus one full-volume technical stop')
 nv=sl['new_unavailable_visual_requests'];need(n['unavailable_visual_requests']==on['unavailable_visual_requests']+nv and len(n['unavailable_visual_requests'])==7 and n['new_unavailable_visual_requests']==nv==aa['unavailable_visual_requests'] and nv[0]['url']==ss[3]['url'] and nv[0]['physical_pdf_page']==2 and nv[0]['zero_based_page']==1 and nv[0]['retry_count']==0,'Six inherited plus one uninspected visual record, not body stop')
 need(n['new_stopped_aliases']==n['new_domain_stops']==[] and len(n['stopped_url_aliases'])==4,'No changed aliases/domain stops')
 for k,v in n.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 need(n['bounded_check_complete'] and n['holds_unchanged'] and not n['application_authorized'] and not n['historical_verification_complete'] and not n['major_roadblock'] and not n['crucial_user_decision_required_now'] and n['water_legal_verification_roadblock_remains'],'Bounded completion, legal/scope/gap holds retained')
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Packet link '+u);links.append(str(p.relative_to(R)))
 need(len(links)==8,'Eight packet links');out=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(out)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==out,'Frozen outputs')
 for x in base:verify(x)
 return {'ok':not errors,'errors':errors,'recorded_on':'2026-11-04','protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'handover_links_rechecked':1211,'local_links_checked':len(links),'source_identities':5,'readable_primary_publications':4,'selected_substantive_text_resources':3,'source_operations_preflight_checked':8,'separate_pre_request_ledger_entries':6,'reused_target_entries_reconciled_after':2,'queries':4,'query_calls':2,'unique_network_tool_calls':7,'new_access_denials':0,'new_technical_failures':1,'failed_requests_repeated':0,'new_stopped_primary_targets':1,'total_stopped_primary_targets':123,'equivalent_aliases':4,'total_unavailable_visual_records':7,'visual_pages_requested':1,'visual_pages_inspected':0,'manual_locators':8,'accepted_bounded_findings':6,'concordant_published_approval_accounts':True,'original_signed_CEO_decision_or_historical_framework_verified':False,'full_approved_scope_verified':False,'approval_page_range_inconsistency_preserved':True,'actual_award_agreement_payment_or_clinical_outcomes_verified':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'inherited_BEEC_download_outcome_uncertain':True,'water_specific_roadblock_remains':True,'pending_current_task_actions':False,'limits':['Scoped files/links and safe predecessor reproduction,not whole workspace/liveDB or independent legal/financial/clinical assurance.','Published approval/developer/funding/date accounts only;no signeddecision,historical procedure/law,exactapprovedscope,settlement or actual clinical use/outcome verification.','16pageabridgement cites25–37approvalrange;not silently corrected.Fullvolume failed toolsize limit,no equivalent recovery;one screenshot no exposedimage.','Two successful-target finds reused earlier preflight without distinct pre-request entries;recording caveat preserved,not fabricated.No stopped/failed request retried.','Six assistantmode2findings,no individualuser/independentreview.All11holds,sevenNSWgates,123stops,fouraliases,sevenvisualrecords andinheritedgapsretained.'],'packet_files':out}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
