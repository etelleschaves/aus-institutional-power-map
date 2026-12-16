"""Scoped JASANZ NDIS auditor approval and JPS reported actions checks; no network calls or excluded-artifact access."""
from pathlib import Path
import hashlib,json,re,sys,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'pathology-fee-repeal-original-text-access-check.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3674,'Scoped inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_apco_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};need(len(urls)==len(ss)==4 and sids=={'JASANZ','AQA-info','audit-process','JPS'},'Four primary public pages')
 need(all(x['substantive_content_read'] and not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Public text, not archived bytes')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==8 and aa['visual_review']==[],'Eight HTML locators, no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and not x['source_hash_bound'],'Locator integrity')
 fs=read(D/'findings.json');ids=['JN'+str(i) for i in range(1,9)];need(fs['research_only'] and fs['original_agenda_section']=='13' and [x['id'] for x in fs['rows']]==ids,'Finding scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 for k in ['agenda_ref','predecessor_preservation_ref']:verify(fs[k])
 need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No individual exercise/implementation or policy upgrade')
 t=fs['source_fields'];need(t['JPS_statement_date']=='2025-10-21' and t['reported_JASANZ_suspension_effective_date']=='2025-10-13' and t['Commission_exception_contract_AND_system_linkage_before']=='2025-10-17','Distinct reported dates and conjunctive exception')
 for k in ['JPS_conditions_and_JASANZ_suspension_separate','AQA_accreditation_and_Commission_approval_separate','provider_paid_audit_description','current_served_new_AQA_application_pause_description']:need(t[k] is True,'Attributed process '+k)
 need(t['Commission_sets_audit_prices_description'] is False,'No regulator-set audit-price claim')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_restrictions_and_BEEC_uncertainty_preserved','accreditation_AQA_approval_audit_provider_registration_outcome_separated','JPS_dates_and_both_exception_conditions_preserved','reported_concerns_attributed_not_independently_adjudicated','current_guidance_not_historical_legal_text'];negative=['original_instruments_or_delegation_verified','current_JPS_status_or_conditions_performance_verified','individual_provider_payment_or_participant_outcome_verified','private_portal_participant_or_provider_record_accessed','source_bytes_saved','visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==4 and sl['query_calls']==2 and sl['unique_primary_targets']==4 and sl['readable_primary_publications']==4 and sl['guarded_source_operations']==6 and sl['failed_source_requests']==[],'Bounded query/publication coverage')
 for k in ['new_access_denials','technical_failed_request_attempts','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages_requested']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_current_task_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 need(sl['inherited_BEEC_download_outcome_uncertain'],'Prior transfer uncertainty retained')
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry'] and len(nxt['do_not_blindly_retry'])==101 and nxt['new_stopped_sources']==[] and nxt['new_stop_details']==[],'All prior stops unchanged, no new stop')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==4 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Aliases/domain preserved')
 need(nxt['source_specific_blocker'] is None and nxt['certificate_download_outcome_uncertain'],'No new source blocker, inherited transfer uncertainty retained')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==101 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==[],'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==6 and {x['url'] for x in ops}==urls,'Four opens and two readable body-text followups')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])|{x['url'] for x in pf['additional_current_task_restrictions']}|{pf['related_copy_restriction']['url']}
 for i,x in enumerate(ops):
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==101 and x['aliases_at_preflight']==4 and x['additional_restrictions_checked']==2 and x['outcome'],'Guarded source operation')
 need(pf['additional_current_task_restrictions']==on['additional_current_task_restrictions']==nxt['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route']==nxt['related_unrequested_policy_copy_route'],'Extra/copy restrictions preserved')
 need(nxt['unavailable_visual_requests']==on['unavailable_visual_requests']==pf['unavailable_visual_requests_preserved'],'Inherited rendering limits unchanged')
 hv=read(R/'power-map/handover-overnight-v134.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3671 and hv['local_links_checked']==962 and hv['inherited_BEEC_download_outcome_uncertain'],'H134 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H134 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'source_identities':4,'readable_primary_publications':4,'source_operations_preflight_checked':6,'manual_locators':8,'queries':4,'query_calls':2,'new_access_denials':0,'technical_failed_request_attempts':0,'visual_pages_requested':0,'visual_pages_inspected':0,'failed_requests_repeated':0,'new_stopped_primary_targets':0,'retained_total_stopped_primary_targets':101,'retained_total_equivalent_aliases':4,'accepted_bounded_findings':8,'handover_links_rechecked':962,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'related_copy_recovery_exclusion_preserved':True,'inherited_unavailable_visual_requests_preserved':True,'original_legal_instruments_or_delegation_verified':False,'current_JPS_status_or_conditions_performance_verified':False,'individual_provider_payment_or_participant_outcome_verified':False,'private_portal_participant_or_provider_record_accessed':False,'inherited_BEEC_download_outcome_uncertain':True,'pending_current_task_actions':False,'limits':['Four public primary HTML pages and dated Commission JPS account, not original treaty/Act/Rules/Guidelines, case decisions, service/delegation or current register status.','Accreditation, AQA approval, provider audit/report/registration and service/outcome distinct. JPS concerns attributed;13October suspension,17October conjunctive exception and21October statement not merged.','No actual JPS exception eligibility/attestations/performance or later review/stay/current status; current application-pause guidance not permanent historical law. No individual provider payment or participant outcome verified.','No new failure/stop,retry,private portal/files,source bytes/archive/visual review or external action. All inherited holds/restrictions/gaps and BEEC transfer uncertainty retained.','Scoped inventory/links, not whole workspace/live database or independent legal/clinical assurance. Assistant mode2 research acceptance, not user/independent review, canonical application, policy adoption or hold release.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
