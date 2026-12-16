"""Scoped Social Traders Victorian procurement recognition checks; no network calls or excluded-artifact access."""
from pathlib import Path
import hashlib,json,re,sys,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'ipp-award-totals-public-reporting-methods.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3730,'Scoped inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_apco_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss};u='https://assets.socialtraders.com.au/downloads/RISE25_data_pack_October2025.pdf';need(len(urls)==len(ss)==4 and sids=={'operator-PDF','overview','fact-sheet','tactics'},'Four exact source identities')
 need(sum(x['substantive_content_read'] for x in ss)==3 and all(x['substantive_content_read']==(x['id']!='operator-PDF') for x in ss) and ss[0]['url']==u and ss[0]['observed_HTTP_status']==502,'Three readable pages and unread502body')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'No archive claim')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==8 and aa['visual_review']==[],'Eight HTML locators, no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and not x['source_hash_bound'],'Locator integrity')
 fs=read(D/'findings.json');ids=['ST'+str(i) for i in range(1,9)];need(fs['research_only'] and fs['original_agenda_section']=='13' and [x['id'] for x in fs['rows']]==ids,'Finding scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 for k in ['agenda_ref','predecessor_preservation_ref']:verify(fs[k])
 need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No individual exercise/implementation or policy upgrade')
 t=fs['source_fields'];need(t['overview_updated']=='2024-11-19' and t['fact_sheet_updated']=='2023-09-27' and t['tactics_updated']=='2025-08-25' and t['reported_Map_for_Impact_decommission_date']=='2023-06-30','Attributed page/change dates')
 need(t['social_enterprise_category_requires_certification_AND_Victorian_operation_premises'] and not t['universal_certifier_gate_for_all_suppliers_established'] and t['direct_and_indirect_mainstream_routes_distinct'],'Recognition/category/stage limits')
 need(t['original_operator_PDF_HTTP_status']==502 and not t['original_operator_PDF_body_read'],'Unread operator criteria, not snippet upgrade')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_restrictions_and_BEEC_uncertainty_preserved','certification_geographic_category_selection_commitment_outcome_separated','Map_change_and_page_dates_attributed','mainstream_routes_and_conditional_tactics_preserved','failed_operator_body_not_replaced_by_search_snippets'];negative=['original_certification_or_legal_authority_verified','individual_certificate_identity_or_award_verified','actual_contract_payment_jobs_or_causal_outcomes_verified','private_system_or_record_accessed','source_bytes_saved','visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==4 and sl['query_calls']==2 and sl['unique_primary_targets']==4 and sl['readable_primary_publications']==3 and sl['guarded_source_operations']==4,'Bounded query/source coverage')
 failures=sl['failed_source_requests'];need(sl['technical_failed_request_attempts']==1 and len(failures)==1,'One actual failure');failure=failures[0];need(failure['url']==u and failure['observed_HTTP_status']==502 and failure['status']=='HTTP502_Bad_Gateway' and failure['attempts']==1 and not failure['substantive_content_read'] and not failure['retry_or_alternate_route_used'],'Exact502not403,no retry/body recovery')
 for k in ['new_access_denials','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages_requested']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_current_task_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 need(sl['inherited_BEEC_download_outcome_uncertain'],'Prior transfer uncertainty retained')
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry']+[u] and len(nxt['do_not_blindly_retry'])==104 and nxt['new_stopped_sources']==[u] and nxt['new_stop_details']==[failure] and nxt['source_specific_blocker']==failure,'103 inherited stops plus exact failed target')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==4 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[] and nxt['certificate_download_outcome_uncertain'],'Aliases/domain/transfer preserved')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==103 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==[failure],'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==4 and {x['url'] for x in ops}==urls,'Four guarded once-only requests')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])|{x['url'] for x in pf['additional_current_task_restrictions']}|{pf['related_copy_restriction']['url']}
 for x in ops:
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==103 and x['aliases_at_preflight']==4 and x['additional_restrictions_checked']==2 and x['outcome'],'Guarded source operation')
 need(pf['additional_current_task_restrictions']==on['additional_current_task_restrictions']==nxt['additional_current_task_restrictions'] and pf['related_copy_restriction']==on['related_unrequested_policy_copy_route']==nxt['related_unrequested_policy_copy_route'],'Extra/copy restriction')
 need(nxt['unavailable_visual_requests']==on['unavailable_visual_requests']==pf['unavailable_visual_requests_preserved'],'Rendering limits unchanged')
 hv=read(R/'power-map/handover-overnight-v138.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3727 and hv['local_links_checked']==994 and hv['inherited_BEEC_download_outcome_uncertain'],'H138 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H138 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'source_identities':4,'readable_primary_publications':3,'source_operations_preflight_checked':4,'manual_locators':8,'queries':4,'query_calls':2,'new_access_denials':0,'technical_failed_request_attempts':1,'observed_new_failure_HTTP_status':502,'visual_pages_requested':0,'visual_pages_inspected':0,'failed_requests_repeated':0,'new_stopped_primary_targets':1,'retained_total_stopped_primary_targets':104,'retained_total_equivalent_aliases':4,'accepted_bounded_findings':8,'handover_links_rechecked':994,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'related_copy_recovery_exclusion_preserved':True,'inherited_unavailable_visual_requests_preserved':True,'original_operator_PDF_body_or_criteria_read':False,'original_legal_or_partnership_authority_verified':False,'individual_certification_identity_or_award_verified':False,'actual_contract_payment_jobs_or_causal_outcomes_verified':False,'private_system_or_record_accessed':False,'inherited_BEEC_download_outcome_uncertain':True,'pending_current_task_actions':False,'limits':['Three governmentpolicyHTMLpages,oneoperatorPDF502failure; no detailedoperatorcriteria/data,sourcebytes/hash/archive or visualreview. Failedbody not recovered or replaced by snippets.','CertificationplusVictorianoperation/premises concernsonecategory; mainstream/other routes and value/contextqualifications retained. DatedMapchange/agencyduties/tactics not originallegalinstruments or actualcompliance.','No individualcertificate/identity/award,originalpartnershipfunding/statutorydelegation,currentMapavailability,signedcommitments,payment/jobs/causaloutcomes verified.','No retry/recovery,privateportal/files,Finderquery,contact/request,upload/publication or externalaction. All inheritedholds/restrictions/gaps and BEECtransferuncertainty retained.','Scoped inventory/links,not wholeworkspace/livedatabase or independentlegal/financialassurance. Assistantmode2researchacceptance,not user/independentreview,policyadoption,canonicalapplication orholdrelease.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
