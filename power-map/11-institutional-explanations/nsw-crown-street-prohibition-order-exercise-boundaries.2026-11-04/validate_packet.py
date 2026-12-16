"""Scoped ASIC2026 matched-followthrough comparison checks; no network calls or excluded-artifact access."""
from pathlib import Path
import hashlib,json,re,sys,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'ewon-historical-governing-edition-verification.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3884,'Scoped inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_apco_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};need(len(urls)==len(ss)==4 and all(x['readable_primary_content'] for x in ss) and sum(x['substantive_content_read'] for x in ss)==3 and ss[3]['read_scope']=='metadata_only','Four readable publications,three selected-text and one limited register shell')
 need(ss[2]['pdf_pages']==4,'Original four-page order')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'No archive claim')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==10 and aa['visual_review']==[],'Ten selected text/metadata/search locators,no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and not x['source_hash_bound'],'Locator integrity')
 fs=read(D/'findings.json');ids=['BC'+str(i) for i in range(1,9)];need(fs['research_only'] and fs['original_agenda_section']=='66;26.4' and [x['id'] for x in fs['rows']]==ids,'Finding scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 for k in ['agenda_ref','predecessor_preservation_ref']:verify(fs[k])
 need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No independent legal/service/status/performance/application upgrade')
 t=fs['source_fields'];need(t=={'order_date_recited':'2024-02-12','landing_publication_date':'2024-02-12','PDF_last_updated_date':'2024-06-21','developer_name':'PSR Crownview Investment Pty Ltd','developer_ACN':'601764578','building_address':'373 Crown Street, Wollongong NSW2500','lot':'Lot100DP1214547','reported_towers':2,'reported_dwellings':149,'decision_maker_named':'David Chandler','authority_cited':'Residential Apartment Buildings(Compliance and Enforcement Powers)Act2020,s9','operative_clause':11,'operative_restriction':'issue_of_occupation_certificate','separate_BWRO_date_recited':'2024-02-12','appeal_days_from_notice_in_order_notes':30,'extracted_clause12_truncated':True,'register_rows_exposed':False,'later_status_verified':False},'Exact recorded order,scope,metadata and extraction limits')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 pr=read(D/'process.json');need(all(pr[k] for k in ['research_only','all_source_requests_preflighted_against_stops','publisher_identity_and_exact_preflight_distinguished','operative_order_distinct_from_general_powers','decision_service_delegation_and_outcomes_separated','metadata_dates_and_register_extraction_limit_preserved','no_absence_inference_from_incomplete_search']),'Process boundaries')
 for k in ['canonical_application','external_action','private_resident_account_accessed','source_bytes_saved','visual_review_completed']:need(pr[k] is False,'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==4 and sl['query_calls']==2 and sl['unique_primary_targets']==4 and sl['readable_primary_publications']==4 and sl['selected_substantive_text_publications']==3 and sl['metadata_only_publications']==1 and sl['guarded_source_operations']==5,'Bounded coverage')
 for k in ['new_access_denials','technical_failed_request_attempts','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages_requested','visual_pages_inspected']:need(sl[k]==0,'Attempts '+k)
 need(sl['failed_source_requests']==[] and sl['exact_destination_preflighted_operations']==4 and sl['publisher_identity_link_preflighted_operations']==1,'No failure and truthful initial link preflight')
 for k in ['pending_current_task_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 need(sl['inherited_BEEC_download_outcome_uncertain'],'Prior transfer uncertainty')
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry'] and len(nxt['do_not_blindly_retry'])==111 and nxt['new_stopped_sources']==[] and nxt['new_stop_details']==[] and nxt['source_specific_blocker'] is None,'All111 stops preserved,no new failure')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==4 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[] and nxt['certificate_download_outcome_uncertain'],'Aliases/domain/transfer preserved')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==111 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==[],'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==5 and {x['url'] for x in ops}==urls,'Four sources,five guarded operations')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])|{x['url'] for x in pf['additional_current_task_restrictions']}|{pf['related_copy_restriction']['url']}
 for i,x in enumerate(ops):
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==111 and x['aliases_at_preflight']==4 and x['additional_restrictions_checked']==2 and x['outcome'],'Guarded source operation')
  if i==2:need(x['publisher_link_source_url']==ss[0]['url'] and x['publisher_link_id']==41 and x['exact_destination_exposed_before_request'] is False and x['preflight_method'] and x['resolved_destination_checked_against_stops_after_request'] is True and x['url']==ss[2]['url'],'Initial publisher-identity preflight not invented exact-URL preflight')
 need(pf['additional_current_task_restrictions']==on['additional_current_task_restrictions']==nxt['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route']==nxt['related_unrequested_policy_copy_route'],'Extra/copy restriction')
 need(pf['unavailable_visual_requests_preserved']==on['unavailable_visual_requests']==nxt['unavailable_visual_requests'],'Prior unavailable renders preserved,none repeated')
 hv=read(R/'power-map/handover-overnight-v149.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3881 and hv['local_links_checked']==1082 and hv['inherited_BEEC_download_outcome_uncertain'],'H149 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H149 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'source_identities':4,'readable_primary_publications':4,'selected_substantive_text_publications':3,'metadata_only_publications':1,'source_operations_preflight_checked':5,'exact_destination_preflighted_operations':4,'publisher_identity_link_preflighted_operations':1,'manual_locators':10,'queries':4,'query_calls':2,'new_access_denials':0,'technical_failed_request_attempts':0,'visual_pages_requested':0,'visual_pages_inspected':0,'failed_requests_repeated':0,'new_stopped_primary_targets':0,'retained_total_stopped_primary_targets':111,'retained_total_equivalent_aliases':4,'accepted_bounded_findings':8,'handover_links_rechecked':1082,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'related_copy_recovery_exclusion_preserved':True,'inherited_unavailable_visual_requests_preserved':True,'original_order_decision_text_established':True,'operative_scope_not_expanded_to_other_bans':True,'historical_Act_and_delegation_independently_verified':False,'actual_service_later_force_appeal_stay_or_revocation_verified':False,'actual_rectification_certificate_occupation_transaction_or_payment_verified':False,'register_shell_limit_not_absence_inference':True,'private_resident_account_accessed':False,'inherited_BEEC_download_outcome_uncertain':True,'pending_current_task_actions':False,'limits':['Four regulator publications,three selected-text and one register-shell observation;not independent corroboration or physical building inspection. Original four-page order supports a recorded decision and occupation-certificate gate,not independently verified statutory/delegation grant or actual service.','Operative clause11not expanded into all broader powers. Separate BWRO/technical schedule not read;repair,safety,revocation,appeal/stay,certificate,occupation,transaction and payment unverified. Clause12extraction truncation and metadata dates retained.','Register shell exposed no rows and queries had limited coverage;not empty register,non-revocation or current-force finding. Generic later guidance not historical Act verification. No private account,title,sourcebytes/visualaudit or externalaction. Assistantmode2research,not user/independent review,policy adoption orholdrelease. Scoped hashes/links,not wholeworkspace/live database or independent legal/engineering assurance;all inherited gaps/restrictions retained.','Initial PDFclick checked official publisher/address/order identity then exact unexposed destination on resolution;other4exactoperations preflighted. No failed/stopped source requested,retry or recovery.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
