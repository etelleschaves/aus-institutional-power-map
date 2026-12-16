"""Scoped Swimming integrity adoption/complaint-route and preservation checks; no network calls."""
from pathlib import Path
import hashlib,json,re,sys,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'waratah-2025-sips-annual-adjustment.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3464,'Scoped inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_waratah_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};need(len(urls)==len(sids)==len(ss)==5,'Five unique primary publications')
 need(sids=={'adoption-table','SIA-blog','response','sport-policy-account','2026-update'} and all(x['substantive_content_read'] for x in ss),'Five readable institutional accounts')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'No claimed archival')
 need(all(x['url'].startswith('https://www.sportintegrity.gov.au/') or x['url'].startswith('https://www.swimming.org.au/') for x in ss),'Primary source hosts')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==8 and aa['visual_review']==[],'Eight locators, no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and not x['source_hash_bound'],'Locator integrity')
 fs=read(D/'findings.json');ids=['SI'+str(i) for i in range(1,9)];need(fs['research_only'] and fs['original_agenda_section']=='70' and [x['id'] for x in fs['rows']]==ids,'Finding scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 for k in ['agenda_ref','predecessor_preservation_ref']:verify(fs[k])
 need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No exercise or policy upgrade')
 t=fs['source_fields'];need(t['SIA_table_Swimming_commencement']=='2022-06-15' and t['SIA_profile_reported_adoption_month']=='2022-03' and t['SIA_profile_reported_effect_date']=='2022-06-01' and t['Swimming_response_reported_implementation']=='2022-06-15','Conflicting source dates retained')
 need(t['SIA_profile_publication']=='2024-10-28' and t['Swimming_policy_page_reported_effect']=='2024-01-01' and t['SIA_template_update_publication']=='2026-07-24' and t['SIA_template_update_adoption_deadline']=='2027-04-30','Dated accounts and future transition distinguished')
 need(all(t[k] is False for k in ['conflicting_2022_dates_resolved','original_Board_resolution_constitution_or_full_adopted_policy_read','Swimming_2026_template_adoption_verified']),'No original-instrument or adoption upgrade')
 need(fs['rows'][0]['claim_type']=='unresolved_adoption_timing' and fs['rows'][3]['claim_type']=='declared_split_complaint_routes' and fs['rows'][5]['claim_type']=='template_transition_not_sport_adoption','Timing, routing and adoption boundaries')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_stops_preserved','institutional_accounts_attributed','constitutional_membership_and_statutory_delegation_separated','complaint_routing_and_case_exercise_separated','date_conflict_preserved','template_publication_and_sport_adoption_separated','confidential_report_and_participant_material_not_accessed']
 negative=['original_Board_constitution_or_full_adopted_policy_read','historical_law_or_actual_delegation_verified','individual_case_or_safety_outcome_verified','private_records_accessed','source_bytes_saved','visual_review_completed','browser_or_underlying_API_used','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==3 and sl['query_calls']==3 and sl['unique_primary_targets']==5 and sl['readable_primary_publications']==5 and sl['guarded_source_operations']==8 and sl['failed_source_requests']==[],'Search coverage')
 for k in ['technical_failed_request_attempts','new_access_denials','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_or_uncertain_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry'] and len(nxt['do_not_blindly_retry'])==94 and nxt['new_stopped_sources']==[],'Stop extension')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==4 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Aliases/domain preserved')
 need(nxt['source_specific_blocker'] is None,'No new source blocker')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==94 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==sl['failed_source_requests'],'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==8 and len({x['url'] for x in ops})==5 and {x['url'] for x in ops}==urls,'Eight guarded operations')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])
 for i,x in enumerate(ops):
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==94 and x['aliases_at_preflight']==4 and x['outcome'],'Guarded request')
 hv=read(R/'power-map/handover-overnight-v119.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3461 and hv['local_links_checked']==842,'H119 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H119 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'primary_publications':5,'unique_primary_targets':5,'source_operations_preflight_checked':8,'manual_locators':8,'queries':3,'query_calls':3,'new_access_denials':0,'technical_failed_request_attempts':0,'failed_requests_repeated':0,'new_stopped_primary_targets':0,'retained_total_stopped_primary_targets':94,'retained_total_equivalent_aliases':4,'accepted_bounded_findings':8,'handover_links_rechecked':842,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'confidential_report_or_participant_material_accessed':False,'source_bytes_or_visual_review':False,'date_conflict_resolved':False,'statutory_delegation_or_case_enforcement_verified':False,'Swimming_2026_template_adoption_verified':False,'independent_safety_or_causal_outcomes_verified':False,'pending_or_uncertain_actions':False,'limits':['Scoped inventory and selected public HTML/text, not whole workspace/live database or independent legal, implementation or safety assurance.','Institutional adoption/routing/delivery/template accounts remain attributed. Original constitution, Board records, full adopted policy/CDDP, statutory grant and individual case instruments unread.','1/15June2022 source-date discrepancy unresolved;2024sport page and2026template transition not merged or upgraded to exact current policy/adoption verification.','No confidential full report, participant material, complaint/health files, private portal, source bytes/hash/archive, PDF/visual audit, browser/private API, contact or upload.','No new failure/retry/recovery or stopped-target request. Assistant mode2 acceptance, not individual user/independent review, policy adoption, canonical application or hold release. All inherited gaps remain.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
