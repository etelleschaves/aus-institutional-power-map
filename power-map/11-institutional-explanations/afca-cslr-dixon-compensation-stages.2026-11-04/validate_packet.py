"""Scoped preservation and AFCA/CSLR compensation-stage checks."""
from pathlib import Path
from datetime import date
import hashlib,json,sys,re,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'luvium-historical-nvr-edition-access-limits.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3366,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_nvr_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};failed=[x['url'] for x in ss[:2]]
 need(len(ss)==len(urls)==len(sids)==7 and sum(x['substantive_content_read'] for x in ss)==5,'Seven targets, five readable publications')
 need(all(not x['substantive_content_read'] and x['status']=='http_403_denial' for x in ss[:2]) and all(x['substantive_content_read'] and x['status']=='readable_HTML' and x['url'].startswith('https://cslr.org.au/') for x in ss[2:]),'Two denied AFCA targets, five operator statements')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Reference-only sources')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==8 and aa['visual_review']==[],'Eight locators, no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and x['observation'] and x['pdf_pages']==[] and not x['source_hash_bound'],'Locator scope')
 fs=read(D/'findings.json');ids=['DC'+str(i) for i in range(1,10)];need(fs['research_only'] and fs['original_agenda_section']=='3' and fs['cross_reference_agenda_sections']==['11','25'] and [x['id'] for x in fs['rows']]==ids,'Findings scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 for k in ['agenda_ref','predecessor_preservation_ref']:verify(fs[k])
 need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No upgrade to law or individual exercise')
 t=fs['source_fields'];need(t['payment_as_at']=='2026-09-30' and t['dixon']=={'claims_paid':1461,'compensation_paid':198982855,'FY2024_FY2026':169415299,'FY2027':29567557,'stated_minus_component_sum':-1} and t['all_firms']=={'claims_paid':1861,'compensation_paid':237986156,'FY2024_FY2026':206981289,'FY2027':31004866,'stated_minus_component_sum':1},'Payment field transcription')
 for k in ['dixon','all_firms']:
  x=t[k];need(x['compensation_paid']-x['FY2024_FY2026']-x['FY2027']==x['stated_minus_component_sum'],'Retained dollar discrepancy '+k)
 need(t['scheme_guidance_cap']==150000 and t['offer_acceptance_days_as_guided']==90 and t['estimates_publication_date']=='2024-03-18' and t['first_levy_estimate']==4800000 and t['first_levy_coverage']==['2024-04-02','2024-06-30'] and t['second_levy_estimate']==24100000 and t['second_levy_coverage']==['2024-07-01','2025-06-30'] and t['separate_pre_CSLR_estimate']==241000000 and t['pre_CSLR_funder_groups_as_reported']==10,'Guidance and estimate fields, not cash')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_stops_preserved','determination_eligibility_offer_and_reported_payment_separated','estimates_and_actual_payments_separated','operator_reports_and_independent_settlement_separated','selected_arithmetic_conflicts_preserved','denied_sources_stopped_without_recovery','private_and_individual_outcome_gaps_preserved'];negative=['original_AFCA_records_or_historical_law_verified','actual_delegation_review_stay_or_recovery_verified','private_claimant_or_bank_records_accessed','browser_or_underlying_API_used','restricted_annexures_accessed','source_bytes_saved','visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==6 and sl['query_calls']==3 and sl['unique_primary_targets']==7 and sl['readable_primary_records']==5 and sl['guarded_source_operations']==7 and len(sl['failed_source_requests'])==2 and [x['url'] for x in sl['failed_source_requests']]==failed and sl['new_access_denials']==2,'Bounded search and two denials')
 for k in ['technical_failed_request_attempts','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_or_uncertain_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry']+failed and len(nxt['do_not_blindly_retry'])==90 and nxt['new_stopped_sources']==failed,'Stop extension')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==2 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Aliases/domain preserved')
 b=nxt['source_specific_blocker'];need(b['targets']==failed and b['status']=='http_403_denials_stopped' and b['attempts_each']==1 and not b['retry_or_alternate_recovery'],'Exact stopped targets')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==88 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==sl['failed_source_requests'],'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==len({x['url'] for x in ops})==7 and {x['url'] for x in ops}==urls,'Source operations')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])
 for i,x in enumerate(ops):
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==(88 if i<3 else 90),'Guarded request')
 hv=read(R/'power-map/handover-overnight-v112.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3363 and hv['local_links_checked']==786,'H112 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H112 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'primary_targets':7,'readable_primary_operator_publications':5,'source_operations_preflight_checked':7,'manual_locators':8,'queries':6,'query_calls':3,'new_access_denials':2,'technical_failed_request_attempts':0,'failed_requests_repeated':0,'new_stopped_primary_targets':2,'retained_total_stopped_primary_targets':90,'retained_total_equivalent_aliases':2,'accepted_bounded_findings':9,'handover_links_rechecked':786,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'restricted_annexures_accessed':False,'private_claimant_or_bank_records_accessed':False,'original_AFCA_or_historical_law_verified':False,'reported_payment_independently_settled_or_unique_people_verified':False,'selected_dollar_discrepancies_retained':2,'pending_or_uncertain_actions':False,'limits':['Scoped inventory, not whole workspace/live database or independent legal/payment assurance.','Five publications from the same scheme operator, not independent corroboration or original AFCA determinations. Current guidance differs from dated18March2024 prospective funding estimates.','Operator-reported1461Dixon claims/$198982855 as at30September2026, not unique people, individual/bank settlement or full redress. Two selected one-dollar conflicts retained without cause/correction/fulltable audit.','Two AFCA403pages stopped after one request each; no retry/alternate recovery or search-snippet conclusions about expulsion/current membership/original decisions.','No historical statute/instruments/delegation, actual review/stay/recovery, private claimant/bank records, browser/API/download, source archive or visual review.','Mode2 assistant bounded acceptance, not individual user/independent review or canonical application. All prior holds/gates/source restrictions/gaps retained.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
