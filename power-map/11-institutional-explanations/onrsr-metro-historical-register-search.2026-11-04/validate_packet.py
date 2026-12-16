"""Scoped preservation and public-register/original-instrument boundary checks."""
from pathlib import Path
import hashlib,json,sys,re,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'onrsr-metro-city-accreditation-opening.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3226,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_metroreg_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};need(len(ss)==len(urls)==len(sids)==3 and all(x['substantive_content_read'] for x in ss),'Three public source surfaces')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Reference-only/manualfacts')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aa['manual_rows'])==len(aids)==6 and aa['visual_review']==[] and aa['browser_UI_visual_alignment_review'] and not aa['UI_screenshot_files_saved'],'Six locators/UI alignment not PDF review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and x['observation'] and x['pdf_pages']==[] and not x['source_hash_bound'],'Locator limits')
 tr=aa['selected_row_manual_transcription'];dates=['2016-03-23','2016-04-18','2016-07-07','2016-10-21','2017-12-20','2017-10-23','2018-09-25','2018-10-29','2019-02-20','2019-06-20','2021-05-04','2024-06-07','2023-12-20','2024-08-16','2026-09-17','2026-10-21'];need(tr['operator']=='Metro Trains Sydney Pty Ltd' and tr['code']=='MTS' and tr['capacity']=='RIM & RSO' and tr['jurisdiction_marked']=='NSW' and tr['date_of_accreditation']=='2014-09-11','Manualrowfields')
 need(tr['application_column']==['Variation']*16 and tr['application_processed_dates_in_display_order']==dates and tr['status_column']==['Approved']*16 and tr['date_order_not_silently_sorted'],'Preserveddisplayorder/statusalignment')
 fs=read(D/'findings.json');ids=['RG'+str(i) for i in range(1,9)];need(fs['research_only'] and fs['original_agenda_section']=='3' and fs['cross_reference_agenda_sections']==['4','11','25'] and [x['id'] for x in fs['rows']]==ids,'Findings scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 verify(fs['agenda_ref']);verify(fs['predecessor_findings_ref']);need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No originalinstrument/exactgrant/performance inference')
 t=fs['candidate_fields'];need(t['operator_in_register']==tr['operator'] and t['register_code']==tr['code'] and t['capacities_in_register']==tr['capacity'] and t['jurisdiction_marked']==tr['jurisdiction_marked'] and t['date_of_accreditation_column']==tr['date_of_accreditation'],'Finding/manualtranscription agreement')
 need(t['candidate_application']=='Variation' and t['candidate_processed_date']==dates[t['candidate_display_index_1based']-1]=='2024-08-16' and t['candidate_status']=='Approved' and t['displayed_variation_count']==16 and not any(t[k] for k in ['original_City_instrument_match_verified','original_grant_or_effective_date_verified','full_scope_or_conditions_verified','immutable_2024_register_snapshot_verified','corporate_ID_or_canonical_identity_allocated']),'Candidate not originalinstrument')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority/holds')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_stops_preserved','current_register_and_historical_instrument_separated','initial_accreditation_processedvariation_and_grantdates_separated','candidate_scope_match_not_assumed','notice_scope_and_safety_endorsement_distinction_preserved','read_only_public_DOM_UI_only','browser_tab_closed'];negative=['original_notice_scope_conditions_or_exactgrant_verified','private_portal_underlying_API_or_export_used','independent_performance_verified','restricted_annexures_accessed','source_bytes_saved','UI_screenshot_files_saved','PDF_visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==8 and sl['query_calls']==4 and sl['unique_opened_primary_targets']==3 and sl['guarded_source_operations']==5 and sl['substantive_public_source_surfaces_read']==3 and sl['original_accreditation_instruments_read']==0 and sl['failed_source_requests']==[],'Coverage')
 for k in ['technical_failed_request_attempts','new_access_denials','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_or_uncertain_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 ui=sl['browser_UI_notes'];need(ui['created_tab']=='21' and ui['closed'] and ui['public_report_read'] and ui['keyboard_PageUp_timeout_checked_without_retry'] and ui['read_only_DOM_and_UI_only'] and not ui['private_portals_or_underlying_APIs_accessed'] and ui['UI_screenshots_inspected'] and not ui['UI_screenshot_files_saved'],'PublicUIlimits/cleanup')
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry'] and len(nxt['do_not_blindly_retry'])==80 and nxt['new_stopped_sources']==[],'Stop inheritance')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==2 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Aliases/domain')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==80 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==[],'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==5 and {x['url'] for x in ops}==urls,'Sourceoperations')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])
 for x in ops:
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==80,'Guarded request')
 hv=read(R/'power-map/handover-overnight-v102.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3223 and hv['local_links_checked']==706,'H102 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H102 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'unique_requested_primary_targets':3,'source_operations_preflight_checked':5,'substantive_public_source_surfaces_read':3,'original_accreditation_instruments_read':0,'manual_locators':6,'displayed_variation_facts':16,'candidate_processed_date':'2024-08-16','candidate_is_original_City_instrument_match':False,'queries':8,'new_access_denials':0,'technical_failed_request_attempts':0,'failed_requests_repeated':0,'new_stopped_primary_targets':0,'retained_total_stopped_primary_targets':80,'retained_total_equivalent_aliases':2,'accepted_bounded_findings':8,'handover_links_rechecked':706,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'restricted_annexures_accessed':False,'pending_or_uncertain_actions':False,'limits':['Scoped inventory, not whole workspace/live database.','Currentpublicregistermanualrowfacts and2026guidance, not original2024notice/conditions or immutablehistoricalsnapshot.','16August2024ApprovedVariationprocesseddate is candidate, not provedCityscope/granteffectivedate;2014initialdate/codeMTSnotcorporateID.','Read-onlyUI/DOMandUIvisualalignment only, no underlyingAPI/privateportal/export/archive/sourcebytes/screenshotsfiles. Navigationtimeoutnotnetworksourcefailure;tabclosed.','Mode2assistant acceptance, not individualuser/independentreview, performanceaudit or canonicalapplication.'],'packet_files':outputs}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
