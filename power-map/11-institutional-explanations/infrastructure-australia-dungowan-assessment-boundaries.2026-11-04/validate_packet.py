"""Scoped IA Dungowan assessment/downstream-boundary and preservation checks; no network calls."""
from pathlib import Path
import hashlib,json,re,sys,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'swimming-original-cddp-access-resolution-search.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3492,'Scoped inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_waratah_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};need(len(urls)==len(sids)==len(ss)==3,'Three original IA publications')
 need(sids=={'evaluation-record','release','original-summary'} and all(x['substantive_content_read'] for x in ss),'Readable text sources')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] and x['url'].startswith('https://www.infrastructureaustralia.gov.au/') for x in ss),'Primary host, no claimed archival')
 need(next(x['pdf_total_pages'] for x in ss if x['id']=='original-summary')==8,'Original summary identity')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==8 and aa['visual_review']==[],'Eight locators, no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and not x['source_hash_bound'],'Locator integrity')
 fs=read(D/'findings.json');ids=['IA'+str(i) for i in range(1,9)];need(fs['research_only'] and fs['original_agenda_section']=='3' and [x['id'] for x in fs['rows']]==ids,'Finding scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 for k in ['agenda_ref','predecessor_preservation_ref']:verify(fs[k])
 need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No exercise or policy upgrade')
 t=fs['source_fields'];need(t['IA_evaluation_date']=='2022-07-05' and t['IA_release_publication_date']=='2022-08-17','Separate evaluation and publication dates')
 need(t['reported_capital_outturn_AUD_million']=={'P50':1034.3,'P90':1178.6} and t['central_appraisal']=={'real_discount_rate_percent':7,'price_year':2022,'BCR':0.09,'NPV_AUD_million':-525.1} and t['alternative_Increased_Urban_Reserve_central_BCR']==0.49,'Distinct modelled price/probability bases')
 need(t['indicative_construction_year']==2023 and t['indicative_completion_year']==2029 and t['modelled_first_benefits_year']==2030 and not t['funding_graphic_amount_role_mapping_visually_verified'] and not t['original_government_response_or_downstream_execution_verified'],'Forecast and execution/visual boundaries')
 need(fs['rows'][1]['claim_type']=='assessment_outcome_not_government_disposition' and fs['rows'][2]['claim_type']=='forecast_cost_and_appraisal_not_cash' and fs['rows'][5]['claim_type']=='attributed_recusal_procedure','Mechanism and attribution boundaries')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_stops_preserved','related_copy_recovery_restriction_preserved','assessment_and_government_decision_separated','forecasts_and_actual_finance_delivery_separated','recusal_account_attributed','uninspectable_screenshot_limit_preserved','screenshot_requests_not_repeated']
 negative=['historical_statutory_authority_or_actual_delegation_verified','actual_funding_approval_payment_or_delivery_verified','independent_model_or_causal_outcomes_verified','confidential_report_or_participant_material_accessed','source_bytes_saved','visual_review_completed','browser_or_underlying_API_used','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==3 and sl['query_calls']==2 and sl['unique_primary_targets']==3 and sl['readable_primary_publications']==3 and sl['guarded_source_operations']==4 and sl['failed_source_requests']==[],'Search coverage')
 for k in ['technical_failed_request_attempts','new_access_denials','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_or_uncertain_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 vr=sl['visual_request_limit'];need(sl['visual_pages_requested']==2 and sl['uninspectable_visual_response_calls']==1 and vr==aa['visual_request_limit'] and vr['physical_pages_requested']==[1,5] and vr['pdf_zero_based_pages_requested']==[0,4] and vr['calls']==1 and not vr['inspectable_images_returned'] and not vr['visual_review_completed'] and not vr['repeated'],'Uninspectable references not visual review')
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry'] and len(nxt['do_not_blindly_retry'])==95 and nxt['new_stopped_sources']==[],'Stop extension')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==4 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Aliases/domain preserved')
 need(bool(nxt['source_specific_blocker']),'Rendering limit retained')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==95 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==sl['failed_source_requests'],'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==4 and len({x['url'] for x in ops})==3 and {x['url'] for x in ops}==urls,'Four guarded operations')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])|{x['url'] for x in pf['additional_current_task_restrictions']}|{pf['related_copy_restriction']['url']}
 for i,x in enumerate(ops):
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==95 and x['aliases_at_preflight']==4 and x['additional_restrictions_checked']==len(on['additional_current_task_restrictions']) and x['outcome'],'Guarded request')
 need(pf['additional_current_task_restrictions']==on['additional_current_task_restrictions']==nxt['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route']==nxt['related_unrequested_policy_copy_route'],'Extra/copy restrictions preserved')
 need(nxt['unavailable_visual_requests']==[vr] and ops[-1]['url']==vr['url'] and ops[-1]['outcome']=='screenshot_references_only_no_inspectable_images_returned','Rendering request stopped, not source-body failure')
 hv=read(R/'power-map/handover-overnight-v121.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3489 and hv['local_links_checked']==858,'H121 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H121 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'primary_publications':3,'unique_primary_targets':3,'source_operations_preflight_checked':4,'manual_locators':8,'queries':3,'query_calls':2,'new_access_denials':0,'technical_failed_request_attempts':0,'uninspectable_visual_response_calls':1,'visual_pages_requested':2,'visual_pages_inspected':0,'failed_requests_repeated':0,'new_stopped_primary_targets':0,'retained_total_stopped_primary_targets':95,'retained_total_equivalent_aliases':4,'accepted_bounded_findings':8,'handover_links_rechecked':858,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'related_copy_recovery_exclusion_preserved':True,'confidential_report_or_participant_material_accessed':False,'source_bytes_or_visual_review':False,'actual_government_funding_approval_payment_or_delivery_verified':False,'independent_model_recusal_or_causal_outcomes_verified':False,'pending_or_uncertain_actions':False,'limits':['Scoped inventory, historical agency assessment and selected public text, not whole workspace/live database or independent legal/financial/engineering assurance.','Three IA publications are one institution account. Proponent full business case/model, historical remit/statutory editions and downstream government execution not inspected.','Cost/probability/price-year/appraisal and indicative programme are forecasts, not actual cash, delivery or measured benefit. List non-support not funding veto/cancellation/planning refusal.','One screenshot command returned references only for physical pages1/5; no inspectable images, visual audit, chart-role verification or repeated rendering request. Original PDF text was readable; no primary access failure.','No source bytes/hash/archive, browser/private API, private model, survey/form submission, contact/upload or external action. All inherited stops/extra restrictions and related Swimming-copy exclusion preserved.','Assistant mode2 bounded research acceptance, not individual user/independent review, policy adoption, canonical application or hold release. All earlier substantive gaps remain.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
