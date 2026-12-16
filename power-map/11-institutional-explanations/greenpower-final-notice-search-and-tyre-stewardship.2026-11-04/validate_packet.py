from pathlib import Path
from urllib.parse import unquote,urlparse
import json,hashlib,importlib.util,re,sys
R=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent;P=D.parent/'greenpower-rules-transition-proposal-final-boundaries.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3996,'3996 scoped protected files')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_greenpower_transition_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt reproduced')
 hv=read(R/'power-map/handover-overnight-v157.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3993 and hv['local_links_checked']==1147,'H157 receipt')
 for x in hv['output_files']+[hv['safe_predecessor_packet_ref']]:verify(x)
 for x in hv['local_link_targets']:need((R/x).is_file(),'H157 link '+x)
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};need(len(ss)==len(urls)==5 and [x['id'] for x in ss]==['GP-news-index','GP-consultation','Gov-schemes','TSA-about','Gov-priority2023'],'Five exact original identities')
 need(all(x['readable_primary_content'] and not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Readable reference-only sources')
 need(sum(x['substantive_content_read'] for x in ss)==4 and ss[0]['read_type']=='metadata_only' and ss[1]['date_as_stated']=='2024-10-08','Four substantive/one finite-index metadata observation')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==10 and aa['visual_review']==[],'Ten selected text locators,no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in {s['id'] for s in ss} and x['locator'] and not x['source_hash_bound'],'Reference-only locator')
 f=read(D/'findings.json');ids=['GN1']+['TS'+str(i) for i in range(1,8)];need(f['research_only'] and [x['id'] for x in f['rows']]==ids and all(x['qualification'] and set(x['anchor_ids'])<=aids for x in f['rows']),'Eight qualified findings')
 for k in ['agenda_ref','predecessor_findings_ref']:verify(f[k])
 need(all(x is False for x in f['stage_boundaries'].values()),'No finaldate,compulsion,payment,participant,audit,ACCC or outcome upgrade')
 gp=f['GreenPower_search'];need(gp['queries']==6 and gp['query_calls']==2 and gp['original_resources_read']==2 and gp['original_open_operations']==4 and not gp['notice_established'] and not gp['complete_historical_notice_universe_checked'] and gp['no_absence_or_denial_inference'],'Finite search,not no-notice proof')
 t=f['tyre_scheme_fields'];need(t=={'government_classification_as_published':'Government accredited industry-led voluntary arrangement','administrator_as_published':'Tyre Stewardship Australia','government_listing_updated':'2026-06-18','priority_list_updated':'2023-11-24','priority_first_listed_period':'2022-23','priority_action_time_as_published':'By November2024','levy_character_as_operator_described':'voluntary','levy_rate_raw':'$0.25c per equivalent passenger unit (EPU)','normalised_binding_levy_rate_AUD':None,'OTR_cap_AUD_as_operator_stated':50,'levy_receipts_or_payment_verified':False,'participant_assessment_alternatives':['current capacity to meet commitments','action plan demonstrates commitments will be met'],'unnamed_2025_department_audit_identified_as_TSA':False,'operator_ACCC_authorisation_original_verified':False,'quantitative_recovery_dataset_verified':False},'Attributable tyre fields,ambiguous rate and evidence limits')
 dec=read(D/'decisions.json');od=read(P/'decisions.json');verify(dec['authority_ref'])
 for k in ['approval_actor','authority_ref','individual_user_review','independent_review','retained_holds','holds_released','canonical_ids_allocated','canonical_catalogue_schema_queue_changes','policy_adopted']:need(dec[k]==od[k],'Authority/hold boundary '+k)
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'],'All11holds,honest attribution')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Explicit bounded assistant decisions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven unsatisfied NSW gates')
 pr=read(D/'process.json')
 for k,v in pr.items():need(v is (False if k in ['source_bytes_saved','visual_review_completed','private_portal_or_workpapers_accessed','external_action','canonical_application'] else True),'Process boundary '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==8 and sl['query_calls']==3 and sl['queries_by_topic']=={'GreenPower_final_notice':6,'TSA':2} and sl['unique_network_tool_calls']==4 and sl['guarded_source_operations']==sl['source_open_operations']==7,'Bounded targeted search and independent fallback')
 need(sl['unique_original_targets']==sl['readable_primary_publications']==5 and sl['selected_substantive_text_publications']==4 and sl['metadata_only_publications']==1 and sl['GreenPower_search_result']==gp,'Five original resources and finite GP coverage')
 need(sl['failed_source_requests']==sl['new_unavailable_visual_requests']==[] and all(sl[k]==0 for k in ['new_access_denials','new_technical_failures','failed_requests_repeated','inherited_stopped_targets_requested','visual_pages_requested','visual_pages_inspected','source_bytes_saved']),'No failure/retry/visual request')
 for k in ['excluded_RSL_artifact_accessed','private_portal_or_workpapers_accessed','external_action','pending_current_task_actions']:need(sl[k] is False,'No prohibited action '+k)
 need(sl['inherited_BEEC_download_outcome_uncertain'],'Prior transfer uncertainty')
 n=read(D/'next-step.json');on=read(P/'next-step.json');pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==118 and pf['aliases_checked']==on['stopped_url_aliases'] and pf['domains_checked']==on['do_not_access_domains'] and pf['extra_restrictions_checked']==on['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route'],'Inherited preflight inventory')
 forbidden={unquote(x) for x in on['do_not_blindly_retry']+[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']]+[x['url'] for x in on['additional_current_task_restrictions']]+[on['related_unrequested_policy_copy_route']['url']]};ops=pf['source_operations'];need(len(ops)==7 and {x['url'] for x in ops}==urls,'Seven exact operations accounted for')
 for x in ops:
  host=urlparse(x['url']).hostname;need(unquote(x['url']) not in forbidden and not any(host==z or host.endswith('.'+z) for z in pf['domains_checked']) and x['preflight_passed'] and x['stops_checked']==118 and x['aliases_checked']==4 and x['additional_restrictions_checked']==2 and x['domain_copy_restrictions_checked'] and not x['outcome_pending'] and x['outcome'],'Guard before every original source open')
 for k in ['do_not_blindly_retry','stopped_url_aliases','do_not_access_domains','additional_current_task_restrictions','related_unrequested_policy_copy_route','unavailable_visual_requests','certificate_download_outcome_uncertain']:need(n[k]==on[k],'Inherited restriction '+k)
 need(len(n['do_not_blindly_retry'])==118 and len(n['stopped_url_aliases'])==4 and len(n['unavailable_visual_requests'])==6 and n['new_stopped_sources']==n['new_stop_details']==n['new_stopped_aliases']==n['new_domain_stops']==n['new_unavailable_visual_requests']==[],'No new stop or removed restriction')
 for k,v in n.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 need(n['bounded_check_complete'] and n['holds_unchanged'] and not n['application_authorized'] and not n['major_roadblock'] and not n['crucial_user_decision_required_now'] and n['water_legal_verification_roadblock_remains'],'Bounded completion,held chains preserved')
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Packet link '+u);links.append(str(p.relative_to(R)))
 need(len(links)==8,'Eight packet links');out=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(out)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==out,'Frozen outputs')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'handover_links_rechecked':1147,'local_links_checked':len(links),'source_identities':5,'readable_primary_publications':5,'selected_substantive_text_publications':4,'metadata_only_publications':1,'source_operations_preflight_checked':7,'queries':8,'query_calls':3,'GreenPower_targeted_queries':6,'GreenPower_final_notice_established':False,'complete_notice_universe_checked':False,'independent_TSA_study_completed':True,'unique_network_tool_calls':4,'new_access_denials':0,'new_technical_failures':0,'failed_requests_repeated':0,'new_stopped_primary_targets':0,'total_stopped_primary_targets':118,'equivalent_aliases':4,'new_unavailable_visual_records':0,'total_unavailable_visual_records':6,'visual_pages_requested':0,'visual_pages_inspected':0,'manual_locators':10,'accepted_bounded_findings':8,'normalised_binding_levy_rate_verified':False,'original_TSA_accreditation_or_ACCC_instrument_verified':False,'actual_payments_participant_compliance_or_outcomes_verified':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'inherited_BEEC_download_outcome_uncertain':True,'water_specific_roadblock_remains':True,'pending_current_task_actions':False,'limits':['Scoped files/links and safe predecessor reproduction,not whole workspace/live database or independent legal,financial or outcome assurance.','GreenPower finalnotice not established from six targeted queries and finite firstnewsindex/consultation pages;no complete absence inference,no draft/gas/cover-month substitution. No source access failure.','TSA government classification and operator statements do not establish original accreditation/ACCCinstruments,compulsory levy,binding rate,actual receipts/expenditure,participant performance or measured recovery/impact. Ambiguous$0.25cnotation and unnamed2025audit retained without normalisation or attribution.','Five reference-only originalHTMLresources,four substantive/one finite-index metadata;no archive,screenshot orprivateaccess. Dated2023-24priority expectation not later enactment/compliance proof.','Eight assistantmode2dispositions,not individual user/independent review. All inherited holds,gates,stops,visual limits,gaps and BEEC uncertainty retained.'],'packet_files':out}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
