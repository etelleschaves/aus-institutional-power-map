"""Scoped preservation and NRFC equity, ownership and governance evidence checks."""
from pathlib import Path
import hashlib,json,sys,re,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'nt-shiplift-access-operator-instrument-search.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3268,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_naif_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};need(len(ss)==len(urls)==len(sids)==4 and all(x['substantive_content_read'] for x in ss),'Four readable primary financier, department and investee accounts')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Reference-only sources')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aa['manual_rows'])==len(aids)==8 and aa['visual_review']==[],'Eight HTML locators, no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and x['observation'] and x['pdf_pages']==[] and not x['source_hash_bound'],'Locator limits')
 fs=read(D/'findings.json');ids=['RM'+str(i) for i in range(1,10)];need(fs['research_only'] and fs['original_agenda_section']=='3' and fs['cross_reference_agenda_sections']==['7','11','25','26.3'] and [x['id'] for x in fs['rows']]==ids,'Findings scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 verify(fs['agenda_ref']);verify(fs['predecessor_preservation_ref']);need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No original instrument, cash or performance inference')
 t=fs['source_fields'];need(t['reported_instrument']=='equity' and t['reported_RME_investment_AUD']==40000000 and t['reported_NRFC_RCF_strategy_commitment_AUD']==100000000,'Distinct equity and strategy commitment')
 need(t['Minister_announcement_date_as_department_reports']=='2024-11-19' and t['transitional_sale_agreement_date_as_company_reports']=='2024-11-16' and t['completion_date_as_company_reports']=='2025-05-15' and t['company_release_date']=='2026-07-21','Attributed transaction stages')
 need(t['majority_holder_at_2025_completion_as_company_reports']=='Resource Capital Funds (RCF)' and t['new_2026_investor_as_company_reports']=='Novo Tellus' and t['NRFC_governance_role_as_company_reports']=='unnamed continuing Board Observer' and t['existing_employee_population_in_current_NRFC_account']==450,'Time-bounded reported roles and population')
 need(not any(t[k] for k in ['NRFC_original_announcement_body_dateline_verified','company_original_contract_or_share_register_read','NRFC_percentage_or_voting_rights_verified','cash_settlement_verified']),'No original contract, percentage, cash or unobserved date inference')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_stops_preserved','equity_commitment_and_cash_settlement_separated','agreement_announcement_completion_and_later_milestone_separated','reported_majority_and_ultimate_control_separated','board_observer_and_director_rights_separated','manufacturing_location_and_investor_nationality_separated','benefit_claims_and_measured_outcomes_separated'];negative=['historical_law_or_transaction_compliance_verified','original_ownership_rights_or_cash_settlement_verified','restricted_annexures_accessed','source_bytes_saved','visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==3 and sl['query_calls']==2 and sl['unique_opened_primary_targets']==4 and sl['guarded_source_operations']==5 and sl['substantive_source_records_read']==4 and sl['original_transaction_or_governance_instruments_read']==0 and sl['failed_source_requests']==[],'Search coverage')
 for k in ['technical_failed_request_attempts','new_access_denials','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_or_uncertain_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry'] and len(nxt['do_not_blindly_retry'])==81 and nxt['new_stopped_sources']==[],'Stop inheritance')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==2 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Aliases and domain')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==81 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==[],'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==5 and {x['url'] for x in ops}==urls,'Source operations')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])
 for x in ops:
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==81,'Guarded request')
 hv=read(R/'power-map/handover-overnight-v105.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3265 and hv['local_links_checked']==730,'H105 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H105 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'unique_requested_primary_targets':4,'source_operations_preflight_checked':5,'substantive_primary_records_read':4,'original_transaction_or_governance_instruments_read':0,'manual_locators':8,'queries':3,'new_access_denials':0,'technical_failed_request_attempts':0,'failed_requests_repeated':0,'new_stopped_primary_targets':0,'retained_total_stopped_primary_targets':81,'retained_total_equivalent_aliases':2,'accepted_bounded_findings':9,'handover_links_rechecked':730,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'restricted_annexures_accessed':False,'pending_or_uncertain_actions':False,'limits':['Scoped inventory, not whole workspace/live database.','Four primary accounts from financier, department and investee; not independent transaction, cash-settlement or performance audit.','Equity and fund-strategy commitment have distinct scope; no implied share percentage, private matching amount or deployed cash.','Agreement, announcement, reported completion and later investor milestone remain attributed stages. Majority-holder and board-observer descriptions do not settle ultimate control or voting rights.','Historical law/Mandate, actual delegation and original subscription/partnership/shareholder instruments remain unverified. No source archive/hash, investment-image inspection or visual review.','Mode2 assistant acceptance, not individual user/independent review or canonical application. All inherited holds/gates/stops/gaps remain.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
