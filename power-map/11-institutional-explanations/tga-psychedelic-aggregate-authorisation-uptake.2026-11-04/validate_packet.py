"""Scoped preservation and TGA aggregate authorisation and uptake checks."""
from pathlib import Path
from datetime import date
import hashlib,json,sys,re,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'tga-psychedelic-scheduling-access-stages.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3408,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_nvr_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss}
 need(len(ss)==len(urls)==len(sids)==3 and sids=={'aggregate','performance','release-log'} and all(x['substantive_content_read'] and x['url'].startswith('https://www.tga.gov.au/') for x in ss),'Three public TGA records')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Reference-only sources')
 need(next(x for x in ss if x['id']=='aggregate')['pages']==5 and next(x for x in ss if x['id']=='performance')['pages']==140,'PDF sizes, not full report review')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==9 and aa['visual_review']==[],'Nine locators, no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and x['observation'] and set(x['pdf_pages'])<=set([1,2,3,4,5,18]) and not x['source_hash_bound'],'Locator scope')
 fs=read(D/'findings.json');ids=['AG'+str(i) for i in range(1,10)];need(fs['research_only'] and fs['original_agenda_section']=='3' and fs['cross_reference_agenda_sections']==['4','25'] and [x['id'] for x in fs['rows']]==ids,'Findings scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 for k in ['agenda_ref','predecessor_preservation_ref']:verify(fs[k])
 need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No upgrade to law or individual exercise')
 t=fs['source_fields'];need(t==aa['manual_transcription'],'Manual transcription and findings agreement')
 need(t['disclosure_release_date']=='2026-09-11' and t['document1_data_as_at']=='2026-08-18','Separate release and cutoff')
 periods=['2023-07/2023-12','2024-01/2024-06','2024-07/2024-12','2025-01/2025-06','2025-07/2025-12','2026-01/2026-06'];values=[[(1,1),(0,0)],[(19,18),(7,7)],[(44,34),(25,23)],[(43,34),(31,17)],[(95,77),(31,27)],[(104,92),(47,38)]]
 expected=[{'period':p,'product':prod,'total_reported':v[0],'newly_commenced_reported':v[1]} for p,pv in zip(periods,values) for prod,v in zip(['MDMA','psilocybine'],pv)];need(t['patients']==expected and len(expected)==12,'All12 patient rows')
 for x in t['patients']:need(0<=x['newly_commenced_reported']<=x['total_reported'],'New is subset, not extra people')
 grants=[{'period':p,'MDMA':v[0],'psilocybine':v[1]} for p,v in zip(periods+['2026-07-01/2026-08-18'],[(3,3),(2,2),(7,8),(9,5),(28,22),(20,24),(2,5)])];need(t['grants']==grants,'Seven grant rows, lastpartialperiod')
 need(t['active_snapshot']=={'as_at':'2026-08-18','MDMA':61,'psilocybine':61,'cross_product_unique_people_verified':False},'Product active stock and overlap')
 first=t['performance_first_year'];later=t['later_FOI_first_year_grants_derived'];need(first=={'period':['2023-07-01','2024-06-30'],'applications_authorised':12,'psychiatrists':9,'MDMA_only':3,'psilocybin_only':3,'both':3} and later=={'MDMA':5,'psilocybine':5,'product_grants_total':10} and t['first_year_discrepancy_unresolved'],'Unreconciled first-year sources')
 need(sum(first[k] for k in ['MDMA_only','psilocybin_only','both'])==first['psychiatrists'] and sum(x['MDMA'] for x in grants[:2])==later['MDMA'] and sum(x['psilocybine'] for x in grants[:2])==later['psilocybine'] and later['MDMA']+later['psilocybine']==later['product_grants_total']!=first['applications_authorised'],'Selected arithmetic only, no forced metric equivalence')
 supply=t['sponsor_report'];need(supply['period']=='2026-01/2026-06' and supply['relevant_reports_identified']==1 and not supply['total_supply_established'] and supply['rows']==[{'product':'MDMA','form':'40mg capsules','pack_size':'25 capsules','quantity_supplied':38},{'product':'MDMA','form':'100% powder for compounding','pack_size':'1g vial','quantity_supplied':1},{'product':'psilocybine','form':'100% powder for compounding','pack_size':'10g vial','quantity_supplied':1}],'Pack/vial supply, not dose calculation')
 need(t['SAS_search']=={'period':['2023-07-01','2026-08-18'],'Category_A_notifications_identified':0,'Category_B_approvals_identified':0},'Bounded SAS search')
 need(t['adverse_event_document2']=={'request_window':['2026-01-01','2026-09-02'],'MDMA_events_reported':2,'psilocybin_events_reported':0,'exact_extraction_date_separately_stated':False,'causal_incidence_or_safety_established':False},'Separate event window and no rate')
 need(aa['selected_PDF_text_pages']=={'aggregate':[1,2,3,4,5],'performance':[18]},'Selected text scope')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_stops_preserved','release_cutoff_and_reporting_periods_separated','grants_active_prescribers_patients_and_supply_separated','self_reporting_duplicates_and_late_reports_qualified','first_year_12_versus_10_conflict_preserved','events_and_exposure_denominators_not_combined','SAS_negative_search_bounded'];negative=['unique_patients_prescribers_doses_or_rates_verified','original_individual_grants_or_condition_compliance_verified','causal_safety_efficacy_or_health_outcomes_verified','private_patient_prescriber_or_health_records_accessed','browser_or_underlying_API_used','restricted_annexures_accessed','source_bytes_saved','visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==2 and sl['query_calls']==1 and sl['unique_primary_targets']==3 and sl['readable_primary_publications']==3 and sl['guarded_source_operations']==5 and sl['failed_source_requests']==[] and sl['selected_PDF_text_pages']=={'aggregate':[1,2,3,4,5],'performance':[18]} and sl['reader_commands']=={'open':3,'find':2},'Bounded aggregate coverage')
 for k in ['technical_failed_request_attempts','new_access_denials','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_or_uncertain_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry'] and len(nxt['do_not_blindly_retry'])==93 and nxt['new_stopped_sources']==[],'Stop extension')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==2 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Aliases/domain preserved')
 need(nxt['source_specific_blocker'] is None,'No new source blocker')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==93 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==[],'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==5 and len({x['url'] for x in ops})==3 and {x['url'] for x in ops}==urls,'Source operations')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])
 for x in ops:
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==93,'Guarded request')
 hv=read(R/'power-map/handover-overnight-v115.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3405 and hv['local_links_checked']==810,'H115 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H115 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'primary_publications':3,'source_operations_preflight_checked':5,'reader_commands':{'open':3,'find':2},'manual_locators':9,'queries':2,'query_calls':1,'selected_PDF_text_pages':{'aggregate':[1,2,3,4,5],'performance':[18]},'manual_patient_rows_checked':12,'manual_grant_rows_checked':7,'new_access_denials':0,'technical_failed_request_attempts':0,'failed_requests_repeated':0,'new_stopped_primary_targets':0,'retained_total_stopped_primary_targets':93,'retained_total_equivalent_aliases':2,'accepted_bounded_findings':9,'handover_links_rechecked':810,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'restricted_annexures_accessed':False,'private_patient_prescriber_or_health_records_accessed':False,'first_year_12_versus_10_difference_preserved':True,'unique_people_doses_rates_or_outcomes_verified':False,'pending_or_uncertain_actions':False,'limits':['Scoped inventory, not whole workspace/live database or independent legal/clinical assurance.','Three same-regulator public records: aggregateFOI5pages, selected performancePDFpage18of140 and release-log entry. No patient/private system access.','Manual transcription/arithmetic only, not source-byte/hash/archive, rendered-table/visual review or fullreport audit.','Release11September2026, Document1cutoff18August2026, patienthalfyearsJuly2023-June2026 and partialgrantperiod to18August differ from Document2January-2September2026 request window.','Self-reported patient counts have unremovable duplicates/reporting lag and no prescriptions/doses. Active61eachproduct may overlap; grants not unique people or active historical series.','Firstyear12applications/9psychiatrists versus later10productgrants retained without definition equivalence, correction or invented cause.','One sponsor report is not total supply. Reported2/0adverseevents not causal incidence, noharm, comparative safety or efficacy; no matched exposure denominator. SAS no-record finding bounded.','No original grants/delegation/HREC/state/import compliance, currentARTG, private clinical records or health outcomes verified. All prior gaps/holds/gates/source restrictions retained.','Mode2 assistant bounded acceptance, not individual user/independent review or canonical application.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
