"""Scoped ASIC2026 matched-followthrough comparison checks; no network calls or excluded-artifact access."""
from pathlib import Path
import hashlib,json,re,sys,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'ewon-binding-decisions-resolution-performance-boundaries.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3870,'Scoped inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_apco_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};need(len(urls)==len(ss)==6 and sum(x['readable_primary_content'] for x in ss)==sum(x['substantive_content_read'] for x in ss)==4,'Six identities,four readable primary publications')
 need(ss[2]['pdf_pages']==20 and ss[3]['pdf_pages']==10 and all(x['read_scope']=='tool_not_accessible_body_unread' for x in ss[4:]),'Later governing page counts,two unread statutory resources')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'No archive claim')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==11 and aa['visual_review']==[],'Eleven selected text/failure anchors,no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and not x['source_hash_bound'],'Locator integrity')
 fs=read(D/'findings.json');ids=['EH'+str(i) for i in range(1,9)];need(fs['research_only'] and fs['original_agenda_section']=='73' and [x['id'] for x in fs['rows']]==ids,'Finding scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 for k in ['agenda_ref','predecessor_preservation_ref']:verify(fs[k])
 need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No complete historical authority or performance/application upgrade')
 t=fs['source_fields'];need(t=={'target_determination_date':'2007-05-21','constitution_base':'2012-03','constitution_served_as_at':'2026-10-29','charter_base':'2012-03','charter_footer_amended':'2024-10-31','charter_filename_as_at':'2024-11-01','charter_temporal_clause':'1.3','charter_new_complaint_boundary':'2012-07-01','charter_binding_decision_clause':11,'charter_acceptance_days':21,'constitution_current_section6':'Member Fees and Charges','charter_appointment_reference_clause':19,'constitution_served_appointment_clause':15,'original_2007_governing_edition_verified':False,'historical_statutory_bodies_read':False,'retrospective_history_not_original_approval':True,'FY25_reporting_discrepancies_preserved':True},'Exact served edition,temporal clause and mismatch boundaries')
 oldf=read(P/'findings.json')['source_fields'];need(oldf['directed_amount_AUD']==599 and oldf['claim_form_amount_AUD']==1215 and oldf['corrected_components_AUD']==1213 and oldf['FY25_investigated_resolutions']==3232 and oldf['FY25_review_completed_investigations_denominator']==2973 and oldf['FY25_90day_text_graph_discrepancy_unresolved'],'Frozen D60/FY25discrepancies and limits preserved')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 pr=read(D/'process.json');need(all(pr[k] for k in ['research_only','all_source_requests_preflighted_against_stops','publisher_identity_and_exact_preflight_distinguished','later_editions_not_historical_substitution','two_inaccessible_statutory_targets_stopped_no_recovery','rules_not_customer_acceptance_payment','source_and_inherited_reporting_discrepancies_preserved']),'Process boundaries')
 for k in ['canonical_application','external_action','private_customer_data_accessed','source_bytes_saved','visual_review_completed']:need(pr[k] is False,'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==10 and sl['query_calls']==4 and sl['unique_primary_targets']==6 and sl['readable_primary_publications']==sl['selected_substantive_text_publications']==4 and sl['guarded_source_operations']==11,'Bounded coverage')
 for k in ['new_access_denials','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages_requested','visual_pages_inspected']:need(sl[k]==0,'Attempts '+k)
 need(sl['technical_failed_request_attempts']==2 and len(sl['failed_source_requests'])==2 and sl['exact_destination_preflighted_operations']==9 and sl['publisher_identity_link_preflighted_operations']==2,'Two inaccessible resources,truthful initial link preflight')
 for k in ['pending_current_task_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 need(sl['inherited_BEEC_download_outcome_uncertain'],'Prior transfer uncertainty')
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');fails=sl['failed_source_requests'];fu=[x['url'] for x in fails]
 need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry']+fu and len(nxt['do_not_blindly_retry'])==111 and nxt['new_stopped_sources']==fu and nxt['new_stop_details']==fails and nxt['source_specific_blocker']['failed_source_requests']==fails,'109 inherited plus2 stopped inaccessible resources')
 for x in fails:need(x['observed_HTTP_status'] is None and x['attempts']==1 and not x['substantive_content_read'] and not x['retry_or_alternate_route_used'],'No invented HTTP/edition body,repeated failure or recovery')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==4 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[] and nxt['certificate_download_outcome_uncertain'],'Aliases/domain/transfer preserved')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==109 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==fails,'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==11 and {x['url'] for x in ops}==urls,'Six sources,eleven guarded operations')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])|{x['url'] for x in pf['additional_current_task_restrictions']}|{pf['related_copy_restriction']['url']}
 for i,x in enumerate(ops):
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==(109 if i<9 else 111) and x['aliases_at_preflight']==4 and x['additional_restrictions_checked']==2 and x['outcome'],'Guarded source operation')
  if i in [2,3]:need(x['publisher_link_source_url']==ss[0]['url'] and x['publisher_link_id']==(59 if i==2 else 60) and x['exact_destination_exposed_before_request'] is False and x['preflight_method'] and x['resolved_destination_checked_against_stops_after_request'] is True and x['url']==ss[i]['url'],'Publisher-identity preflight not invented exact-URL preflight')
  if i>=9:need(x['url'] not in fu and x['new_failure_targets_also_checked']==2,'Post-failure checks include2 new stops')
 need(sum(x['url'] in fu for x in ops)==2,'No failed request repeated')
 need(pf['additional_current_task_restrictions']==on['additional_current_task_restrictions']==nxt['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route']==nxt['related_unrequested_policy_copy_route'],'Extra/copy restriction')
 need(pf['unavailable_visual_requests_preserved']==on['unavailable_visual_requests']==nxt['unavailable_visual_requests'],'Prior unavailable renders preserved,none repeated')
 hv=read(R/'power-map/handover-overnight-v148.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3867 and hv['local_links_checked']==1074 and hv['inherited_BEEC_download_outcome_uncertain'],'H148 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H148 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'source_identities':6,'readable_primary_publications':4,'selected_substantive_text_publications':4,'source_operations_preflight_checked':11,'exact_destination_preflighted_operations':9,'publisher_identity_link_preflighted_operations':2,'manual_locators':11,'queries':10,'query_calls':4,'new_access_denials':0,'technical_failed_request_attempts':2,'visual_pages_requested':0,'visual_pages_inspected':0,'failed_requests_repeated':0,'new_stopped_primary_targets':2,'retained_total_stopped_primary_targets':111,'retained_total_equivalent_aliases':4,'accepted_bounded_findings':8,'handover_links_rechecked':1074,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'related_copy_recovery_exclusion_preserved':True,'inherited_unavailable_visual_requests_preserved':True,'later_editions_and_temporal_clause_verified':True,'original_2007_governing_or_statutory_editions_verified':False,'actual_delegation_acceptance_payment_or_enforcement_verified':False,'mixed_edition_cross_reference_and_prior_reporting_limits_preserved':True,'private_customer_data_accessed':False,'inherited_BEEC_download_outcome_uncertain':True,'pending_current_task_actions':False,'limits':['Four readable EWON publications and two inaccessible requested NSW legislative resources;no HTTP/body/editionmetadata for failures. Exact2007governing framework/statutory approval chain remains unverified. No alternative dates/formats/hosts/copies recovered.','Later Constitution29October2026 and Charter amended31October2024 are not2007text. Charter1.3refers pre1July2012complaints to earlier applicable framework;old content not supplied. Cross-reference19/15 and original D60/FY25reporting discrepancies preserved without inferred invalidity or harmonisation.','Later scheme conditions/delegation/acceptance provisions not actual grants or customer performance,and scheme appeal wording not independent external court-jurisdiction verification. No private records,sourcebytes/visualaudit,externalaction or canonical application. Assistantmode2research,not user/independent review,policy adoption orholdrelease. Scoped hashes/links,not wholeworkspace/live database or independent legal assurance;all inherited gaps/restrictions retained.','Two initial PDFclicks preflighted official publisher/label identity then exact destination on resolution;other9exactoperations preflighted. After2failures,current111stops checked;no failed request repeated.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
