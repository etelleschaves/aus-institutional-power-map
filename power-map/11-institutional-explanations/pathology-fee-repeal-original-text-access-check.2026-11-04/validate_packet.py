"""Scoped original pathology fee-repeal access check checks; no network calls or excluded-artifact access."""
from pathlib import Path
import hashlib,json,re,sys,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'pathology-accreditation-medicare-approval-gates.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3660,'Scoped inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_apco_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json');sr=ss['sources'];u='https://www.legislation.gov.au/C2025A00040/asmade/text';urls={u};need(len(sr)==1 and sr[0]['url']==u and not sr[0]['substantive_content_read'] and sr[0]['observed_HTTP_status'] is None and not sr[0]['source_bytes_saved'] and sr[0]['source_sha256'] is None and not sr[0]['governed_archive'],'Unread original target, no HTTP/archival claim');verify(ss['prior_guidance_ref'])
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(aids=={'attempt','inherited-conflict'} and len(aa['manual_rows'])==2 and aa['visual_review']==[],'Process anchors only');verify(aa['manual_rows'][1]['source_ref'])
 fs=read(D/'findings.json');ids=['PF'+str(i) for i in range(1,5)];need(fs['research_only'] and fs['original_agenda_section']=='13' and [x['id'] for x in fs['rows']]==ids,'Four process findings')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified process finding')
 for k in ['agenda_ref','predecessor_preservation_ref']:verify(fs[k])
 need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No original-law or outcome upgrade')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','search_snippet_not_accepted_as_original_law','original_text_unread_and_guidance_conflict_preserved','inherited_restrictions_and_BEEC_uncertainty_preserved'];negative=['original_legal_text_read','observed_HTTP_denial','failed_source_recovery_or_retry','private_portal_or_patient_record_access','source_bytes_saved','visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==4 and sl['query_calls']==2 and sl['first_two_queries_no_results'] and sl['unique_primary_targets']==1 and sl['readable_primary_publications']==0 and sl['guarded_source_operations']==1,'Exact bounded search coverage')
 need(sl['technical_failed_request_attempts']==1 and len(sl['failed_source_requests'])==1,'Single observed failure')
 failure=sl['failed_source_requests'][0];need(failure['url']==u and failure['status']=='tool_not_accessible_internal_error' and failure['observed_HTTP_status'] is None and failure['attempts']==1 and not failure['substantive_content_read'] and not failure['retry_or_alternate_route_used'],'No HTTP/body/recovery invention')
 for k in ['new_access_denials','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages_requested']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_current_task_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 need(sl['inherited_BEEC_download_outcome_uncertain'],'Prior transfer uncertainty')
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry']+[u] and len(nxt['do_not_blindly_retry'])==101 and nxt['new_stopped_sources']==[u] and nxt['new_stop_details']==[failure] and nxt['source_specific_blocker']==failure,'Retained 100 stops plus one exact failed route')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==4 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[] and nxt['certificate_download_outcome_uncertain'],'Aliases/domain/transfer preserved')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==100 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==[failure],'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==1 and ops[0]['url']==u,'One guarded request')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])|{x['url'] for x in pf['additional_current_task_restrictions']}|{pf['related_copy_restriction']['url']}
 for x in ops:
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==100 and x['aliases_at_preflight']==4 and x['additional_restrictions_checked']==2 and x['outcome'],'Guarded source operation')
 need(pf['additional_current_task_restrictions']==on['additional_current_task_restrictions']==nxt['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route']==nxt['related_unrequested_policy_copy_route'],'Extra/copy restriction')
 need(nxt['unavailable_visual_requests']==on['unavailable_visual_requests']==pf['unavailable_visual_requests_preserved'],'Rendering limits unchanged')
 hv=read(R/'power-map/handover-overnight-v133.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3657 and hv['local_links_checked']==954 and hv['inherited_BEEC_download_outcome_uncertain'],'H133 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H133 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'source_identities':1,'readable_primary_publications':0,'source_operations_preflight_checked':1,'manual_locators':2,'queries':4,'query_calls':2,'new_access_denials':0,'technical_failed_request_attempts':1,'failed_requests_repeated':0,'new_stopped_primary_targets':1,'retained_total_stopped_primary_targets':101,'retained_total_equivalent_aliases':4,'accepted_bounded_process_findings':4,'substantive_original_legal_findings':0,'handover_links_rechecked':954,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'related_copy_recovery_exclusion_preserved':True,'inherited_unavailable_visual_requests_preserved':True,'original_legal_text_read':False,'fee_conflict_or_RACGP_scope_resolved':False,'individual_approval_payment_refund_or_outcome_verified':False,'inherited_BEEC_download_outcome_uncertain':True,'pending_current_task_actions':False,'limits':['One original-text route failed with tool not-accessible error, not observed HTTP403; zero readable original legal publications.','Candidate Act title/identifier from search results only; no accepted enactment, commencement, application/refund or current-law finding. Inherited fee/inspection gaps remain.','No retry, alternative representation/copy recovery, private access, source bytes/archive/visual review or external action.','Scoped inventory/links, not whole workspace/live database or independent legal/financial/clinical assurance. Assistant mode2 process acceptance, not individual user/independent review or canonical application. All holds/restrictions/gaps and BEEC transfer uncertainty retained.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
