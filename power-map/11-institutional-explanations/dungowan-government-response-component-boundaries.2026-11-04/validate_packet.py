"""Scoped Dungowan government-response/component-boundary and preservation checks; no network calls."""
from pathlib import Path
import hashlib,json,re,sys,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'infrastructure-australia-dungowan-assessment-boundaries.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3506,'Scoped inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_waratah_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};need(len(urls)==len(sids)==len(ss)==4,'Four original government publications')
 need(sids=={'NSW-response','planning-record','Commonwealth-budget','joint-pipeline-release'} and all(x['substantive_content_read'] for x in ss),'Readable official text/metadata')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'No claimed archival')
 need(next(x['pdf_total_pages'] for x in ss if x['id']=='Commonwealth-budget')==230 and next(x['url'] for x in ss if x['id']=='Commonwealth-budget').startswith('https://archive.budget.gov.au/2023-24/'),'Original Budget identity')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==8 and aa['visual_review']==[],'Eight locators, no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and not x['source_hash_bound'],'Locator integrity')
 fs=read(D/'findings.json');ids=['DR'+str(i) for i in range(1,9)];need(fs['research_only'] and fs['original_agenda_section']=='3' and [x['id'] for x in fs['rows']]==ids,'Finding scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 for k in ['agenda_ref','predecessor_preservation_ref']:verify(fs[k])
 need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No exercise or policy upgrade')
 t=fs['source_fields'];need(t['NSW_response_publication_date']=='2023-05-10' and t['Commonwealth_budget_year']=='2023-24' and t['Commonwealth_Dungowan_amount_not_proceeding_AUD_million']==595 and t['Commonwealth_Dungowan_years']==7 and t['Commonwealth_Dungowan_start_year']=='2026-27' and t['NSW_anticipated_saving_AUD_million']==632,'Separate State and Commonwealth fiscal/date scopes')
 need(t['joint_pipeline_release_date']=='2023-08-11' and t['reported_pipeline_cost_AUD_million']==55 and t['reported_pipeline_length_km']==21 and t['reported_pipeline_capacity_ML_per_day']==22 and t['planning_header_status']=='Withdrawn','Separate pipeline and planning metadata')
 need(not t['actual_commissioning_handover_or_cash_verified'] and not t['exclusive_or_counterfactual_IA_causation_verified'] and fs['rows'][3]['claim_type']=='project_component_boundary' and fs['rows'][4]['claim_type']=='reported_completion_not_commissioning_or_outcome' and fs['rows'][6]['claim_type']=='documented_invocation_not_causal_attribution','Component, stage and causal boundaries')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_stops_and_extra_restrictions_preserved','independent_government_response_authorship_identified','assessment_budget_state_and_planning_records_separated','dam_and_pipeline_components_separated','budget_savings_and_actual_cash_separated','reported_completion_and_commissioning_separated','public_acknowledgement_and_causation_separated','public_submissions_not_used_as_agency_findings']
 negative=['original_funding_termination_or_withdrawal_instrument_read','actual_cash_commissioning_handover_or_outcome_verified','exclusive_IA_causation_verified','private_records_or_portal_login_accessed','confidential_report_or_participant_material_accessed','source_bytes_saved','visual_review_completed','browser_or_underlying_API_used','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==4 and sl['query_calls']==2 and sl['unique_primary_targets']==4 and sl['readable_primary_publications']==4 and sl['guarded_source_operations']==4 and sl['failed_source_requests']==[],'Search coverage')
 for k in ['technical_failed_request_attempts','new_access_denials','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_or_uncertain_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 need(sl['visual_pages_requested']==0,'No visual request or previous rendering retry')
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry'] and len(nxt['do_not_blindly_retry'])==95 and nxt['new_stopped_sources']==[],'Stop extension')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==4 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Aliases/domain preserved')
 need(nxt['source_specific_blocker'] is None,'No new source blocker')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==95 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==sl['failed_source_requests'],'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==4 and len({x['url'] for x in ops})==4 and {x['url'] for x in ops}==urls,'Four guarded operations')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])|{x['url'] for x in pf['additional_current_task_restrictions']}|{pf['related_copy_restriction']['url']}
 for i,x in enumerate(ops):
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==95 and x['aliases_at_preflight']==4 and x['additional_restrictions_checked']==len(on['additional_current_task_restrictions']) and x['outcome'],'Guarded request')
 need(pf['additional_current_task_restrictions']==on['additional_current_task_restrictions']==nxt['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route']==nxt['related_unrequested_policy_copy_route'],'Extra/copy restrictions preserved')
 need(nxt['unavailable_visual_requests']==on['unavailable_visual_requests']==pf['unavailable_visual_requests_preserved'],'Inherited rendering limits unchanged')
 hv=read(R/'power-map/handover-overnight-v122.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3503 and hv['local_links_checked']==866,'H122 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H122 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'primary_publications':4,'unique_primary_targets':4,'source_operations_preflight_checked':4,'manual_locators':8,'queries':4,'query_calls':2,'new_access_denials':0,'technical_failed_request_attempts':0,'visual_pages_requested':0,'visual_pages_inspected':0,'failed_requests_repeated':0,'new_stopped_primary_targets':0,'retained_total_stopped_primary_targets':95,'retained_total_equivalent_aliases':4,'accepted_bounded_findings':8,'handover_links_rechecked':866,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'related_copy_recovery_exclusion_preserved':True,'inherited_unavailable_visual_requests_preserved':True,'confidential_report_or_participant_material_accessed':False,'source_bytes_or_visual_review':False,'original_funding_or_withdrawal_instrument_verified':False,'actual_cash_commissioning_handover_or_outcome_verified':False,'exclusive_IA_causal_effect_verified':False,'public_submissions_used_as_agency_findings':False,'pending_or_uncertain_actions':False,'limits':['Scoped inventory, public response/Budget and selected planning metadata, not whole workspace/live database or independent legal/financial/engineering assurance.','Government authorship independent of IA, not independent audit of its own claims. Explicit IA invocation not sole/counterfactual causation or a binding assessor veto.','State anticipated saving and Commonwealth future budget measure have different scopes; not audited actual saving, refund, expenditure, settled shares or original termination instruments.','Dam disposition is not cessation of every pipeline. Reported pipeline completion coexists with ongoing testing/prospective commissioning/connections/handover; actual transfer, flow and measured benefit unverified.','Planning Withdrawn header not exact event date or original instrument. Public submissions not used as agency findings. No portal login, visual request, bytes/archive, browser/API, contact/upload or external action.','All inherited source/visual stops and extra/copy restrictions retained. Assistant mode2 acceptance, not individual user/independent review, policy adoption, canonical application or hold release.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
