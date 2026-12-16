"""Scoped ASIC2026 matched-followthrough comparison checks; no network calls or excluded-artifact access."""
from pathlib import Path
import hashlib,json,re,sys,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'asic-2026-audit-matched-followthrough-comparison.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3842,'Scoped inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_apco_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};need(len(urls)==len(ss)==5,'Five exact source identities')
 need(sum(x['readable_primary_content'] for x in ss)==sum(x['substantive_content_read'] for x in ss)==2,'Two selected-text publications')
 need(sum(x['read_scope']=='HTTP403_body_unread' for x in ss)==3 and ss[1]['pdf_pages']==94,'Three unread HTTP403 sources;94page determination')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'No archive claim')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==10 and aa['visual_review']==[],'Ten selected text anchors,no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and not x['source_hash_bound'],'Locator integrity')
 fs=read(D/'findings.json');ids=['SM'+str(i) for i in range(1,9)];need(fs['research_only'] and fs['original_agenda_section']=='26;63' and [x['id'] for x in fs['rows']]==ids,'Finding scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 for k in ['agenda_ref','predecessor_preservation_ref']:verify(fs[k])
 need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No causal/implementation/legal/application upgrade')
 t=fs['source_fields'];need(t=={'decision_date':'2024-11-28','reference':'ERC0378','per_customer_consent_years':2,'proposed_duration_years':3,'reported_safeguard_start':'2025-12-01','reported_program_end':'2031-05-31','last_day_customer_protection_example_end':'2033-05-31','target_uptake_year':2030,'ECA_webpage_updated':'2025-03-28','original_ECA_submission_verified':False,'jurisdictional_flat_offer_implementation_verified':False},'Decision account and unresolved original/local law boundaries')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 pr=read(D/'process.json');need(all(pr[k] for k in ['research_only','all_source_requests_preflighted_against_stops','three_HTTP403_resources_stopped_no_recovery','source_versions_and_attribution_limits_preserved','conditional_safeguards_not_actual_compliance']),'Process boundaries')
 for k in ['canonical_application','external_action','private_customer_data_accessed','source_bytes_saved','visual_review_completed']:need(pr[k] is False,'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==4 and sl['query_calls']==2 and sl['unique_primary_targets']==5 and sl['readable_primary_publications']==sl['selected_substantive_text_publications']==2 and sl['guarded_source_operations']==8,'Bounded coverage')
 need(sl['new_access_denials']==3 and len(sl['failed_source_requests'])==3,'Three source denials')
 for k in ['technical_failed_request_attempts','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages_requested','visual_pages_inspected']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_current_task_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 need(sl['inherited_BEEC_download_outcome_uncertain'],'Prior transfer uncertainty')
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');fails=sl['failed_source_requests'];fu=[x['url'] for x in fails]
 need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry']+fu and len(nxt['do_not_blindly_retry'])==109 and nxt['new_stopped_sources']==fu and nxt['new_stop_details']==fails and nxt['source_specific_blocker']['failed_source_requests']==fails,'106 inherited plus3 stopped HTTP403 resources')
 for x in fails:need(x['observed_HTTP_status']==403 and x['attempts']==1 and not x['substantive_content_read'] and not x['retry_or_alternate_route_used'],'Failure status and no recovery')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==4 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[] and nxt['certificate_download_outcome_uncertain'],'Aliases/domain/transfer preserved')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==106 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==fails,'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==8 and {x['url'] for x in ops}==urls,'Five sources,eight guarded operations')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])|{x['url'] for x in pf['additional_current_task_restrictions']}|{pf['related_copy_restriction']['url']}
 for i,x in enumerate(ops):
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==(106 if i<5 else 109) and x['aliases_at_preflight']==4 and x['additional_restrictions_checked']==2 and x['outcome'],'Guarded source operation')
  if i>=5:need(x['url'] not in fu and x['new_failure_targets_also_checked']==3,'Post-failure checks include3 new stops')
 need(sum(x['url'] in fu for x in ops)==3,'No failed request repeated')
 need(pf['additional_current_task_restrictions']==on['additional_current_task_restrictions']==nxt['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route']==nxt['related_unrequested_policy_copy_route'],'Extra/copy restriction')
 need(pf['unavailable_visual_requests_preserved']==on['unavailable_visual_requests']==nxt['unavailable_visual_requests'],'Prior unavailable renders preserved,none repeated')
 hv=read(R/'power-map/handover-overnight-v146.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3839 and hv['local_links_checked']==1058 and hv['inherited_BEEC_download_outcome_uncertain'],'H146 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H146 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'source_identities':5,'readable_primary_publications':2,'selected_substantive_text_publications':2,'source_operations_preflight_checked':8,'manual_locators':10,'queries':4,'query_calls':2,'new_access_denials':3,'technical_failed_request_attempts':0,'visual_pages_requested':0,'visual_pages_inspected':0,'failed_requests_repeated':0,'new_stopped_primary_targets':3,'retained_total_stopped_primary_targets':109,'retained_total_equivalent_aliases':4,'accepted_bounded_findings':8,'handover_links_rechecked':1058,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'related_copy_recovery_exclusion_preserved':True,'inherited_unavailable_visual_requests_preserved':True,'original_ECA_submission_verified':False,'actual_implementation_compliance_or_causal_influence_verified':False,'inherited_BEEC_download_outcome_uncertain':True,'pending_current_task_actions':False,'limits':['Two selected-text publications;three HTTP403 resources stopped once without recovery. Full original ECA submitted PDF,original amending/local instruments/current law not verified.','Published position and decision attribution do not establish causal influence. Conditions,exceptions,per-customer duration and program timing remain distinct;no actual compliance,installation,bills,savings or outcomes measured.','No private customer records,sourcebytes/archive,visual review,external action or canonical application. Assistantmode2 research acceptance,not user/independent review,policy adoption or hold release. Scoped hashes/links,not wholeworkspace/live database or independent legal assurance. All inherited gaps/restrictions preserved.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
