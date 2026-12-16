"""Scoped NABERS/BEEC public registration/disclosure and preservation checks; no network calls."""
from pathlib import Path
import hashlib,json,re,sys,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'dungowan-commissioning-handover-source-search.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3534,'Scoped inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_waratah_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};need(len(urls)==len(sids)==len(ss)==4,'Four official programme/register resources')
 need(sids=={'NABERS-component','BEEC-process','register-entry','public-register'} and all(x['substantive_content_read'] for x in ss),'Readable programme and public-register observations')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'No claimed archival')
 need(next(x['url'] for x in ss if x['id']=='public-register')=='https://cbdportal.cbd.gov.au/RatedBuildingSearch/','Public resource, not private application root')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==8 and aa['visual_review']==[],'Eight locators, no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and not x['source_hash_bound'],'Locator integrity')
 fs=read(D/'findings.json');ids=['NB'+str(i) for i in range(1,9)];need(fs['research_only'] and fs['original_agenda_section']=='13' and [x['id'] for x in fs['rows']]==ids,'Finding scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 for k in ['agenda_ref','predecessor_preservation_ref']:verify(fs[k])
 need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No exercise or policy upgrade')
 t=fs['source_fields'];need(t['public_register_path']=='/RatedBuildingSearch/' and t['address_query']=='1 Bligh' and t['completed_public_searches']==1 and t['visible_BEEC_rows']==17,'Bounded public observation')
 sample={'certificate_no':'B1525-2026/17','address':'1 Bligh Street Sydney NSW 2000','current_from':'2026-06-25','current_to':'2027-06-14','assessor_display':'Madhav Dhakal CBDA0514','stars':5};need(t['sample']==sample and t['historical_example']=={'certificate_no':'B1525-2022/12','current_from':'2022-06-25','current_to':'2023-06-24','stars':5.5},'Exact public metadata and temporal example')
 need(all(t[k] is False for k in ['certificate_body_or_functional_space_coverage_read','base_or_whole_sample_scope_verified','private_assessor_portal_accessed','independent_statutory_edition_or_actual_legal_grant_verified']),'Metadata not certificate/measurement/legal grant')
 need(fs['rows'][4]['claim_type']=='observed_public_register_entry' and fs['rows'][5]['claim_type']=='historical_metadata_not_timeless_rating','Observed/current vs historical distinction')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_stops_and_extra_restrictions_preserved','rating_registration_and_disclosure_separated','component_scope_expiry_and_history_separated','public_metadata_and_individual_legal_measurement_verification_separated','browser_public_AX_and_documented_DOM_used','embedded_control_errors_state_checked_and_resolved','task_browser_tab_closed']
 negative=['private_assessor_portal_or_login_accessed','direct_underlying_API_called','certificate_body_history_or_export_opened','actual_measurement_advertising_or_ownership_verified','confidential_report_or_participant_material_accessed','source_bytes_saved','visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==2 and sl['query_calls']==1 and sl['unique_primary_targets']==4 and sl['readable_primary_publications']==4 and sl['guarded_source_operations']==8 and sl['failed_source_requests']==[],'Bounded research coverage')
 for k in ['technical_failed_request_attempts','new_access_denials','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages','visual_pages_requested']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_or_uncertain_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 b=sl['browser'];need(b['created_tab']=='27' and b['closed'] and b['empty_task_tab_inventory_verified'] and b['completed_public_searches']==1 and b['building_address_query']=='1 Bligh' and b['visible_BEEC_rows']==17 and b['current_row']==sample,'Observed query and tab cleanup')
 need(b['documented_DOM_used'] and not b['embedded_search_submitted'] and b['top_level_search_submitted'] and len(sl['ui_interaction_errors'])==3,'State-checked UI error resolution, one completed query')
 for k in ['assessor_application_portal_accessed','underlying_API_called','certificate_button_clicked','history_button_clicked','certificate_body_read','export_download']:need(b[k] is False,'Public-only boundary '+k)
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry'] and len(nxt['do_not_blindly_retry'])==97 and nxt['new_stopped_sources']==[],'Stop extension')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==4 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Aliases/domain preserved')
 need(nxt['source_specific_blocker'] is None,'No new source blocker')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==97 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==sl['failed_source_requests'],'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==8 and len({x['url'] for x in ops})==4 and {x['url'] for x in ops}==urls,'Eight guarded source-level operations')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])|{x['url'] for x in pf['additional_current_task_restrictions']}|{pf['related_copy_restriction']['url']}
 for i,x in enumerate(ops):
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==97 and x['aliases_at_preflight']==4 and x['additional_restrictions_checked']==len(on['additional_current_task_restrictions']) and x['outcome'],'Guarded request')
 need(pf['additional_current_task_restrictions']==on['additional_current_task_restrictions']==nxt['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route']==nxt['related_unrequested_policy_copy_route'],'Extra/copy restrictions preserved')
 need(nxt['unavailable_visual_requests']==on['unavailable_visual_requests']==pf['unavailable_visual_requests_preserved'],'Inherited rendering limits unchanged')
 hv=read(R/'power-map/handover-overnight-v124.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3531 and hv['local_links_checked']==882,'H124 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H124 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'primary_publications':4,'unique_primary_targets':4,'source_operations_preflight_checked':8,'manual_locators':8,'queries':2,'query_calls':1,'new_access_denials':0,'technical_failed_request_attempts':0,'resolved_embedded_UI_control_errors':3,'completed_public_register_queries':1,'visual_pages_requested':0,'visual_pages_inspected':0,'failed_requests_repeated':0,'new_stopped_primary_targets':0,'retained_total_stopped_primary_targets':97,'retained_total_equivalent_aliases':4,'accepted_bounded_findings':8,'handover_links_rechecked':882,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'related_copy_recovery_exclusion_preserved':True,'inherited_unavailable_visual_requests_preserved':True,'confidential_report_or_participant_material_accessed':False,'source_bytes_or_visual_review':False,'private_assessor_portal_or_direct_API_accessed':False,'certificate_body_underlying_measurements_or_actual_compliance_verified':False,'canonical_building_or_assessor_identity_allocated':False,'task_browser_tab_closed':True,'pending_or_uncertain_actions':False,'limits':['Scoped inventory and attributed current programme/public-register observations, not whole workspace/live database or independent legal/measurement/compliance assurance.','One public address search,17visible current/expired rows, not a complete national/history export, distinct buildings or causal performance trend. Exact sample metadata not certificate body/approval or underlying assessment.','Operator, assessor, department, building owner/tenant, component scope/expiry and transaction obligation remain distinct. Statutory/technical editions, actual legal grants/accreditation, ownership, ads/transactions and notices/sanctions unread.','Three embedded UI control errors resolved via the same observed public resource top-level, no source/access denial or failed-source recovery. One completed query, initial unsubmitted empty labels not absence evidence.','No private assessor application/login, direct underlying API, certificate/history/export/download, bytes/archive, visual request, private bills/meters/leases, contact/application/upload or external action.','All inherited stops/visual/extra/copy restrictions preserved. Assistant mode2 acceptance, not individual user/independent review, policy adoption, canonical application or hold release.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
