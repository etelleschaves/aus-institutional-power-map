from pathlib import Path
from urllib.parse import unquote,urlparse
import json,hashlib,importlib.util,re,sys
R=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent;P=D.parent/'fasd-dated-public-delivery-and-followup-search.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==4150,'4150 protected files')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_fasd_delivery_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt reproduced')
 hv=read(R/'power-map/handover-overnight-v168.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==4147 and hv['local_links_checked']==1235 and hv['total_stopped_primary_targets']==125,'Frozen H168 receipt')
 for x in hv['output_files']+[hv['safe_predecessor_packet_ref']]:verify(x)
 for x in hv['local_link_targets']:need((R/x).is_file(),'H168 link '+x)
 ids=['NL'+str(i) for i in range(1,7)]
 dec=read(D/'decisions.json');od=read(P/'decisions.json');verify(dec['authority_ref'])
 for k in ['approval_actor','authority_ref','individual_user_review','independent_review','retained_holds','holds_released','canonical_ids_allocated','canonical_catalogue_schema_queue_changes','policy_adopted']:need(dec[k]==od[k],'Authority/hold '+k)
 need(len(dec['retained_holds'])==11 and [x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded assistant dispositions,11holds')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven unsatisfied NSWgates')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};need(len(ss)==len(urls)==3 and [x['readable_primary_content'] for x in ss]==[True,False,True] and [x['substantive_content_read'] for x in ss]==[False,False,True],'Metadata,failedinventory and originalC16text distinguished')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] and x['read_scope'] for x in ss),'Reference-only selected text')
 need([x['link_id'] for x in read(D/'sources.json')['publisher_provenance']]==[8,100],'NHMRC-to-Register-to-original linkage')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==7 and aa['visual_review']==[],'Seven textlocators,no visual audit')
 for x in aa['manual_rows']:need(x['source_id'] in ['Act-current-metadata','Act-C16-original'] and x['locator'] and not x['source_hash_bound'],'Readable source locator')
 f=read(D/'findings.json');need(f['research_only'] and [x['id'] for x in f['rows']]==ids and all(x['qualification'] and set(x['anchor_ids'])<=aids for x in f['rows']),'Six qualified findings')
 for k in ['agenda_ref','original_checkpoint_ref','predecessor_findings_ref']:verify(f[k])
 need(f['original_agenda_sections']==['3','15'] and all(v is False for v in f['stage_boundaries'].values()),'No historical/compliance/application upgrades')
 t=f['legal_fields'];need(t['Act_number']==225 and t['Act_year']==1992 and t['compilation_id']=='C2024C00108' and t['compilation_number']==16 and t['compilation_date']=='2024-03-20' and t['registration_date']=='2024-04-03' and t['case_reference_date']=='2025-03-24' and t['currently_labelled_latest'] and not t['explicit_historical_interval_verified'] and not t['full_historical_applicability_verified'],'Correctedition andexplicit temporalqualification')
 need(t['external_approval_section']=='14A' and t['approval_actor']=='CEO on advice of Council' and t['consultation_condition_section']=='14A(2)' and t['conditional_dispensation_section']=='14B' and t['submission_procedures_section']=='15' and not t['procedures_are_legislative_instruments'] and t['delegation_section']=='82' and t['regulatory_notice_period_days'] is None,'Selected legalframework/control andunreadRegulations limits')
 need(all(t[k] is False for k in ['specific_FASD_Council_advice_approval_or_delegation_verified','actual_case_compliance_or_invalidity_verified','universal_statutory_five_year_approval_term_verified']),'No actualcase/term/invalidity inference')
 pr=read(D/'process.json');falsekeys=['source_bytes_saved','visual_review_completed','clinical_advice_or_patient_records','external_action','canonical_application']
 for k,v in pr.items():need(v is (False if k in falsekeys else True),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==1 and sl['query_calls']==1 and sl['unique_network_tool_calls']==5 and sl['guarded_source_operations']==5 and sl['source_open_or_click_operations']==4 and sl['source_click_operations']==2 and sl['source_open_operations']==2 and sl['source_find_operations']==1 and sl['unique_original_targets']==3 and sl['readable_primary_publications']==2 and sl['selected_substantive_text_publications']==sl['metadata_publications']==1,'One query,five operations,3targets')
 fails=sl['failed_source_requests'];need(len(fails)==1 and fails[0]['url']==ss[1]['url']=='https://www.legislation.gov.au/C2004A04516/versions' and fails[0]['failure_type']=='tool_inaccessible_no_status' and not fails[0]['body_read'] and not fails[0]['origin_HTTP_response_authenticated'] and fails[0]['retry_count']==0 and sl['new_technical_failures']==1 and sl['new_access_denials']==0,'One failedinventory,no origin denial/body/retry')
 need(sl['inventory_and_original_body_requested_same_batch_before_failure_known'] and sl['new_unavailable_visual_requests']==[] and all(sl[k]==0 for k in ['failed_requests_repeated','inherited_stopped_targets_requested','visual_pages_requested','visual_pages_inspected','source_bytes_saved']),'Samebatchoriginalbody notinventoryrecovery;no retry/visual/archive')
 for k in ['excluded_RSL_artifact_accessed','private_portal_or_workpapers_accessed','clinical_advice_or_patient_data','external_action','pending_current_task_actions']:need(sl[k] is False,'No prohibited action '+k)
 need(sl['inherited_BEEC_download_outcome_uncertain'],'Inherited uncertainty retained')
 n=read(D/'next-step.json');on=read(P/'next-step.json');pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==125 and pf['aliases_checked']==on['stopped_url_aliases'] and pf['domains_checked']==on['do_not_access_domains'] and pf['extra_restrictions_checked']==on['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route'],'Inherited source-stoppreflight')
 forbidden={unquote(x) for x in on['do_not_blindly_retry']+[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']]+[x['url'] for x in on['additional_current_task_restrictions']]+[on['related_unrequested_policy_copy_route']['url']]};ops=pf['source_operations'];need(len(ops)==5 and {x['url'] for x in ops}==urls and pf['separate_pre_request_entries']==5 and pf['reused_target_entries_reconciled_after']==0,'All operations preflighted')
 for x in ops:
  host=urlparse(x['url']).hostname;need(unquote(x['url']) not in forbidden and not any(host==z or host.endswith('.'+z) for z in pf['domains_checked']) and x['preflight_passed'] and x['stops_checked']==125 and x['aliases_checked']==4 and x['additional_restrictions_checked']==2 and x['domain_copy_restrictions_checked'] and not x['outcome_pending'] and x['outcome'],'Guard/outcome each operation')
 need(sum(x['url']==fails[0]['url'] for x in ops)==1 and all(ops[i]['preflight_type']=='publisher_identity_before_click_exact_resolved_URL_checked_after' and ops[i]['resolved_URL_postcheck_passed'] for i in [0,2]),'Failureonce,two publisheridentity/resolvedpostchecks')
 for k in ['stopped_url_aliases','do_not_access_domains','additional_current_task_restrictions','related_unrequested_policy_copy_route','unavailable_visual_requests','certificate_download_outcome_uncertain']:need(n[k]==on[k],'Inherited restriction '+k)
 need(n['new_stopped_sources']==[fails[0]['url']] and n['new_stop_details']==fails and n['do_not_blindly_retry']==on['do_not_blindly_retry']+n['new_stopped_sources'] and len(n['do_not_blindly_retry'])==126 and len(n['stopped_url_aliases'])==4 and len(n['unavailable_visual_requests'])==7 and n['new_stopped_aliases']==n['new_domain_stops']==n['new_unavailable_visual_requests']==[],'125inheritedplusoneinventory stop,allotherrestrictions')
 for k,v in n.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 need(n['bounded_check_complete'] and n['holds_unchanged'] and not n['application_authorized'] and not n['historical_verification_complete'] and not n['major_roadblock'] and not n['crucial_user_decision_required_now'] and n['water_legal_verification_roadblock_remains'],'Boundedcompletion without historical/caseclearance')
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Packet link '+u);links.append(str(p.relative_to(R)))
 need(len(links)==8,'Eight packetlinks');out=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(out)==10,'Eleven-filepacket')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==out,'Frozenoutputs')
 for x in base:verify(x)
 return {'ok':not errors,'errors':errors,'recorded_on':'2026-11-04','protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'handover_links_rechecked':1235,'local_links_checked':len(links),'source_identities':3,'readable_primary_publications':2,'selected_substantive_text_resources':1,'source_operations_preflight_checked':5,'separate_pre_request_ledger_entries':5,'publisher_identity_resolved_URL_postchecks':2,'queries':1,'query_calls':1,'unique_network_tool_calls':5,'new_access_denials':0,'new_technical_failures':1,'failed_requests_repeated':0,'new_stopped_primary_targets':1,'total_stopped_primary_targets':126,'equivalent_aliases':4,'total_unavailable_visual_records':7,'visual_pages_requested':0,'visual_pages_inspected':0,'manual_locators':7,'accepted_bounded_findings':6,'original_C16_selected_controls_verified':True,'explicit_historical_interval_or_full_24March2025applicability_verified':False,'actual_FASD_approval_consultation_delegation_compliance_verified':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'inherited_BEEC_download_outcome_uncertain':True,'water_specific_roadblock_remains':True,'pending_current_task_actions':False,'limits':['Scopedfiles/links/safepredecessorreproduction,notwholeworkspace/liveDB or independent legalassurance.','SelectedoriginalC16text verified;currentlatestlabel notexplicit historicalinterval/full24March2025applicability. Compilation20March2024andregistration3April2024distinct.Inventoryfailed,no equivalentrecovery.','CEO/Council/externaldeveloper,s14Aconsultation,s14Bconditionaldispensation,s15procedures ands82delegations distinguished fromactualcaseproof.Regulations/procedureedition/formalities/externalmodificationgaps retained.','Sixassistantmode2findings,no individualuser/independentreview.No actualFASDcompliance,invalidity,universalapprovalterm,payment orclinicaleffect inference.126stops,sevenvisualrecords,11holds,sevenNSWgates andallpriorgaps retained.'],'packet_files':out}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
