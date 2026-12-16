"""Scoped preservation and ASQA provider/credential decision stages and public-record limits checks."""
from pathlib import Path
import hashlib,json,sys,re,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'wing-historical-aviation-edition-limits.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3324,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_naif_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};need(len(ss)==len(urls)==len(sids)==5 and all(x['substantive_content_read'] for x in ss),'Five readable regulator publications')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Reference-only sources')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aa['manual_rows'])==len(aids)==8 and aa['visual_review']==[],'Eight public text locators, no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and x['observation'] and all(isinstance(n,int) and n>0 for n in x['pdf_pages']) and not x['source_hash_bound'],'Locator limits')
 fs=read(D/'findings.json');ids=['AS'+str(i) for i in range(1,10)];need(fs['research_only'] and fs['original_agenda_section']=='3' and fs['cross_reference_agenda_sections']==['11','12','25'] and [x['id'] for x in fs['rows']]==ids,'Findings scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 verify(fs['agenda_ref']);verify(fs['predecessor_preservation_ref']);need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No original instrument, cash or performance inference')
 t=fs['source_fields'];need(t['provider_name_as_reported']=='Luvium Pty Ltd' and t['trading_name_as_reported']=='Australia Education & Career College' and t['RTO_code_as_reported']=='52865','Reported identity labels')
 need(t['registration_cancellation_effective_as_reported']=='2024-10-19' and t['credential_issue_period_as_reported']==['2023-01-01','2024-10-19'] and t['notice_date_as_reported']=='2024-11-06' and t['initial_notified_students_as_reported']==7360 and t['initial_response_days_after_receipt_as_reported']==7,'Registration and notice scope')
 need(t['interim_statement_date']=='2024-11-15' and t['interim_nonrespondents_lower_bound_exclusive']==6400 and t['interim_responses_lower_bound_exclusive']==780 and t['later_statement_date']=='2025-01-31' and t['later_cancellation_months_as_reported']==['2024-11','2024-12'] and t['Luvium_student_scope_in_later_report']==7360,'Interim and later dated units')
 need(t['four_provider_credentials_lower_bound_exclusive']==21000 and t['four_provider_response_approx_percent']==20 and not any(t[k] for k in ['current_page_publication_or_update_date_verified','historical_statute_actual_delegation_or_individual_decisions_verified','National_Register_or_USI_implementation_verified','review_stay_or_current_individual_effect_verified']),'Four-provider quantities not Luvium/individual outcomes')
 from datetime import date
 timeline=[t[k] for k in ['registration_cancellation_effective_as_reported','notice_date_as_reported','interim_statement_date','later_statement_date']];need(list(map(date.fromisoformat,timeline))==sorted(map(date.fromisoformat,timeline)),'Reported stage chronology')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_stops_preserved','provider_and_credential_decisions_separated','notice_interim_and_later_report_dates_separated','students_credentials_and_four_provider_totals_separated','generic_FAQ_and_dated_reports_separated','maker_dependent_review_and_actual_review_separated','publication_USI_and_downstream_outcomes_separated','temporary_browser_tab_closed'];negative=['historical_law_or_original_individual_decisions_verified','actual_reviews_stays_records_or_outcomes_verified','private_student_portal_or_records_accessed','restricted_annexures_accessed','source_bytes_saved','visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==3 and sl['query_calls']==2 and sl['unique_opened_primary_targets']==5 and sl['guarded_source_operations']==7 and sl['substantive_regulator_publications_read']==5 and sl['original_individual_decisions_or_private_records_read']==0 and sl['failed_source_requests']==[],'Search coverage')
 for k in ['technical_failed_request_attempts','new_access_denials','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages']:need(sl[k]==0,'Attempts '+k)
 bn=sl['browser_notes'];need(bn['created_tab']=='22' and bn['closed'] and bn['public_AX_only'] and bn['exact_pdf_hrefs_from_official_page'] and not any(bn[k] for k in ['private_portals_or_student_records_accessed','underlying_API_or_exports_used','UI_or_PDF_screenshots_inspected','source_files_downloaded']),'Public-link browser scope and cleanup')
 for k in ['pending_or_uncertain_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry'] and len(nxt['do_not_blindly_retry'])==87 and nxt['new_stopped_sources']==[],'Stop inheritance')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==2 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Aliases and domain')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==87 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==[],'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==7 and {x['url'] for x in ops}==urls,'Source operations')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])
 for x in ops:
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==87,'Guarded request')
 hv=read(R/'power-map/handover-overnight-v109.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3321 and hv['local_links_checked']==762,'H109 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H109 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'unique_requested_primary_targets':5,'source_operations_preflight_checked':7,'substantive_regulator_publications_read':5,'original_individual_decisions_or_private_records_read':0,'manual_locators':8,'queries':3,'new_access_denials':0,'technical_failed_request_attempts':0,'failed_requests_repeated':0,'new_stopped_primary_targets':0,'retained_total_stopped_primary_targets':87,'retained_total_equivalent_aliases':2,'accepted_bounded_findings':9,'handover_links_rechecked':762,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'restricted_annexures_accessed':False,'private_student_portal_or_records_accessed':False,'temporary_public_tab_closed':True,'pending_or_uncertain_actions':False,'limits':['Scoped inventory, not whole workspace/live database or independent legal/competence assurance.','Five ASQA publications support attributed reported stages; not independent decision-file, student-competence or performance audits.','Registration, notice, credential decision, maker-dependent review and publication/USI/return steps remain separate. Students/credentials/four-provider totals not conflated; lower bounds are not an exact partition.','Undated generic FAQs and hosting paths do not settle historical publication day or current individual legal status. Original decisions, historical law/delegation, review/stay and implementation remain unverified.','No private/student portal, student record, source archive/download, screenshot or PDF visual review. Public AX link observation only; tab22 closed.','Mode2 assistant acceptance, not individual user/independent review, canonical application or downstream outcome determination.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
