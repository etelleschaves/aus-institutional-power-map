"""Scoped ASIC2026 matched-followthrough comparison checks; no network calls or excluded-artifact access."""
from pathlib import Path
import hashlib,json,re,sys,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'nsw-crown-street-rectification-followthrough-search.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3912,'Scoped inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_apco_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};need(len(urls)==len(ss)==3 and all(x['readable_primary_content'] for x in ss) and sum(x['substantive_content_read'] for x in ss)==2 and ss[0]['read_scope']=='metadata_only','Three public publications,two selected-text and one metadata index')
 need(ss[1]['pdf_pages']==1 and ss[2]['pdf_pages']==9,'Snapshot and full report physical page counts')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'No archive claim')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==10 and aa['visual_review']==[],'Ten selected locators,no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and not x['source_hash_bound'],'Locator integrity')
 fs=read(D/'findings.json');ids=['IG'+str(i) for i in range(1,9)];need(fs['research_only'] and fs['original_agenda_section']=='61' and [x['id'] for x in fs['rows']]==ids,'Finding scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 for k in ['agenda_ref','predecessor_preservation_ref']:verify(fs[k])
 need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No sanction,population,legal,implementation or application upgrade')
 t=fs['source_fields'];need(t=={'publication_month':'2023-10','investigated_water_year':'2021-22','region':'NSW Macquarie','investigated_trades_reported_in_snapshot':59,'reported_sample_compliance_percent':100,'regional_allocation_trades':302,'regional_zero_price_trades':121,'regional_zero_price_percent_reported':40,'Basin_allocation_trades':24124,'Basin_zero_price_trades':9222,'Basin_zero_price_percent_reported':38,'NSW_allocation_trades':9645,'NSW_zero_price_trades':4740,'NSW_zero_price_percent_reported':49,'reported_sample_classification_percent':{'common_WAL_ownership':38,'noncommercial_related_or_irrigation_scheme':58,'environmental':4},'investigation_report_physical_pages':9,'snapshot_pages':1,'historical_legal_editions_independently_verified':False,'representative_population_compliance_rate_established':False,'subsequent_adoption_or_implementation_verified':False},'Exact attributed scope,units,periods and result limits')
 need(9645+12662+1689+128==24124 and 4740+3760+656+66==9222 and round(121/302*100)==40 and round(9222/24124*100)==38 and round(4740/9645*100)==49,'Published table/rounded proportions internally consistent,not sample extrapolation')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 pr=read(D/'process.json');need(all(pr[k] for k in ['research_only','all_source_requests_preflighted_against_stops','publisher_identity_and_exact_preflight_distinguished','investigation_not_penalty_or_undertaking_inferred','sample_scope_denominators_periods_and_definitions_preserved','reported_compliance_not_all_data_quality_or_market_outcome','recommendations_not_adoption_implementation_or_causation','inherited_unavailable_visuals_and_all_holds_preserved']),'Process boundaries')
 for k in ['canonical_application','external_action','private_water_account_accessed','source_bytes_saved','visual_review_completed']:need(pr[k] is False,'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==5 and sl['query_calls']==3 and sl['unique_primary_targets']==3 and sl['readable_primary_publications']==3 and sl['selected_substantive_text_publications']==2 and sl['metadata_only_publications']==1 and sl['guarded_source_operations']==4,'Bounded coverage')
 for k in ['new_access_denials','technical_failed_request_attempts','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages_requested','visual_pages_inspected']:need(sl[k]==0,'Attempts '+k)
 need(sl['failed_source_requests']==[] and sl['exact_destination_preflighted_operations']==3 and sl['publisher_identity_link_preflighted_operations']==1 and sl['new_unavailable_visual_requests']==[],'No failure or render request,truthful initial link preflight')
 for k in ['pending_current_task_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 need(sl['inherited_BEEC_download_outcome_uncertain'],'Prior transfer uncertainty')
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry'] and len(nxt['do_not_blindly_retry'])==111 and nxt['new_stopped_sources']==[] and nxt['new_stop_details']==[] and nxt['source_specific_blocker'] is None,'All111stops preserved,no new failed source')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==4 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[] and nxt['certificate_download_outcome_uncertain'],'Aliases/domain/transfer preserved')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==111 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==[],'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==4 and {x['url'] for x in ops}==urls,'Three sources,four guarded operations')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])|{x['url'] for x in pf['additional_current_task_restrictions']}|{pf['related_copy_restriction']['url']}
 for i,x in enumerate(ops):
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==111 and x['aliases_at_preflight']==4 and x['additional_restrictions_checked']==2 and x['outcome'],'Guarded source operation')
  if i==3:need(x['publisher_link_source_url']==ss[0]['url'] and x['publisher_link_id']==72 and x['exact_destination_exposed_before_request'] is False and x['preflight_method'] and x['resolved_destination_checked_against_stops_after_request'] is True and x['url']==ss[2]['url'],'Publisher-identity preflight not invented exact-URL preflight')
 need(pf['additional_current_task_restrictions']==on['additional_current_task_restrictions']==nxt['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route']==nxt['related_unrequested_policy_copy_route'],'Extra/copy restriction')
 need(pf['unavailable_visual_requests_preserved']==on['unavailable_visual_requests']==nxt['unavailable_visual_requests'] and len(nxt['unavailable_visual_requests'])==3 and nxt['new_unavailable_visual_requests']==[],'Three unavailable-visual records preserved,no repeat or new render')
 hv=read(R/'power-map/handover-overnight-v151.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3909 and hv['local_links_checked']==1098 and hv['inherited_BEEC_download_outcome_uncertain'],'H151 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H151 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'source_identities':3,'readable_primary_publications':3,'selected_substantive_text_publications':2,'metadata_only_publications':1,'source_operations_preflight_checked':4,'exact_destination_preflighted_operations':3,'publisher_identity_link_preflighted_operations':1,'manual_locators':10,'queries':5,'query_calls':3,'new_access_denials':0,'technical_failed_request_attempts':0,'visual_pages_requested':0,'visual_pages_inspected':0,'failed_requests_repeated':0,'new_stopped_primary_targets':0,'retained_total_stopped_primary_targets':111,'retained_total_equivalent_aliases':4,'accepted_bounded_findings':8,'handover_links_rechecked':1098,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'related_copy_recovery_exclusion_preserved':True,'inherited_unavailable_visual_requests_preserved':True,'new_unavailable_visual_request_records':0,'total_unavailable_visual_request_records':3,'original_investigation_and_sample_result_reported':True,'particular_sanction_or_undertaking_established':False,'representative_Basin_or_current_market_compliance_established':False,'original_historical_law_or_implementation_verified':False,'data_accuracy_market_outcome_or_causal_influence_verified':False,'scope_denominators_periods_and_proposals_preserved':True,'private_water_account_accessed':False,'inherited_BEEC_download_outcome_uncertain':True,'pending_current_task_actions':False,'limits':['Three IGWC publications share publisher/investigation;two selected-text and one metadata.59sampletrades and reported100%assessedcompliance not all-region/Basin/current-market rate,verified full data integrity or independent underlying-trade audit. No particular sanction/undertaking inferred,and no assertion other enforcement did not occur.','Regional/Basin/NSW zero-price denominators,reported sample categories and older external no-price statistics kept distinct;no invented integer categories,identity/ownership links or like-for-like trend. Historical legal quotations,remit and critique attributed,not original legislative/grant verification. Recommendations/support not adoption,commencement,implementation or causal influence.','No privatewateraccount,originaltrades,marketprice/environmental outcome,sourcebytes/visualaudit or externalaction. Assistantmode2bounded research,not user/independent review,adoptedpolicy orholdrelease. Scoped hashes/links,not wholeworkspace/live database or independent legal/economic assurance;all inherited restrictions/gaps and3unavailablevisualrecords retained.','Initial reportPDFclick preflighted publisher/topic/month/label identity then exact unexposed destination on resolution;other3exactoperations preflighted. No failed/stopped request,retry,recovery or newrender.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
