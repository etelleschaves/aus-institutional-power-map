"""Scoped preservation and Public Luvium register decision metadata and boundaries checks."""
from pathlib import Path
import hashlib,json,sys,re,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'asqa-luvium-registration-qualification-stages.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3338,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_naif_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={u for x in ss for u in [x['url'],x['resolved_public_view']]};sids={x['id'] for x in ss};need(len(ss)==len(sids)==1 and len(urls)==2 and all(x['substantive_content_read'] for x in ss),'One public provider resource, two observed URLs')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Reference-only sources')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aa['manual_rows'])==len(aids)==8 and aa['visual_review']==[],'Eight public AX locators, no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and x['observation'] and x['pdf_pages']==[] and not x['source_hash_bound'],'Locator limits')
 fs=read(D/'findings.json');ids=['RG'+str(i) for i in range(1,10)];need(fs['research_only'] and fs['original_agenda_section']=='3' and fs['cross_reference_agenda_sections']==['11','12','25'] and [x['id'] for x in fs['rows']]==ids,'Findings scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 verify(fs['agenda_ref']);verify(fs['predecessor_preservation_ref']);need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No original instrument, cash or performance inference')
 t=fs['registered_fields'];need(t==aa['selected_public_fields_manual_transcription'],'Manual transcription and findings agreement')
 need(t['code']=='52865' and t['legal_name']=='Luvium Pty Ltd' and t['ABN_as_displayed']=='78 105 957 079' and t['ACN_as_displayed']=='105 957 079' and t['status']=='Cancelled' and t['registration_manager']==t['registration_exerciser']=='Australian Skills Quality Authority','Public identity/manager labels')
 need(t['initial_registration_date']==t['registration_start_date']=='2018-11-08' and t['registration_end_date']=='2024-10-19' and t['end_reason']=='Registration period was cancelled without consent of the organisation','Registration fields')
 pd=t['provider_decision'];cd=t['credential_decision'];need(pd['reference']=='RD0005066' and pd['type']=='Cancellation' and pd['status']=='In effect' and pd['review_status']=='N/A' and pd['decision_maker_label']=='National VET Regulator' and pd['statutory_label']=='National Vocational Education and Training Regulator Act 2011-s39' and pd['decision_date']=='2024-10-18' and pd['effective_date']=='2024-10-19','Provider decision fields')
 need(cd['reference']=='RD0006184' and cd['type']=='Cancelled qualifications / statements of attainment' and cd['status']=='In effect' and cd['review_status']=='ART review ongoing' and cd['decision_maker_label']=='National VET Regulator' and cd['statutory_label']=='National Vocational Education and Training Regulator Act 2011-s56' and cd['headline_last_decision_date']=='2024-12-19' and cd['headline_last_effective_date']=='2024-12-27' and cd['first_decision_date_in_note']=='2024-11-15' and cd['first_effective_date_in_note']=='2024-11-22' and cd['credential_issue_period']==['2023-01-01','2024-10-19'],'Credential, multiple-date and review fields')
 need(not any(t[k] for k in ['first_publication_timestamp_seen','provider_update_date_verified','full_history_view_used','private_USI_or_student_records_accessed']),'No unobserved publication/history/private-record claims')
 from datetime import date
 need(date.fromisoformat(pd['decision_date'])<date.fromisoformat(pd['effective_date']) and date.fromisoformat(cd['first_decision_date_in_note'])<date.fromisoformat(cd['first_effective_date_in_note'])<date.fromisoformat(cd['headline_last_decision_date'])<date.fromisoformat(cd['headline_last_effective_date']),'Decision and effect order preserved')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_stops_preserved','register_summary_and_original_decisions_separated','decision_effect_first_and_last_dates_separated','review_labels_and_actual_review_stay_separated','public_presence_and_first_publication_time_separated','role_identity_labels_not_admitted_to_canonical','private_records_and_outcomes_not_inferred','temporary_browser_tab_closed'];negative=['original_decisions_delegation_or_historical_law_verified','actual_review_stay_or_individual_outcomes_verified','private_student_or_USI_records_accessed','underlying_API_exports_or_downloads_used','restricted_annexures_accessed','source_bytes_saved','visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==2 and sl['query_calls']==1 and sl['unique_primary_provider_resources']==1 and set(sl['observed_public_URLs'])==urls and sl['guarded_source_operations']==3 and sl['public_views_read']==['summary','RD0006184_details','RD0005066_details'] and sl['original_decisions_or_private_records_read']==0 and sl['failed_source_requests']==[],'Bounded public view coverage')
 bn=sl['browser_notes'];need(bn['created_tab']=='23' and bn['closed'] and bn['public_AX_only'] and bn['normal_public_UI_details'] and bn['show_history_switch']=='no' and bn['selected_decision_views']==['RD0006184','RD0005066'] and not any(bn[k] for k in ['private_student_records_or_USI_accessed','underlying_API_exports_or_downloads_used','screenshots_or_source_bytes_saved','publication_timestamp_seen']),'Public browser scope and cleanup')
 for k in ['technical_failed_request_attempts','new_access_denials','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_or_uncertain_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry'] and len(nxt['do_not_blindly_retry'])==87 and nxt['new_stopped_sources']==[],'Stop inheritance')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==2 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Aliases and domain')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==87 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==[],'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==3 and {x['url'] for x in ops}==urls,'Source operations')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])
 for x in ops:
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==87,'Guarded request')
 hv=read(R/'power-map/handover-overnight-v110.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3335 and hv['local_links_checked']==770,'H110 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H110 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'unique_primary_provider_resources':1,'observed_public_URLs':2,'source_operations_preflight_checked':3,'public_views_read':3,'original_decisions_or_private_records_read':0,'manual_locators':8,'queries':2,'new_access_denials':0,'technical_failed_request_attempts':0,'failed_requests_repeated':0,'new_stopped_primary_targets':0,'retained_total_stopped_primary_targets':87,'retained_total_equivalent_aliases':2,'accepted_bounded_findings':9,'handover_links_rechecked':770,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'restricted_annexures_accessed':False,'private_student_or_USI_records_accessed':False,'temporary_public_tab_closed':True,'first_publication_timestamp_verified':False,'pending_or_uncertain_actions':False,'limits':['Scoped inventory, not whole workspace/live database or independent legal/individual-outcome assurance.','One public provider resource and two normal Details dialogs via AX, not original signed decisions or three independent sources.','Current decision/effect/first-last dates and ART/N/A statuses are register metadata, not actual delegation, tribunal application/stay/disposition or individual effect.','No publication/update timestamp seen; current public presence and global training-package notice do not establish historical publication time. Show history no; no complete-history/absence inference.','Public ABN/ACN labels not independently corroborated or canonically admitted. No private student/USI verification, underlying API/export/download, source archive or screenshot/visual review; tab23 closed.','Mode2 assistant acceptance, not individual user/independent review, policy adoption, canonical application or downstream outcome determination.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
