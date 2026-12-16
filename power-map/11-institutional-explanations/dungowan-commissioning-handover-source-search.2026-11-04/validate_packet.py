"""Scoped Dungowan original commissioning/transfer search and preservation checks; no network calls."""
from pathlib import Path
import hashlib,json,re,sys,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'dungowan-government-response-component-boundaries.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3520,'Scoped inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_waratah_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};need(len(urls)==len(sids)==len(ss)==3,'Three primary targets')
 need(sids=={'WaterNSW-report-target','Council-paper-target','department-project'} and sum(x['substantive_content_read'] for x in ss)==1,'One readable account, two unread bodies')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'No claimed archival')
 need(next(x['last_updated_date'] for x in ss if x['id']=='department-project')=='2026-02-17','Dated departmental account')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==6 and aa['visual_review']==[],'Six locators, no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and not x['source_hash_bound'],'Locator integrity')
 fs=read(D/'findings.json');ids=['DH'+str(i) for i in range(1,7)];need(fs['research_only'] and fs['original_agenda_section']=='3' and [x['id'] for x in fs['rows']]==ids,'Finding scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 for k in ['agenda_ref','predecessor_preservation_ref']:verify(fs[k])
 need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No exercise or policy upgrade')
 t=fs['source_fields'];need(t['department_page_updated']=='2026-02-17' and t['reported_construction_completion_month']=='2023-08' and t['department_project_status']=='completed','Construction account, not original commissioning')
 need(t['reported_length_km']==21 and t['department_commitment_and_estimated_cost_AUD_million']==80 and t['department_scope_includes_business_case'] and t['prior_reported_pipeline_cost_AUD_million']==55,'Component/funding scope without reconciliation')
 need(t['report_reader_size_bytes']==42917371 and t['Council_paper_access_status']==403 and not t['original_commissioning_or_asset_transfer_instrument_obtained'] and not t['search_only_transfer_order_verified'],'Exact source limits, no original-instrument upgrade')
 need(fs['rows'][0]['claim_type']=='reported_construction_not_original_commissioning' and fs['rows'][1]['claim_type']=='component_identity_boundary' and fs['rows'][4]['claim_type']=='qualified_original_record_gap','Construction, identity and search boundaries')
 verify(aa['inherited_stage_ref'])
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_stops_and_extra_restrictions_preserved','completion_and_commissioning_transfer_separated','connected_pipeline_asset_identity_gap_preserved','funding_scope_and_actual_cash_separated','both_failed_targets_stopped','no_failed_target_recovery','search_coverage_limits_preserved']
 negative=['failed_source_bodies_read','original_commissioning_or_transfer_instrument_obtained','search_snippets_upgraded_to_original_evidence','absence_noncommissioning_or_nontransfer_inferred','private_records_or_portal_login_accessed','confidential_report_or_participant_material_accessed','source_bytes_saved','visual_review_completed','browser_or_underlying_API_used','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==6 and sl['query_calls']==3 and sl['unique_primary_targets']==3 and sl['readable_primary_publications']==1 and sl['guarded_source_operations']==3 and len(sl['failed_source_requests'])==2,'Bounded search coverage')
 need(sl['technical_failed_request_attempts']==1 and sl['new_access_denials']==1,'One technical size failure and one observed403')
 for k in ['failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages','visual_pages_requested']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_or_uncertain_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry']+nxt['new_stopped_sources'] and len(nxt['do_not_blindly_retry'])==97 and len(nxt['new_stopped_sources'])==2,'Stop extension')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==4 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Aliases/domain preserved')
 need(bool(nxt['source_specific_blocker']),'Original execution gap/source blockers retained')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==95 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==sl['failed_source_requests'],'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==3 and len({x['url'] for x in ops})==3 and {x['url'] for x in ops}==urls,'Three guarded operations')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])|{x['url'] for x in pf['additional_current_task_restrictions']}|{pf['related_copy_restriction']['url']}
 for i,x in enumerate(ops):
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==[95,96,96][i] and x['aliases_at_preflight']==4 and x['additional_restrictions_checked']==len(on['additional_current_task_restrictions']) and x['outcome'],'Guarded request')
 need([x['url'] for x in sl['failed_source_requests']]==nxt['new_stopped_sources']==[ops[0]['url'],ops[1]['url']] and ops[2]['url'] not in nxt['new_stopped_sources'],'Failed targets stopped, successful independent target retained')
 need(sl['failed_source_requests'][0]['kind']=='technical_reader_content_length_too_large' and sl['failed_source_requests'][1]['kind']=='HTTP403_Forbidden','Failure types preserved')
 need(pf['additional_current_task_restrictions']==on['additional_current_task_restrictions']==nxt['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route']==nxt['related_unrequested_policy_copy_route'],'Extra/copy restrictions preserved')
 need(nxt['unavailable_visual_requests']==on['unavailable_visual_requests']==pf['unavailable_visual_requests_preserved'],'Inherited rendering limits unchanged')
 hv=read(R/'power-map/handover-overnight-v123.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3517 and hv['local_links_checked']==874,'H123 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H123 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'primary_publications':1,'unique_primary_targets':3,'source_operations_preflight_checked':3,'manual_locators':6,'queries':6,'query_calls':3,'new_access_denials':1,'technical_failed_request_attempts':1,'visual_pages_requested':0,'visual_pages_inspected':0,'failed_requests_repeated':0,'new_stopped_primary_targets':2,'retained_total_stopped_primary_targets':97,'retained_total_equivalent_aliases':4,'accepted_bounded_findings':6,'handover_links_rechecked':874,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'related_copy_recovery_exclusion_preserved':True,'inherited_unavailable_visual_requests_preserved':True,'confidential_report_or_participant_material_accessed':False,'source_bytes_or_visual_review':False,'original_commissioning_or_asset_transfer_verified':False,'failed_source_bodies_read':False,'search_snippets_upgraded_to_original_evidence':False,'absence_noncommissioning_or_nontransfer_inferred':False,'pending_or_uncertain_actions':False,'limits':['Scoped inventory and one public construction/scope account plus bounded source/search outcomes, not whole workspace/live database or independent legal/financial/engineering assurance.','WaterNSW report reader-size failure42917371bytes and Council-paper403Forbidden, each once, both bodies unread/stopped; no alternative route/format/host/browser/cache/archive/copy recovery.','Original commissioning/acceptance/asset-transfer record not obtained. Search-only transfer-order and easement snippets not original evidence; incomplete search not absence/noncommissioning/nontransfer/noncompliance.','Connected replacement/drought pipeline identities and funding scopes remain separate; no exact cash/ownership reconciliation, measured flows/savings or causal outcomes.','No login, private/landholder records, visual request, bytes/archive, browser/API, contact/upload or external action. All inherited stops/visual/extra/copy restrictions preserved.','Assistant mode2 bounded research acceptance, not individual user/independent review, policy adoption, canonical application or hold release.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
