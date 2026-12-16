"""Scoped Swimming original-policy access/resolution-search and preservation checks; no network calls."""
from pathlib import Path
import hashlib,json,re,sys,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'swimming-integrity-adoption-complaint-routes.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3478,'Scoped inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_waratah_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};need(len(urls)==len(sids)==len(ss)==2,'Two primary targets')
 need(sids=={'publisher-hub','original-policy-target'} and sum(x['substantive_content_read'] for x in ss)==1,'Readable hub, unread PDF')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'No claimed archival')
 need(next(x['url'] for x in ss if x['id']=='publisher-hub')=='https://www.swimming.org.au/swimming-australia-integrity-hub','Publisher identity')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==5 and aa['visual_review']==[],'Five locators, no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and not x['source_hash_bound'],'Locator integrity')
 fs=read(D/'findings.json');ids=['SP'+str(i) for i in range(1,6)];need(fs['research_only'] and fs['original_agenda_section']=='70' and [x['id'] for x in fs['rows']]==ids,'Finding scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 for k in ['agenda_ref','predecessor_preservation_ref']:verify(fs[k])
 need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No exercise or policy upgrade')
 t=fs['source_fields'];need(t['publisher_CDDP_link_verified'] and t['failed_PDF_requests']==1 and all(t[k] is False for k in ['policy_body_read','original_Board_resolution_obtained','HTTP_access_denial_observed','failed_policy_recovery_attempted','search_only_copy_version_or_byte_equivalence_verified']),'Source failure and adoption/version boundaries')
 need(fs['rows'][0]['claim_type']=='publisher_link_provenance' and fs['rows'][1]['claim_type']=='bounded_source_access_failure' and fs['rows'][2]['claim_type']=='qualified_search_outcome','Process-only acceptance')
 verify(aa['inherited_gap_ref'])
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_stops_preserved','publisher_link_and_adoption_separated','single_failed_PDF_stopped','copy_or_alternate_recovery_not_attempted','search_limits_preserved','task_browser_tab_closed']
 negative=['policy_body_or_original_resolution_read','formal_adoption_or_policy_version_verified','absence_of_resolution_or_noncompliance_inferred','confidential_report_or_participant_material_accessed','source_bytes_saved','visual_review_completed','underlying_private_API_used','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==5 and sl['query_calls']==3 and sl['unique_primary_targets']==2 and sl['readable_primary_publications']==1 and sl['guarded_source_operations']==3,'Search coverage')
 need(len(sl['failed_source_requests'])==1 and sl['technical_failed_request_attempts']==1 and sl['new_access_denials']==0,'One technical failure without inferred denial')
 for k in ['failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_or_uncertain_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 b=sl['browser'];need(b['created_tab']=='26' and b['public_accordion_index']==64 and b['policy_link_AX_index']==147 and b['closed'] and b['empty_task_tab_inventory_verified'],'Public AX link discovery and cleanup')
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry']+nxt['new_stopped_sources'] and len(nxt['do_not_blindly_retry'])==95 and len(nxt['new_stopped_sources'])==1,'Stop extension')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==4 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Aliases/domain preserved')
 need(bool(nxt['source_specific_blocker']),'Original-policy blocker retained')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==94 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==sl['failed_source_requests'],'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==3 and len({x['url'] for x in ops})==2 and {x['url'] for x in ops}==urls,'Three guarded operations')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])
 for i,x in enumerate(ops):
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==94 and x['aliases_at_preflight']==4 and x['outcome'],'Guarded request')
 need(ops[-1]['url']==sl['failed_source_requests'][0]['url']==nxt['new_stopped_sources'][0] and 'technical_reader_unavailable' in ops[-1]['outcome'],'Failed target stopped once')
 copy=sl['related_unrequested_policy_copy_route'];need(copy==nxt['related_unrequested_policy_copy_route'] and copy['url'] not in urls and copy['status']=='search_only_not_opened_not_a_permitted_failed_policy_recovery','Copy not requested/equated')
 need(nxt['additional_current_task_restrictions'][:-1]==on['additional_current_task_restrictions'] and nxt['additional_current_task_restrictions'][-1]['url']==copy['url'],'Related recovery restriction preserved')
 hv=read(R/'power-map/handover-overnight-v120.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3475 and hv['local_links_checked']==850,'H120 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H120 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'primary_publications':1,'unique_primary_targets':2,'source_operations_preflight_checked':3,'manual_locators':5,'queries':5,'query_calls':3,'new_access_denials':0,'technical_failed_request_attempts':1,'failed_requests_repeated':0,'new_stopped_primary_targets':1,'retained_total_stopped_primary_targets':95,'retained_total_equivalent_aliases':4,'accepted_bounded_findings':5,'handover_links_rechecked':850,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'confidential_report_or_participant_material_accessed':False,'source_bytes_or_visual_review':False,'policy_body_or_original_resolution_read':False,'formal_adoption_version_or_enforcement_verified':False,'absence_of_resolution_or_noncompliance_inferred':False,'failed_policy_recovered_through_copy_or_other_route':False,'task_browser_tab_closed':True,'pending_or_uncertain_actions':False,'limits':['Scoped inventory, publisher-link provenance and technical/search outcome; not whole workspace/live database or independent legal/implementation assurance.','One linked PDF failure without observed HTTP/authentication status. No readable policy body, original national Board resolution or substantive policy/adoption conclusion.','Five-query search incomplete; no absence/non-adoption/noncompliance inference. Search-only related copy excluded from recovery without asserted byte/version equivalence.','No browser policy load/download, alternate path/format/host, cache/archive/copy recovery, confidential report, participant material, private portal, underlying API, contact/upload or external action.','Assistant mode2 bounded process acceptance, not individual user/independent review, policy adoption, canonical application or hold release. All prior substantive gaps remain.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
