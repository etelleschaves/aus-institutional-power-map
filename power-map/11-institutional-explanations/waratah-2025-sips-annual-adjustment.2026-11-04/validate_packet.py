"""Scoped2025Waratah annual adjustment and preservation checks; no network calls."""
from pathlib import Path
import hashlib,json,re,sys,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'waratah-original-aer-sips-determination.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3450,'Scoped inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_waratah_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};need(len(urls)==len(sids)==len(ss)==3,'Three unique primary targets')
 need(sids=={'decision','overview','proposal'} and all(x['substantive_content_read'] for x in ss),'Three readable publications')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'No claimed archival')
 pdf=next(x for x in ss if x['id']=='proposal');need(pdf['url'].startswith('https://www.aer.gov.au/system/files/') and pdf['pdf_total_pages']==5 and pdf['document_date']=='2025-03-28','Public applicant document identity')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==7 and aa['visual_review']==[],'Seven locators, no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and not x['source_hash_bound'],'Locator integrity')
 fs=read(D/'findings.json');ids=['WA'+str(i) for i in range(1,8)];need(fs['research_only'] and fs['original_agenda_section']=='3' and [x['id'] for x in fs['rows']]==ids,'Finding scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 for k in ['agenda_ref','predecessor_preservation_ref']:verify(fs[k])
 need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No exercise or policy upgrade')
 t=fs['source_fields'];need(t['proposal_submission_date']=='2025-03-28' and t['AER_recorded_acceptance_date']=='2025-05-12' and t['applicant_calculation_milestone_date']=='2025-03-28' and not t['calculation_date_is_verified_operating_date'],'Separate submission, decision and calculation events')
 need(t['regulator_public_decision_read'] and t['public_redactions_preserved'] and all(t[k] is False for k in ['separate_signed_decision_read','updated_schedule_published_on_reviewed_decision_page','original_Gazette_requested_or_read','numbering_crosswalk_verified']),'Public account and unverified instrument/crosswalk boundaries')
 need(fs['rows'][3]['claim_type']=='proposal_parameter_not_operating_event' and fs['rows'][4]['claim_type']=='unresolved_identifier_context' and not t['calculation_date_is_verified_operating_date'] and not t['numbering_crosswalk_verified'],'Parameter and identifier boundaries')
 verify(aa['inherited_comparison_ref'])
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_stops_preserved','regulator_assessment_attributed','proposal_parameters_and_operating_events_separated','amount_payable_and_actual_cash_separated','public_redactions_preserved','numbering_context_gap_retained','Gazette_and_equivalent_encodings_not_requested']
 negative=['historical_statutory_editions_verified','separate_signed_decision_or_updated_schedule_read','numbering_crosswalk_verified','private_records_accessed','redacted_content_recovered','source_bytes_saved','visual_review_completed','browser_or_underlying_API_used','actual_financing_ownership_payment_operation_or_outcomes_verified','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==1 and sl['query_calls']==1 and sl['unique_primary_targets']==3 and sl['readable_primary_publications']==3 and sl['guarded_source_operations']==3 and sl['failed_source_requests']==[],'Search coverage')
 for k in ['technical_failed_request_attempts','new_access_denials','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_or_uncertain_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry'] and len(nxt['do_not_blindly_retry'])==94 and nxt['new_stopped_sources']==[],'Stop extension')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==4 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Aliases/domain preserved')
 need(bool(nxt['source_specific_blocker']),'Gazette gap retained')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==94 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==sl['failed_source_requests'],'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==3 and len({x['url'] for x in ops})==3 and {x['url'] for x in ops}==urls,'Three guarded operations')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])
 for i,x in enumerate(ops):
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==94 and x['aliases_at_preflight']==4 and x['outcome'],'Guarded request')
 hv=read(R/'power-map/handover-overnight-v118.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3447 and hv['local_links_checked']==834,'H118 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H118 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'primary_publications':3,'unique_primary_targets':3,'source_operations_preflight_checked':3,'manual_locators':7,'queries':1,'query_calls':1,'new_access_denials':0,'technical_failed_request_attempts':0,'failed_requests_repeated':0,'new_stopped_primary_targets':0,'retained_total_stopped_primary_targets':94,'retained_total_equivalent_aliases':4,'accepted_bounded_findings':7,'handover_links_rechecked':834,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'Gazette_or_equivalent_encodings_requested':False,'public_redactions_preserved':True,'source_bytes_or_visual_review':False,'proposal_calculation_dates_upgraded_to_actual_milestones':False,'amount_payable_upgraded_to_actual_cash':False,'numbering_crosswalk_verified':False,'actual_financing_ownership_payment_operation_or_outcomes_verified':False,'pending_or_uncertain_actions':False,'limits':['Scoped inventory and selected public text, not whole workspace/live database or independent legal/financial/engineering assurance.','Regulator decision account and applicant calculation convention are attributed; no separate signed decision, confidential updated schedule, unread attachments A–I or original contract inspected.','No historical-law/delegation, executed financing/control, actual cash, operating-compliance or causal-outcome verification. Numbering crosswalk remains unresolved.','No new failure/retry/recovery or Gazette request, source bytes/hash/archive, complete PDF/visual audit, browser/private API, contact/upload or external action.','Assistant mode2 research acceptance, not individual user/independent review, canonical application, policy adoption or hold release. All inherited gaps remain.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
