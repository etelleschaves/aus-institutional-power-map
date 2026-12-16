"""Scoped integrity and legal-stage/payment boundary checks, not full legal or financial assurance."""
from pathlib import Path
import hashlib,json,sys,re,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'becs-subsequent-report-search.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3128,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_esafety_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];sids={x['id'] for x in ss};urls={x['url'] for x in ss};need(len(ss)==len(sids)==len(urls)==6 and sum(x['substantive_content_read'] for x in ss)==5,'Six targets/five records')
 for x in ss:need(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'],'Reference-only sources')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aa['manual_rows'])==len(aids)==10 and aa['visual_review']==[],'Ten selected locators')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and x['observation'] and x['pdf_pages']==[] and not x['source_hash_bound'],'HTML/order/error anchor')
 fs=read(D/'findings.json');ids=['ES'+str(i) for i in range(1,10)];need(fs['research_only'] and fs['original_agenda_section']=='3' and fs['cross_reference_agenda_sections']==['16','25'] and [x['id'] for x in fs['rows']]==ids,'Agenda/findings')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified evidence')
 verify(fs['agenda_ref']);verify(fs['predecessor_preservation_ref']);need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No application/complete-law/payment/outcome inference')
 t=fs['dates_and_amounts'];need(t['notice_given']=='2023-02-22' and t['notice_report_period_start']=='2022-01-24' and t['notice_report_period_end']=='2023-01-31' and t['notice_response_deadline']==t['declared_contravention_start']=='2023-03-29' and t['merger_date_in_Court_record']=='2023-03-15' and t['declared_contravention_end']==t['supplementary_response']=='2023-05-05','Separate notice/report/merger/contravention dates')
 need(t['reported_infringement_notice_month']=='2023-09' and t['reported_infringement_AUD']==610500 and t['agency_nonpayment_report_date']=='2023-12-21' and t['reported_appeal_dismissal']=='2025-07-31' and t['judgment_and_order_date']=='2026-05-21','Agency and Court stages')
 need(t['penalty_AUD']==650000 and t['cost_contribution_AUD']==100000 and t['nominal_ordered_total_AUD']==t['penalty_AUD']+t['cost_contribution_AUD']==750000 and t['reported_infringement_AUD'] not in [t['penalty_AUD'],t['cost_contribution_AUD'],t['nominal_ordered_total_AUD']],'Distinct money categories and nominal sum')
 need(t['penalty_payee']=='Commonwealth of Australia' and t['cost_payee']=='applicant eSafety Commissioner' and t['order_payment_days_from_making']==45 and t['nominal_total_not_single_payment_or_receipt'] and not t['absolute_calendar_deadline_computed'] and not t['actual_payment_default_entry_or_general_compliance_verified'],'Payees/deadline/receipt limits')
 need(fs['case_map']=={'judicial_review':'VID956/2023','appeal':'VID1186/2024','civil_penalty':'VID1092/2023','Court_citation_read':'[2026] FCA 629','Court_citation_unavailable':'[2025] FCAFC 99'},'Distinct cases/citations')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No canonical application/individual review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_stops_preserved','notice_allegation_and_Court_declaration_separated','merger_obligation_not_name_based_identity_merge','consent_proposal_not_automatic_judicial_order','ordered_amounts_payees_and_receipts_separated','restricted_annexures_not_accessed','failed_appeal_source_stopped'];negative=['historical_law_full_current_procedure_verified','actual_payment_default_or_platform_outcomes_verified','source_bytes_saved','visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==3 and sl['query_calls']==2 and sl['unique_opened_primary_targets']==6 and sl['substantive_source_records_read']==5 and sl['original_Court_judgments_read']==1 and sl['agency_records_read']==4 and sl['guarded_source_operations']==7,'Source coverage')
 fails=sl['failed_source_requests'];need(len(fails)==1 and fails[0]['attempts']==sl['technical_failed_request_attempts']==1 and fails[0]['url']==next(x['url'] for x in ss if x['id']=='appeal-target') and fails[0]['outcome']=='technical_unavailable_stopped_without_retry','One original appeal stop')
 for k in ['new_access_denials','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_or_uncertain_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 nxt=read(D/'next-step.json');oldnext=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'],'Next boundary')
 need(nxt['do_not_blindly_retry']==oldnext['do_not_blindly_retry']+[fails[0]['url']] and len(nxt['do_not_blindly_retry'])==74 and nxt['new_stopped_sources']==fails and nxt['inherited_stops_preserved'],'Stop inheritance')
 need(nxt['stopped_url_aliases']==oldnext['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==2 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==oldnext['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Aliases/domain')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==73 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in oldnext['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==[fails[0]['url']],'Preflight input')
 ops=pf['source_operations'];need(len(ops)==7 and {x['url'] for x in ops}==urls and sum(x['url']==fails[0]['url'] for x in ops)==1,'All explicit targets/no failed retry')
 stopped=set(oldnext['do_not_blindly_retry'])|set(pf['aliases_checked'])
 for x in ops:
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']),'Guarded source')
 hv=read(R/'power-map/handover-overnight-v95.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3125 and hv['local_links_checked']==650,'H95 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H95 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'unique_requested_primary_targets':6,'source_operations_preflight_checked':7,'substantive_source_records_read':5,'original_Court_judgments_read':1,'manual_locators':10,'queries':3,'new_access_denials':0,'technical_failed_request_attempts':1,'failed_requests_repeated':0,'new_stopped_primary_targets':1,'retained_total_stopped_primary_targets':74,'retained_total_equivalent_aliases':2,'accepted_bounded_findings':9,'handover_links_rechecked':650,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'restricted_annexures_accessed':False,'pending_or_uncertain_actions':False,'limits':['Scoped inventory, not whole workspace/live database.','One2026Courtdecision/fouragencyrecords, not independenthistorical-legislation/originalnotice/delegation/fullcurrentprocedure or receipt audit.','Specificcivilreportingdeclaration/consentorders, not all earlier allegations, criminalconviction, banksettlement or platformoutcomes.','Original2025appeal stopped once; laterCourtbackground/agencyaccount not full appellate-reasons review. ConfidentialC/D/privatefiles/Wordattachments untouched.','Reference-only HTML, no bytes/hash/archive/download/extraction/visual/sealedreview. Mode2assistant acceptance, not user/independent review.'],'packet_files':outputs}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
