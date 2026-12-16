"""Scoped preservation and Waratah finance/service/operation-stage checks."""
from pathlib import Path
from datetime import date
import hashlib,json,sys,re,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'tga-psychedelic-aggregate-authorisation-uptake.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3422,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_nvr_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss}
 need(len(ss)==len(urls)==len(sids)==4 and sids=={'finance-2023','project','case','operation-2026'} and all(x['substantive_content_read'] and (x['url'].startswith('https://www.cefc.com.au/') or x['url'].startswith('https://www.energyco.nsw.gov.au/')) for x in ss),'Four primary financier/planner records')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Reference-only sources')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==9 and aa['visual_review']==[],'Nine locators, no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and x['observation'] and x['pdf_pages']==[] and not x['source_hash_bound'],'Locator scope')
 fs=read(D/'findings.json');ids=['WB'+str(i) for i in range(1,10)];need(fs['research_only'] and fs['original_agenda_section']=='3' and fs['cross_reference_agenda_sections']==['11','25','26.3'] and [x['id'] for x in fs['rows']]==ids,'Findings scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 for k in ['agenda_ref','predecessor_preservation_ref']:verify(fs[k])
 need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No upgrade to law or individual exercise')
 t=fs['source_fields'];need(t['commitment_publication_date']=='2023-06-29' and t['CEFC_commitment_AUD']==100000000 and t['raising_2023']=={'amount_AUD':500000000,'qualifier':'over'} and t['raising_case']=={'amount_AUD':500000000,'qualifier':'as stated, not independently exact'},'Attributed commitment and raising scopes')
 need(t['physical_capacity']=={'power_MW':850,'energy_MWh':1680} and t['SIPS_service_minimum']=={'power_MW':700,'energy_MWh':1400,'qualifier':'at least'} and t['reported_initial_operation']=={'month':'2025-08','power_MW':350},'Capacity/service/partial-operation distinctions')
 need(t['reported_full_operation_statement_date']=='2026-09-28' and t['CEFC_reported_full_commercial_month']=='2026-09' and t['CEFC_case_updated_month']=='2026-10' and t['CEFC_milestone_footnote_statement_month']=='2025-08' and t['EnergyCo_page_footer_updated_date']=='2026-05-25','Publication/citation limits retained')
 need(t['reported_private_investment_2026']=={'amount_AUD':1000000000,'qualifier':'over','scope':'Waratah Super Battery Project; not directly reconciled to2023raising'} and not t['financing_instrument_type_verified'] and not t['cash_disbursement_or_ownership_percentages_verified'] and not t['actual_dispatch_reliability_price_or_emissions_effects_verified'],'No type/cash/ownership or causal outcome inference')
 need(t['reported_network_direction_date']=='2022-10-14' and t['reported_planning_approval_date']=='2023-02-23' and t['reported_construction_start_date']=='2023-05-31' and t['reported_construction_complete_month']=='2024-10','Attributed timeline')
 need(t['reported_AER_events']==[{'component':'SIPS contestable','date':'2022-12-14'},{'component':'SIPS annual adjustment','date':'2023-06-16'},{'component':'paired generation contestable','date':'2023-11-29'},{'component':'paired generation remake','date':'2024-05-13'},{'component':'network/control non-contestable','date':'2023-12-15'},{'component':'network/control remake','date':'2024-06-19'}],'Attributed determinations, not original instruments')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_stops_preserved','commitment_fundraising_and_actual_cash_separated','capital_ownership_and_delivery_roles_separated','physical_capacity_service_minimum_and_dispatch_separated','AER_revenue_mechanism_and_actual_payments_separated','dated_operation_statement_and_original_approval_separated','page_stage_and_footnote_limits_preserved'];negative=['original_financing_or_disbursement_verified','ownership_percentages_control_or_original_delegation_verified','original_SIPS_AER_Gazette_AEMO_instruments_verified','measured_dispatch_causal_prices_reliability_or_outcomes_verified','private_contract_account_or_market_records_accessed','browser_or_underlying_API_used','restricted_annexures_accessed','source_bytes_saved','visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==4 and sl['query_calls']==2 and sl['unique_primary_targets']==4 and sl['readable_primary_publications']==4 and sl['guarded_source_operations']==4 and sl['failed_source_requests']==[],'Bounded public records coverage')
 for k in ['technical_failed_request_attempts','new_access_denials','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_or_uncertain_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry'] and len(nxt['do_not_blindly_retry'])==93 and nxt['new_stopped_sources']==[],'Stop extension')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==2 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Aliases/domain preserved')
 need(nxt['source_specific_blocker'] is None,'No new source blocker')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==93 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==[],'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==4 and len({x['url'] for x in ops})==4 and {x['url'] for x in ops}==urls,'Source operations')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])
 for x in ops:
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==93,'Guarded request')
 hv=read(R/'power-map/handover-overnight-v116.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3419 and hv['local_links_checked']==818,'H116 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H116 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'primary_publications':4,'source_operations_preflight_checked':4,'manual_locators':9,'queries':4,'query_calls':2,'new_access_denials':0,'technical_failed_request_attempts':0,'failed_requests_repeated':0,'new_stopped_primary_targets':0,'retained_total_stopped_primary_targets':93,'retained_total_equivalent_aliases':2,'accepted_bounded_findings':9,'handover_links_rechecked':818,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'restricted_annexures_accessed':False,'private_contract_account_or_market_records_accessed':False,'page_stage_and_footnote_limits_preserved':True,'original_finance_regulatory_instruments_or_cash_verified':False,'causal_dispatch_price_reliability_or_outcomes_verified':False,'pending_or_uncertain_actions':False,'limits':['Scoped inventory, not whole workspace/live database or independent legal/financial/performance assurance.','Four CEFC/EnergyCo institutional publications, not original finance/contracts/Gazette/AER/AEMO records or independent transaction/dispatch audits.','100millioncommitment within raising is not cash, exactprojectcost, instrumenttype or20percentownership. Capital labels not full legal-vehicle/control identity verification.','850MW/1680MWh physical account differs from at-least700MW/1400MWh service requirement and actual dispatch. Declared SFV/tariff chain not actual payment/bills.','Dated28September2026full-operation/AEMOapproval account not original approval/exacteventday or measuredbenefits. Mixed EnergyCopage stages/update label and CEFCSeptember2026milestone/August2025citation mismatch retained.','No source bytes/hash/archive, visual review, browser/API/download, private contract/account/marketdata, contacts/uploads or source failures.','Mode2 assistant bounded acceptance, not individual user/independent review, policy adoption or canonical application. All inherited holds/gates/stops/gaps retained.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
