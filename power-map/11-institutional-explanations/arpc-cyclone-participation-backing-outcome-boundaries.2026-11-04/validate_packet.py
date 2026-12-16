"""Scoped ARPC cyclone participation/backing/outcomes checks; no network calls or excluded-artifact access."""
from pathlib import Path
import hashlib,json,re,sys,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'nsw-land-registry-original-instrument-source-search.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3618,'Scoped inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_apco_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};need(len(urls)==len(ss)==5 and sids=={'pool','onboarding','participation2025','performance2026','monitoring2025'},'Five distinct official public HTML sources')
 need(all(x['substantive_content_read'] and not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Public text read, no archival claim')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==8 and aa['visual_review']==[],'Eight HTML locators, no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and not x['source_hash_bound'],'Locator integrity')
 fs=read(D/'findings.json');ids=['CY'+str(i) for i in range(1,9)];need(fs['research_only'] and fs['original_agenda_section']=='3' and [x['id'] for x in fs['rows']]==ids,'Finding scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 for k in ['agenda_ref','predecessor_preservation_ref']:verify(fs[k])
 need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No individual exercise/implementation or policy upgrade')
 t=fs['source_fields'];need(t['operator_reported_pool_start']=='2022-07-01' and t['participation_release_date']=='2025-01-02' and t['performance_release_date']=='2026-10-26' and t['building_stock_date']=='2026-06-30','Distinct event/report/stock dates')
 need(t['reported_buildings_approx']==3200000 and t['reported_cumulative_cyclone_claims_paid_more_than_AUD']==1000000000 and t['claims_cumulative_start_year']==2022 and t['guarantee_description_AUD']==10000000000 and t['guarantee_annually_reinstated_description'] and t['reported_cyclone_event_tail_hours']==48,'Reported units/contingent backing and event tail')
 need(t['ACCC_summary_date']=='2025-07-22' and t['ACCC_report_ordinal']==4 and t['ACCC_home_contents_medium_high_risk_change_percent']==-11 and t['ACCC_measure_denominator']=='per AUD100000suminsured' and t['ARPC_2026_summary_highest_risk_home_change_percent']==-37 and t['ARPC_assessment_month']=='2026-05','Different dated premium measures')
 for k in ['exact_legal_threshold_boundary_verified','raw_methods_or_full_reports_read','individual_retail_payment_or_current_market_outcome_verified']:need(t[k] is False,'Unverified boundary '+k)
 need('policyholders choose their insurer' in fs['rows'][0]['finding'],'Customer choice belongs to policyholder')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_restrictions_and_BEEC_uncertainty_preserved','reinsurance_and_retail_roles_separated','eligibility_joining_declaration_backing_claims_outcomes_separated','report_dates_populations_denominators_and_cumulative_stock_units_preserved','legal_threshold_wording_limits_preserved']
 negative=['original_statutory_guarantee_delegation_or_contract_verified','individual_insurer_policy_or_claim_settlement_verified','raw_methods_or_causal_analysis_reproduced','universal_current_affordability_or_market_outcome_verified','private_PACE_policy_or_claim_record_accessed','source_bytes_saved','visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==2 and sl['query_calls']==1 and sl['unique_primary_targets']==5 and sl['readable_primary_publications']==5 and sl['guarded_source_operations']==7 and sl['failed_source_requests']==[],'Bounded query/source coverage')
 for k in ['new_access_denials','technical_failed_request_attempts','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages_requested']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_current_task_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 need(sl['inherited_BEEC_download_outcome_uncertain'],'Prior transfer uncertainty retained')
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry'] and len(nxt['do_not_blindly_retry'])==100 and nxt['new_stopped_sources']==[] and nxt['new_stop_details']==[],'All prior stops unchanged, no new stop')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==4 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Aliases/domain preserved')
 need(nxt['source_specific_blocker'] is None and nxt['certificate_download_outcome_uncertain'],'No new source blocker, inherited transfer uncertainty retained')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==100 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==[],'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==7 and {x['url'] for x in ops}==urls,'Five opens and two readable-text followups')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])|{x['url'] for x in pf['additional_current_task_restrictions']}|{pf['related_copy_restriction']['url']}
 for i,x in enumerate(ops):
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==100 and x['aliases_at_preflight']==4 and x['additional_restrictions_checked']==2 and x['outcome'],'Guarded source operation')
 need(pf['additional_current_task_restrictions']==on['additional_current_task_restrictions']==nxt['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route']==nxt['related_unrequested_policy_copy_route'],'Extra/copy restrictions preserved')
 need(nxt['unavailable_visual_requests']==on['unavailable_visual_requests']==pf['unavailable_visual_requests_preserved'],'Inherited rendering limits unchanged')
 hv=read(R/'power-map/handover-overnight-v130.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3615 and hv['local_links_checked']==930 and hv['inherited_BEEC_download_outcome_uncertain'],'H130 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H130 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'source_identities':5,'readable_primary_publications':5,'source_operations_preflight_checked':7,'manual_locators':8,'queries':2,'query_calls':1,'new_access_denials':0,'technical_failed_request_attempts':0,'visual_pages_requested':0,'visual_pages_inspected':0,'failed_requests_repeated':0,'new_stopped_primary_targets':0,'retained_total_stopped_primary_targets':100,'retained_total_equivalent_aliases':4,'accepted_bounded_findings':8,'handover_links_rechecked':930,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'related_copy_recovery_exclusion_preserved':True,'inherited_unavailable_visual_requests_preserved':True,'source_bytes_or_visual_review':False,'private_PACE_policy_claim_or_external_action':False,'original_grants_contracts_or_individual_claim_payments_verified':False,'full_methods_raw_data_or_causal_estimates_reproduced':False,'universal_current_affordability_availability_or_guarantee_draw_verified':False,'inherited_BEEC_download_outcome_uncertain':True,'pending_current_task_actions':False,'limits':['Scoped inventory and public primary HTML research,not whole workspace/live database or independent legal/financial/outcome assurance.','Operator roles/participation/guarantee/event descriptions and aggregate releases,not original law/contracts/declarations,individual joining compliance,bank/retail settlements or audited guarantee draw.','2025ACCCnormalised medium/high home-and-contents and2026ARPChighest-risk home averages differ;no equating/averaging/universal benefit or raw causal analysis reproduced. Full reports/methods unread.','No new failure/stop,retry,privatePACE/policy/claim record,source bytes/hash/archive,visual audit,contact/request/subscription/payment/upload or external action.','All inherited restrictions/holds/NSWgates/BEECtransfer uncertainty retained. Assistant mode2 bounded research acceptance,not individual user/independent review,canonical application,policy adoption or hold release.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
