"""Scoped preservation and Wing historical aviation edition and access limits checks."""
from pathlib import Path
import hashlib,json,sys,re,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'casa-wing-act-permissions-response.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3310,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_naif_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};need(len(ss)==len(urls)==len(sids)==5 and sum(x['substantive_content_read'] for x in ss)==2 and all(x['content_scope']==('metadata_only' if x['substantive_content_read'] else 'unavailable_body') for x in ss),'Two readable primary metadata records and three unread bodies')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Reference-only sources')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aa['manual_rows'])==len(aids)==4 and aa['visual_review']==[],'Four metadata/context locators, no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and x['observation'] and x['pdf_pages']==[] and not x['source_hash_bound'],'Locator limits')
 fs=read(D/'findings.json');ids=['AL'+str(i) for i in range(1,7)];need(fs['research_only'] and fs['original_agenda_section']=='3' and fs['cross_reference_agenda_sections']==['4','11','25'] and [x['id'] for x in fs['rows']]==ids,'Findings scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 verify(fs['agenda_ref']);verify(fs['predecessor_preservation_ref']);need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No original instrument, cash or performance inference')
 t=fs['source_fields'];need(t['Act_early_compilation_id']=='C2016C01097' and t['Act_early_compilation_number']==61 and t['Act_early_interval']==['2016-11-17','2019-11-06'] and t['Act_later_compilation_id']=='C2019C00320' and t['Act_later_compilation_number']==62 and t['Act_later_interval']==['2019-11-07','2020-12-17'],'Verified compilation metadata')
 need(t['amending_Act_id_in_metadata']=='C2019A00099' and t['amending_item_in_metadata']=='Schedule1 item1','Metadata amendment identifier only')
 need(not any(t[k] for k in ['historical_Act_body_read','historical_CASR_edition_or_body_verified','amending_Act_body_read','exact_s9A_change_verified','Government_response_exact_day_or_compilation_assignment_verified','stopped_original_exemption_requested']),'No unobserved body, provision, day or exemption access')
 from datetime import date
 lo,hi=map(date.fromisoformat,t['Act_early_interval']);need(all(lo<=date.fromisoformat(day)<=hi for day in ['2019-02-27','2019-03-08','2019-04-05','2019-07-01','2019-07-31']),'Early-event interval mapping')
 need(date.fromisoformat(t['Act_early_interval'][1]).toordinal()+1==date.fromisoformat(t['Act_later_interval'][0]).toordinal() and date(2019,11,1)<=hi<date(2019,11,30),'Adjacent transition and month-only ambiguity')
 need(read(P/'findings.json')['source_fields']['Government_response_month']=='2019-11','Predecessor month scope')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_stops_preserved','edition_metadata_and_legal_body_separated','early_events_and_November_transition_separated','response_month_not_assigned_unverified_exact_day','general_framework_and_Wing_exercise_separated','stopped_exemption_untouched','three_failed_bodies_stopped'];negative=['full_historical_framework_or_exact_provisions_verified','actual_delegation_current_permission_compliance_or_outcomes_verified','restricted_annexures_accessed','source_bytes_saved','visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');failed=['https://www.legislation.gov.au/C2016C01097','https://www.legislation.gov.au/F1998B00220/2019-04-05/text','https://www.legislation.gov.au/C2019A00099/asmade/text'];failures=sl['failed_source_requests'];need(len(sl['queries'])==6 and sl['query_calls']==3 and sl['unique_opened_primary_targets']==5 and sl['guarded_source_operations']==5 and sl['readable_Register_metadata_records']==2 and sl['historical_legal_bodies_read']==0,'Search coverage')
 need(len(failures)==3 and [x['url'] for x in failures]==failed and all(x['failure_type']=='reader_unavailable' and x['attempts']==1 and not x['denial'] and not x['retried'] for x in failures),'Three stopped bodies, no HTTP/status or retry inference')
 need(sl['technical_failed_request_attempts']==3,'Three technical attempts')
 for k in ['new_access_denials','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_or_uncertain_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry']+failed and len(nxt['do_not_blindly_retry'])==87 and nxt['new_stopped_sources']==failures,'Stop inheritance')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==2 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Aliases and domain')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked_initially']==84 and pf['stops_after_first_two_failures']==86 and pf['stops_after_all_failures']==87 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==failures,'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==5 and {x['url'] for x in ops}==urls,'Source operations')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])
 for i,x in enumerate(ops):
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==(84 if i<4 else 86) and not(i>3 and x['url'] in failed[:2]),'Guarded request')
 hv=read(R/'power-map/handover-overnight-v108.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3307 and hv['local_links_checked']==754 and hv['pre_delivery_prose_correction'],'H108 receipt and recorded draft correction')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H108 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'unique_requested_primary_targets':5,'source_operations_preflight_checked':5,'readable_Register_metadata_records':2,'historical_legal_bodies_read':0,'historical_verification_complete':False,'manual_locators':4,'queries':6,'new_access_denials':0,'technical_failed_request_attempts':3,'failed_requests_repeated':0,'new_stopped_primary_targets':3,'retained_total_stopped_primary_targets':87,'retained_total_equivalent_aliases':2,'accepted_bounded_findings':6,'handover_links_rechecked':754,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'restricted_annexures_accessed':False,'stopped_original_exemption_requested':False,'pending_or_uncertain_actions':False,'limits':['Scoped inventory, not whole workspace/live database or substantive legal verification.','Act C61/C62 intervals and CASR authorising-series relationship verified from two metadata records; no historical legal body read.','C61 body, CASR target-date body and independent2019 amending Act each unavailable once, stopped without recovery. No explicit HTTP/authentication status supplied.','Early-event interval mapping does not establish exact provisions or compliance; November response month spans the6/7November transition and is not assigned an unverified day/version.','Original2019 instrument, actual delegation/current permission/compliance and outcomes remain unverified; stopped exemption untouched. No source bytes/archive or visual review.','Mode2 assistant acceptance is limited to metadata/qualifications/recommendation, not individual user/independent review or canonical application.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
