"""Scoped UDI original-law/phasing partial check checks; no network calls or excluded-artifact access."""
from pathlib import Path
import hashlib,json,re,sys,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'gs1-udi-issuer-data-artg-role-boundaries.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3772,'Scoped inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_apco_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};u='https://www.legislation.gov.au/F2025L00414/asmade/text';need(len(urls)==len(ss)==3 and sids=={'original-amendment','TGA-phasing','TGA-July-news'},'Three exact sources')
 need(sum(x['substantive_content_read'] for x in ss)==2 and all(x['substantive_content_read']==(x['id']!='original-amendment') for x in ss) and ss[0]['url']==u and ss[0]['observed_HTTP_status'] is None,'Unreadoriginal/noHTTPstatus and two guidancebodies')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Noarchiveclaim')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==6 and aa['visual_review']==[],'Six guidance/failurelocators, no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and not x['source_hash_bound'],'Locator integrity')
 fs=read(D/'findings.json');ids=['UL'+str(i) for i in range(1,7)];need(fs['research_only'] and fs['original_agenda_section']=='13' and [x['id'] for x in fs['rows']]==ids,'Finding scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 for k in ['agenda_ref','predecessor_preservation_ref']:verify(fs[k])
 need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No individual exercise/implementation or policy upgrade')
 t=fs['source_fields'];need(t['candidate_original_identifier']=='F2025L00414' and not t['original_body_read'] and t['original_request_HTTP_status'] is None,'Originaltextgap not statutoryupgrade')
 need(t['TGA_phase_page_updated']=='2026-06-22' and t['TGA_first_phase_news_published']=='2026-07-01','Guidance/newsdates')
 expected=[{'date':'2026-07-01','groups':['Class III','Class IIb']},{'date':'2027-07-01','groups':['Class IIa']},{'date':'2028-07-01','groups':['Class Is','Class 3 IVD','Class 4 IVD']},{'date':'2029-07-01','groups':['Class 1 IVD','Class 2 IVD']}];need(t['attributed_high_level_phase_starts']==expected and t['headline_schedule_only_not_individual_deadline'] and t['preparation_voluntary_and_mandatory_stages_separate'],'Attributedheadlinephases,notindividualdeadline')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_restrictions_and_BEEC_uncertainty_preserved','original_law_and_current_guidance_not_conflated','headline_class_phases_not_universal_individual_deadlines','preparation_voluntary_mandatory_and_actual_compliance_separated','issuer_identifier_ARTG_database_state_limits_retained'];negative=['original_legal_body_or_complete_framework_verified','detailed_transition_exemption_marking_submission_or_CtS_rules_verified','individual_authorisation_compliance_or_clinical_outcomes_verified','private_database_patient_or_portal_record_accessed','source_bytes_saved','visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Processfields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==2 and sl['query_calls']==1 and sl['unique_primary_targets']==3 and sl['readable_primary_publications']==2 and sl['guarded_source_operations']==3,'Boundedcoverage')
 failures=sl['failed_source_requests'];need(sl['technical_failed_request_attempts']==1 and len(failures)==1,'Oneactualfailure');failure=failures[0];need(failure['url']==u and failure['observed_HTTP_status'] is None and failure['status']=='tool_not_accessible_internal_error' and failure['attempts']==1 and not failure['substantive_content_read'] and not failure['retry_or_alternate_route_used'],'Exacttoolerror,nobody/HTTP/recoveryinvention')
 for k in ['new_access_denials','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages_requested']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_current_task_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 need(sl['inherited_BEEC_download_outcome_uncertain'],'Priortransferuncertaintyretained')
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Nextboundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry']+[u] and len(nxt['do_not_blindly_retry'])==105 and nxt['new_stopped_sources']==[u] and nxt['new_stop_details']==[failure] and nxt['source_specific_blocker']==failure,'104inheritedstops plus exactfailedtarget')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==4 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[] and nxt['certificate_download_outcome_uncertain'],'Aliases/domain/transferpreserved')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==104 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==[failure],'Preflightinputs')
 ops=pf['source_operations'];need(len(ops)==3 and {x['url'] for x in ops}==urls,'Threeguardedonce-onlyrequests')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])|{x['url'] for x in pf['additional_current_task_restrictions']}|{pf['related_copy_restriction']['url']}
 for x in ops:
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==104 and x['aliases_at_preflight']==4 and x['additional_restrictions_checked']==2 and x['outcome'],'Guardedsourceoperation')
 need(pf['additional_current_task_restrictions']==on['additional_current_task_restrictions']==nxt['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route']==nxt['related_unrequested_policy_copy_route'],'Extra/copyrestriction')
 need(nxt['unavailable_visual_requests']==on['unavailable_visual_requests']==pf['unavailable_visual_requests_preserved'],'Renderinglimitsunchanged')
 hv=read(R/'power-map/handover-overnight-v141.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3769 and hv['local_links_checked']==1018 and hv['inherited_BEEC_download_outcome_uncertain'],'H141 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H141 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'source_identities':3,'readable_primary_publications':2,'source_operations_preflight_checked':3,'manual_locators':6,'queries':2,'query_calls':1,'new_access_denials':0,'technical_failed_request_attempts':1,'observed_new_failure_HTTP_status':None,'visual_pages_requested':0,'visual_pages_inspected':0,'failed_requests_repeated':0,'new_stopped_primary_targets':1,'retained_total_stopped_primary_targets':105,'retained_total_equivalent_aliases':4,'accepted_bounded_findings':6,'substantive_original_legal_findings':0,'handover_links_rechecked':1018,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'related_copy_recovery_exclusion_preserved':True,'inherited_unavailable_visual_requests_preserved':True,'original_legal_body_or_complete_framework_verified':False,'attributed_high_level_phase_guidance_read':True,'detailed_transition_exemption_marking_submission_or_CtS_rules_verified':False,'individual_authorisation_compliance_or_clinical_outcomes_verified':False,'private_database_patient_or_portal_record_accessed':False,'inherited_BEEC_download_outcome_uncertain':True,'pending_current_task_actions':False,'limits':['Original as-made text failed once: tool-not-accessible error, no HTTP status/body. No recovery, snippet replacement or substantive original-law finding.', 'Two TGA guidance pages read. Headline 2026–2029 class dates are not individual deadlines; full historical/current law and detailed obligations remain unchecked.', 'Preparation, voluntary and mandatory stages, identifiers, ARTG/database states and actual compliance/outcomes remain distinct. No individual case, measured clinical benefit or transaction verified.', 'No retry, recovery, private record access, source bytes, archive, visual review or external action. Inherited holds, restrictions, gaps and BEEC transfer uncertainty retained.', 'Scoped inventory/links, not whole-workspace/live-database or independent legal/clinical assurance. Assistant mode 2 research acceptance, not user/independent review, policy adoption, canonical application or hold release.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
