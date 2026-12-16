"""Scoped preservation and TGA scheduling and access-stage checks."""
from pathlib import Path
from datetime import date
import hashlib,json,sys,re,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'dixon-cslr-historical-legislation-access-limits.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3394,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_nvr_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];urls={x['url'] for x in ss};sids={x['id'] for x in ss}
 need(len(ss)==len(urls)==len(sids)==4 and sids=={'notice','qa','decision','july'} and all(x['substantive_content_read'] and x['url'].startswith('https://www.tga.gov.au/') for x in ss),'Four readable TGA publications')
 need(all(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'] for x in ss),'Reference-only sources')
 need(next(x for x in ss if x['id']=='decision')['pages']==11,'Original notice text page count')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aids)==len(aa['manual_rows'])==9 and aa['visual_review']==[],'Nine locators, no visual review')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and x['observation'] and set(x['pdf_pages'])<=set(range(4,12)) and not x['source_hash_bound'],'Locator scope')
 fs=read(D/'findings.json');ids=['PS'+str(i) for i in range(1,10)];need(fs['research_only'] and fs['original_agenda_section']=='3' and fs['cross_reference_agenda_sections']==['4','25'] and [x['id'] for x in fs['rows']]==ids,'Findings scope')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified finding')
 for k in ['agenda_ref','predecessor_preservation_ref']:verify(fs[k])
 need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No upgrade to law or individual exercise')
 t=fs['source_fields'];need(t['notice_publication_date']=='2023-02-03' and t['qa_updated_date']=='2023-02-10' and t['implementation_date_in_notice']=='2023-07-01' and t['july_update_publication_date']=='2023-07-03' and t['independent_final_decisions_in_notice']==2,'Separate notice/implementation dates and decisions')
 need(t['notice_interim_decision_date']=='2022-10-21' and t['qa_interim_decision_month']=='2022-12' and t['interim_date_conflict_unresolved'],'Interim date conflict retained')
 need(t['indication_map']=={'psilocybine':'treatment-resistant depression','MDMA':'post-traumatic stress disorder'},'Separate indications')
 need(t['submissions_as_reported']=={'psilocybine_premeeting':{'total':6650,'written_component':2332},'psilocybine_interim':{'total':3442,'written_component':1758},'MDMA_premeeting':{'total':6505,'written_component':2068},'MDMA_interim':{'total':3403,'written_component':1658}},'Per-substance/round counts and written subsets')
 for x in t['submissions_as_reported'].values():need(0<=x['written_component']<=x['total'],'Subset not additional count')
 need(t['original_PDF_pages']==11 and t['publications_read']==4 and t['individual_approvals_or_patients_verified']==0 and aa['selected_PDF_text_pages_one_based']==list(range(4,12)),'Text scope and no individual outcomes')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds preserved')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Bounded disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application or invented review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_targets_preflight_checked','inherited_stops_preserved','two_final_decisions_and_product_registration_separated','AP_HREC_trial_state_and_supply_gates_separated','delegate_advice_and_minister_roles_separated','stated_reasons_participation_and_outcomes_separated','interim_date_conflict_preserved','dated2023_and_current2026_status_separated','temporary_browser_tab_closed'];negative=['historical_statutes_or_actual_delegation_verified','original_ACMS_advice_or_stakeholder_causation_verified','individual_authorisations_supply_or_outcomes_verified','private_prescriber_patient_or_health_records_accessed','underlying_API_exports_or_downloads_used','restricted_annexures_accessed','source_bytes_saved','visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==3 and sl['query_calls']==2 and sl['unique_primary_targets']==4 and sl['readable_primary_publications']==4 and sl['guarded_source_operations']==5 and sl['failed_source_requests']==[] and sl['selected_PDF_text_pages_one_based']==list(range(4,12)),'Bounded coverage')
 bn=sl['browser_notes'];need(bn['created_tab']=='24' and bn['pdf_link_AX_index']==73 and bn['closed'] and bn['empty_task_tab_inventory_verified'] and not bn['private_AP_or_patient_records_accessed'] and not bn['underlying_API_download_or_screenshot_used'],'Public href discovery and browser cleanup')
 for k in ['technical_failed_request_attempts','new_access_denials','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_or_uncertain_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 nxt=read(D/'next-step.json');on=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'] and not nxt['historical_verification_complete'],'Next boundary')
 need(nxt['do_not_blindly_retry']==on['do_not_blindly_retry'] and len(nxt['do_not_blindly_retry'])==93 and nxt['new_stopped_sources']==[],'Stop extension')
 need(nxt['stopped_url_aliases']==on['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==2 and nxt['new_stopped_aliases']==[] and nxt['do_not_access_domains']==on['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Aliases/domain preserved')
 need(nxt['source_specific_blocker'] is None,'No new source blocker')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==93 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in on['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==[],'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==5 and len({x['url'] for x in ops})==4 and {x['url'] for x in ops}==urls,'Source operations')
 stopped=set(on['do_not_blindly_retry'])|set(pf['aliases_checked'])
 for x in ops:
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']) and x['stops_at_preflight']==93,'Guarded request')
 hv=read(R/'power-map/handover-overnight-v114.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3391 and hv['local_links_checked']==802,'H114 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H114 link '+p)
 links=[]
 for u in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in u:need(u in urls,'Source citation '+u)
  else:
   p=(D/u).resolve();need(p.is_file() or p==D/'verification.json','Link '+u);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'primary_publications':4,'source_operations_preflight_checked':5,'manual_locators':9,'queries':3,'query_calls':2,'original_PDF_text_pages':11,'selected_PDF_text_pages_one_based':list(range(4,12)),'new_access_denials':0,'technical_failed_request_attempts':0,'failed_requests_repeated':0,'new_stopped_primary_targets':0,'retained_total_stopped_primary_targets':93,'retained_total_equivalent_aliases':2,'accepted_bounded_findings':9,'handover_links_rechecked':802,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'restricted_annexures_accessed':False,'private_prescriber_patient_or_health_records_accessed':False,'temporary_public_tab_closed':True,'interim_date_conflict_preserved':True,'historical_law_or_actual_delegation_independently_verified':False,'individual_authorisations_treatments_or_outcomes_verified':False,'pending_or_uncertain_actions':False,'limits':['Scoped inventory, not whole workspace/live database or independent legal/clinical assurance.','Four same-regulator publications, including original public final-decision notice. Two independent substance decisions are not product registration or current2026 ARTG status.','OriginalPDF11pages text-readable; selected pages4-11 anchored, no source bytes/hash/archive, screenshot/visual review or coloured-markup audit. Not consolidated Standard or historical Act/Regulations/delegation verification.','Notice interim21October2022 versus Q&A December2022 conflict preserved. Per-substance/round submission counts are not unique people/votes or stakeholder causation.','HREC/AP/trial/state/import/supply gates and July pathway account do not establish individual authorisations, compliance, actual treatment, reports, reimbursement or health outcomes. Dated agency reasons are not independent clinical advice.','Public AX used only for exact PDF href on successful notice; tab24 closed/empty inventory verified. No private health/prescriber records, API/export/download/contact/upload.','Mode2 assistant bounded research acceptance, not individual user/independent review, policy adoption or canonical application. All inherited holds/gates/stops/gaps retained.'],'packet_files':outputs}

if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
