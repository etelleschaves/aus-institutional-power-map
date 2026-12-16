"""Scoped integrity and evidence-boundary checks, not an independent legal/financial audit."""
from pathlib import Path
import hashlib,json,sys,re,importlib.util
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parents[2];P=D.parent/'victoria-cds-historical-statutory-framework.2026-11-04'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':str(p.relative_to(R)),'sha256':sha(p)}
def check():
 errors=[]
 def need(b,s):
  if not b:errors.append(s)
 def verify(x):
  p=R/x['path'];need(p.is_file() and sha(p)==x['sha256'],'Drift '+str(p))
 base=read(D/'preservation-baseline.json')['files'];need(len(base)==len({x['path'] for x in base})==3044,'Inventory')
 for x in base:verify(x)
 spec=importlib.util.spec_from_file_location('safe_trustees_prior',P/'validate_packet.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);prior=m.check();need(prior['ok'] and prior==read(P/'verification.json'),'Safe predecessor receipt')
 ss=read(D/'sources.json');sources=ss['sources'];sids={x['id'] for x in sources};urls={x['url'] for x in sources};need(len(sources)==len(sids)==len(urls)==2 and ss['publication_identity'],'One report, two formats')
 for x in sources:need(x['publication_date']=='2019-06-27' and x['substantive_content_read'] and not x['source_bytes_saved'] and x['source_sha256'] is None and not x['governed_archive'],'Selected reference-only source')
 need(next(x['PDF_page_count'] for x in sources if x['id']=='report-pdf')==106,'PDF metadata')
 aa=read(D/'anchors.json');aids={x['id'] for x in aa['manual_rows']};need(len(aa['manual_rows'])==len(aids)==9 and aa['visual_review']==[],'Nine text locators')
 for x in aa['manual_rows']:
  need(x['source_id'] in sids and x['locator'] and x['observation'] and not x['source_hash_bound'],'Anchor')
  need(all(0<=p<106 for p in x['pdf_pages']) and (x['source_id']=='report-pdf' or x['pdf_pages']==[]),'PDF page bound')
 fs=read(D/'findings.json');ids=['ST'+str(i) for i in range(1,9)];need(fs['research_only'] and fs['original_agenda_section']=='71' and fs['cross_reference_agenda_sections']==['5','9'] and [x['id'] for x in fs['rows']]==ids,'Agenda/findings')
 for x in fs['rows']:need(x['qualification'] and set(x['anchor_ids'])<=aids,'Qualified evidence')
 verify(fs['agenda_ref']);verify(fs['predecessor_preservation_ref']);need(fs['rows'][-1]['claim_type']=='analyst_recommendation' and all(v is False for v in fs['stage_boundaries'].values()),'Stage limits')
 ts=fs['temporal_scope'];need(ts['report_date']=='2019-06-27' and ts['investigation_notice_date_reported']=='2018-07-05' and ts['prospective_fee_review_month']==ts['prospective_CSA_variation_month']=='2019-12' and ts['prospective_conditional_threshold_decision_month']=='2020-06' and not ts['historical_legal_editions_checked'] and not ts['actual_completion_or_deadline_breach_verified'],'Separate dates and unknown compliance')
 av=fs['reported_aggregate_values'];need([av[k] for k in ['selected_cases','complaints_since2015','approx_redress_AUD','redress_clients','apologies','agreed_meet_or_consult']]==[30,648,65000,13,11,5] and not av['population_rate_or_complete_remediation_inferred'] and not av['bank_settlement_independently_verified'],'Attributed aggregates, no prevalence or payment assurance')
 need('subject to Treasurer approval' in fs['rows'][4]['qualification'] and 'no application/ruling' in fs['rows'][4]['qualification'],'Conditional response preserved')
 need('Both HTML and PDFtext repeat' in fs['rows'][5]['qualification'] and 'missed deadlines' in fs['rows'][5]['qualification'],'Unresolved source wording and no breach inference')
 dec=read(D/'decisions.json');old=read(P/'decisions.json');verify(dec['authority_ref']);need({k:v for k,v in dec.items() if k not in ['rows','recorded_on']}=={k:v for k,v in old.items() if k not in ['rows','recorded_on']},'Authority and holds')
 need([x['finding_id'] for x in dec['rows']]==ids and all(x['status']=='accepted_bounded_research' and x['scope'] and x['reason'] for x in dec['rows']),'Research acceptance')
 need(len(dec['retained_holds'])==11 and not dec['individual_user_review'] and not dec['independent_review'] and not dec['holds_released'] and not dec['canonical_ids_allocated'] and not dec['canonical_catalogue_schema_queue_changes'] and not dec['policy_adopted'],'No application/individual review')
 gates=read(R/'power-map/13-government-positions/nsw-chief-endpoint-policy-v2.2026-11-03/policy-draft.json')['release_gates'];need(len(gates)==7 and all(x['status']=='not_satisfied_by_this_draft' for x in gates),'Seven NSW gates')
 positive=['research_only','all_explicit_sources_preflight_checked','inherited_stops_preserved','report_formats_not_independent_corroboration','recommendation_response_execution_outcome_separated','conditional_response_and_text_ambiguity_preserved','sample_not_population_rate','no_client_sensitive_profiles_extracted'];negative=['historical_law_independently_verified','later_implementation_verified','source_bytes_saved','visual_review_completed','canonical_application','external_action'];pr=read(D/'process.json');need(set(pr)==set(positive+negative),'Process fields')
 for k,v in pr.items():need(v is (k in positive),'Process '+k)
 sl=read(D/'search-log.json');need(len(sl['queries'])==6 and sl['query_calls']==4 and sl['unique_opened_primary_targets']==2 and sl['distinct_report_publications']==1 and sl['substantive_source_formats_read']==2 and sl['PDF_report_page_count']==106 and sl['guarded_source_operation_groups']==5 and sl['reader_requests']==8,'Coverage')
 need(sl['failed_source_requests']==[] and sl['followthrough_search_limits'],'No failures or negative follow-through inference')
 for k in ['technical_failed_request_attempts','new_access_denials','failed_requests_repeated','inherited_stopped_targets_requested','stopped_domains_requested','source_bytes_saved','visual_pages']:need(sl[k]==0,'Attempts '+k)
 for k in ['pending_or_uncertain_actions','excluded_RSL_artifact_accessed','external_action']:need(sl[k] is False,'Action '+k)
 nxt=read(D/'next-step.json');oldnext=read(P/'next-step.json');need(nxt['bounded_check_complete'] and nxt['holds_unchanged'] and not nxt['application_authorized'] and not nxt['crucial_user_decision_required_now'],'Next boundary')
 need(nxt['do_not_blindly_retry']==oldnext['do_not_blindly_retry'] and len(nxt['do_not_blindly_retry'])==67 and nxt['new_stopped_sources']==[] and nxt['inherited_stops_preserved'],'All exact stops unchanged')
 need(nxt['stopped_url_aliases']==oldnext['stopped_url_aliases'] and len(nxt['stopped_url_aliases'])==1 and nxt['do_not_access_domains']==oldnext['do_not_access_domains']==['abcb.gov.au'] and nxt['new_domain_stops']==[],'Alias/domain')
 for k,v in nxt.items():
  if k.startswith('preserved_') and k.endswith('_ref'):verify(v)
 pf=sl['preflight'];verify(pf['inherited_next_step_ref']);need(pf['stops_checked']==67 and pf['aliases_checked']==[x['equivalent_resolved_url'] for x in oldnext['stopped_url_aliases']] and pf['domains_checked']==['abcb.gov.au'] and pf['new_failures']==[],'Preflight inputs')
 ops=pf['source_operations'];need(len(ops)==5 and {x['url'] for x in ops}==urls,'Operation groups')
 stopped=set(oldnext['do_not_blindly_retry'])|set(pf['aliases_checked'])
 for x in ops:
  host=x['url'].split('/')[2];need(x['preflight_passed'] and x['url'] not in stopped and not any(host==d or host.endswith('.'+d) for d in pf['domains_checked']),'Guarded source')
 hv=read(R/'power-map/handover-overnight-v89.2026-11-04/verification.json');need(hv['ok'] and hv['protected_files_checked']==3041 and hv['local_links_checked']==602,'H89 receipt')
 for x in hv['output_files']:verify(x)
 for p in hv['local_link_targets']:need((R/p).is_file(),'H89 link '+p)
 links=[]
 for t in re.findall(r'\[[^\]]+\]\(([^)]+)\)',(D/'README.md').read_text()):
  if '://' in t:need(t in urls,'Source citation '+t)
  else:
   p=(D/t).resolve();need(p.is_file() or p==D/'verification.json','Link '+t);links.append(str(p.relative_to(R)))
 outputs=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name!='verification.json'];need(len(outputs)==10,'Eleven-file packet')
 if (D/'verification.json').exists():need(read(D/'verification.json')['packet_files']==outputs,'Frozen packet')
 for x in base:verify(x)
 return {'ok':not errors,'recorded_on':'2026-11-04','errors':errors,'protected_files_checked':len(base),'safe_predecessor_receipt_reproduced':prior==read(P/'verification.json'),'unique_requested_primary_targets':2,'distinct_report_publications':1,'source_operations_preflight_checked':5,'reader_requests':8,'substantive_source_formats_read':2,'PDF_report_page_count':106,'manual_locators':9,'queries':6,'new_access_denials':0,'technical_failed_request_attempts':0,'failed_requests_repeated':0,'new_stopped_primary_targets':0,'retained_total_stopped_primary_targets':67,'accepted_bounded_findings':8,'handover_links_rechecked':602,'local_links_checked':len(links),'retained_holds':dec['retained_holds'],'unsatisfied_NSW_gates':7,'canonical_catalogue_schema_queue_hold_changes':False,'excluded_RSL_artifact_accessed':False,'pending_or_uncertain_actions':False,'limits':['Scoped inventory, not whole workspace/live database.','Two formats of one2019report, selected institutional/aggregate text only; no individual sensitive profiles extracted.','Recommendations/conditional responses and limited reported redress, not historical-law, executed instruments, independently reconciled settlement or later outcome assurance.','Recommendation5wording retained, no intent/correction or deadline-breach inference. Follow-through search incomplete, no non-action inference.','No bytes/hash/archive, local extraction or visual PDFreview. Mode2assistant acceptance, not user/independent review.'],'packet_files':outputs}
if __name__=='__main__':
 v=check();print(json.dumps(v,indent=2));sys.exit(0 if v['ok'] else 1)
