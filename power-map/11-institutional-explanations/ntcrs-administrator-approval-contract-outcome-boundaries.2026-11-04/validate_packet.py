from pathlib import Path
from urllib.parse import unquote,urlparse
import json,hashlib,importlib.util,re,sys
R=Path(__file__).resolve().parents[3];D=Path(__file__).resolve().parent;P=D.parent/'tsa-accc-determination-conduct-condition-date-boundaries.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+x['path'])
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==4038,'4038 protected files')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_tsa_accc_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt reproduced')
 hv=read(R/'power-map/handover-overnight-v160.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==4035 and hv['local_links_checked']==1171 and hv['total_stopped_primary_targets']==119,'Frozen H160 receipt')
 for x in hv['output_files']+[hv['safe_predecessor_packet_ref']]:verify(x)
 for x in hv['local_link_targets']:need((R/x).is_file(),'H160 link '+x)
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};need(len(ss)==len(urls)==4 and [x['id'] for x in ss]==['Gov-arrangements','Gov-roles','Gov-councils','Gov-outcomes2012'],'Four agency originals')
 need(all(x['readable_primary_content'] and x['substantive_content_read'] and not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Reference-only selected originals')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==11 and aa['visual_review']==[],'Eleven text anchors,not visual review')
 for x in aa['manual_rows']:need(x['source_id'] in {z['id'] for z in ss} and x['locator'] and not x['source_hash_bound'],'Reference-only locator')
 f=read(D/'findings.json');ids=['NC'+str(i) for i in range(1,9)];need(f['research_only'] and f['original_agenda_sections']==['64'] and [x['id'] for x in f['rows']]==ids and all(x['qualification'] and set(x['anchor_ids'])<=aids for x in f['rows']),'Eight qualified findings')
 for k in ['agenda_ref','predecessor_findings_ref']:verify(f[k])
 need(all(v is False for v in f['stage_boundaries'].values()),'No originallegal,individualcontract,payment,currentcompliance/impact or canonical upgrade')
 t=f['scheme_fields'];need(t['scheme_classification_as_published']=='co-regulatory' and t['approved_list_updated']=='2026-05-20' and t['approved_names_as_published']==['Activ Group Solutions Pty Ltd (Ecoactiv)','Australia and New Zealand Recycling Platform Limited (TechCollect)','Ecocycle Pty Ltd','Ecycle Solutions Pty Ltd','Sustainable Product Stewards Pty Ltd'],'Published classification/list,not new canonical adoption')
 need(t['roles_page_updated']=='2025-08-29' and t['council_guidance_updated']=='2024-06-14' and t['current_guidance_threshold_operator']=='more than' and [x['count'] for x in t['current_guidance_thresholds']]==[5000,5000,15000] and not t['thresholds_independently_verified_in_original_law'],'Dated threshold guidance not original law')
 need(t['EPSA_exit_as_reported']=={'requested_cancellation':True,'ceased_date':'2021-06-30'} and t['MRI_exit_as_reported']=={'Minister_cancelled_month':'2021-04','cited_provision':'Recycling and Waste Reduction Act2020s87','outcome_periods':['2016-17','2017-18']} and not t['original_exit_instruments_verified'],'Distinct reported exits,not original instruments')
 need(t['access_design_percent_approx']==98 and t['material_recovery_target_percent']==90 and t['material_recovery_denominator']=='weight of material the arrangement recycles in the financial year' and t['material_recovery_destination_as_published']=='sent for further processing into useable materials' and not t['actualcoverage_or_finalproduct_verified'] and not t['department_hosting_adopts_administrator_report_views'],'Target denominator/end-stage and report nonendorsement')
 h=f['historical_results'];need(h['report_publication_year']==2014 and h['results_period']=='2012-13' and h['EOL_tonnes_estimated']==137756 and h['target_percent']==30 and h['target_tonnes_reported']==41327 and h['recycling_tonnes_reported']==40813 and h['percentage_of_scheme_target_reported']==98.8,'Historical reported figures')
 need(round(h['EOL_tonnes_estimated']*h['target_percent']/100)==h['target_tonnes_reported'] and h['derived_target_shortfall_tonnes']==h['target_tonnes_reported']-h['recycling_tonnes_reported']==514 and abs(h['derived_target_achievement_percent']-h['recycling_tonnes_reported']/h['target_tonnes_reported']*100)<1e-12 and round(h['derived_target_achievement_percent'],1)==h['percentage_of_scheme_target_reported'],'Independent arithmetic check,target not nationaldenominator')
 need(h['percentage_denominator']=='scheme recycling target,not totalnationalEOLwaste' and h['collection_services_reported']==635 and h['collection_period']=='scheme commencement through endJune2013' and not h['collection_services_unique_permanent_sites_verified'] and h['all_liable_parties_joined_as_reported'] and not h['ANZRP_met_recycling_target_as_reported'] and not h['outside_scheme_national_recycling_data_available_as_reported'] and not h['full_report_methodology_or_raw_data_audited'],'Historical membership/target/data/service distinctions')
 dec=read(D/'decisions.json');od=read(P/'decisions.json');verify(dec['authority_ref'])
 for k in ['approval_actor','authority_ref','individual_user_review','independent_review','retained_holds','holds_released','canonical_ids_allocated','canonical_catalogue_schema_queue_changes','policy_adopted']:need(dec[k]==od[k],'Authority/hold '+k)
 need(len(dec['retained_holds'])==11 and [x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded assistant dispositions,11holds')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven unsatisfied NSWgates')
 pr=read(D/'process.json')
 for k,v in pr.items():need(v is (False if k in ['source_bytes_saved','visual_review_completed','private_portal_or_workpapers_accessed','external_action','canonical_application'] else True),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==2 and sl['query_calls']==1 and sl['unique_network_tool_calls']==2 and sl['guarded_source_operations']==sl['source_open_or_click_operations']==4 and sl['source_find_operations']==0 and sl['unique_original_targets']==sl['readable_primary_publications']==sl['selected_substantive_text_publications']==4,'Finite search/four originals')
 need(sl['failed_source_requests']==sl['new_unavailable_visual_requests']==[] and all(sl[k]==0 for k in ['new_access_denials','new_technical_failures','failed_requests_repeated','inherited_stopped_targets_requested','visual_pages_requested','visual_pages_inspected','source_bytes_saved']),'No failure,retry,visual or archive')
 for k in ['excluded_RSL_artifact_accessed','private_portal_or_workpapers_accessed','external_action','pending_current_task_actions']:need(sl[k] is False,'No prohibited action '+k)
 need(sl['inherited_BEEC_download_outcome_uncertain'],'Prior transfer uncertainty')
 n=read(D/'next-step.json');on=read(P/'next-step.json');pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==119 and pf['aliases_checked']==on['stopped_url_aliases'] and pf['domains_checked']==on['do_not_access_domains'] and pf['extra_restrictions_checked']==on['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route'],'Inherited119stop preflight')
 forbidden={unquote(x) for x in on['do_not_blindly_retry']+[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']]+[x['url'] for x in on['additional_current_task_restrictions']]+[on['related_unrequested_policy_copy_route']['url']]};ops=pf['source_operations'];need(len(ops)==4 and {x['url'] for x in ops}==urls,'Four exact operations accounted for')
 for x in ops:
  host=urlparse(x['url']).hostname;need(unquote(x['url']) not in forbidden and not any(host==z or host.endswith('.'+z) for z in pf['domains_checked']) and x['preflight_passed'] and x['stops_checked']==119 and x['aliases_checked']==4 and x['additional_restrictions_checked']==2 and x['domain_copy_restrictions_checked'] and not x['outcome_pending'] and x['outcome'],'Guard/outcome each original open')
 need(all(x['at_utc']>hv['verification_completed_at_utc'] for x in ops),'H160 frozen before newsource requests')
 for k in ['do_not_blindly_retry','stopped_url_aliases','do_not_access_domains','additional_current_task_restrictions','related_unrequested_policy_copy_route','unavailable_visual_requests','certificate_download_outcome_uncertain']:need(n[k]==on[k],'Inherited restriction '+k)
 need(len(n['do_not_blindly_retry'])==119 and len(n['stopped_url_aliases'])==4 and len(n['unavailable_visual_requests'])==6 and n['new_stopped_sources']==n['new_stop_details']==n['new_stopped_aliases']==n['new_domain_stops']==n['new_unavailable_visual_requests']==[],'No added/removed restriction')
 for k,v in n.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 need(n['bounded_check_complete'] and n['holds_unchanged'] and not n['application_authorized'] and not n['major_roadblock'] and not n['crucial_user_decision_required_now'] and n['water_legal_verification_roadblock_remains'],'Bounded completion,held chains retained')
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Packet link '+u);links.append(str(p.relative_to(R)))
 need(len(links)==8,'Eight packet links');out=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(out)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==out,'Frozen outputs')
 for x in base:verify(x)
 return {'ok':not errors,'errors':errors,'recorded_on':'2026-11-04','protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'handover_links_rechecked':1171,'local_links_checked':len(links),'source_identities':4,'readable_primary_publications':4,'source_operations_preflight_checked':4,'queries':2,'query_calls':1,'unique_network_tool_calls':2,'new_access_denials':0,'new_technical_failures':0,'failed_requests_repeated':0,'new_stopped_primary_targets':0,'total_stopped_primary_targets':119,'equivalent_aliases':4,'total_unavailable_visual_records':6,'visual_pages_requested':0,'visual_pages_inspected':0,'manual_locators':11,'accepted_bounded_findings':8,'NTCRS_approval_contract_recycler_roles_separated':True,'historical_target_denominator_arithmetic_checked':True,'original_approval_cancellation_historical_law_verified':False,'individual_contract_payment_or_causal_outcomes_verified':False,'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'inherited_BEEC_download_outcome_uncertain':True,'water_specific_roadblock_remains':True,'pending_current_task_actions':False,'limits':['Scoped files/links and safe predecessor reproduction,not whole workspace/live database or independent legal/financial/outcome assurance.','Four reference-only original agencyHTMLtexts,not original approval/cancellation instruments,historical law,individual contracts,actualauditopinions or sourcearchive.','Current2024-26guidance/list and reported2021exits distinct from2012-13executivesummary;no fullreport/rawdata/methodology or currentcompliance inference.','Reported98.8percent is of scheme target,not nationalEOLuniverse.635services not uniquepermanentsites;missing outside-schemedata notzero. Targets/reportpublication not measuredcoverage,finalproducts,endorsement or causalimpact.','Eight assistantmode2findings;all119stops,11holds,7gates andinheritedgaps preserved. H160safecompletion preceded newtopic.'],'packet_files':out}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
