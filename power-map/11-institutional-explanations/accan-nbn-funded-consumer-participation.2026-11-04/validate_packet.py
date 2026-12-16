"""Scoped integrity and evidence-boundary checks, not independent legal/economic assurance."""
from pathlib import Path
import hashlib,json,sys,re,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'state-trustees-historical-authority-transition.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3072,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_accan_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json')['sources'];sids={x['id'] for x in ss};urls={x['url'] for x in ss};need(len(ss)==len(sids)==len(urls)==3 and all(x['substantive_content_read'] for x in ss),'Three primary records')
 for x in ss:need(not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'],'Reference-only evidence')
 need(next(x['PDF_pages'] for x in ss if x['id']=='submission')==162,'PDF metadata')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aa['manual_rows'])==len(aids)==9 and aa['visual_review']==[],'Nine locators')
 for x in aa['manual_rows']:need(x['source_id'] in sids and x['locator'] and x['observation'] and not x['source_hash_bound'] and all(0<=p<162 for p in x['pdf_pages']) and (x['source_id']=='submission' or x['pdf_pages']==[]),'Selected text anchor')
 fs=read(D/'findings.json');ids=['AC'+str(i) for i in range(1,9)];need(fs['research_only'] and fs['original_agenda_section']=='63' and fs['cross_reference_agenda_sections']==['11','12','25'] and [x['id'] for x in fs['rows']]==ids,'Agenda/findings')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified evidence')
 verify(fs['agenda_ref']);verify(fs['predecessor_preservation_ref']);need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'No stage/application inference')
 x=fs['temporal_and_amount_fields'];need(x['grant_announcement']=='2024-12-05' and x['reported_grant_AUD']==2560000 and x['separate_forecast_NBN_spend_AUD']==110000000000 and x['forecast_horizon_year']==2040,'Distinct funding/forecast categories')
 need(x['announced_expected_regulatory_start']=='2026-07-01' and x['announced_expected_regulatory_end']=='2029-06-30' and x['announced_expected_final_decision_by']=='2026-06-30' and x['consultation_cycle_length_options_years']==[3,4,5],'Expected dates not approved cycle')
 need(x['consultation_stage_label']=='2025-08-22' and x['stated_initial_submission_deadline']=='2025-09-19' and x['submission_document_date']=='2025-11-04' and x['regulator_listing_date']=='2025-11-06' and x['unread_NBN_response_listing_date']=='2025-12-17','Separate date types')
 for k in ['actual_receipt_date_or_timeliness_verified','final_decision_or_proposal_implementation_verified','funding_payment_or_forecast_expenditure_approved_verified']:need(x[k] is False,'Unverified stage '+k)
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority/holds')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Disposition')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No canonical application/individual review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven gates')
 positive=['research_only','all_explicit_sources_preflight_checked','inherited_stops_preserved','funding_not_control_or_payment','published_submission_not_regulatory_endorsement','document_listing_and_receipt_dates_separated','mixed_positions_and_future_proposals_attributed','consultant_roles_not_approval_power'];negative=['historical_law_independently_verified','original_grant_contract_or_payment_verified','regulatory_adoption_or_causal_outcomes_verified','source_bytes_saved','visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==3 and sl['query_calls']==1 and sl['unique_opened_primary_targets']==3 and sl['substantive_source_records_read']==3 and sl['HTML_sources_read']==2 and sl['PDF_sources_selected_text_read']==1 and sl['PDF_report_page_count']==162 and sl['guarded_source_operations']==sl['reader_requests']==6,'Coverage')
 need(sl['failed_source_requests']==[],'No failed requests')
 for k in ['technical_failed_request_attempts','new_access_denials','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_or_uncertain_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 nxt=read(D/'next-step.json');oldnext=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'],'Next boundary')
 need(nxt['do_not_blindly_retry']==oldnext['do_not_blindly_retry'] and len(nxt['do_not_blindly_retry'])==70 and nxt['new_stopped_sources']==[] and nxt['inherited_stops_preserved'],'Exact stops unchanged')
 need(nxt['stopped_url_aliases']==oldnext['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==1 and nxt['do_not_access_domains']==oldnext['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Alias/domain')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 leads=nxt['new_independent_primary_leads_not_opened'];need(len(leads)==1 and leads[0]['listing_date']=='2025-12-17' and leads[0]['source_page_url'] in urls and 'not yet inspected' in leads[0]['status'],'Unopened counterparty lead')
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==70 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in oldnext['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==[],'Preflight input')
 ops=pf['source_operations'];need(len(ops)==6 and {x['url'] for x in ops}==urls,'Source operation accounting')
 stopped=set(oldnext['do_not_blindly_retry'])|set(pf['aliases_checked'])
 for x in ops:
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']),'Guarded source')
 hv=read(R/'power-map/handover-overnight-v91.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3069 and hv['local_links_checked']==618,'H91 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H91 link '+p)
 links=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in urls,'Source citation '+t)
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Link '+t);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'unique_requested_primary_targets':3,'source_operations_preflight_checked':6,'substantive_source_records_read':3,'selected_PDF_source_page_pairs':len({p for x in aa['manual_rows'] for p in x['pdf_pages']}),'manual_locators':9,'queries':3,'new_access_denials':0,'technical_failed_request_attempts':0,'failed_requests_repeated':0,'new_stopped_primary_targets':0,'retained_total_stopped_primary_targets':70,'accepted_bounded_findings':8,'handover_links_rechecked':618,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'pending_or_uncertain_actions':False,'limits':['Scoped inventory, not whole workspace/live database.','Recipient grant statement, regulator consultation/listing and selected original submission, not grant execution/payment, legal-edition or economic/sampling audit.','Document/listing/receipt dates separate; no timeliness, decision, adoption or causal-impact conclusion.','Attributed mixed advocacy, consultants/forum and proposed work only. Reply/attachments/final determination unread.','Reference-only text, no new bytes/hash/archive/download/extraction/visual review. Mode2assistant acceptance, not user/independent review.'],'packet_files':outputs}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
