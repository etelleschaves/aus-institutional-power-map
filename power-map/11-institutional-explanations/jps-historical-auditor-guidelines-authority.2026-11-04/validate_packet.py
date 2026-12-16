"""Scoped JPS historical auditor Guidelines and authority access check checks; no network calls or excluded-artifact access."""
from pathlib import Path
import hashlib,json,re,sys,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'jasanz-ndis-auditor-accreditation-approval-jps.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3688,'Scoped inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_apco_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json');sr=ss['sources'];us=['https://www.legislation.gov.au/F2025C01100','https://www.legislation.gov.au/C2013A00020/versions'];urls=set(us);need(len(sr)==2 and [x['url'] for x in sr]==us,'Two exact attempted targets')
 need(all(not x['substantive_content_read'] and x['observed_HTTP_status'] is None and not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in sr),'No original legal content/HTTP/archival claim');verify(ss['prior_public_guidance_and_JPS_ref'])
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(aids=={'failed-guidelines','failed-act-versions','inherited-JPS'} and len(aa['manual_rows'])==3 and aa['visual_review']==[],'Three access/inherited locators');verify(aa['manual_rows'][2]['source_ref'])
 fs=read(D/'findings.json');ids=['JL'+str(i) for i in range(1,5)];need(fs['research_only'] and fs['original_agenda_section']=='13' and fs['target_historical_date']=='2025-10-21' and [x['id'] for x in fs['rows']]==ids,'Four process findings, target date')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified process finding')
 for k in ['agenda_ref','predecessor_preservation_ref']:verify(fs[k])
 need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No historical-law/actual-exercise upgrade')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','search_snippets_not_accepted_as_historical_law','historical_version_and_authority_gap_preserved','inherited_restrictions_and_BEEC_uncertainty_preserved'];negative=['historical_legal_metadata_or_text_read','observed_HTTP_denial','failed_source_recovery_or_retry','private_portal_participant_or_provider_record_access','source_bytes_saved','visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==6 and sl['query_calls']==3 and sl['last_two_queries_no_results'] and sl['unique_primary_targets']==2 and sl['readable_primary_publications']==0 and sl['guarded_source_operations']==2,'Exact bounded coverage')
 failures=sl['failed_source_requests'];need(sl['technical_failed_request_attempts']==2 and len(failures)==2 and [x['url'] for x in failures]==us,'Two exact observed failures')
 for f in failures:need(f['status']=='tool_not_accessible_internal_error' and f['observed_HTTP_status'] is None and f['attempts']==1 and not f['substantive_content_read'] and not f['retry_or_alternate_route_used'],'No HTTP/body/recovery invention')
 for k in ['new_access_denials','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages_requested']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_current_task_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 need(sl['inherited_BEEC_download_outcome_uncertain'],'Prior transfer uncertainty')
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry']+us and len(nxt['do_not_blindly_retry'])==103 and nxt['new_stopped_sources']==us and nxt['new_stop_details']==failures and nxt['source_specific_blocker']['targets']==failures,'Retained101 stops plus two exact failed targets')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==4 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[] and nxt['certificate_download_outcome_uncertain'],'Aliases/domain/transfer preserved')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==101 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==failures,'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==2 and [x['url'] for x in ops]==us,'Two guarded requests')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])|{x['url'] for x in pf['additional_current_task_restrictions']}|{pf['related_copy_restriction']['url']}
 for x in ops:
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==101 and x['aliases_at_preflight']==4 and x['additional_restrictions_checked']==2 and x['outcome'],'Guarded source operation')
 need(pf['additional_current_task_restrictions']==on['additional_current_task_restrictions']==nxt['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route']==nxt['related_unrequested_policy_copy_route'],'Extra/copy restriction')
 need(nxt['unavailable_visual_requests']==on['unavailable_visual_requests']==pf['unavailable_visual_requests_preserved'],'Rendering limits unchanged')
 hv=read(R/'power-map/handover-overnight-v135.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3685 and hv['local_links_checked']==970 and hv['inherited_BEEC_download_outcome_uncertain'],'H135 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H135 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'source_identities':2,'readable_primary_publications':0,'source_operations_preflight_checked':2,'manual_locators':3,'queries':6,'query_calls':3,'new_access_denials':0,'technical_failed_request_attempts':2,'failed_requests_repeated':0,'new_stopped_primary_targets':2,'retained_total_stopped_primary_targets':103,'retained_total_equivalent_aliases':4,'accepted_bounded_process_findings':4,'substantive_historical_legal_findings':0,'handover_links_rechecked':970,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'related_copy_recovery_exclusion_preserved':True,'inherited_unavailable_visual_requests_preserved':True,'historical_legal_metadata_or_text_read':False,'historical_Guidelines_Act_authority_or_delegation_verified':False,'actual_JPS_conditions_current_status_or_compliance_verified':False,'inherited_BEEC_download_outcome_uncertain':True,'pending_current_task_actions':False,'limits':['Two metadata/version-history routes failed once each with tool-not-accessible errors, no observed HTTP status or content.','No historically applicable Guidelines/Act edition, authority/delegation or original case instrument established for21October2025. Current-index/later/older search snippets not accepted historical law.','Predecessor roles and JPS account remain attributed, not current status, actual conditions/compliance or outcomes. No retry/recovery, private files, source bytes/archive/visual review or external action.','Scoped inventory/links, not whole workspace/live database or independent legal/clinical assurance. Assistant mode2 process acceptance, not individual user/independent review, canonical application or hold release. All inherited gaps/restrictions and BEEC transfer uncertainty retained.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
