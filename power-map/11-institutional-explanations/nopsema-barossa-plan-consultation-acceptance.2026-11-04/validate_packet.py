"""Scoped preservation and decision/consultation/notification evidence checks."""
from pathlib import Path
import hashlib,json,sys,re,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'esafety-historical-act-bose-verification.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3156,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_barossa_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};need(len(ss)==len(urls)==len(sids)==3 and all(x['substantive_content_read'] for x in ss),'Three readable targets')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss) and next(x for x in ss if x['id']=='reasons')['PDF_total_pages']==63,'Reference-only selected text')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aa['manual_rows'])==len(aids)==9 and aa['visual_review']==[] and aa['selected_anchor_PDF_pages']==[1,2,3,28,29,30,50,51,58,59],'Nine locators and selected pages')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and x['observation'] and not x['source_hash_bound'] and set(x['pdf_pages'])<=set(aa['selected_anchor_PDF_pages']),'Locator limits')
 fs=read(D/'findings.json');ids=['BR'+str(i) for i in range(1,10)];need(fs['research_only'] and fs['original_agenda_section']=='3' and fs['cross_reference_agenda_sections']==['11','18','25'] and [x['id'] for x in fs['rows']]==ids,'Findings scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 verify(fs['agenda_ref']);verify(fs['predecessor_preservation_ref']);need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No positive law/delegation/outcome inference')
 t=fs['case_identifiers'];need(t['titleholder']=='Santos NA Barossa Pty Ltd' and t['ACN']=='109974932' and t['activity_id']=='458' and t['EP_assessment_id']=='6773' and t['plan_document']=='BAD-200-0003' and t['plan_revision']==6 and t['petroleum_licence']=='NT/L1','Identity/plan distinctions')
 need(t['plan_revision_date']=='2023-11-15' and t['initial_submission_date']=='2021-10-06' and t['earlier_acceptance_date']=='2022-03-14' and t['reported_set_aside_decision_date']=='2022-09-21' and t['acceptance_date']=='2023-12-15' and t['reasons_date']=='2024-01-04','Plan/decision/reasons timeline')
 need(t['reasons_internal_document']=='A1036721' and t['download_identifier']=='A1048236' and t['reported_activity_start']=='2024-01-13' and t['reported_activity_stop']=='2025-11-02' and t['reported_dates_based_on_titleholder_notifications'] and not t['original_judgments_read'],'Identifier and notified-date provenance')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority/holds')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_stops_preserved','operator_titleholder_project_and_co_venturers_separated','plan_decision_reasons_and_notification_dates_separated','regulator_assessment_separated_from_independent_law','consultation_assessment_separated_from_consent_and_causation','reported_dates_and_commitments_separated_from_actual_outcomes'];negative=['original_historical_law_delegation_or_judgments_verified','actual_payment_compliance_production_or_environmental_outcomes_verified','restricted_annexures_accessed','source_bytes_saved','visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==2 and sl['query_calls']==1 and sl['unique_opened_primary_targets']==3 and sl['guarded_source_operations']==6 and sl['substantive_source_records_read']==3 and sl['original_reasons_records_read']==1,'Coverage')
 need(sl['failed_source_requests']==[],'No failures')
 for k in ['technical_failed_request_attempts','new_access_denials','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_or_uncertain_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry'] and len(nxt['do_not_blindly_retry'])==77 and nxt['new_stopped_sources']==[],'Stop inheritance')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==2 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Aliases/domain')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==77 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==[],'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==6 and {x['url'] for x in ops}==urls and sum(x['url']=='https://docs.nopsema.gov.au/A1048236' for x in ops)==4,'Source operations')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])
 for x in ops:
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==77,'Guarded request')
 hv=read(R/'power-map/handover-overnight-v97.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3153 and hv['local_links_checked']==666,'H97 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H97 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'unique_requested_primary_targets':3,'source_operations_preflight_checked':6,'substantive_source_records_read':3,'original_reasons_records_read':1,'manual_locators':9,'queries':2,'new_access_denials':0,'technical_failed_request_attempts':0,'failed_requests_repeated':0,'new_stopped_primary_targets':0,'retained_total_stopped_primary_targets':77,'retained_total_equivalent_aliases':2,'accepted_bounded_findings':9,'handover_links_rechecked':666,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'restricted_annexures_accessed':False,'pending_or_uncertain_actions':False,'limits':['Scoped inventory, not whole workspace/live database.','Selected original regulator reasons and two agency records, not full EP, original statutes/delegation/judgments, signed acceptance or current-procedure audit.','Consultation assessment is not consent/causal influence; financial-assurance/reporting commitments and titleholder-notified dates not verified funds/compliance/production/outcomes.','Reference-only selected text, no bytes/hash/archive/download/extraction/visual/signature review.','Mode2 assistant research acceptance, not individual user/independent review or canonical application.'],'packet_files':outputs}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
