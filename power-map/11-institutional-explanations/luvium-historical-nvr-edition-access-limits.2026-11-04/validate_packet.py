"""Scoped preservation and bounded historical NVR edition/access checks."""
from pathlib import Path
from datetime import date
import hashlib,json,sys,re,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'luvium-public-register-decision-metadata.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3352,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_nvr_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};body='https://www.legislation.gov.au/C2024C00461';series='https://www.legislation.gov.au/Series/C2011A00012'
 need(len(ss)==len(urls)==len(sids)==2 and urls=={series,body},'Two targets')
 need(ss[0]['substantive_content_read'] and ss[0]['status']=='readable_series_metadata' and not ss[1]['substantive_content_read'] and ss[1]['status']=='technical_reader_unavailable' and ss[1]['attempts']==1,'Metadata success and body failure')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Reference-only sources')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==4 and aa['visual_review']==[],'Four locators, no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and x['observation'] and x['pdf_pages']==[] and not x['source_hash_bound'],'Locator scope')
 fs=read(D/'findings.json');ids=['NL'+str(i) for i in range(1,6)];need(fs['research_only'] and fs['original_agenda_section']=='3' and fs['cross_reference_agenda_sections']==['11','12','25'] and [x['id'] for x in fs['rows']]==ids,'Findings scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 for k in ['agenda_ref','predecessor_preservation_ref','prior_register_metadata_ref']:verify(fs[k])
 need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No upgrade to law or individual exercise')
 t=fs['edition_metadata'];need(t==aa['edition_metadata_transcription'],'Metadata transcription agreement')
 need(t['series_id']=='C2011A00012' and t['compilation_id']=='C2024C00461' and t['compilation_number']==25 and t['effective_from']=='2024-10-14' and t['previous_compilation_id']=='C2024C00284' and t['previous_effective_to']=='2024-10-13' and t['series_lists_as_latest'],'Edition metadata')
 priorfields=read(P/'findings.json')['registered_fields'];pd=priorfields['provider_decision'];cd=priorfields['credential_decision'];dates=[pd['decision_date'],pd['effective_date'],cd['first_decision_date_in_note'],cd['first_effective_date_in_note'],cd['headline_last_decision_date'],cd['headline_last_effective_date']]
 need(t['dates_compared']==dates and all(date.fromisoformat(x)>=date.fromisoformat(t['effective_from']) for x in dates) and t['metadata_matches_all_six_dates'],'Temporal mapping')
 need(t['amendment_metadata']=={'id':'C2024A00039','schedule':15,'items':[17,18,33]} and not t['body_read'] and not t['s39_s56_text_verified'] and not t['amending_act_or_commencement_text_read'],'Unverified body/amendment scope')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_stops_preserved','series_metadata_and_legislative_body_separated','decision_dates_and_effect_dates_separated','technical_failure_and_denial_separated','failed_target_stopped_without_recovery','review_and_individual_outcome_gaps_preserved'];negative=['historical_s39_s56_text_verified','original_decisions_or_actual_delegation_verified','actual_review_stay_or_individual_outcomes_verified','private_student_or_USI_records_accessed','browser_or_underlying_API_used','restricted_annexures_accessed','source_bytes_saved','visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==2 and sl['query_calls']==1 and sl['unique_primary_targets']==2 and sl['readable_primary_records']==1 and sl['guarded_source_operations']==2 and len(sl['failed_source_requests'])==1 and sl['failed_source_requests'][0]['url']==body and sl['technical_failed_request_attempts']==1,'Bounded search and failure')
 for k in ['new_access_denials','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_or_uncertain_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry']+[body] and len(nxt['do_not_blindly_retry'])==88 and nxt['new_stopped_sources']==[body],'Stop extension')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==2 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Aliases/domain preserved')
 b=nxt['source_specific_blocker'];need(b['target']==body and b['status']=='technical_failure_stopped' and b['attempts']==1 and not b['retry_or_alternate_recovery'],'Exact blocker')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==87 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==sl['failed_source_requests'],'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==len({x['url'] for x in ops})==2 and {x['url'] for x in ops}==urls,'Source operations')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])
 for x in ops:
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==87,'Guarded request')
 hv=read(R/'power-map/handover-overnight-v111.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3349 and hv['local_links_checked']==778,'H111 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H111 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'primary_targets':2,'readable_primary_metadata_records':1,'source_operations_preflight_checked':2,'manual_locators':4,'queries':2,'query_calls':1,'new_access_denials':0,'technical_failed_request_attempts':1,'failed_requests_repeated':0,'new_stopped_primary_targets':1,'retained_total_stopped_primary_targets':88,'retained_total_equivalent_aliases':2,'accepted_bounded_findings':5,'handover_links_rechecked':778,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'restricted_annexures_accessed':False,'private_student_or_USI_records_accessed':False,'historical_s39_s56_text_verified':False,'metadata_matches_all_six_dates':True,'pending_or_uncertain_actions':False,'limits':['Scoped inventory, not whole workspace/live database or independent legal/individual-outcome assurance.','Primary series identifies C25/C2024C00461 from14October2024 matching prior register dates, not original decisions or special application/transitional rules.','Compilation reader failed once without HTTP/authentication status; newly stopped, no retry/alternate recovery. Historical s39/s56 wording, conditions, notice/effect/delegation and review powers remain unverified.','No original decisions, actual tribunal review/stay, first-publication metadata, private student/USI records, implementation or downstream outcomes.','No browser/API/download, source archive or visual review. All inherited holds/gates/source restrictions/gaps preserved.','Mode2 assistant acceptance of bounded metadata/gap findings, not individual user/independent legal review or canonical application.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
