from pathlib import Path
from urllib.parse import unquote,urlparse
import json,hashlib,importlib.util,re,sys
R=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent;P=D.parent/'didg-commonwealth-search-and-donatelife-consent.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3968,'3968 scoped protected files')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_didg_ota_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt reproduced')
 hv=read(R/'power-map/handover-overnight-v155.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3965 and hv['local_links_checked']==1131,'H155 receipt')
 for x in hv['output_files']+[hv['safe_predecessor_packet_ref']]:verify(x)
 for x in hv['local_link_targets']:need((R/x).is_file(),'H155 link '+x)
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};need(len(ss)==len(urls)==2 and [x['id'] for x in ss]==['GP-audit2025','GP-rules11.2'],'Two original source identities')
 need([x['physical_pages_total'] for x in ss]==[90,45] and ss[0]['document_date']=='2026-09-29','Publication identity and page totals')
 need(all(x['readable_primary_content'] and x['substantive_content_read'] and not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Selected readable reference-only sources')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==11 and aa['visual_review']==[],'Eleven selected anchors,no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in {s['id'] for s in ss} and x['locator'] and not x['source_hash_bound'],'Reference locator integrity')
 f=read(D/'findings.json');ids=['GP'+str(i) for i in range(1,8)];need(f['research_only'] and [x['id'] for x in f['rows']]==ids and all(x['qualification'] and set(x['anchor_ids'])<=aids for x in f['rows']),'Seven qualified anchored findings')
 verify(f['agenda_ref']);need(all(x is False for x in f['stage_boundaries'].values()),'No contract/registry/impact/application upgrade')
 c=f['reported_case'];need(c=={'provider_name_as_published':'Genuity Retail','activity_start':'2025-01-01','activity_end':'2025-12-31','report_date':'2026-09-29','report_version':'Final V1','printed_page':36,'physical_page':41,'section':'4.21','reported_business_MWh':5.0,'reported_total_MWh':5.0,'reported_LGCs_surrendered':5,'sufficiency_mark_as_extracted':'sufficient/checkmark','reported_business_customer_rows':1,'reported_external_GreenPower_customers':0,'own_use_statement_present':True,'opinion':'fairly presented in all material respects in accordance with rules11.1and11.2','independent_registry_verification':False},'Exact reported own-use case,not registry/retail-uptake claim')
 scope=f['source_scope'];need(scope=={'audit_physical_pages':90,'rules_physical_pages':45,'rules_version_read':'11.2','rules_cover_month':'2025-06','audit_versions_cited':['11.1','11.2'],'exact_version_transition_independently_verified':False,'information_collation_start':'2026-01-01','information_collation_end':'2026-09-29','report_preparation_start':'2026-06-01','report_preparation_end':'2026-09-29','assurance_type_as_reported':'reasonable assurance,selective testing','internal_control_effectiveness_opinion_provided':False},'Activity/report/assurance/version scope distinct')
 dec=read(D/'decisions.json');od=read(P/'decisions.json');verify(dec['authority_ref'])
 for k in ['approval_actor','authority_ref','individual_user_review','independent_review','retained_holds','holds_released','canonical_ids_allocated','canonical_catalogue_schema_queue_changes','policy_adopted']:need(dec[k]==od[k],'Authority/hold boundary '+k)
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'],'All11holds,honest attribution')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Explicit assistant dispositions')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven unsatisfied NSW gates')
 pr=read(D/'process.json')
 for k,v in pr.items():need(v is (False if k in ['source_bytes_saved','visual_review_completed','private_account_or_confidential_report_accessed','external_action','canonical_application'] else True),'Process boundary '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==2 and sl['query_calls']==1 and sl['unique_network_tool_calls']==5 and sl['guarded_source_operations']==9 and sl['source_open_operations']==6 and sl['find_operations']==2 and sl['unique_original_targets']==sl['readable_primary_publications']==sl['selected_text_publications']==2,'Bounded discovery and exact operation counts')
 need(sl['failed_source_requests']==[] and sl['new_access_denials']==sl['new_technical_failures']==sl['failed_requests_repeated']==sl['inherited_stopped_targets_requested']==sl['source_bytes_saved']==sl['visual_pages_inspected']==0 and sl['visual_pages_requested']==sl['visual_request_calls']==1,'No source failure/retry,new unavailable render distinct')
 for k in ['excluded_RSL_artifact_accessed','private_account_or_confidential_report_accessed','external_action','pending_current_task_actions']:need(sl[k] is False,'No prohibited action '+k)
 need(sl['inherited_BEEC_download_outcome_uncertain'],'Prior transfer uncertainty')
 n=read(D/'next-step.json');on=read(P/'next-step.json');pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==118 and pf['aliases_checked']==on['stopped_url_aliases'] and pf['domains_checked']==on['do_not_access_domains'] and pf['extra_restrictions_checked']==on['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route'],'Inherited preflight inventory')
 forbidden={unquote(x) for x in on['do_not_blindly_retry']+[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']]+[x['url'] for x in on['additional_current_task_restrictions']]+[on['related_unrequested_policy_copy_route']['url']]};ops=pf['source_operations'];need(len(ops)==9 and {x['url'] for x in ops}==urls,'All operations accounted for')
 for x in ops:
  host=urlparse(x['url']).hostname;need(unquote(x['url']) not in forbidden and not any(host==z or host.endswith('.'+z) for z in pf['domains_checked']) and x['preflight_passed'] and x['stops_checked']==118 and x['aliases_checked']==4 and x['additional_restrictions_checked']==2 and x['domain_copy_restrictions_checked'] and not x['outcome_pending'] and x['outcome'],'Guard before every source operation')
 for k in ['do_not_blindly_retry','stopped_url_aliases','do_not_access_domains','additional_current_task_restrictions','related_unrequested_policy_copy_route','certificate_download_outcome_uncertain']:need(n[k]==on[k],'Inherited restriction '+k)
 need(len(n['do_not_blindly_retry'])==118 and len(n['stopped_url_aliases'])==4 and n['new_stopped_sources']==n['new_stop_details']==n['new_stopped_aliases']==n['new_domain_stops']==[],'No new stop or removed restriction')
 vr=sl['new_unavailable_visual_requests'];need(len(vr)==1 and n['new_unavailable_visual_requests']==aa['unavailable_visual_requests']==vr and n['unavailable_visual_requests']==on['unavailable_visual_requests']+vr and len(n['unavailable_visual_requests'])==6,'Five inherited plus one new unavailable render')
 need(vr[0]['physical_pages_requested']==[41] and vr[0]['zero_based_pages_requested']==[40] and vr[0]['do_not_repeat'] and not vr[0]['visual_review_completed'] and not vr[0]['retry_or_alternate_render_used'],'Exact selected screenshot,no fabricated image review')
 for k,v in n.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 need(n['bounded_check_complete'] and n['holds_unchanged'] and not n['application_authorized'] and not n['major_roadblock'] and not n['crucial_user_decision_required_now'] and n['water_legal_verification_roadblock_remains'],'Bounded completion,preserved held chains')
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Packet link '+u);links.append(str(p.relative_to(R)))
 need(len(links)==8,'Eight packet links');out=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(out)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==out,'Frozen packet outputs')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'handover_links_rechecked':1131,'local_links_checked':len(links),'source_identities':2,'readable_primary_publications':2,'source_operations_preflight_checked':9,'source_open_operations':6,'find_operations':2,'queries':2,'query_calls':1,'unique_network_tool_calls':5,'new_access_denials':0,'new_technical_failures':0,'failed_requests_repeated':0,'new_stopped_primary_targets':0,'total_stopped_primary_targets':118,'equivalent_aliases':4,'new_unavailable_visual_records':1,'total_unavailable_visual_records':6,'visual_pages_requested':1,'visual_pages_inspected':0,'manual_locators':11,'accepted_bounded_findings':7,'reported_Genuity_MWh':5.0,'reported_Genuity_LGCs':5,'reported_external_GreenPower_customers':0,'independent_registry_verification':False,'complete_rule_transition_verified':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'inherited_BEEC_download_outcome_uncertain':True,'water_specific_roadblock_remains':True,'pending_current_task_actions':False,'limits':['Scoped file/link checks and safe predecessor reproduction,not whole workspace/live database or independent legal,registry or impact assurance.','Two reference-only original PDFs,selected text;no archive or complete provider/rule review. One screenshot returned no inspectable image,no retry or visual review. No source access failure.','Published requirements and commissioned reasonable-assurance opinion are not direct individual contract,accreditation,serial-level transfer/confirmation/retirement or current-status verification. Reported5MWh/5LGCs are own use,not external retail uptake. Customer units are contracts,not unique entities.','Audit cites11.1and11.2;only11.2 read. Exact transition and full historical rules remain unverified;scheduled2026clauses not applied retrospectively. No physical-electricity tracing,newcapacity,causal emissions or environmental-impact proof.','Seven assistant mode2dispositions,not individual user or independent review. All inherited holds,gates,stops,gaps and BEEC uncertainty retained.'],'packet_files':out}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
