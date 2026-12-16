"""Scoped preservation and NT access/pricing/operator evidence checks."""
from pathlib import Path
import hashlib,json,sys,re,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'naif-darwin-shiplift-financing-stages.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3254,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_naif_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};need(len(ss)==len(urls)==len(sids)==6 and sum(x['substantive_content_read'] for x in ss)==5 and not next(x for x in ss if x['id']=='dli_unread')['substantive_content_read'],'Five readable NT records and one unread failed lead')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Reference-only sources')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aa['manual_rows'])==len(aids)==8 and aa['visual_review']==[],'Eight text locators, no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and x['observation'] and not x['source_hash_bound'] and all(isinstance(n,int) and n>0 for n in x['pdf_pages']),'Locator limits')
 fs=read(D/'findings.json');ids=['NT'+str(i) for i in range(1,10)];need(fs['research_only'] and fs['original_agenda_section']=='3' and fs['cross_reference_agenda_sections']==['7','11','25','26.3'] and [x['id'] for x in fs['rows']]==ids,'Findings scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 verify(fs['agenda_ref']);verify(fs['predecessor_preservation_ref']);need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No original instrument, cash or performance inference')
 t=fs['source_fields'];need(t['project_page_updated']=='2026-11-02' and t['bill_serial']==78 and t['bill_introduced']=='2026-08-26' and t['bill_status']=='Passed' and t['bill_passage_date']=='2026-10-22' and not t['bill_amended'] and not t['bill_is_assented_text_verified'] and not t['commencement_verified'] and t['proposed_backstop_only']=='2027-08-24','Bill status and conditional mechanism')
 need(t['Treasury_submission_date']=='2025-06-27' and t['reported_operating_deed_year']==2022 and t['reported_deed_parties']==['Territory','Northern Ship Support Pty Ltd','Paspaley Pearl Properties Pty Ltd'] and t['reported_loan_execution_date']=='2020-07-29' and t['reported_loan_AUD']==300000000 and t['reported_minimum_Territory_contribution_AUD']==100000000,'Attributed deed and loan account')
 need(t['reported_program_additions_AUD']==[100000000,337900000,115000000,267100000] and sum(t['reported_program_additions_AUD'])==t['reported_program_total_AUD']==820000000 and not t['actual_price_determination_read'] and not t['original_operating_or_loan_deed_read'],'Budget arithmetic, not original contract/payment')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_stops_preserved','bill_passage_assent_commencement_separated','operator_group_and_named_deed_parties_not_merged','reported_execution_close_and_drawdown_separated','budget_allocations_and_actual_expenditure_separated','planned_advice_and_issued_determination_separated','failed_DLI_target_stopped'];negative=['original_executed_contracts_or_current_regime_verified','actual_prices_access_cash_construction_or_outcomes_verified','restricted_annexures_accessed','source_bytes_saved','visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');failed='https://parliament.nt.gov.au/committees/list/public-accounts-committee/Darwin-Ship-Lift-Project/Submission-No.-5-Department-of-Logistics-and-Infrastructure-27-June-2025_Redacted.pdf';failures=sl['failed_source_requests'];need(len(sl['queries'])==9 and sl['query_calls']==4 and sl['unique_opened_primary_targets']==6 and sl['guarded_source_operations']==7 and sl['substantive_source_records_read']==5 and sl['original_contracts_or_issued_price_determinations_read']==0,'Search coverage')
 need(len(failures)==1 and failures[0]['url']==failed and failures[0]['failure_type']=='technical_content_length' and failures[0]['attempts']==1 and not failures[0]['denial'] and not failures[0]['retried'] and '11565127' in failures[0]['reason'],'One technical failure, not access denial or numerical cutoff')
 need(sl['technical_failed_request_attempts']==1,'One failed attempt')
 for k in ['new_access_denials','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_or_uncertain_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry']+[failed] and len(nxt['do_not_blindly_retry'])==81 and nxt['new_stopped_sources']==failures,'Stop inheritance')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==2 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Aliases and domain')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked_initially']==80 and pf['stops_checked_after_failure']==81 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==failures,'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==7 and {x['url'] for x in ops}==urls,'Source operations')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])
 for i,x in enumerate(ops):
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==(80 if i<5 else 81) and not(i>4 and x['url']==failed),'Guarded request')
 hv=read(R/'power-map/handover-overnight-v104.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3251 and hv['local_links_checked']==722,'H104 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H104 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'unique_requested_primary_targets':6,'source_operations_preflight_checked':7,'substantive_primary_NT_records_read':5,'original_contracts_or_issued_price_determinations_read':0,'manual_locators':8,'queries':9,'new_access_denials':0,'technical_failed_request_attempts':1,'failed_requests_repeated':0,'new_stopped_primary_targets':1,'retained_total_stopped_primary_targets':81,'retained_total_equivalent_aliases':2,'accepted_bounded_findings':9,'handover_links_rechecked':722,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'restricted_annexures_accessed':False,'pending_or_uncertain_actions':False,'limits':['Scoped inventory, not whole workspace/live database.','Five official NT records readable; one DLI PDF stopped after one technical content-length failure. No retry, alternate route or snippet substitution.','Introduced bill and passage metadata do not establish assented text or actual commencement; no issued Ship Lift tariff/access/queuing instrument inspected.','Treasury deed/loan/accounting/budget accounts are attributed, not original contracts, legal identity, cashflows or realised outcomes. Port of Darwin determination priority is separate.','Reference-only text, no source archive/hash, visual review or private contract access. Mode2 assistant acceptance, not individual user/independent review or canonical application.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
