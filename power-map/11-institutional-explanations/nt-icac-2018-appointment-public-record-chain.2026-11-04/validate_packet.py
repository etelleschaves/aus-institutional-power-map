from pathlib import Path
from urllib.parse import unquote,urlparse
import json,hashlib,importlib.util,re,sys
R=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent;P=D.parent/'ntcrs-2023-24-credit-material-recovery-rules.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==4094,'4094 protected files')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_ntcrs_credit_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt reproduced')
 hv=read(R/'power-map/handover-overnight-v164.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==4091 and hv['local_links_checked']==1203 and hv['total_stopped_primary_targets']==121,'Frozen H164 receipt')
 for x in hv['output_files']+[hv['safe_predecessor_packet_ref']]:verify(x)
 for x in hv['local_link_targets']:need((R/x).is_file(),'H164 link '+x)
 ids=['NA'+str(i) for i in range(1,7)]
 dec=read(D/'decisions.json');od=read(P/'decisions.json');verify(dec['authority_ref'])
 for k in ['approval_actor','authority_ref','individual_user_review','independent_review','retained_holds','holds_released','canonical_ids_allocated','canonical_catalogue_schema_queue_changes','policy_adopted']:need(dec[k]==od[k],'Authority/hold '+k)
 need(len(dec['retained_holds'])==11 and [x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded assistant dispositions,11holds')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven unsatisfied NSWgates')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};need(len(ss)==len(urls)==4 and [x['readable_primary_content'] for x in ss]==[False,True,True,True] and [x['substantive_content_read'] for x in ss]==[False,False,False,True],'Failed nomination, selected index, shell and original hearing distinguished')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] and x['read_scope'] for x in ss),'Reference-only sources')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==6 and aa['visual_review']==[],'Six text locators, no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in ['parliament-index','estimates-transcript'] and x['locator'] and not x['source_hash_bound'],'Readable source locator')
 f=read(D/'findings.json');need(f['research_only'] and [x['id'] for x in f['rows']]==ids and all(x['qualification'] and set(x['anchor_ids'])<=aids for x in f['rows']),'Six qualified findings')
 for k in ['original_checkpoint_ref','accepted_NT2_ledger_ref','accepted_NT2_review_ref']:verify(f[k])
 nt2=[x for x in read(R/f['accepted_NT2_ledger_ref']['path'])['rows'] if x['decision_id']=='NT2'][0];need(nt2['status']=='accepted_bounded_research' and nt2['approval_actor']=='user' and not nt2['canonical_applied'] and nt2['review_ref']['pointer']==f['accepted_NT2_review_pointer']=='/rows/1' and nt2['review_ref']['sha256']==f['accepted_NT2_review_ref']['sha256'],'Frozen NT2 user acceptance and bounded pointer preserved')
 t=f['date_fields'];need(t=={'index_document_date':'2018-05-31','index_appointment_from':'2018-07-01','index_deemed_tabled':'2018-06-21','hearing_date':'2019-06-12','witness_reported_appointment_start':'2018-07-02','witness_reported_Act_commencement':'2018-11-30','difference_explanation_verified':False,'original_signed_appointment_retrieved':False,'historical_commencement_law_verified':False},'Date attribution and original instrument/law limits')
 need(all(v is False for v in f['stage_boundaries'].values()),'No appointment, legal, tenure or outcome upgrade')
 pr=read(D/'process.json')
 for k,v in pr.items():need(v is (False if k in ['source_bytes_saved','visual_review_completed','current_holder_or_allegations_investigated','private_portal_or_workpapers_accessed','external_action','canonical_application'] else True),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==10 and sl['query_calls']==5 and sl['unique_network_tool_calls']==9 and sl['guarded_source_operations']==7 and sl['source_open_or_click_operations']==4 and sl['source_find_operations']==3 and sl['unique_original_targets']==4 and sl['readable_primary_publications']==3 and sl['selected_substantive_text_publications']==sl['selected_index_metadata_publications']==sl['navigation_shell_publications']==1,'Bounded query/operation/resource coverage')
 need(sl['response_inspection_limit'] and len(sl['failed_source_requests'])==1 and sl['new_technical_failures']==1 and sl['new_access_denials']==0 and all(sl[k]==0 for k in ['failed_requests_repeated','inherited_stopped_targets_requested','visual_pages_requested','visual_pages_inspected','source_bytes_saved']) and sl['new_unavailable_visual_requests']==[],'One technical failure, no denial/retry/visual/archive')
 fail=sl['failed_source_requests'][0];need(fail['url']==ss[0]['url']=='https://digitalntl.nt.gov.au/10070/383835' and not fail['body_read'] and not fail['origin_HTTP_response_authenticated'] and fail['retry_count']==0 and fail['failure_type']=='tool_inaccessible_no_status','Technical failure not authenticated HTTP denial or read body')
 for k in ['excluded_RSL_artifact_accessed','private_portal_or_workpapers_accessed','external_action','pending_current_task_actions']:need(sl[k] is False,'No prohibited action '+k)
 need(sl['inherited_BEEC_download_outcome_uncertain'],'Inherited transfer uncertainty retained')
 n=read(D/'next-step.json');on=read(P/'next-step.json');pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==121 and pf['aliases_checked']==on['stopped_url_aliases'] and pf['domains_checked']==on['do_not_access_domains'] and pf['extra_restrictions_checked']==on['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route'],'Inherited preflight')
 forbidden={unquote(x) for x in on['do_not_blindly_retry']+[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']]+[x['url'] for x in on['additional_current_task_restrictions']]+[on['related_unrequested_policy_copy_route']['url']]};ops=pf['source_operations'];need(len(ops)==7 and {x['url'] for x in ops}==urls,'Each requested source operation accounted')
 for i,x in enumerate(ops):
  host=urlparse(x['url']).hostname;need(unquote(x['url']) not in forbidden and not any(host==z or host.endswith('.'+z) for z in pf['domains_checked']) and x['preflight_passed'] and x['stops_checked']==121 and x['aliases_checked']==4 and x['additional_restrictions_checked']==2 and x['domain_copy_restrictions_checked'] and not x['outcome_pending'] and x['outcome'],'Guard/outcome each operation')
  if i:need(x['url']!=fail['url'],'Failed target not repeated')
 need('truncated' in ops[2]['outcome'] and ops[2]['url']==ops[3]['url'],'Uninspected successful response and later exact read distinguished')
 for k in ['stopped_url_aliases','do_not_access_domains','additional_current_task_restrictions','related_unrequested_policy_copy_route','unavailable_visual_requests','certificate_download_outcome_uncertain']:need(n[k]==on[k],'Inherited restriction '+k)
 need(n['new_stopped_sources']==[fail['url']] and n['new_stop_details']==sl['failed_source_requests'] and n['do_not_blindly_retry']==on['do_not_blindly_retry']+n['new_stopped_sources'] and len(n['do_not_blindly_retry'])==122 and len(n['stopped_url_aliases'])==4 and len(n['unavailable_visual_requests'])==6,'121 inherited plus one technical source stop')
 need(n['new_stopped_aliases']==n['new_domain_stops']==n['new_unavailable_visual_requests']==[],'No extra/visual/domain stop')
 for k,v in n.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 need(n['bounded_check_complete'] and n['holds_unchanged'] and not n['application_authorized'] and not n['historical_verification_complete'] and not n['major_roadblock'] and not n['crucial_user_decision_required_now'] and n['water_legal_verification_roadblock_remains'],'Bounded completion with appointment and inherited law gaps')
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Packet link '+u);links.append(str(p.relative_to(R)))
 need(len(links)==8,'Eight packet links');out=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(out)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==out,'Frozen outputs')
 for x in base:verify(x)
 return {'ok':not errors,'errors':errors,'recorded_on':'2026-11-04','protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'handover_links_rechecked':1203,'local_links_checked':len(links),'source_identities':4,'readable_primary_publications':3,'selected_original_hearing_text_resources':1,'index_metadata_resources':1,'navigation_shell_resources':1,'source_operations_preflight_checked':7,'queries':10,'query_calls':5,'unique_network_tool_calls':9,'new_access_denials':0,'new_technical_failures':1,'failed_requests_repeated':0,'new_stopped_primary_targets':1,'total_stopped_primary_targets':122,'equivalent_aliases':4,'total_unavailable_visual_records':6,'visual_pages_requested':0,'visual_pages_inspected':0,'manual_locators':6,'accepted_bounded_findings':6,'original_public_hearing_act_verified':True,'original_signed_appointment_verified':False,'historical_commencement_law_verified':False,'July_date_difference_resolved':False,'NT2_scope_preserved':True,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'inherited_BEEC_download_outcome_uncertain':True,'water_specific_roadblock_remains':True,'pending_current_task_actions':False,'limits':['Scoped files/links and safe predecessor reproduction, not whole workspace/live database or independent legal/identity/outcome assurance.','Index identifies paper755 dates; official transcript establishes public appearance and attributed appointment/Act timing. Original signed appointment and historical legal timing unverified; no absence/invalidity inference.','One nomination metadata technical failure, no authenticated origin response/body and no retry/recovery. One executed search/find response truncated before inspection; no claim from unseen output.','Six assistant mode2 research findings, not individual user/independent review. All inherited restrictions,11holds,7gates and prior gaps preserved;122total stops.','Reference-only selected text, no visual/archival/private access or consequential person-level conclusion.'],'packet_files':out}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
