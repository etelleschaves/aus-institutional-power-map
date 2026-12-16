"""Scoped preservation and accreditation/announcement/performance boundary checks."""
from pathlib import Path
import hashlib,json,sys,re,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'amsa-navigation-historical-framework.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3212,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_onrsr_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};need(len(ss)==len(urls)==len(sids)==3 and all(x['substantive_content_read'] for x in ss),'Three readable primary targets')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss) and next(x for x in ss if x['id']=='annual-report')['PDF_total_pages']==47,'Reference-only selected report')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aa['manual_rows'])==len(aids)==7 and aa['visual_review']==[] and aa['selected_anchor_PDF_pages']==[2,6,18],'Seven locators/selectedspreads')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and x['observation'] and not x['source_hash_bound'] and set(x['pdf_pages'])<=set(aa['selected_anchor_PDF_pages']),'Locator limits')
 fs=read(D/'findings.json');ids=['OR'+str(i) for i in range(1,9)];need(fs['research_only'] and fs['original_agenda_section']=='3' and fs['cross_reference_agenda_sections']==['4','11','25'] and [x['id'] for x in fs['rows']]==ids,'Findings scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 verify(fs['agenda_ref']);verify(fs['predecessor_preservation_ref']);need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No originalinstrument/identity/outcome inference')
 t=fs['case_fields'];need(t['operator_as_reported']=='Metro Trains Sydney' and t['accredited_capacities_as_reported']==['rail infrastructure manager','rolling stock operator'] and t['line_section']=='Chatswood through Sydney CBD to Sydenham','Distinct roles/scope')
 need(t['statement_release_month']=='2024-08' and t['statement_last_updated']=='2024-10-25' and t['government_announcement_date']=='2024-08-16' and t['planned_opening_date']==t['retrospectively_reported_opening_date']=='2024-08-19' and t['report_period']=='2024-2025','Temporal provenance')
 need(t['distance_km_in_report']==16 and t['distance_km_in_release']==15.5 and not any(t[k] for k in ['distance_measurement_basis_verified','exact_accreditation_grant_or_effective_date_verified','original_certificate_or_variation_read','operator_corporate_identity_admitted']),'Sourcefigures/date/instrument limits')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority/holds')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_stops_preserved','regulator_agency_project_and_operator_capacities_separated','prospective_assessment_approval_announcement_and_reportedopening_separated','month_update_and_exactgrant_dates_not_collapsed','scope_futurestages_and_source_distance_qualifications_preserved','assessment_assurance_separated_from_causal_safety_outcome'];negative=['original_law_delegation_certificate_or_safetycase_verified','independent_operational_metrics_payment_or_outcomes_verified','restricted_annexures_accessed','source_bytes_saved','visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==5 and sl['query_calls']==3 and sl['unique_opened_primary_targets']==3 and sl['guarded_source_operations']==4 and sl['substantive_source_records_read']==3 and sl['original_accreditation_instruments_read']==0 and sl['failed_source_requests']==[],'Coverage')
 for k in ['technical_failed_request_attempts','new_access_denials','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_or_uncertain_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry'] and len(nxt['do_not_blindly_retry'])==80 and nxt['new_stopped_sources']==[],'Stop inheritance')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==2 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Aliases/domain')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==80 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==[],'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==4 and {x['url'] for x in ops}==urls and sum(x['url']==next(y['url'] for y in ss if y['id']=='annual-report') for x in ops)==2,'Sourceoperations')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])
 for x in ops:
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==80,'Guarded request')
 hv=read(R/'power-map/handover-overnight-v101.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3209 and hv['local_links_checked']==698,'H101 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H101 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'unique_requested_primary_targets':3,'source_operations_preflight_checked':4,'substantive_source_records_read':3,'original_accreditation_instruments_read':0,'manual_locators':7,'queries':5,'new_access_denials':0,'technical_failed_request_attempts':0,'failed_requests_repeated':0,'new_stopped_primary_targets':0,'retained_total_stopped_primary_targets':80,'retained_total_equivalent_aliases':2,'accepted_bounded_findings':8,'handover_links_rechecked':698,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'restricted_annexures_accessed':False,'pending_or_uncertain_actions':False,'limits':['Scoped inventory, not whole workspace/live database.','Three primaryagency/governmentrecords, not originalcertificate/variation/conditions, exactgrantdate, historicalRSNL/delegation or safetycase.','Month/update/prospectiveannouncement and retrospectivereport not collapsed; 16/15.5km sourcefigures not independentlyreconciled.','Accreditationassurance and reportedopening not zero-risk, causalbenefit/politicalinfluence or independentoperational/financialperformance audit.','Reference-only selectedHTML/PDFspreads, no bytes/archive/download/extraction/visualreview. Mode2assistant acceptance, not user/independentreview or canonicalapplication.'],'packet_files':outputs}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
