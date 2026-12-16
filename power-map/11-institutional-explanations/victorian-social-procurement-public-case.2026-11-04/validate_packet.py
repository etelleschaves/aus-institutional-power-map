"""Scoped independent Victorian procurement reported case checks; no network calls or excluded-artifact access."""
from pathlib import Path
import hashlib,json,re,sys,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'social-traders-victorian-procurement-recognition.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3744,'Scoped inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_apco_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};need(len(urls)==len(ss)==2 and sids=={'case','period-guidance'},'Two official sections,not independentcorroboration')
 need(all(x['substantive_content_read'] and not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Publictext,no archiveclaim')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==6 and aa['visual_review']==[],'Six case/guidance locators, no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and not x['source_hash_bound'],'Locator integrity')
 fs=read(D/'findings.json');ids=['VC'+str(i) for i in range(1,7)];need(fs['research_only'] and fs['original_agenda_section']=='13' and [x['id'] for x in fs['rows']]==ids,'Finding scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 for k in ['agenda_ref','predecessor_preservation_ref']:verify(fs[k])
 need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No individual exercise/implementation or policy upgrade')
 t=fs['source_fields'];need(t['report_financial_year']=='2021-22' and t['both_pages_updated']=='2023-10-06' and t['reported_project_label']=='New Schools 2023 Bundle A' and t['reported_project_sites']==5,'Case/report/update periods distinct')
 need(t['reported_spend_AUD_approximate']==7500 and t['reported_spend_qualifier']=='nearly' and t['reported_employment_hours']==130,'Attributedapproximatefigures,not cash/wages')
 need(t['reported_organisation_transition_numerator']==15 and t['reported_organisation_transition_denominator']==16 and t['reported_organisation_transition_percent_rounded']==94 and t['reported_additional_employees']==18 and t['reported_additional_full_time']==4 and t['reported_additional_casual']==6,'Organisationcohort and incompletebreakdownretained')
 need(t['period_guidance_certification_OR_Map_alternative'] and not t['individual_Fruit2Work_certification_proved'] and not t['actual_payment_or_project_causal_outcomes_verified'],'No retroactive/currentindividualstageupgrade')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_restrictions_and_BEEC_uncertainty_preserved','reported_head_subcontract_roles_not_direct_award_inferred','report_year_project_label_and_cohorts_separated','period_Map_alternative_not_current_rule_retroapplied','attestation_and_guidance_not_independent_compliance_audit','personal_story_and_sensitive_identity_details_not_used'];negative=['individual_certificate_or_exact_legal_parties_verified','signed_contract_selection_or_service_acceptance_verified','actual_cash_wages_timesheets_or_causal_outcomes_verified','private_system_or_record_accessed','source_bytes_saved','visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Processfields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==9 and sl['query_calls']==4 and sl['unique_primary_targets']==2 and sl['readable_primary_publications']==2 and sl['guarded_source_operations']==2 and sl['failed_source_requests']==[],'Boundedquery/publicationcoverage')
 for k in ['new_access_denials','technical_failed_request_attempts','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages_requested']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_current_task_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 need(sl['inherited_BEEC_download_outcome_uncertain'],'Priortransferuncertaintyretained')
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry'] and len(nxt['do_not_blindly_retry'])==104 and nxt['new_stopped_sources']==[] and nxt['new_stop_details']==[],'All prior stops unchanged, no new stop')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==4 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Aliases/domain preserved')
 need(nxt['source_specific_blocker'] is None and nxt['certificate_download_outcome_uncertain'],'No new source blocker, inherited transfer uncertainty retained')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==104 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==[],'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==2 and {x['url'] for x in ops}==urls,'Two once-only officialsectionopens')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])|{x['url'] for x in pf['additional_current_task_restrictions']}|{pf['related_copy_restriction']['url']}
 for i,x in enumerate(ops):
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==104 and x['aliases_at_preflight']==4 and x['additional_restrictions_checked']==2 and x['outcome'],'Guarded source operation')
 need(pf['additional_current_task_restrictions']==on['additional_current_task_restrictions']==nxt['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route']==nxt['related_unrequested_policy_copy_route'],'Extra/copy restrictions preserved')
 need(nxt['unavailable_visual_requests']==on['unavailable_visual_requests']==pf['unavailable_visual_requests_preserved'],'Inherited rendering limits unchanged')
 hv=read(R/'power-map/handover-overnight-v139.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3741 and hv['local_links_checked']==1002 and hv['inherited_BEEC_download_outcome_uncertain'],'H139 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H139 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'source_identities':2,'readable_primary_publications':2,'source_operations_preflight_checked':2,'manual_locators':6,'queries':9,'query_calls':4,'new_access_denials':0,'technical_failed_request_attempts':0,'visual_pages_requested':0,'visual_pages_inspected':0,'failed_requests_repeated':0,'new_stopped_primary_targets':0,'retained_total_stopped_primary_targets':104,'retained_total_equivalent_aliases':4,'accepted_bounded_findings':6,'handover_links_rechecked':1002,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'related_copy_recovery_exclusion_preserved':True,'inherited_unavailable_visual_requests_preserved':True,'two_sections_not_independent_corroboration':True,'individual_certification_exact_legal_identity_or_selection_verified':False,'signed_contract_or_service_acceptance_verified':False,'cash_wages_timesheets_or_causal_outcomes_verified':False,'organisation_transition_cohort_attributed_to_subcontract':False,'personal_story_or_sensitive_identity_details_used':False,'private_system_or_record_accessed':False,'inherited_BEEC_download_outcome_uncertain':True,'pending_current_task_actions':False,'limits':['Two sections ofoneofficial2021-22annualreport,updated6October2023,not independentcorroboration,originalcontracts/certificates/ledgersorfullreport/visualaudit.','ReportedVSBA/Hutchinson/Fruit2Workchain andapproximate2021-22spend/hours distinct fromproject2023label;organisationtransition/workforcefiguresnot attributed exclusively tosubcontract,breakdownincomplete.','PeriodMapalternative andlaterrecognitionchanges keptseparate. Actualcertificate/legalparties/selection,signedterms/acceptance,settlement/wages/timesheets/compliance/causality unverified. Personalstory/sensitivedetailsnotused.','No newfailure/stop,retry/stoppedoperatorPDFrecovery,privateportal/records,sourcebytes/archive/visualreview,contact/request/payment/upload/publication or externalaction. All inheritedholds/restrictions/gaps andBEECtransferuncertaintyretained.','Scoped inventory/links,not wholeworkspace/livedatabaseorindependentlegal/financialassurance. Assistantmode2researchacceptance,notuser/independentreview,policyadoption,canonicalapplicationorholdrelease.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
