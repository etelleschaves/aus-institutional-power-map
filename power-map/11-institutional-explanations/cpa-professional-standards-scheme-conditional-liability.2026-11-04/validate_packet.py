"""Scoped CPA conditional-liability scheme checks; no network calls or excluded-artifact access."""
from pathlib import Path
import hashlib,json,re,sys,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'udi-original-legal-framework-phasing-check.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3786,'Scoped inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_apco_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};need(len(urls)==len(ss)==4 and sids=={'PSC-index','PSC-approval','CPA-guidance','scheme-text'},'Four exact source identities')
 need(all(x['substantive_content_read'] and not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Public read text, no archive claim')
 need(ss[-1]['pdf_pages']==6 and ss[-1]['resolved_url'].replace('(2025-2030)','%282025-2030%29')==ss[-1]['url'],'Successful PDF redirect scope')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==9 and aa['visual_review']==[],'Nine text locators, no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and not x['source_hash_bound'],'Locator integrity')
 fs=read(D/'findings.json');ids=['CP'+str(i) for i in range(1,9)];need(fs['research_only'] and fs['original_agenda_section']=='13' and [x['id'] for x in fs['rows']]==ids,'Finding scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 for k in ['agenda_ref','predecessor_preservation_ref']:verify(fs[k])
 need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No individual exercise/implementation or policy upgrade')
 t=fs['source_fields'];need(t['Council_report_published']=='2025-05-20' and t['Council_reported_approval']=='2025-05-09' and t['current_index_term']=='2025-2030' and t['previous_extension_reported_through']=='2025-08-20','Attributed approval/index dates')
 need(t['CPA_table_common_start']=='2025-08-21' and t['CPA_table_common_end']=='2030-08-20' and t['scheme_clause_6_1_2_ACT_SA_notice_qualification'],'Operator table and original-text qualifications preserved')
 need(t['scheme_clause_4_1_damages_threshold_AUD']==2000000 and not t['threshold_is_universal_cap'] and t['court_insurance_conditions_in_scheme'] and t['CPA_exemption_and_higher_ceiling_discretion_described'] and not t['scheme_is_insurance'] and t['PDF_pages']==6 and t['visual_pages_inspected']==0,'Conditional limit not actual coverage or insurance')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_restrictions_and_BEEC_uncertainty_preserved','association_membership_participation_insurance_and_court_limit_separated','ACT_SA_notice_qualification_and_operator_table_both_preserved','powers_undertakings_and_outcomes_separated','unavailable_screenshots_recorded_without_repeat'];negative=['original_Gazette_notices_and_complete_historical_law_verified','individual_coverage_discretionary_exercise_compliance_payment_or_outcomes_verified','private_member_claim_or_portal_record_accessed','source_bytes_saved','visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==3 and sl['query_calls']==2 and sl['unique_primary_targets']==4 and sl['readable_primary_publications']==4 and sl['guarded_source_operations']==5,'Bounded coverage')
 for k in ['new_access_denials','technical_failed_request_attempts','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages_inspected']:need(sl[k]==0,'Attempts '+k)
 need(sl['failed_source_requests']==[] and sl['visual_pages_requested']==4 and sl['screenshot_calls']==1,'Readable bodies; single uninspectable screenshot call')
 vis=sl['new_unavailable_visual_requests'];need(len(vis)==1 and vis[0]['url']==ss[-1]['url'] and vis[0]['pdf_zero_based_pages_requested']==[1,2,3,4] and vis[0]['physical_pages_requested']==[2,3,4,5] and vis[0]['calls']==1 and not vis[0]['inspectable_images_returned'] and not vis[0]['visual_review_completed'] and not vis[0]['repeated'],'Truthful rendering limit')
 for k in ['pending_current_task_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 need(sl['inherited_BEEC_download_outcome_uncertain'],'Prior transfer uncertainty retained')
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry'] and len(nxt['do_not_blindly_retry'])==105 and nxt['new_stopped_sources']==[] and nxt['new_stop_details']==[] and nxt['source_specific_blocker'] is None,'All 105 stops preserved; no new body failure')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==4 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[] and nxt['certificate_download_outcome_uncertain'],'Aliases/domain/transfer preserved')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==105 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==[],'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==5 and {x['url'] for x in ops}==urls|{ss[-1]['resolved_url']},'Four read targets plus rendering operation')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])|{x['url'] for x in pf['additional_current_task_restrictions']}|{pf['related_copy_restriction']['url']}
 for x in ops:
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==105 and x['aliases_at_preflight']==4 and x['additional_restrictions_checked']==2 and x['outcome'],'Guarded source operation')
 need(pf['additional_current_task_restrictions']==on['additional_current_task_restrictions']==nxt['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route']==nxt['related_unrequested_policy_copy_route'],'Extra/copy restriction')
 need(pf['unavailable_visual_requests_preserved']==on['unavailable_visual_requests'] and nxt['unavailable_visual_requests']==on['unavailable_visual_requests']+vis,'Rendering limits inherited and appended, not failed body')
 hv=read(R/'power-map/handover-overnight-v142.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3783 and hv['local_links_checked']==1026 and hv['inherited_BEEC_download_outcome_uncertain'],'H142 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H142 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'source_identities':4,'readable_primary_publications':4,'source_operations_preflight_checked':5,'manual_locators':9,'queries':3,'query_calls':2,'new_access_denials':0,'technical_failed_request_attempts':0,'visual_pages_requested':4,'visual_pages_inspected':0,'screenshot_calls':1,'new_unavailable_visual_requests':vis,'failed_requests_repeated':0,'new_stopped_primary_targets':0,'retained_total_stopped_primary_targets':105,'retained_total_equivalent_aliases':4,'accepted_bounded_findings':8,'handover_links_rechecked':1026,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'related_copy_recovery_exclusion_preserved':True,'inherited_unavailable_visual_requests_preserved':True,'scheme_text_read_but_original_Gazette_notices_and_full_historical_law_unverified':True,'ACT_SA_notice_qualification_and_operator_table_preserved':True,'individual_coverage_discretionary_exercise_compliance_payment_or_outcomes_verified':False,'private_member_claim_or_portal_record_accessed':False,'inherited_BEEC_download_outcome_uncertain':True,'pending_current_task_actions':False,'limits':['Four public primary publications, including selected six-page scheme text; no original Gazette, Minister-notice, complete historical law/Commonwealth prescription or individual claim verification.','CPA association/membership, scheme participation, insurance/court conditions and actual coverage/payment/outcomes remain distinct. Threshold is not universal cap; ACT/SA notice qualification retained with operator date table.','Four screenshots returned references without inspectable images; no visual review or repeated request. Text remains readable; no new body failure/stop. No source bytes/archive or private member/claim/portal access.','Scoped inventory/links, not whole-workspace/live-database or independent legal assurance. Assistant mode 2 research acceptance, not individual user/independent review, policy adoption, canonical application or hold release. All inherited restrictions/gaps and BEEC uncertainty remain.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
