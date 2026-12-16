from pathlib import Path
from urllib.parse import unquote,urlparse
import json,hashlib,importlib.util,re,sys
R=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent;P=D.parent/'wine-australia-jindalee-cancellation-export-stages.2026-11-05'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==4374,'4374 protected')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_wine_export_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor reproduced')
 hv=read(R/'power-map/handover-overnight-v184.2026-11-05/verification.json');need(hv['ok'] and hv['protected_files_checked']==4371 and hv['local_links_checked']==1363,'Frozen H184')
 for x in hv['output_files']+[hv['safe_predecessor_packet_ref']]:verify(x)
 for x in hv['local_link_targets']:need((R/x).is_file(),'H184 link '+x)
 ids=['WL'+str(i) for i in range(1,7)];dec=read(D/'decisions.json');od=read(P/'decisions.json');verify(dec['authority_ref'])
 for k in ['approval_actor','authority_ref','individual_user_review','independent_review','retained_holds','holds_released','canonical_ids_allocated','canonical_catalogue_schema_queue_changes','policy_adopted']:need(dec[k]==od[k],'Authority '+k)
 need(dec['recorded_on']=='2026-11-05' and len(dec['retained_holds'])==11 and [x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Six delegated dispositions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven NSW gates')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};need(len(ss)==len(urls)==5 and all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss) and [x['readable_primary_content'] for x in ss]==[True,True,True,False,True] and [x['substantive_content_read'] for x in ss]==[False,False,False,False,True],'Four readable views/one failed Regulations history/no archive')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==10 and aa['visual_review']==[] and all(x['source_id'] in {s['id'] for s in ss} and x['locator'] and x['text_only'] and not x['source_hash_bound'] and x['access_only']==(x['source_id']=='unavailable-Regulations-history') for x in aa['manual_rows']),'Ten textual locators')
 f=read(D/'findings.json');need(f['research_only'] and [x['id'] for x in f['rows']]==ids and all(x['qualification'] and set(x['anchor_ids'])<=aids for x in f['rows']),'Six qualified findings')
 for k in ['agenda_ref','checkpoint_ref','predecessor_findings_ref']:verify(f[k])
 need(all(x is False for x in f['stage_boundaries'].values()),'No stage upgrades');t=f['case_fields']
 need(t['Act_ID']=='C2021C00310' and t['Act_series']=='C2004A02362' and t['Act_number_year']=='161/1980' and t['Act_citation']=='Wine Australia Act2013' and t['Act_compilation']==39 and t['Act_compilation_date']=='2021-07-01' and t['Act_registered']=='2021-08-19' and t['Act_metadata_effective_window']==['2021-07-01','2024-10-13'] and t['reference_statement']=='2024-06-11','Act identity/time-window provenance')
 need(t['old_Regulations_ID']=='F2021C00316' and t['old_Regulations_compilation']==2 and t['old_Regulations_effective_window']==['2021-03-28','2021-06-30'] and not t['June2024_Regulations_edition_verified'],'Out-of-period Regulations not adopted')
 need(t['selected_Act_sections']==['7(f)','8(2)(a)','8(2A)–(2H)','43','44','39J','44AB','46(1)(c)–(f)'] and t['cancellation_enabling_provision']=='46(1)(d)(i)' and t['Authority_delegation_form']=='writing under seal' and t['Authority_delegation_exclusions']==['30(2)','power of delegation'],'Enabling/delegation scope')
 need(t['GI_28day_review_rule_not_applied_to_licence_cancellation'] and t['historical_section44_imprisonment_months']==6 and t['historical_section39J_imprisonment_years']==2 and t['inherited_current_guide_section44_imprisonment_years']==2 and not t['penalty_difference_reconciled'],'GI notice scope/offence/version distinction')
 need(not t['actual_notice_service_effective_date_delegation_or_review_verified'] and not t['actual_conviction_injunction_trade_or_outcomes_verified'],'No notice/review/actuals upgrade')
 verify(f['predecessor_sources_ref']);verify(read(D/'sources.json')['inherited_current_guide_sources_ref'])
 pr=read(D/'process.json')
 for k,v in pr.items():need(v is (False if k in ['source_bytes_saved','visual_review_completed','private_records_accessed','reporting_form_opened_or_submitted','external_action','canonical_application'] else True),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==5 and sl['query_calls']==2 and sl['unique_network_tool_calls']==9 and sl['source_operations_count']==10 and sl['unique_original_targets']==5 and sl['readable_primary_publications']==2 and sl['readable_source_views']==4 and sl['substantive_primary_documents']==1,'Network accounting')
 fail=sl['failed_source_requests'];need(len(fail)==1 and fail[0]['url']==ss[3]['url'] and fail[0]['failure_type']=='tool_inaccessible_no_status' and not fail[0]['origin_HTTP_response_authenticated'] and not fail[0]['body_read'] and fail[0]['retry_count']==0 and sl['new_access_denials']==0 and sl['new_technical_failures']==1 and sl['requests_after_confirmed_failure']==0,'One Regulations-history technical stop/no recovery')
 need(not sl['pending_current_task_actions'] and not sl['excluded_RSL_artifact_accessed'] and not sl['private_records_accessed'] and not sl['external_action'] and sl['source_bytes_saved']==0,'No pending/private/external')
 n=read(D/'next-step.json');on=read(P/'next-step.json');pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==137 and pf['aliases_checked']==5 and pf['additional_restrictions_checked']==7 and pf['domain_copy_restrictions_checked'],'Inherited preflight')
 forbidden={unquote(x) for x in on['do_not_blindly_retry']+[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']]+[x['url'] for x in on['additional_current_task_restrictions']]+[on['related_unrequested_policy_copy_route']['url']]};ops=sl['source_operations'];need(len(ops)==10 and len({x['url'] for x in ops})==5 and {x['url'] for x in ops}==urls,'Ten operations/five targets')
 for x in ops:
  host=urlparse(x['url']).hostname;need(unquote(x['url']) not in forbidden and not any(host==h or host.endswith('.'+h) for h in on['do_not_access_domains']) and x['preflight_passed'] and x['stops_checked']==137 and x['aliases_checked']==5 and x['additional_restrictions_checked']==7 and x['domain_copy_restrictions_checked'] and not x['outcome_pending'] and x['outcome'] and x['resolved_url_postcheck_passed'],'Preflight/outcome')
 need([ops[i]['link_id'] for i in [1,2,5]]==[25,11,257] and all(ops[i]['resolved_url_postcheck_required'] and ops[i]['public_identity'] for i in [1,2,5]),'Regulator Regulations/Act history/Document link preflight')
 need(ops[4]['action']=='find' and ops[4]['pattern']=='Document:' and ops[4]['url']==ss[2]['url'] and ops[6]['pattern']=='Offences in relation to export of grape products' and [ops[i]['lineno'] for i in [7,8,9]]==[1075,4020,4180],'Scoped Act text retrieval')
 need(all(ops[i]['url']==ss[4]['url'] for i in [5,6,7,8,9]) and all(ops[i]['current_failures_checked']==1 for i in [4,5,6,7,8,9]) and sum(x['url']==fail[0]['url'] for x in ops)==1,'Independent Act continuation/no failed history retry')
 need(sl['additional_query_preflight']['passed'],'Out-of-period edition discovery preflight')
 qp=pf['query_preflight'];need(qp['queries_do_not_target_stopped_sources'] and qp['domains_checked']==on['do_not_access_domains'],'Query preflight')
 need(sl['visual_operations']==sl['new_unavailable_visual_requests']==[] and sl['visual_pages_requested']==sl['visual_pages_inspected']==0,'No visual requests')
 for k in ['stopped_url_aliases','additional_current_task_restrictions','do_not_access_domains','related_unrequested_policy_copy_route','certificate_download_outcome_uncertain','unavailable_visual_requests']:need(n[k]==on[k],'Inherited '+k)
 need(n['new_stopped_sources']==[fail[0]['url']] and n['new_stop_details']==fail and n['do_not_blindly_retry']==on['do_not_blindly_retry']+n['new_stopped_sources'] and len(n['do_not_blindly_retry'])==138,'137 plus one Regulations history stop')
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
 return {'ok':not errors,'errors':errors,'recorded_on':'2026-11-05','protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'handover_links_rechecked':1363,'local_links_checked':8,'accepted_bounded_findings':6,'source_identities':5,'source_operations_preflight_checked':10,'new_access_denials':0,'new_technical_failures':1,'requests_after_confirmed_failure':0,'new_stopped_primary_targets':1,'total_stopped_primary_targets':138,'equivalent_aliases':5,'additional_source_restrictions':7,'total_unavailable_visual_records':12,'visual_pages_requested':0,'visual_pages_inspected':0,'manual_locators':10,'selected_historical_Wine_Act_framework_verified':True,'matching_Regulations_or_actual_notice_review_verified':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'pending_current_task_actions':False,'limits':['Scoped files/links and safe predecessor reproduction, not whole workspace/liveDB or independent legal review.','Selected Actcompilation39coversJune2024; matching Regulations edition unavailable. Oldlinkedcompilation2notadopted, no complete cancellation/notice/review framework verified.','GI determination notice/review not generic licensing procedure. Historical44sixmonths versus guide2years unreconciled; no actual notice, review, conviction, injunction, trade or outcome inferred.','Six assistant mode2 decisions, not individual user/independent review;138stops,5aliases,7extras,12visual limitations,11holds and7NSWgates retained.'],'packet_files':out}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
